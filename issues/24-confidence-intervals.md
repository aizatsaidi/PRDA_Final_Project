# 24 [Evaluation] Confidence intervals and accuracy-speed figure

- **GitHub issue:** #24
- **Suggested owner:** Aizat
- **Depends on:** 18, 20, 23
- **Status:** Done

## Description

Every tracking configuration was run once on two test videos, and the report says that differences of 1-2 points "should not be read as proof". This issue measures how large a difference must be to be trusted: 95% intervals for MOTA and IDF1, and for the differences between configurations, with a paired block bootstrap over frames. It also draws one summary figure of accuracy against speed (GPU and CPU).

## Tasks

- [x] `src/bootstrap.py`: per-frame error counts (same scoring as `src/evaluation.py`), paired block bootstrap, interval and difference tables
- [x] Check that the per-frame counts give exactly the MOTA and IDF1 of Table 7
- [x] `notebooks/24_confidence_intervals.ipynb` (CPU is enough, no new tracking runs)
- [x] Check that the conclusions do not depend on the block length (15, 30 and 60 frames)
- [x] `results/tracking_intervals.csv`, `results/tracking_differences.csv`
- [x] `report/figures/accuracy_speed_tradeoff.png`, `report/figures/tracking_differences.png`
- [x] Add the results to the report (methodology 3.6, results 4.4 and 4.7)

## Outputs

- `src/bootstrap.py`, `notebooks/24_confidence_intervals.ipynb`
- `results/tracking_intervals.csv`, `results/tracking_differences.csv`
- `report/figures/accuracy_speed_tradeoff.png`, `report/figures/tracking_differences.png`

## Completion notes

- 29 Dec 2026: computed from the issue 18 tracking outputs and the MOT17 ground truth in the shared Drive. The per-frame counts reproduce Table 7 exactly for all six configurations (MOTA, IDF1 and ID switches).
- Blocks of 30 frames, 2,000 resamples, seed 0, the same blocks for every configuration.
- **Clear differences** (95% interval of the difference does not contain 0): small vs nano with every tracker, in both MOTA (+5.1 to +7.6) and IDF1 (+6.5 to +7.3); full vs normal ByteTrack with nano in MOTA (+1.8, interval +1.1 to +2.5).
- **Not clear:** ByteTrack vs DeepSORT in MOTA (-0.4 and -0.3) and IDF1 (+1.7 and +1.9, intervals from about -1 to +5, ByteTrack better in 87-88% of resamples); full vs normal ByteTrack with small; full ByteTrack vs DeepSORT with small.
- The same differences are clear with blocks of 15 and 60 frames; only the interval widths change.
- The IDF1 intervals keep the ID matching of the full video fixed, so they are slightly too narrow; MOTA has no such approximation. HOTA was not resampled.
