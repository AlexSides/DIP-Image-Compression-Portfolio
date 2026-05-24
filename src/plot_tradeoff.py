from pathlib import Path
import csv
import matplotlib.pyplot as plt

summary_path = Path("results/summary/summary_by_method_resolution.csv")
plot_dir = Path("results/plots")
plot_dir.mkdir(parents=True, exist_ok=True)

rows = []
with summary_path.open("r") as f:
    reader = csv.DictReader(f)
    for row in reader:
        if row["avg_psnr"].lower() == "inf":
            continue
        rows.append(row)

plt.figure(figsize=(9, 6))

for row in rows:
    method = row["method"]
    res = row["resolution"]
    cr = float(row["avg_compression_ratio"])
    psnr = float(row["avg_psnr"])

    plt.scatter(cr, psnr)
    plt.text(cr + 0.03, psnr, f"{method}-{res}", fontsize=8)

plt.xlabel("Average Compression Ratio")
plt.ylabel("Average PSNR (dB)")
plt.title("Compression Ratio vs PSNR Tradeoff")
plt.grid(True, alpha=0.3)
plt.tight_layout()

out = plot_dir / "compression_ratio_vs_psnr_tradeoff.png"
plt.savefig(out, dpi=300)
plt.close()

print(f"Saved: {out}")
