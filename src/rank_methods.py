from pathlib import Path
import csv

path = Path("results/summary/summary_by_method_resolution.csv")

rows = []
with path.open("r") as f:
    reader = csv.DictReader(f)
    for row in reader:
        rows.append(row)

print("\nBest compression ratio by resolution:")
for res in [64, 128, 224]:
    group = [r for r in rows if int(r["resolution"]) == res]
    best = max(group, key=lambda r: float(r["avg_compression_ratio"]))
    print(f"{res}: {best['method']} CR={best['avg_compression_ratio']}")

print("\nBest lossy PSNR by resolution:")
for res in [64, 128, 224]:
    group = [
        r for r in rows
        if int(r["resolution"]) == res and r["avg_psnr"].lower() != "inf"
    ]
    best = max(group, key=lambda r: float(r["avg_psnr"]))
    print(f"{res}: {best['method']} PSNR={best['avg_psnr']}")

print("\nLowest lossy MSE by resolution:")
for res in [64, 128, 224]:
    group = [
        r for r in rows
        if int(r["resolution"]) == res and r["method"] != "lossless"
    ]
    best = min(group, key=lambda r: float(r["avg_mse"]))
    print(f"{res}: {best['method']} MSE={best['avg_mse']}")
