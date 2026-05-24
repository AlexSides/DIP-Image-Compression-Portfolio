#!/usr/bin/env python3

from pathlib import Path
import argparse
import csv
import io
import math
import time

import cv2
import numpy as np


CSV_COLUMNS = [
    "method",
    "resolution",
    "image_name",
    "original_size_bytes",
    "compressed_size_bytes",
    "compression_ratio",
    "size_reduction_percent",
    "mse",
    "psnr",
    "runtime_seconds",
]


def list_images(image_dir):
    extensions = {".jpg", ".jpeg", ".png"}
    return sorted(
        p for p in image_dir.iterdir()
        if p.is_file() and p.suffix.lower() in extensions
    )


def mse_psnr(original, reconstructed):
    diff = original.astype(np.float64) - reconstructed.astype(np.float64)
    mse = float(np.mean(diff * diff))

    if mse == 0.0:
        psnr = float("inf")
    else:
        psnr = float(10.0 * math.log10((255.0 * 255.0) / mse))

    return mse, psnr


def format_float(value):
    if math.isinf(value):
        return "inf"
    return f"{value:.6f}"


def pad_to_block_size(image, block_size):
    height, width = image.shape[:2]

    pad_h = (block_size - (height % block_size)) % block_size
    pad_w = (block_size - (width % block_size)) % block_size

    padded = np.pad(
        image,
        ((0, pad_h), (0, pad_w), (0, 0)),
        mode="edge"
    )

    return padded, height, width


def make_ifs_transforms(num_transforms, seed):
    rng = np.random.default_rng(seed)
    return rng.uniform(-1.0, 1.0, size=(num_transforms, 6)).astype(np.float32)


def fractal_style_reconstruct(
    image_bgr,
    block_size,
    quant_step,
    num_transforms,
    ifs_seed,
    perturbation_strength
):
    if block_size < 2:
        raise ValueError("block_size must be at least 2.")

    if quant_step <= 0:
        raise ValueError("quant_step must be positive.")

    transforms = make_ifs_transforms(num_transforms, ifs_seed)

    padded, original_h, original_w = pad_to_block_size(image_bgr, block_size)
    padded_f32 = padded.astype(np.float32)

    h, w, channels = padded_f32.shape

    compressed_h = h // block_size
    compressed_w = w // block_size

    compressed_blocks = np.zeros((compressed_h, compressed_w, channels), dtype=np.int16)
    reconstructed = np.zeros_like(padded_f32)

    if num_transforms > 0:
        transform_bias = float(np.mean(transforms[:, [0, 3]]))
    else:
        transform_bias = 0.0

    for y in range(compressed_h):
        for x in range(compressed_w):
            y0 = y * block_size
            x0 = x * block_size

            block = padded_f32[y0:y0 + block_size, x0:x0 + block_size, :]

            block_mean = np.mean(block, axis=(0, 1))
            block_mean = block_mean + perturbation_strength * transform_bias

            q_mean = np.round(block_mean / quant_step).astype(np.int16)
            compressed_blocks[y, x, :] = q_mean

            rec_color = q_mean.astype(np.float32) * quant_step
            reconstructed[y0:y0 + block_size, x0:x0 + block_size, :] = rec_color

    reconstructed = reconstructed[:original_h, :original_w, :]
    reconstructed_u8 = np.clip(np.round(reconstructed), 0, 255).astype(np.uint8)

    return reconstructed_u8, compressed_blocks, transforms


def estimate_compressed_size_bytes(
    compressed_blocks,
    transforms,
    original_shape,
    block_size,
    quant_step,
    num_transforms,
    perturbation_strength
):
    buffer = io.BytesIO()

    np.savez_compressed(
        buffer,
        compressed_blocks=compressed_blocks,
        transforms=transforms,
        original_shape=np.array(original_shape, dtype=np.int32),
        block_size=np.array([block_size], dtype=np.int32),
        quant_step=np.array([quant_step], dtype=np.float32),
        num_transforms=np.array([num_transforms], dtype=np.int32),
        perturbation_strength=np.array([perturbation_strength], dtype=np.float32),
    )

    return len(buffer.getvalue())


def process_one_image(
    image_path,
    output_dir,
    resolution,
    block_size,
    quant_step,
    num_transforms,
    ifs_seed,
    perturbation_strength,
    save_images
):
    start = time.perf_counter()

    original = cv2.imread(str(image_path), cv2.IMREAD_COLOR)
    if original is None:
        raise ValueError(f"Could not read image: {image_path}")

    reconstructed, compressed_blocks, transforms = fractal_style_reconstruct(
        image_bgr=original,
        block_size=block_size,
        quant_step=quant_step,
        num_transforms=num_transforms,
        ifs_seed=ifs_seed,
        perturbation_strength=perturbation_strength,
    )

    if save_images:
        output_dir.mkdir(parents=True, exist_ok=True)
        output_path = output_dir / f"{image_path.stem}_fractal.png"
        ok = cv2.imwrite(str(output_path), reconstructed)
        if not ok:
            raise RuntimeError(f"Could not save image: {output_path}")

    mse, psnr = mse_psnr(original, reconstructed)

    original_size_bytes = int(original.nbytes)

    compressed_size_bytes = estimate_compressed_size_bytes(
        compressed_blocks=compressed_blocks,
        transforms=transforms,
        original_shape=original.shape,
        block_size=block_size,
        quant_step=quant_step,
        num_transforms=num_transforms,
        perturbation_strength=perturbation_strength,
    )

    compression_ratio = original_size_bytes / compressed_size_bytes
    size_reduction_percent = (1.0 - compressed_size_bytes / original_size_bytes) * 100.0

    runtime = time.perf_counter() - start

    return {
        "method": "fractal_style",
        "resolution": resolution,
        "image_name": image_path.name,
        "original_size_bytes": original_size_bytes,
        "compressed_size_bytes": compressed_size_bytes,
        "compression_ratio": format_float(compression_ratio),
        "size_reduction_percent": format_float(size_reduction_percent),
        "mse": format_float(mse),
        "psnr": format_float(psnr),
        "runtime_seconds": format_float(runtime),
    }


def write_csv(csv_path, rows):
    csv_path.parent.mkdir(parents=True, exist_ok=True)

    with csv_path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)


def run_for_resolution(
    project_root,
    resolution,
    limit,
    block_size,
    quant_step,
    num_transforms,
    ifs_seed,
    perturbation_strength,
    save_images
):
    image_dir = project_root / "datasets" / f"dataset_{resolution}" / "images"
    output_dir = project_root / "outputs" / "fractal" / str(resolution)

    if limit > 0:
        csv_path = project_root / "results" / "raw" / f"fractal_{resolution}_test{limit}.csv"
    else:
        csv_path = project_root / "results" / "raw" / f"fractal_{resolution}.csv"

    if not image_dir.exists():
        raise FileNotFoundError(f"Missing image folder: {image_dir}")

    image_paths = list_images(image_dir)

    if limit > 0:
        image_paths = image_paths[:limit]

    rows = []

    print(f"[fractal] resolution={resolution}, images={len(image_paths)}")
    print(
        f"[fractal] block_size={block_size}, quant_step={quant_step}, "
        f"num_transforms={num_transforms}, perturbation_strength={perturbation_strength}"
    )

    for idx, image_path in enumerate(image_paths, start=1):
        image_ifs_seed = ifs_seed + resolution * 1000 + idx

        row = process_one_image(
            image_path=image_path,
            output_dir=output_dir,
            resolution=resolution,
            block_size=block_size,
            quant_step=quant_step,
            num_transforms=num_transforms,
            ifs_seed=image_ifs_seed,
            perturbation_strength=perturbation_strength,
            save_images=save_images,
        )

        rows.append(row)

        if idx <= 5 or idx % 500 == 0:
            print(
                f"{idx}/{len(image_paths)} {image_path.name} "
                f"MSE={row['mse']} PSNR={row['psnr']} CR={row['compression_ratio']}"
            )

    write_csv(csv_path, rows)
    print(f"Saved CSV: {csv_path}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-root", default=".")
    parser.add_argument("--resolution", choices=["64", "128", "224", "all"], default="64")
    parser.add_argument("--limit", type=int, default=5)
    parser.add_argument("--block-size", type=int, default=2)
    parser.add_argument("--quant-step", type=float, default=4.0)
    parser.add_argument("--num-transforms", type=int, default=50)
    parser.add_argument("--ifs-seed", type=int, default=777)
    parser.add_argument("--perturbation-strength", type=float, default=0.0)
    parser.add_argument("--save-images", action="store_true")

    args = parser.parse_args()

    project_root = Path(args.project_root).resolve()

    if args.resolution == "all":
        resolutions = [64, 128, 224]
    else:
        resolutions = [int(args.resolution)]

    for resolution in resolutions:
        run_for_resolution(
            project_root=project_root,
            resolution=resolution,
            limit=args.limit,
            block_size=args.block_size,
            quant_step=args.quant_step,
            num_transforms=args.num_transforms,
            ifs_seed=args.ifs_seed,
            perturbation_strength=args.perturbation_strength,
            save_images=args.save_images,
        )


if __name__ == "__main__":
    main()
