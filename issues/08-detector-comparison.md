# 08 [Evaluation] Detector comparison: Precision, Recall, mAP@0.5, FPS

- **GitHub issue:** #7
- **Suggested owner:** Aizat
- **Depends on:** 06
- **Status:** In progress (notebook ready, needs to be run in Colab)

## Description

Evaluate both fine-tuned detectors on the **test split** and compare them.

## Tasks

- [x] Create `notebooks/08_detector_evaluation.ipynb`
- [ ] Measure Precision, Recall, mAP@0.5 (and mAP@0.5:0.95) and FPS for both models on the test split
- [ ] Save the table to `results/detector_results.csv`
- [ ] Save a bar chart to `results/detector_comparison.png`
- [ ] Write 3-5 sentences of interpretation in the Completion notes (accuracy vs speed trade-off)

## Outputs

- `notebooks/08_detector_evaluation.ipynb`
- `results/detector_results.csv`
- `results/detector_comparison.png`

## Completion notes

- Created `notebooks/08_detector_evaluation.ipynb`. It needs no settings changes: open it in Colab with a T4 GPU and click Run all (about 10-15 minutes).
- Test split = MOT17-09 (shop entrance) and MOT17-11 (inside a shopping mall), from issue 03. Neither was used for training or for choosing any setting.
- Accuracy: `model.val(split="test")` with the standard low confidence 0.001 and NMS IoU 0.7, on the whole test split and on each test video separately. Precision and Recall are at the best-F1 confidence (Ultralytics default).
- Speed: one frame at a time (batch 1) at the tracker's confidence 0.40, 300 timed frames after 20 warm-up frames, images already in memory. Includes pre-processing, the network and NMS. Also records parameters and file size.
- Outputs in `DRIVE_ROOT/results/`: `detector_results.csv`, `detector_results_per_sequence.csv`, `detector_comparison.png`. Copy them into the local `results/` folder and commit.
