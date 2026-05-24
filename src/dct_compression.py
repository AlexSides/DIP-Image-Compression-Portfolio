#!/usr/bin/env python3

from pathlib import Path
import argparse
import csv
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


def dct_reconstruct(image_bgr, block_size, keep_fraction, quant_step):
    if not (0.0 < keep_fraction <= 1.0):
        raise ValueError("keep_fraction must be between 0 and 1.")

    if quant_step <= 0:
        raise ValueError("quant_step must be positive.")

    padded, original_h, original_w = pad_to_block_size(image_bgr, block_size)
    padded = padded.astype(np.float32)

    h, w, channels = padded.shape

    reconstructed = np.zeros_like(padded, dtype=np.float32)
    quantized_coeffs = np.zeros((h, w, channels), dtype=np.int16)

    coeffs_to_keep = max(1, int(round(keep_fraction * block_size * block_size)))

    for c in range(channels):
        for y in range(0, h, block_size):
            for x in range(0, w, block_size):
                block = padded[y:y + block_size, x:x + block_size, c]

                dct_block = cv2.dct(block)

                flat = dct_block.flatten()
                keep_indices = np.argsort(np.abs(flat))[-coeffs_to_keep:]

                compressed_flat = np.zeros_like(flat)
                compressed_flat[keep_indices] = flat[keep_indices]

                compressed_block = compressed_flat.reshape((block_size, block_size))

                q_block = np.round(compressed_block / quant_step).astype(np.int16)
                quantized_coeffs[y:y + block_size, x:x + block_size, c] = q_block

                dequantized_block = q_block.astype(np.float32) * quant_step
                rec_block = cv2.idct(dequantized_block)

                reconstructed[y:y + block_size, x:x + block_size, c] = rec_block

    reconstructed = reconstructed[:original_h, :original_w, :]
    reconstructed_u8 = np.clip(np.round(reconstructed), 0, 255).astype(np.uint8)

    return reconstructed_u8, quantized_coeffs


def estimate_compressed_size_bytes(coeffs):
    """
    Estimate compressed size by encoding quantized DCT coefficients into a compressed NPZ in memory.
    This avoids creating thousands of NPZ files during testing.
    """
    import io

    buffer = io.BytesIO()
    np.savez_compressed(buffer, coeffs=coeffs)
    return len(buffer.getvalue())


def process_one_image(
    image_path,
    output_dir,
    resolution,
    block_size,
    keep_fraction,
    quant_step,
    save_images
):
    start = time.perf_counter()

    original = cv2.imread(str(image_path), cv2.IMREAD_COLOR)
    if original is None:
        raise ValueError(f"Could not read image: {image_path}")

    reconstructed, coeffs = dct_reconstruct(
        image_bgr=original,
        block_size=block_size,
        keep_fraction=keep_fraction,
        quant_step=quant_step,
    )

    if save_images:
        output_dir.mkdir(parents=True, exist_ok=True)
        output_path = output_dir / f"{image_path.stem}_dct.png"
        ok = cv2.imwrite(str(output_path), reconstructed)
        if not ok:
            raise RuntimeError(f"Could not save image: {output_path}")

    mse, psnr = mse_psnr(original, reconstructed)

    original_size_bytes = int(original.nbytes)
    compressed_size_bytes = estimate_compressed_size_bytes(coeffs)

    compression_ratio = original_size_bytes / compressed_size_bytes
    size_reduction_percent = (1.0 - compressed_size_bytes / original_size_bytes) * 100.0

    runtime = time.perf_counter() - start

    return {
        "method": "dct",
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
    keep_fraction,
    quant_step,
    save_images
):
    image_dir = project_root / "datasets" / f"dataset_{resolution}" / "images"
    output_dir = project_root / "outputs" / "dct" / str(resolution)

    if limit > 0:
        csv_path = project_root / "results" / "raw" / f"dct_{resolution}_test{limit}.csv"
    else:
        csv_path = project_root / "results" / "raw" / f"dct_{resolution}.csv"

    if not image_dir.exists():
        raise FileNotFoundError(f"Missing image folder: {image_dir}")

    image_paths = list_images(image_dir)

    if limit > 0:
        image_paths = image_paths[:limit]

    rows = []

    print(f"[dct] resolution={resolution}, images={len(image_paths)}")
    print(f"[dct] block_size={block_size}, keep_fraction={keep_fraction}, quant_step={quant_step}")

    for idx, image_path in enumerate(image_paths, start=1):
        row = process_one_image(
            image_path=image_path,
            output_dir=output_dir,
            resolution=resolution,
            block_size=block_size,
            keep_fraction=keep_fraction,
            quant_step=quant_step,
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
    parser.add_argument("--block-size", type=int, default=8)
    parser.add_argument("--keep-fraction", type=float, default=0.25)
    parser.add_argument("--quant-step", type=float, default=10.0)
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
            keep_fraction=args.keep_fraction,
            quant_step=args.quant_step,
            save_images=args.save_images,
        )


if __name__ == "__main__":
    main()
