# 08 [Evaluation] Detector comparison: Precision, Recall, mAP@0.5, FPS

- **GitHub issue:** #7
- **Suggested owner:** Aizat
- **Depends on:** 06
- **Status:** Done

## Description

Evaluate both fine-tuned detectors on the **test split** and compare them.

## Tasks

- [x] Create `notebooks/08_detector_evaluation.ipynb`
- [x] Measure Precision, Recall, mAP@0.5 (and mAP@0.5:0.95) and FPS for both models on the test split
- [x] Save the table to `results/detector_results.csv`
- [x] Save a bar chart to `results/detector_comparison.png`
- [x] Write 3-5 sentences of interpretation in the Completion notes (accuracy vs speed trade-off)

## Outputs

- `notebooks/08_detector_evaluation.ipynb`
- `results/detector_results.csv`
- `results/detector_comparison.png`

## Completion notes

- Created `notebooks/08_detector_evaluation.ipynb`. It needs no settings changes: open it in Colab with a T4 GPU and click Run all (about 10-15 minutes).
- Test split = MOT17-09 (shop entrance) and MOT17-11 (inside a shopping mall), from issue 03. Neither was used for training or for choosing any setting.
- Accuracy: `model.val(split="test")` with the standard low confidence 0.001 and NMS IoU 0.7, on the whole test split and on each test video separately. Precision and Recall are at the best-F1 confidence (Ultralytics default).
- Speed: one frame at a time (batch 1) at the tracker's confidence 0.40, images already in memory. Both models get a 50-frame warm-up, then 5 alternating timing rounds of 200 frames (nano, small, small, nano, ...); the median round is reported. Records end-to-end time (pre-processing + network + NMS) and network-only time, plus parameters and file size.
- Outputs in `DRIVE_ROOT/results/`: `detector_results.csv`, `detector_results_per_sequence.csv`, `detector_comparison.png`. Copy them into the local `results/` folder and commit.

### Results (22 Dec 2026, Colab Tesla T4, test split = MOT17-09 + MOT17-11)

| Model | Precision | Recall | mAP@0.5 | mAP@0.5:0.95 | End-to-end FPS (median, range) | Network ms/frame (batch 1) | Network ms/image (batch 16) | Parameters | File size |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| YOLO11 nano | 0.857 | 0.660 | 0.747 | 0.492 | 85.6 (61.6-87.0) | 8.1 | 2.9 | 2.6 M | 5.5 MB |
| YOLO11 small | **0.923** | **0.694** | **0.791** | **0.523** | 79.7 (65.1-84.9) | 8.8 | 5.1 | 9.4 M | 19.1 MB |

Per test video (mAP@0.5): MOT17-09 shop entrance: nano 0.779, small **0.852**; MOT17-11 inside a mall: nano 0.724, small **0.756**. Full table: `results/detector_results_per_sequence.csv`. Chart: `results/detector_comparison.png`.

**Interpretation (for issue 14):**

- **Small is more accurate on every metric and on both test videos** (+4.4 points mAP@0.5, +3.4 points Recall, +6.6 points Precision overall). The gain is largest at the shop entrance (+7.3 points mAP@0.5), mainly because nano makes many more false detections there (Precision 0.770 vs 0.922).
- **Speed: the difference is much smaller than the model sizes suggest.** Small has 3.6x more parameters, and when the GPU is fully busy (batch 16) it needs 1.75x more time per image (5.1 vs 2.9 ms). But one frame at a time, as in live tracking, both spend most of the time on fixed overhead (image resizing, moving data to the GPU, NMS), so nano is only about 7% faster (85.6 vs 79.7 FPS). The 5 timing rounds also overlap (61.6-87.0 vs 65.1-84.9 FPS), so on a T4 this speed difference is small and not clearly reliable.
- **Both detectors are well above real-time** (25-30 FPS camera video) on a T4 GPU, so for a shopping-complex system with a GPU, **small is the better choice**: more accurate at almost the same speed. Nano would matter on weaker hardware (CPU or edge devices), where the network time dominates; this was not measured and is a limitation.
- Test scores are higher than the validation scores in issue 06 (e.g. small mAP@0.5 0.791 vs 0.654). The validation video (MOT17-10, shopping street at night) is harder than the two test videos, where people are also larger in the image (median 26-33% of image height vs 11%, see `data/README.md`).
- A first version of the speed test timed nano first while the GPU was still warming up and wrongly showed small as faster (80.7 vs 59.8 FPS). It was replaced by the warm-up + alternating-rounds method above; only the corrected numbers are reported.
