# Dataset Setup

This public repository does not include the original dataset.

The archived course submission identifies the dataset as the Kaggle Butterfly Image Classification dataset:

- [Kaggle Butterfly Image Classification](https://www.kaggle.com/datasets/phucthaiv02/butterfly-image-classification)

## Option 1: Prepare From a Manually Downloaded Kaggle Zip

1. Download the dataset zip from Kaggle.
2. Keep the zip local and uncommitted.
3. Run:

```bash
python src/prepare_dataset.py --zip-path butterfly-image-classification.zip --raw-dir datasets/dataset_raw --output-root datasets
```

This extracts the raw dataset and creates:

```text
datasets/
|-- dataset_64/
|   `-- images/
|-- dataset_128/
|   `-- images/
`-- dataset_224/
    `-- images/
```

## Option 2: Download With Kaggle CLI

1. Install the requirements from `requirements.txt`
2. Configure your Kaggle API credentials locally
3. Run:

```bash
python src/download_dataset.py --output-dir datasets --unzip
python src/prepare_dataset.py --raw-dir datasets --output-root datasets
```

## Option 3: Use a Different Image Collection

If you want to reproduce the workflow with another image set, place those images in a local folder and use:

```bash
python src/resize_dataset.py --input-dir path/to/source_images --output-dir datasets/dataset_224/images --size 224
python src/resize_dataset.py --input-dir path/to/source_images --output-dir datasets/dataset_128/images --size 128
python src/resize_dataset.py --input-dir path/to/source_images --output-dir datasets/dataset_64/images --size 64
```

## Notes

- `datasets/` is ignored by Git so the repo stays lightweight
- `*.zip` is ignored, which helps protect downloaded dataset archives from accidental commits
- The compression scripts expect `datasets/dataset_64/images`, `datasets/dataset_128/images`, and `datasets/dataset_224/images` to exist before running
- Use `--limit 5` for quick smoke tests and `--limit 0` for full runs
