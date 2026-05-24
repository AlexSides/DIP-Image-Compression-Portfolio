# DIP Image Compression Comparison

This project compares multiple image compression approaches across three image resolutions (`64x64`, `128x128`, and `224x224`). The goal is to evaluate how each method trades off reconstruction quality, storage savings, and runtime when applied to the same image set.

The repository is prepared as a public portfolio version of the project. It includes the Python source code, lightweight result samples, and example plots, but it does **not** include the original dataset or the full raw experiment outputs.

## Methods

- `lossless`: PNG-based lossless compression baseline.
- `dct`: Block-based discrete cosine transform with coefficient selection and quantization.
- `wavelet`: Wavelet decomposition with thresholding and quantization.
- `fractal_style`: Exploratory fractal-style approximation included as an experimental baseline.

## Metrics

Each run records the following metrics per image:

- Mean squared error (MSE)
- Peak signal-to-noise ratio (PSNR)
- Compression ratio
- Size reduction percentage
- Runtime in seconds

Aggregated summaries are stored in [results/summary/summary_by_method_resolution.csv](results/summary/summary_by_method_resolution.csv).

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

## Dataset Note

The dataset used for the original project is not included in this public repo.

To reproduce the experiments:

1. Download or collect your image dataset separately.
2. Place the original images in `datasets/source/images/`.
3. Use `src/resize_dataset.py` to create the resized experiment folders expected by the compression scripts.

Expected local structure:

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

Supported file types are `.jpg`, `.jpeg`, and `.png`.

More setup detail is in [docs/dataset_setup.md](docs/dataset_setup.md).

## Installation

```bash
python -m pip install -r requirements.txt
```

## Sample Commands

Create resized datasets:

```bash
python src/resize_dataset.py --input-dir datasets/source/images --output-dir datasets/dataset_224/images --size 224
python src/resize_dataset.py --input-dir datasets/source/images --output-dir datasets/dataset_128/images --size 128
python src/resize_dataset.py --input-dir datasets/source/images --output-dir datasets/dataset_64/images --size 64
```

Run the compression methods on a small sample:

```bash
python src/lossless_compression.py --project-root . --resolution all --limit 5 --save-images
python src/dct_compression.py --project-root . --resolution all --limit 5 --block-size 8 --keep-fraction 0.25 --quant-step 10
python src/wavelet_compression.py --project-root . --resolution all --limit 5 --wavelet haar --level 2 --threshold 40 --quant-step 10
python src/fractal_compression.py --project-root . --resolution all --limit 5 --block-size 2 --quant-step 4 --num-transforms 50
```

Summarize and visualize results:

```bash
python src/summarize_results.py
python src/plot_summary_results.py
python src/plot_tradeoff.py
```

Set `--limit 0` to process the full local dataset instead of a sample.

## High-Level Results Observed

The included summary files and plots reflect the local project run captured in this workspace.

- Lossless compression preserved the images exactly (`MSE = 0`, `PSNR = inf`) but had the lowest compression ratios, ranging from about `1.36x` to `1.73x`.
- DCT provided the strongest lossy quality/compression trade-off in the included results, reaching about `3.40x`, `4.42x`, and `5.00x` compression at `64`, `128`, and `224` resolution while also producing the best average PSNR among the lossy methods.
- Wavelet compression was faster than DCT at `128` and `224` resolution in this run, but its average PSNR stayed lower than DCT.
- The fractal-style baseline achieved the highest average compression ratio at `224` resolution (`5.56x`) and the largest average size reduction (`81.58%`), but it also had the slowest runtime and lower fidelity than DCT.
- Across all included methods, compression ratios generally increased as image resolution increased from `64` to `224`.

See [docs/results_notes.md](docs/results_notes.md) for a short interpretation of the included outputs.

## Public Repo Scope

Included:

- Source code in `src/`
- Lightweight sample CSVs in `results/samples/`
- Aggregated summary CSVs in `results/summary/`
- Example plots in `results/plots/`

Excluded:

- Original datasets
- Resized image folders
- Generated output image folders
- Full raw result dumps and large archives
