from pathlib import Path
import csv

DATASET_ROOT = Path("datasets")
RESOLUTIONS = [224, 128, 64]

rows = []

for resolution in RESOLUTIONS:
    image_dir = DATASET_ROOT / f"dataset_{resolution}" / "images"

    for path in sorted(image_dir.iterdir()):
        if path.suffix.lower() not in [".jpg", ".jpeg", ".png"]:
            continue

        rows.append({
            "resolution": resolution,
            "image_name": path.name,
            "image_id": path.stem,
            "path": str(path)
        })

out_path = Path("results/file_list_all_resolutions.csv")

with out_path.open("w", newline="") as f:
    writer = csv.DictWriter(
        f,
        fieldnames=["resolution", "image_name", "image_id", "path"]
    )
    writer.writeheader()
    writer.writerows(rows)

print(f"Saved: {out_path}")
print(f"Rows: {len(rows)}")

for resolution in RESOLUTIONS:
    count = sum(1 for r in rows if r["resolution"] == resolution)
    print(f"{resolution}: {count}")
