# Results Notes

The included outputs are intentionally small and portfolio-safe:

- `results/summary/summary_by_method_resolution.csv` contains aggregated metrics by method and resolution.
- `results/samples/` contains tiny five-image CSV samples that show the per-image output schema.
- `results/plots/` contains example plots generated from the summarized results in the archived project package.

## Observations From the Included Summary

- The archived summary covers `9,285` images per resolution.
- Lossless compression produced exact reconstructions on the local run, with `MSE = 0` and `PSNR = inf` for every tested resolution.
- DCT delivered the best average lossy reconstruction quality in the included summary, with average PSNR values of about `29.13 dB`, `32.15 dB`, and `32.40 dB` at `64`, `128`, and `224`.
- Wavelet compression ran quickly and stayed competitive on compression ratio at higher resolutions, but its quality metrics remained below DCT in this run.
- The fractal-style baseline was the slowest method overall, but it reached the highest average compression ratio at `224` resolution.
- Compression ratios increased with resolution for every method included in the summary.

## Important Interpretation Note

The `fractal_compression.py` script represents an exploratory fractal-style approximation, and the summary labels it as `fractal_style`. It should be described that way in portfolio material rather than presented as a full classical fractal codec implementation.
