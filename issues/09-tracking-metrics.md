# 09 [Evaluation] Tracking metrics: MOTA, IDF1, ID switches, FPS

- **GitHub issue:** #9
- **Suggested owner:** Ali
- **Depends on:** 06, 07
- **Status:** Done (real run finished on the test split, results committed on 23 Dec 2026)

## Description

Score all four configurations (2 detectors x 2 trackers) against MOT17 ground truth on the test split. This is the core evidence for the 25-mark evaluation criterion.

## Tasks

- [x] Create `notebooks/09_tracking_evaluation.ipynb` using `src/tracking.py`
- [x] Run all 4 configurations on the test split with identical settings
- [x] Compute MOTA, IDF1, ID switches, false positives, false negatives and FPS with `motmetrics`
- [x] Save the 2x2 results table to `results/tracking_results.csv`
- [x] Save plots of IDF1 and ID switches per configuration to `results/`
- [x] Save 3-6 screenshots of typical tracking failures (ID switch after occlusion, missed small person, etc.) to `results/failure_examples/`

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
- For the report: the original MOT17 sequences stay in `data/MOT17/train/`, so scoring uses those folders (frames and ground truth), not the YOLO-format copies. The ground truth keeps heavily hidden people (visibility below 0.25, about 24% of boxes), which lowers Recall and MOTA for every configuration. Distractor classes are not ignored (see `src/evaluation.py`), so scores can be slightly below the official benchmark.
- Dry run done in Colab on 19 Dec 2026 (pretrained weights, MOT17-09, first 150 frames; not for the report). It found and fixed a scoring bug: the first version scored the 150 tracked frames against the ground truth of all 525 frames, which gave Recall of about 14%. Scoring now takes `max_frame`. After the fix: Recall 68-73%, MOTA 49-54%, IDF1 72-76%, and ByteTrack is about 3x faster than DeepSORT (43-45 vs 15-17 FPS).
- **Real run done (22-23 Dec 2026, Colab T4, fine-tuned weights from issue 06, test split MOT17-09 + MOT17-11, 1,425 frames, 101 people).** Results are in `results/tracking_results.csv`, `results/tracking_results_per_sequence.csv`, `results/tracking_{mota,idf1,id_switches,fps}.png` and `results/failure_examples/` (8 images, all from MOT17-09). The notebook also scores the pretrained `yolo11n.pt` and `yolo11s.pt` as reference rows (`INCLUDE_PRETRAINED = True`), so there are 8 rows in total.
- Main results (fine-tuned, both videos together): nano + DeepSORT MOTA 51.4, IDF1 49.8, 55 ID switches, 12.7 FPS; nano + ByteTrack 50.9, 58.9, 67, 59.2 FPS; small + DeepSORT 59.1, 56.8, 71, 11.3 FPS; small + ByteTrack 58.3, 62.9, 93, 55.8 FPS.
- Findings: (1) the detector matters most (small beats nano by about 7-8 points MOTA, Recall 68.2% vs 59.4%); (2) MOTA is almost the same for both trackers (0.5-0.8 points apart); (3) DeepSORT has 18-24% fewer ID switches, but ByteTrack has higher IDF1 with the fine-tuned detectors (with the pretrained detectors DeepSORT is equal or better, so there is no general IDF1 winner); (4) ByteTrack is 4.7-4.9 times faster and is the only tracker above 25 FPS; (5) fine-tuning helps the small model (+5.1 MOTA) but not the nano model (-1.5 MOTA), as expected from the early overfitting in issue 06; (6) best for a live system: small + ByteTrack.
- Check against issue 05: the pretrained nano + DeepSORT row gives 50 ID switches, 952 FP and 5,949 FN, which is exactly the sum of the two baseline videos in `results/baseline_notes.md`, so the two scoring notebooks agree.
- Failure examples: ID switches happen when two or three people overlap (a child next to an adult, three people behind each other), and the clearest missed people are hidden behind another person, not small or far away. See report Section 4.5.
- Bugs found on the way: dry run scored 150 frames against all 525 ground-truth frames (fixed with `max_frame`); the weights check failed for the pretrained rows (fixed: names with "pretrained" are skipped); Colab "Save in GitHub" had replaced the notebook with an empty one (restored). Do not save this notebook to GitHub from Colab.
- Written into the report: Section 3.4 (trackers), Sections 4.4 (tracker comparison, Tables 7-9, Figure Z) and 4.5 (error analysis, Figures E1-E6), and the tracker-speed line of Section 4.6.
