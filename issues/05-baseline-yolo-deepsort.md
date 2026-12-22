# 05 [Model] Baseline: pretrained YOLO + DeepSORT on one MOT17 sequence

- **GitHub issue:** #5
- **Suggested owner:** Aizat, Ali
- **Depends on:** 02
- **Status:** Done

## Description

Before any training, prove that the full pipeline works end to end using a **pretrained** YOLO model and DeepSORT on one MOT17 sequence.

## Tasks

- [x] Create `notebooks/05_baseline_yolo_deepsort.ipynb` using a pretrained YOLO nano model (COCO class 0 = person) and `deep_sort_realtime`
- [x] Run it on one sequence from the test split and save an annotated video (boxes + track IDs) to `DRIVE_ROOT/videos/`
- [x] Save the tracker output in MOTChallenge format to `DRIVE_ROOT/tracking_outputs/baseline/`
- [x] Compute MOTA, IDF1 and ID switches with `motmetrics` and record FPS
- [x] Write the numbers and observations in `results/baseline_notes.md`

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
- Video mode run on 16 Dec 2026 (pipeline check). MOT17 mode run on 22 Dec 2026 on both test sequences (MOT17-09 and MOT17-11): MOTA 52.6% / 53.1%, IDF1 56.4% / 60.7%, 12-14 FPS. Full results and observations in `results/baseline_notes.md`.
