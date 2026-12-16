# 05 [Model] Baseline: pretrained YOLO + DeepSORT on one MOT17 sequence

- **GitHub issue:** #5
- **Suggested owner:** Aizat, Ali
- **Depends on:** 02
- **Status:** In progress

## Description

Before any training, prove that the full pipeline works end to end using a **pretrained** YOLO model and DeepSORT on one MOT17 sequence.

## Tasks

- [x] Create `notebooks/05_baseline_yolo_deepsort.ipynb` using a pretrained YOLO nano model (COCO class 0 = person) and `deep_sort_realtime`
- [ ] Run it on one sequence from the test split and save an annotated video (boxes + track IDs) to `DRIVE_ROOT/videos/`
- [ ] Save the tracker output in MOTChallenge format to `DRIVE_ROOT/tracking_outputs/baseline/`
- [ ] Compute MOTA, IDF1 and ID switches with `motmetrics` and record FPS
- [ ] Write the numbers and observations in `results/baseline_notes.md`

## Outputs

- `notebooks/05_baseline_yolo_deepsort.ipynb`
- `results/baseline_notes.md`

## Completion notes

- Created `notebooks/05_baseline_yolo_deepsort.ipynb` with two modes:
  - `MODE = "video"`: runs on any pedestrian video in `DRIVE_ROOT/videos/` (usable now, before MOT17 is ready). Gives annotated video, unique person count and FPS.
  - `MODE = "mot17"`: runs on one MOT17 sequence and also computes MOTA, IDF1, ID switches, FP, FN, Precision and Recall with `motmetrics` (IoU >= 0.5, ground truth filtered to class 1 / flag 1).
- Model: pretrained `yolo11n.pt` (COCO person class), DeepSORT via `deep_sort_realtime` (max_age 30, n_init 3, max_cosine 0.2, MobileNet embedder), confidence 0.40, image size 640, seed 42.
- Outputs: annotated video in `DRIVE_ROOT/videos/`, MOT-format file in `DRIVE_ROOT/tracking_outputs/<run>/`, cumulative table `DRIVE_ROOT/tracking_outputs/baseline_results.csv`.
- Added a NumPy 2 compatibility line for `motmetrics` 1.4 and added `tabulate` to `requirements.txt` (needed to print Markdown tables).
- Created `results/baseline_notes.md` template.
- **Remaining:** run video mode now to check the pipeline; after issue 02/03, run MOT17 mode on a test-split sequence and paste the printed results into `results/baseline_notes.md`.
