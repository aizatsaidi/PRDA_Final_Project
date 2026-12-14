# 05 [Model] Baseline: pretrained YOLO + DeepSORT on one MOT17 sequence

- **GitHub issue:** #5
- **Suggested owner:** Aizat, Ali
- **Depends on:** 02
- **Status:** Not started

## Description

Before any training, prove that the full pipeline works end to end using a **pretrained** YOLO model and DeepSORT on one MOT17 sequence.

## Tasks

- [ ] Create `notebooks/05_baseline_yolo_deepsort.ipynb` using a pretrained YOLO nano model (COCO class 0 = person) and `deep_sort_realtime`
- [ ] Run it on one sequence from the test split and save an annotated video (boxes + track IDs) to `DRIVE_ROOT/videos/`
- [ ] Save the tracker output in MOTChallenge format to `DRIVE_ROOT/tracking_outputs/baseline/`
- [ ] Compute MOTA, IDF1 and ID switches with `motmetrics` and record FPS
- [ ] Write the numbers and observations in `results/baseline_notes.md`

## Outputs

- `notebooks/05_baseline_yolo_deepsort.ipynb`
- `results/baseline_notes.md`

## Completion notes

_To be filled in when the issue is done._
