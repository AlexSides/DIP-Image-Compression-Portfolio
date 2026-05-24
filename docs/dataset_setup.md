# Dataset Setup

This public repository does not include the original image dataset.

## Option 1: Reuse the Original Project Dataset

If you still have access to the same dataset used during the course project, download or copy it locally and place the source images in:

```text
datasets/source/images/
```

Then create the resized experiment folders:

```bash
python src/resize_dataset.py --input-dir datasets/source/images --output-dir datasets/dataset_224/images --size 224
python src/resize_dataset.py --input-dir datasets/source/images --output-dir datasets/dataset_128/images --size 128
python src/resize_dataset.py --input-dir datasets/source/images --output-dir datasets/dataset_64/images --size 64
```

## Option 2: Use a Different Image Collection

The scripts work with any folder of `.jpg`, `.jpeg`, or `.png` files. If the original dataset is not public, you can still reproduce the workflow by using another image collection with the same directory layout.

## Expected Folder Layout

```text
datasets/
|-- source/
|   `-- images/
|-- dataset_64/
|   `-- images/
|-- dataset_128/
|   `-- images/
`-- dataset_224/
    `-- images/
```

## Notes

- `datasets/` is ignored by Git on purpose so the repo stays lightweight.
- The compression scripts expect the resized folders to exist before running.
- Use `--limit 5` for quick smoke tests and `--limit 0` for full runs.
