from pathlib import Path
import csv
import math

tuning_dir = Path("results/tuning/wavelet")
out_path = tuning_dir / "wavelet_tuning_summary.csv"

files = [
    ("threshold=20, quant=8", "wavelet_64_t20_q8_n10.csv"),
    ("threshold=30, quant=10", "wavelet_64_t30_q10_n10.csv"),
    ("threshold=40, quant=10", "wavelet_64_t40_q10_n10.csv"),
]

summary_rows = []

for setting, filename in files:
    path = tuning_dir / filename

    compression_ratios = []
    size_reductions = []
    mses = []
    psnrs = []

    with path.open("r", newline="") as f:
        reader = csv.DictReader(f)

        for row in reader:
            compression_ratios.append(float(row["compression_ratio"]))
            size_reductions.append(float(row["size_reduction_percent"]))
            mses.append(float(row["mse"]))

            if row["psnr"].lower() != "inf":
                psnrs.append(float(row["psnr"]))

    summary_rows.append({
        "setting": setting,
        "images": len(compression_ratios),
        "avg_compression_ratio": sum(compression_ratios) / len(compression_ratios),
        "avg_size_reduction_percent": sum(size_reductions) / len(size_reductions),
        "avg_mse": sum(mses) / len(mses),
        "avg_psnr": sum(psnrs) / len(psnrs),
    })

with out_path.open("w", newline="") as f:
    writer = csv.DictWriter(
        f,
        fieldnames=[
            "setting",
            "images",
            "avg_compression_ratio",
            "avg_size_reduction_percent",
            "avg_mse",
            "avg_psnr",
        ],
    )
    writer.writeheader()

    for row in summary_rows:
        writer.writerow({
            "setting": row["setting"],
            "images": row["images"],
            "avg_compression_ratio": f"{row['avg_compression_ratio']:.6f}",
            "avg_size_reduction_percent": f"{row['avg_size_reduction_percent']:.6f}",
            "avg_mse": f"{row['avg_mse']:.6f}",
            "avg_psnr": f"{row['avg_psnr']:.6f}",
        })

print(f"Saved: {out_path}")
print()

with out_path.open("r") as f:
    print(f.read())
