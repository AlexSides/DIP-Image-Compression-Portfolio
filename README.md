# DIP Image Compression Portfolio

This repository is a public-facing portfolio version of a Digital Image Processing course project comparing image compression methods across multiple resolutions. It packages the Python source, lightweight result artifacts, and example visuals from the archived project submission while intentionally excluding the dataset itself and the full raw experiment outputs.

## At-a-Glance Visuals

These two figures give the fastest visual read of the project: the compression/evaluation workflow and a side-by-side reconstruction example on a butterfly image.

![Butterfly compression workflow](docs/assets/butterfly-compression-workflow.png)

![Butterfly method comparison](docs/assets/butterfly-method-comparison.png)

## Project Context

- Original course project: `EE 4323/5323 Digital Image Processing`
- Portfolio owner: `Eric Sides`
- Original archived submission source used for this repo refresh: the provided `DIP_PROJECT` zip archive
- Collaboration note: the archived course submission credits Eric Sides and Nathan Charles, and this repo is a cleaned public portfolio adaptation of that work

## Goal

The project compares image compression methods at `64x64`, `128x128`, and `224x224` resolution to study how compression behavior changes with image size. The analysis focuses on the trade-off between fidelity, storage savings, and runtime.

## Methods

- `lossless`: PNG-based lossless compression baseline
- `dct`: block-based discrete cosine transform with coefficient selection and quantization
- `wavelet`: wavelet decomposition with thresholding and quantization
- `fractal_style`: exploratory fractal-style approximation used as an experimental baseline

## Metrics

Each run records:

- Mean squared error (`MSE`)
- Peak signal-to-noise ratio (`PSNR`)
- Compression ratio
- Size reduction percentage
- Runtime in seconds

Aggregated metrics are stored in [results/summary/summary_by_method_resolution.csv](results/summary/summary_by_method_resolution.csv).

## Dataset

The archived project submission identifies the dataset as the [Kaggle Butterfly Image Classification dataset](https://www.kaggle.com/datasets/phucthaiv02/butterfly-image-classification).

The dataset is **not** included in this public repo.

There are two supported setup paths:

1. Download the Kaggle dataset manually, then run `src/prepare_dataset.py`
2. Use the Kaggle CLI helper in `src/download_dataset.py`, then run `src/prepare_dataset.py`

For a custom image collection, you can still use `src/resize_dataset.py` to build the expected resolution folders.

More detail is in [docs/dataset_setup.md](docs/dataset_setup.md).

## Installation

```bash
python -m pip install -r requirements.txt
```

If you want to use the Kaggle download helper, make sure your Kaggle API credentials are configured locally.

## Repository Layout

```text
.
|-- docs/
|-- results/
|   |-- plots/
|   |-- samples/
|   `-- summary/
|-- src/
|-- .gitignore
|-- README.md
`-- requirements.txt
```

## Sample Commands

Download the Kaggle dataset with the CLI helper:

```bash
python src/download_dataset.py --output-dir datasets --unzip
python src/prepare_dataset.py --raw-dir datasets --output-root datasets
```

Prepare the dataset from a manually downloaded Kaggle zip:

```bash
python src/prepare_dataset.py --zip-path butterfly-image-classification.zip --raw-dir datasets/dataset_raw --output-root datasets
```

Run the compression methods on a small sample:

```bash
python src/lossless_compression.py --project-root . --resolution all --limit 5 --save-images
python src/dct_compression.py --project-root . --resolution all --limit 5 --block-size 8 --keep-fraction 0.25 --quant-step 10
python src/wavelet_compression.py --project-root . --resolution all --limit 5 --wavelet haar --level 2 --threshold 40 --quant-step 10
python src/fractal_compression.py --project-root . --resolution all --limit 5 --block-size 2 --quant-step 4 --num-transforms 50
```

Summarize and visualize:

```bash
python src/summarize_results.py
python src/plot_summary_results.py
python src/plot_tradeoff.py
python src/make_visual_comparison.py
```

Set `--limit 0` to process the full local dataset instead of a quick sample.

## High-Level Results Observed

The included summary reflects the archived full run in this project package. The summary file reports `9,285` images per resolution.

- Lossless compression preserved the images exactly (`MSE = 0`, `PSNR = inf`) but had the lowest compression ratios, roughly `1.36x` to `1.73x`
- DCT showed the strongest lossy quality/compression trade-off in the archived results, reaching about `3.40x`, `4.42x`, and `5.00x` compression at `64`, `128`, and `224`
- Wavelet compression remained competitive on runtime and compression ratio, especially at higher resolutions, but its average `PSNR` stayed below DCT in this run
- The fractal-style baseline reached the highest average compression ratio at `224` resolution (`5.56x`) and the largest average size reduction (`81.58%`), but it was also the slowest method and produced lower fidelity than DCT
- Compression ratios generally increased as image resolution increased from `64` to `224`

See [docs/results_notes.md](docs/results_notes.md) for a short interpretation of the archived outputs.

## Performance Visuals

![Compression ratio vs resolution](results/plots/avg_compression_ratio_vs_resolution.png)

![Compression ratio vs PSNR tradeoff](results/plots/compression_ratio_vs_psnr_tradeoff.png)

## Public Repo Scope

Included:

- Python source in `src/`
- Dataset-preparation helpers from the archived course submission
- Lightweight sample CSVs in `results/samples/`
- Aggregated summary CSVs in `results/summary/`
- Example plots in `results/plots/`

Excluded:

- Original datasets
- Kaggle dataset archives
- Resized image folders
- Generated output image folders
- Full raw result dumps and large archives
