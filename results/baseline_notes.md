# Baseline Results: Pretrained YOLO + DeepSORT (Issue 05)

Purpose: confirm the full detection + tracking pipeline works before training, and give a "before fine-tuning" reference point for the later comparisons.

## Settings

_TODO: paste the "Settings" block printed by section 7 of `notebooks/05_baseline_yolo_deepsort.ipynb`._

## Results

### Video mode (pipeline check)

_TODO: paste the results table for the sample video run (source, frames, unique IDs, FPS)._

### MOT17 mode (scored against ground truth)

_TODO: paste the results table for the MOT17 test-split sequence (MOTA, IDF1, ID switches, FP, FN, Precision, Recall, FPS)._

## Observations

_TODO: 3-5 sentences, e.g. where ID switches happen (occlusion, crowds), missed small or far-away people, speed on the T4 GPU._

## Notes

- Ground truth is filtered to pedestrians (class 1) that MOT17 marks as considered (flag 1). Distractor classes are not ignored as in the official MOTChallenge evaluation, so scores may be slightly lower than official benchmark numbers.
