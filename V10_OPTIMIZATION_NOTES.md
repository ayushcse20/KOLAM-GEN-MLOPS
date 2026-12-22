# KOLAM GEN V10 — Efficiency update

## Changes

- `reconstruction.py`: lazy reconstruction candidate evaluation. When the user selects Faithful, Cleaned or Outline mode, only that requested renderer is evaluated. Auto only runs centre-line evaluation when the skeleton passed its prerequisite checks. This avoids wasted connected-component checks and distance transforms.
- `traditional_kolam.py`: memoized immutable floor texture per appearance and resolution, copied before paths are drawn. The same floor is used across seeds to reduce memory allocation and CPU work; Kolam geometry is unchanged.
- `traditional_kolam.py`: Pulli Lotus dot-position candidates (36 per radial band) are now evaluated in one bounded-memory distance query per band rather than repeatedly scanning all paths for each candidate.

## Verification

- `python test_traditional.py` — 72 configurations passed.
- `python test_optimized.py` — 315 configurations and deterministic 2x render comparisons passed.
- Nine samples (3 families × 3 seeds) matched V9 **pixel-for-pixel** for Clean white lines, with identical dots and validation dictionaries.
- All five reconstruction modes (Faithful, Cleaned, Outline, Auto, Centre-line) matched V9 pixel-for-pixel on a synthetic nested-loop test image and gave the same verdict.

## Benchmark environment and interpretation

Measured in this workspace using Python 3.13, NumPy 2.3.5 and OpenCV 4.13. Tests used 11×11, detail 5, five distinct seeds per style/family. Values are median of seeds 1–4, in milliseconds. Results vary with machine, CPU load and input. Floor texture is intentionally cached in V10 (not V9).

| Family / style | V9 ms | V10 ms (initial batch) |
|---|---:|---:|
| Sikku / rice-flour | 37.87 | 28.40 |
| Pulli Lotus / rice-flour | 52.45 | 43.94 (further improved to about 27 ms after batching) |
| Padi / rice-flour | 25.85 | 15.52 |
| Sikku / clean | 9.02 | 6.27 |
| Pulli / clean | 6.88 | 3.38 |
| Padi / clean | 8.06 | 3.25 |

On a synthetic 600×600 image with 6 nested circles and 16 dots:

| Reconstruction mode | V9 ms | V10 ms |
|---|---:|---:|
| Faithful | 54.29 | 15.29 |
| Cleaned | 47.24 | 14.82 |
| Outline | 49.17 | 19.32 |
| Auto | 49.38 | 20.00 |

These are performance timings, not reconstruction accuracy measurements or validation of cultural authenticity.

## Limitations

- The app still produces Kolam-inspired designs; traditional authenticity must be judged from curated reference examples and Kolam-specific construction rules.
- The reconstructed result cannot restore detail that preprocessing lost.
- Tests above are algorithm-level; the full browser UI was not manually tested.
- Recognition remains removed, as requested.
