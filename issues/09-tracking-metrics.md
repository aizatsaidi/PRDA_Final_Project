# 09 [Evaluation] Tracking metrics: MOTA, IDF1, ID switches, FPS

- **GitHub issue:** #9
- **Suggested owner:** Ali
- **Depends on:** 06, 07
- **Status:** Not started

## Description

Score all four configurations (2 detectors x 2 trackers) against MOT17 ground truth on the test split. This is the core evidence for the 25-mark evaluation criterion.

## Tasks

- [ ] Create `notebooks/09_tracking_evaluation.ipynb` using `src/tracking.py`
- [ ] Run all 4 configurations on the test split with identical settings
- [ ] Compute MOTA, IDF1, ID switches, false positives, false negatives and FPS with `motmetrics`
- [ ] Save the 2x2 results table to `results/tracking_results.csv`
- [ ] Save plots of IDF1 and ID switches per configuration to `results/`
- [ ] Save 3-6 screenshots of typical tracking failures (ID switch after occlusion, missed small person, etc.) to `results/failure_examples/`

## Outputs

- `notebooks/09_tracking_evaluation.ipynb`
- `results/tracking_results.csv`
- `results/*.png`
- `results/failure_examples/`

## Completion notes

_To be filled in when the issue is done._
