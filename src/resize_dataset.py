from pathlib import Path
import argparse
import cv2

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input-dir", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--size", type=int, required=True)
    parser.add_argument("--limit", type=int, default=0)
    args = parser.parse_args()

    input_dir = Path(args.input_dir)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    image_paths = sorted([
        p for p in input_dir.iterdir()
        if p.suffix.lower() in [".jpg", ".jpeg", ".png"]
    ])

    if args.limit > 0:
        image_paths = image_paths[:args.limit]

    print(f"Input images: {len(image_paths)}")
    print(f"Output folder: {output_dir}")
    print(f"Target size: {args.size}x{args.size}")

    saved = 0
    failed = 0

    for i, path in enumerate(image_paths, start=1):
        image = cv2.imread(str(path), cv2.IMREAD_COLOR)

        if image is None:
            print(f"FAILED to read: {path}")
            failed += 1
            continue

        resized = cv2.resize(
            image,
            (args.size, args.size),
            interpolation=cv2.INTER_AREA
        )

        output_path = output_dir / path.name
        ok = cv2.imwrite(str(output_path), resized)

        if ok:
            saved += 1
        else:
            print(f"FAILED to save: {output_path}")
            failed += 1

        if i % 500 == 0:
            print(f"Processed {i}/{len(image_paths)}")

    print("Done.")
    print(f"Saved: {saved}")
    print(f"Failed: {failed}")

if __name__ == "__main__":
    main()
