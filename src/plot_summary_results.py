from pathlib import Path
import csv
import math

import matplotlib.pyplot as plt

SUMMARY_PATH = Path("results/summary/summary_by_method_resolution.csv")
PLOT_DIR = Path("results/plots")
PLOT_DIR.mkdir(parents=True, exist_ok=True)

rows = []

with SUMMARY_PATH.open("r", newline="") as f:
    reader = csv.DictReader(f)
    for row in reader:
        rows.append(row)

methods = sorted(set(row["method"] for row in rows))
resolutions = [64, 128, 224]

def get_value(method, resolution, column):
    for row in rows:
        if row["method"] == method and int(row["resolution"]) == resolution:
            value = row[column]
            if value.lower() == "inf":
                return math.inf
            return float(value)
    raise ValueError(f"Missing {method} {resolution} {column}")

def plot_metric(column, ylabel, title, filename, skip_inf=False):
    plt.figure(figsize=(8, 5))

    for method in methods:
        y_values = []

        for resolution in resolutions:
            value = get_value(method, resolution, column)
            if skip_inf and math.isinf(value):
                y_values.append(float("nan"))
            else:
                y_values.append(value)

        plt.plot(resolutions, y_values, marker="o", label=method)

    plt.xlabel("Resolution")
    plt.ylabel(ylabel)
    plt.title(title)
    plt.xticks(resolutions)
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()

    out_path = PLOT_DIR / filename
    plt.savefig(out_path, dpi=300)
    plt.close()

    print(f"Saved: {out_path}")

plot_metric(
    column="avg_compression_ratio",
    ylabel="Average Compression Ratio",
    title="Average Compression Ratio vs Resolution",
    filename="avg_compression_ratio_vs_resolution.png",
)

plot_metric(
    column="avg_size_reduction_percent",
    ylabel="Average Size Reduction (%)",
    title="Average Size Reduction vs Resolution",
    filename="avg_size_reduction_vs_resolution.png",
)

plot_metric(
    column="avg_mse",
    ylabel="Average MSE",
    title="Average MSE vs Resolution",
    filename="avg_mse_vs_resolution.png",
)

plot_metric(
    column="avg_psnr",
    ylabel="Average PSNR (dB)",
    title="Average PSNR vs Resolution",
    filename="avg_psnr_vs_resolution.png",
    skip_inf=True,
)

plot_metric(
    column="avg_runtime_seconds",
    ylabel="Average Runtime per Image (seconds)",
    title="Average Runtime vs Resolution",
    filename="avg_runtime_vs_resolution.png",
)
