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


def process_one_image(image_path, output_dir, resolution, png_level, save_images):
    start = time.perf_counter()

    original = cv2.imread(str(image_path), cv2.IMREAD_COLOR)
    if original is None:
        raise ValueError(f"Could not read image: {image_path}")

    params = [cv2.IMWRITE_PNG_COMPRESSION, png_level]
    ok, buffer = cv2.imencode(".png", original, params)

    if not ok:
        raise RuntimeError(f"PNG encode failed: {image_path}")

    reconstructed = cv2.imdecode(buffer, cv2.IMREAD_COLOR)
    if reconstructed is None:
        raise RuntimeError(f"PNG decode failed: {image_path}")

    mse, psnr = mse_psnr(original, reconstructed)

    if save_images:
        output_dir.mkdir(parents=True, exist_ok=True)
        output_path = output_dir / f"{image_path.stem}_lossless.png"
        ok = cv2.imwrite(str(output_path), reconstructed)
        if not ok:
            raise RuntimeError(f"Could not save image: {output_path}")

    original_size_bytes = int(original.nbytes)
    compressed_size_bytes = int(len(buffer))

    compression_ratio = original_size_bytes / compressed_size_bytes
    size_reduction_percent = (1.0 - compressed_size_bytes / original_size_bytes) * 100.0

    runtime = time.perf_counter() - start

    return {
        "method": "lossless",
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


def run_for_resolution(project_root, resolution, limit, png_level, save_images):
    image_dir = project_root / "datasets" / f"dataset_{resolution}" / "images"
    output_dir = project_root / "outputs" / "lossless" / str(resolution)

    if limit > 0:
        csv_path = project_root / "results" / "raw" / f"lossless_{resolution}_test{limit}.csv"
    else:
        csv_path = project_root / "results" / "raw" / f"lossless_{resolution}.csv"

    if not image_dir.exists():
        raise FileNotFoundError(f"Missing image folder: {image_dir}")

    image_paths = list_images(image_dir)

    if limit > 0:
        image_paths = image_paths[:limit]

    rows = []

    print(f"[lossless] resolution={resolution}, images={len(image_paths)}")

    for idx, image_path in enumerate(image_paths, start=1):
        row = process_one_image(
            image_path=image_path,
            output_dir=output_dir,
            resolution=resolution,
            png_level=png_level,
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
    parser.add_argument("--png-level", type=int, default=9, choices=range(10))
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
            png_level=args.png_level,
            save_images=args.save_images,
        )


if __name__ == "__main__":
    main()
