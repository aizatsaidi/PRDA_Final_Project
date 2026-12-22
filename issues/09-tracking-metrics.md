# 09 [Evaluation] Tracking metrics: MOTA, IDF1, ID switches, FPS

- **GitHub issue:** #9
- **Suggested owner:** Ali
- **Depends on:** 06, 07
- **Status:** In progress (code ready and tested; waiting for the fine-tuned weights from issue 06 before the real run)

## Description

Score all four configurations (2 detectors x 2 trackers) against MOT17 ground truth on the test split. This is the core evidence for the 25-mark evaluation criterion.

## Tasks

- [x] Create `notebooks/09_tracking_evaluation.ipynb` using `src/tracking.py`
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

- Created `src/evaluation.py`, `notebooks/09_tracking_evaluation.ipynb`.
- `src/evaluation.py`: loads MOT files, scores one or several sequences per configuration with `motmetrics` (MOTA, IDF1, ID switches, FP, FN, Precision, Recall, MT, ML, Frag; an OVERALL row when there are several sequences), finds typical failure frames (ID switch, missed small person), draws them (green = ground truth, orange = tracker), and makes the bar charts. Scoring rules are the same as the baseline in issue 05.
- The notebook runs the 4 configurations (`nano_deepsort`, `nano_bytetrack`, `small_deepsort`, `small_bytetrack`) on `TEST_SEQUENCES` using `src/tracking.py`, then scores, saves and plots. Finished runs are skipped after a Colab disconnect (`RERUN = False`). Results are saved in `DRIVE_ROOT/results/`: `tracking_results.csv`, `tracking_results_per_sequence.csv`, `tracking_idf1.png`, `tracking_mota.png`, `tracking_id_switches.png`, `tracking_fps.png`, `failure_examples/`. Copy them into the local `results/` folder and commit.
- `DRY_RUN = True` tests everything with pretrained weights on a few frames and writes to `results/dry_run/`. These numbers are NOT for the report.
- Tested on CPU with a made-up ground truth: a perfect result scores 100 and ignores distractor rows and flag-0 rows, an empty result scores 0, a deliberate ID swap is counted as one switch and found as a failure example, and the plots are saved. Not yet run on real MOT17 data or on the T4.
- **Remaining before this issue is Done:**
  1. ~~Set `TEST_SEQUENCES` to the test split from issue 03.~~ Done: the notebook reads it from `src/split_dataset.py` (MOT17-09 and MOT17-11).
  2. Run with `DRY_RUN = False` after issue 06 has saved `yolo_nano_best.pt` and `yolo_small_best.pt`.
  3. Tick the remaining tasks, copy the results into `results/` and write the numbers in these notes.
- For the report: the original MOT17 sequences stay in `data/MOT17/train/`, so scoring uses those folders (frames and ground truth), not the YOLO-format copies. The ground truth keeps heavily hidden people (visibility below 0.25, about 24% of boxes), which lowers Recall and MOTA for every configuration. Distractor classes are not ignored (see `src/evaluation.py`), so scores can be slightly below the official benchmark.
- Dry run done in Colab on 19 Dec 2026 (pretrained weights, MOT17-09, first 150 frames; not for the report). It found and fixed a scoring bug: the first version scored the 150 tracked frames against the ground truth of all 525 frames, which gave Recall of about 14%. Scoring now takes `max_frame`. After the fix: Recall 68-73%, MOTA 49-54%, IDF1 72-76%, and ByteTrack is about 3x faster than DeepSORT (43-45 vs 15-17 FPS).
