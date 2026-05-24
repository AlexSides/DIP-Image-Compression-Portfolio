from pathlib import Path
import csv
import math
from collections import defaultdict

RAW_DIR = Path("results/raw")
SUMMARY_DIR = Path("results/summary")
SUMMARY_DIR.mkdir(parents=True, exist_ok=True)

methods = ["lossless", "dct", "wavelet", "fractal"]
resolutions = [64, 128, 224]

all_rows = []

for method in methods:
    for resolution in resolutions:
        path = RAW_DIR / f"{method}_{resolution}.csv"

        if not path.exists():
            print(f"Missing: {path}")
            continue

        with path.open("r", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                all_rows.append(row)

all_results_path = SUMMARY_DIR / "all_results.csv"

with all_results_path.open("w", newline="") as f:
    fieldnames = [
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

    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(all_rows)

print(f"Saved: {all_results_path}")
print(f"Total rows: {len(all_rows)}")

groups = defaultdict(list)

for row in all_rows:
    key = (row["method"], int(row["resolution"]))
    groups[key].append(row)

summary_rows = []

for key in sorted(groups.keys(), key=lambda x: (x[0], x[1])):
    method, resolution = key
    rows = groups[key]

    compression_ratios = [float(r["compression_ratio"]) for r in rows]
    size_reductions = [float(r["size_reduction_percent"]) for r in rows]
    mses = [float(r["mse"]) for r in rows]
    runtimes = [float(r["runtime_seconds"]) for r in rows]

    psnrs = []
    inf_psnr_count = 0

    for r in rows:
        value = r["psnr"].strip().lower()
        if value == "inf":
            inf_psnr_count += 1
        else:
            psnrs.append(float(value))

    if psnrs:
        avg_psnr = sum(psnrs) / len(psnrs)
        avg_psnr_text = f"{avg_psnr:.6f}"
    else:
        avg_psnr_text = "inf"

    summary_rows.append({
        "method": method,
        "resolution": resolution,
        "image_count": len(rows),
        "avg_original_size_bytes": f"{sum(float(r['original_size_bytes']) for r in rows) / len(rows):.6f}",
        "avg_compressed_size_bytes": f"{sum(float(r['compressed_size_bytes']) for r in rows) / len(rows):.6f}",
        "avg_compression_ratio": f"{sum(compression_ratios) / len(compression_ratios):.6f}",
        "avg_size_reduction_percent": f"{sum(size_reductions) / len(size_reductions):.6f}",
        "avg_mse": f"{sum(mses) / len(mses):.6f}",
        "avg_psnr": avg_psnr_text,
        "inf_psnr_count": inf_psnr_count,
        "avg_runtime_seconds": f"{sum(runtimes) / len(runtimes):.6f}",
    })

summary_path = SUMMARY_DIR / "summary_by_method_resolution.csv"

with summary_path.open("w", newline="") as f:
    fieldnames = [
        "method",
        "resolution",
        "image_count",
        "avg_original_size_bytes",
        "avg_compressed_size_bytes",
        "avg_compression_ratio",
        "avg_size_reduction_percent",
        "avg_mse",
        "avg_psnr",
        "inf_psnr_count",
        "avg_runtime_seconds",
    ]

    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(summary_rows)

print(f"Saved: {summary_path}")
print()

with summary_path.open("r") as f:
    print(f.read())
