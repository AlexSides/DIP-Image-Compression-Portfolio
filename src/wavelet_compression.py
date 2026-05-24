#!/usr/bin/env python3

from pathlib import Path
import argparse
import csv
import io
import math
import time

import cv2
import numpy as np
import pywt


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


def threshold_detail_coefficients(coeffs, threshold):
    thresholded = []

    for idx, item in enumerate(coeffs):
        if idx == 0:
            thresholded.append(item)
        else:
            cH, cV, cD = item
            thresholded.append((
                pywt.threshold(cH, threshold, mode="soft"),
                pywt.threshold(cV, threshold, mode="soft"),
                pywt.threshold(cD, threshold, mode="soft"),
            ))

    return thresholded


def quantize_coeffs(coeffs, quant_step):
    q_coeffs = []

    for idx, item in enumerate(coeffs):
        if idx == 0:
            q_coeffs.append(np.round(item / quant_step).astype(np.int16))
        else:
            q_coeffs.append(tuple(
                np.round(arr / quant_step).astype(np.int16)
                for arr in item
            ))

    return q_coeffs


def dequantize_coeffs(q_coeffs, quant_step):
    coeffs = []

    for idx, item in enumerate(q_coeffs):
        if idx == 0:
            coeffs.append(item.astype(np.float32) * quant_step)
        else:
            coeffs.append(tuple(
                arr.astype(np.float32) * quant_step
                for arr in item
            ))

    return coeffs


def flatten_coeffs_for_npz(channel_coeffs):
    arrays = {}

    for channel_idx, q_coeffs in enumerate(channel_coeffs):
        for idx, item in enumerate(q_coeffs):
            if idx == 0:
                arrays[f"ch{channel_idx}_cA_{idx}"] = item
            else:
                cH, cV, cD = item
                arrays[f"ch{channel_idx}_cH_{idx}"] = cH
                arrays[f"ch{channel_idx}_cV_{idx}"] = cV
                arrays[f"ch{channel_idx}_cD_{idx}"] = cD

    return arrays


def estimate_compressed_size_bytes(channel_coeffs, original_shape, wavelet_name, level, threshold, quant_step):
    arrays = flatten_coeffs_for_npz(channel_coeffs)

    arrays["original_shape"] = np.array(original_shape, dtype=np.int32)
    arrays["level"] = np.array([level], dtype=np.int32)
    arrays["threshold"] = np.array([threshold], dtype=np.float32)
    arrays["quant_step"] = np.array([quant_step], dtype=np.float32)
    arrays["wavelet_name"] = np.array([wavelet_name])

    buffer = io.BytesIO()
    np.savez_compressed(buffer, **arrays)
    return len(buffer.getvalue())


def wavelet_reconstruct(image_bgr, wavelet_name, level, threshold, quant_step):
    channels = cv2.split(image_bgr)

    reconstructed_channels = []
    all_q_coeffs = []

    for channel in channels:
        channel_f32 = channel.astype(np.float32)

        coeffs = pywt.wavedec2(channel_f32, wavelet=wavelet_name, level=level)
        thresholded = threshold_detail_coefficients(coeffs, threshold)
        q_coeffs = quantize_coeffs(thresholded, quant_step)
        dequantized = dequantize_coeffs(q_coeffs, quant_step)

        rec = pywt.waverec2(dequantized, wavelet=wavelet_name)
        rec = rec[:channel.shape[0], :channel.shape[1]]
        rec_u8 = np.clip(np.round(rec), 0, 255).astype(np.uint8)

        reconstructed_channels.append(rec_u8)
        all_q_coeffs.append(q_coeffs)

    reconstructed = cv2.merge(reconstructed_channels)
    return reconstructed, all_q_coeffs


def process_one_image(
    image_path,
    output_dir,
    resolution,
    wavelet_name,
    level,
    threshold,
    quant_step,
    save_images
):
    start = time.perf_counter()

    original = cv2.imread(str(image_path), cv2.IMREAD_COLOR)
    if original is None:
        raise ValueError(f"Could not read image: {image_path}")

    reconstructed, q_coeffs = wavelet_reconstruct(
        image_bgr=original,
        wavelet_name=wavelet_name,
        level=level,
        threshold=threshold,
        quant_step=quant_step,
    )

    if save_images:
        output_dir.mkdir(parents=True, exist_ok=True)
        output_path = output_dir / f"{image_path.stem}_wavelet.png"
        ok = cv2.imwrite(str(output_path), reconstructed)
        if not ok:
            raise RuntimeError(f"Could not save image: {output_path}")

    mse, psnr = mse_psnr(original, reconstructed)

    original_size_bytes = int(original.nbytes)
    compressed_size_bytes = estimate_compressed_size_bytes(
        channel_coeffs=q_coeffs,
        original_shape=original.shape,
        wavelet_name=wavelet_name,
        level=level,
        threshold=threshold,
        quant_step=quant_step,
    )

    compression_ratio = original_size_bytes / compressed_size_bytes
    size_reduction_percent = (1.0 - compressed_size_bytes / original_size_bytes) * 100.0

    runtime = time.perf_counter() - start

    return {
        "method": "wavelet",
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
    wavelet_name,
    level,
    threshold,
    quant_step,
    save_images
):
    image_dir = project_root / "datasets" / f"dataset_{resolution}" / "images"
    output_dir = project_root / "outputs" / "wavelet" / str(resolution)

    if limit > 0:
        csv_path = project_root / "results" / "raw" / f"wavelet_{resolution}_test{limit}.csv"
    else:
        csv_path = project_root / "results" / "raw" / f"wavelet_{resolution}.csv"

    if not image_dir.exists():
        raise FileNotFoundError(f"Missing image folder: {image_dir}")

    image_paths = list_images(image_dir)

    if limit > 0:
        image_paths = image_paths[:limit]

    rows = []

    print(f"[wavelet] resolution={resolution}, images={len(image_paths)}")
    print(f"[wavelet] wavelet={wavelet_name}, level={level}, threshold={threshold}, quant_step={quant_step}")

    for idx, image_path in enumerate(image_paths, start=1):
        row = process_one_image(
            image_path=image_path,
            output_dir=output_dir,
            resolution=resolution,
            wavelet_name=wavelet_name,
            level=level,
            threshold=threshold,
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
    parser.add_argument("--wavelet", default="haar")
    parser.add_argument("--level", type=int, default=2)
    parser.add_argument("--threshold", type=float, default=40.0)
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
            wavelet_name=args.wavelet,
            level=args.level,
            threshold=args.threshold,
            quant_step=args.quant_step,
            save_images=args.save_images,
        )


if __name__ == "__main__":
    main()
