# - project - DIP image compression project for EE 4323/5323.
# - file - prepare_dataset.py
# - purpose - Combines train/test images and creates 224x224, 128x128, and 64x64 datasets.
# - authors - Eric Sides and Nathan Charles.
# - note - Dataset files are not included; this script prepares them after download.

# - imports - Load command line, zip, file path, and OpenCV image tools.
from pathlib import Path
import argparse
import zipfile

import cv2


# - image list - Recursively find supported images inside a folder.
def find_images(folder):
    extensions = {".jpg", ".jpeg", ".png"}
    return sorted(
        p for p in folder.rglob("*")
        if p.is_file() and p.suffix.lower() in extensions
    )


# - folder search - Find likely train and test folders after the Kaggle zip is extracted.
def find_split_folder(root, split_name):
    candidates = [
        p for p in root.rglob("*")
        if p.is_dir() and p.name.lower() == split_name.lower()
    ]

    if not candidates:
        raise FileNotFoundError(f"Could not find {split_name} folder under {root}")

    return candidates[0]


# - resize output - Save one image into each resolution folder with a stable combined name.
def save_resized_versions(image_path, split_name, output_root, sizes):
    image = cv2.imread(str(image_path), cv2.IMREAD_COLOR)
    if image is None:
        print(f"Skipped unreadable image: {image_path}")
        return False

    safe_name = f"{split_name}_{image_path.stem}.jpg"

    for size in sizes:
        out_dir = output_root / f"dataset_{size}" / "images"
        out_dir.mkdir(parents=True, exist_ok=True)

        resized = cv2.resize(image, (size, size), interpolation=cv2.INTER_AREA)
        out_path = out_dir / safe_name

        ok = cv2.imwrite(str(out_path), resized)
        if not ok:
            raise RuntimeError(f"Could not save resized image: {out_path}")

    return True


# - main setup - Extract the raw dataset if needed and build the resized datasets.
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--zip-path", help="Optional Kaggle dataset zip path to extract first.")
    parser.add_argument("--raw-dir", default="datasets/dataset_raw", help="Extracted raw dataset folder.")
    parser.add_argument("--output-root", default="datasets", help="Output folder for resized datasets.")
    parser.add_argument("--limit", type=int, default=0, help="Optional image limit for quick testing.")
    args = parser.parse_args()

    raw_dir = Path(args.raw_dir)
    output_root = Path(args.output_root)
    sizes = [224, 128, 64]

    if args.zip_path:
        raw_dir.mkdir(parents=True, exist_ok=True)
        print(f"Extracting dataset zip to: {raw_dir}")
        with zipfile.ZipFile(args.zip_path, "r") as zip_file:
            zip_file.extractall(raw_dir)

    train_dir = find_split_folder(raw_dir, "train")
    test_dir = find_split_folder(raw_dir, "test")

    split_images = [
        ("train", find_images(train_dir)),
        ("test", find_images(test_dir)),
    ]

    saved = 0

    for split_name, image_paths in split_images:
        if args.limit > 0:
            image_paths = image_paths[:args.limit]

        print(f"Preparing {len(image_paths)} {split_name} images...")

        for idx, image_path in enumerate(image_paths, start=1):
            if save_resized_versions(image_path, split_name, output_root, sizes):
                saved += 1

            if idx % 500 == 0:
                print(f"{split_name}: processed {idx}/{len(image_paths)}")

    print("Dataset preparation complete.")
    print(f"Images prepared before resolution copies: {saved}")
    print("Created folders: datasets/dataset_224/images, dataset_128/images, dataset_64/images")


if __name__ == "__main__":
    main()
