# 4. Experimental Results and Discussion

> **Draft status (22 Dec 2026).** Sections 4.1-4.3 use final results from issues 05, 06 and 08. Sections marked **TODO** wait for issue 09 (Ali: tracker comparison and failure examples). Every number here comes from a file in `results/`; keep it that way. Figure and table numbers will be fixed in the final formatting (issue 15).

## 4.1 Detector training (validation split)

Both detectors were fine-tuned with identical settings (Table 2) and scored on the validation sequence MOT17-10 (654 frames, 12,837 boxes) after every epoch.

**Table 3.** Validation results of the best epoch (`results/training_settings.csv`)

| Model | Epochs run | Best epoch | Precision | Recall | mAP@0.5 | mAP@0.5:0.95 | Training time |
|---|---:|---:|---:|---:|---:|---:|---:|
| YOLO11 nano | 11 / 30 | 1 | 0.749 | 0.475 | 0.569 | 0.274 | 12.7 min |
| YOLO11 small | 11 / 30 | 1 | **0.790** | **0.555** | **0.654** | **0.312** | 13.8 min |

**Figure X.** Training curves: `results/yolo_nano_training_curves.png` and `results/yolo_small_training_curves.png` (box loss and validation mAP per epoch).

Both models reached their best validation score in the **first epoch**, and early stopping ended training after 11 epochs. The curves show the typical sign of **overfitting**: the training box loss keeps falling (nano 1.53 → 1.08, small 1.37 → 0.95), while the validation box loss stays flat or rises and validation mAP@0.5 drops (nano 0.569 → about 0.53, small 0.654 → about 0.60). Three causes are likely:

- **Little variety in the training data.** Only four training scenes are available, and MOT17-04 alone holds 56% of the training boxes (a high-angle street at night).
- **A different validation scene.** MOT17-10 is a shopping street at night with small people (median height 10.6% of the image), unlike most training frames.
- **Strong starting weights.** The COCO-pretrained models already detect people well. Fine-tuning with a learning rate of 0.01 moves the weights away from this good starting point faster than the small dataset can replace it.

The larger model was better on every validation metric (+8.5 points mAP@0.5, +8.0 points Recall) at almost the same training time.

## 4.2 Detector comparison on the test split (Experiment E1)

**Table 4.** Detection accuracy and speed on the test split, MOT17-09 + MOT17-11 (`results/detector_results.csv`)

| Model | Precision | Recall | mAP@0.5 | mAP@0.5:0.95 | End-to-end FPS, median (range of 5 rounds) | Network time, batch 1 | Network time per image, batch 16 | Parameters | File size |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| YOLO11 nano | 0.857 | 0.660 | 0.747 | 0.492 | **85.6** (61.6-87.0) | 8.1 ms | **2.9 ms** | 2.6 M | 5.5 MB |
| YOLO11 small | **0.923** | **0.694** | **0.791** | **0.523** | 79.7 (65.1-84.9) | 8.8 ms | 5.1 ms | 9.4 M | 19.1 MB |

**Table 5.** mAP@0.5 per test video (`results/detector_results_per_sequence.csv`)

| Test video | Scene | Nano | Small | Difference |
|---|---|---:|---:|---:|
| MOT17-09 | Shop entrance | 0.779 | **0.852** | +0.073 |
| MOT17-11 | Inside a shopping mall | 0.724 | **0.756** | +0.032 |

**Figure Y.** `results/detector_comparison.png` (accuracy metrics and end-to-end FPS).

**Accuracy.** YOLO11 small is more accurate on every metric and on both test videos: +4.4 points mAP@0.5, +3.4 points Recall and +6.6 points Precision on the whole test split. The largest gain is at the shop entrance (+7.3 points mAP@0.5), mainly because nano makes many more false detections there (Precision 0.770 vs 0.922). Recall stays below 0.70 for both models; part of the reason is that about 24% of the ground-truth boxes in MOT17 are people who are mostly hidden.

**Speed.** The speed difference is much smaller than the difference in model size. Small has 3.6× more parameters, and when the GPU is fully busy (batch 16) it needs 1.75× more network time per image (5.1 vs 2.9 ms). One frame at a time, as in live tracking, both models spend most of the time on fixed work that does not depend on model size (resizing the image, copying it to the GPU, non-maximum suppression). Nano is then only about 7% faster (85.6 vs 79.7 FPS), and the timing rounds of the two models overlap (61.6-87.0 vs 65.1-84.9 FPS), so on a T4 GPU this difference is small and not clearly reliable.

**Test vs validation.** Both models score higher on the test split than on the validation split (e.g. small mAP@0.5 0.791 vs 0.654). The validation video (MOT17-10, night, small people) is harder than the two test videos, where people appear much larger in the image (median height 26.4% and 33.2% of the image vs 10.6%).

**Choice of detector.** Both detectors run well above the 25-30 FPS of a normal camera on a T4 GPU, so for a shopping-complex system with a GPU, **YOLO11 small is the better choice**: it is clearly more accurate at almost the same speed. Nano would only be preferred on weaker hardware (CPU or edge devices), where network time dominates; this was not measured.

## 4.3 Baseline tracking: pretrained YOLO11 nano + DeepSORT

**Table 6.** Baseline tracking results on the test videos (`results/baseline_notes.md`)

| Test video | Frames | Real people | Track IDs | MOTA | IDF1 | ID switches | FP | FN | Precision | Recall | FPS |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| MOT17-09 (shop entrance) | 525 | 26 | 39 | 52.6% | 56.4% | 36 | 503 | 1,987 | 86.9% | 62.7% | 14.3 |
| MOT17-11 (inside a mall) | 900 | 75 | 51 | 53.1% | 60.7% | 14 | 449 | 3,962 | 92.4% | 58.0% | 12.2 |

- **Missed people are the main error.** False negatives (1,987 and 3,962) are 4-9 times more than false positives (about 450-500). The tracker rarely invents a person (Precision 87-92%) but misses about 40% of them (Recall 58-63%).
- **People counts are wrong in both directions.** At the shop entrance the tracker created 39 IDs for 26 real people (over-count), because people who were briefly hidden came back with a new ID (36 ID switches). Inside the mall it created only 51 IDs for 75 people (under-count), because many people were never detected. A footfall count based on track IDs would therefore need calibration before it could be used in a shopping complex.
- **DeepSORT is the speed bottleneck.** The detector alone runs at about 86 FPS (Table 4), but detection plus DeepSORT runs at only 12-14 FPS, below real time, because DeepSORT computes an appearance feature for every detected person in every frame.

## 4.4 Tracker comparison (Experiment E2)

**TODO (Ali, issue 09):** add the 2 × 2 table from `results/tracking_results.csv` (nano/small × DeepSORT/ByteTrack: MOTA, IDF1, ID switches, FP, FN, MT, ML, FPS), the per-sequence table, and the charts (`tracking_idf1.png`, `tracking_mota.png`, `tracking_id_switches.png`, `tracking_fps.png`). Then discuss:

- Does DeepSORT's appearance model reduce ID switches compared with ByteTrack (compare with the 36 switches of the baseline at the shop entrance)?
- How much faster is ByteTrack, and does it reach real time (≥ 25 FPS)?
- Does the more accurate detector (small) improve tracking (MOTA, IDF1) as much as it improved detection?
- Compare the fine-tuned results with the baseline in Table 6.

## 4.5 Error analysis

**TODO (Ali, issue 09):** use 3-6 images from `results/failure_examples/` (ID switch after occlusion, missed small or hidden person). For each, explain what happened and why (occlusion, crowd, small size, similar clothing).

## 4.6 Discussion and limitations

**Trade-offs found so far.**

- *Detector size:* the larger detector gives clearly better accuracy for a small speed cost on a GPU (Section 4.2).
- *Fine-tuning:* fine-tuning on four MOT17 scenes did not improve the validation score after the first epoch (Section 4.1); a more careful fine-tuning set-up is needed to benefit from it.
- *Tracker speed:* the appearance model of DeepSORT reduces speed from about 86 FPS to 12-14 FPS (Section 4.3). **TODO:** add whether it pays off in fewer ID switches (Section 4.4).

**Limitations.**

1. **Small dataset.** Only 7 labelled MOT17 sequences exist: 4 for training, 1 for validation and 2 for testing. Validation depends on one video and test results on two.
2. **Scene gap.** MOT17 contains streets, squares and only two shop or mall scenes; real shopping complexes have different camera heights, lighting and crowd density. The 40-second mall demo clip was used only qualitatively.
3. **Hidden people.** About 24% of ground-truth boxes are people who are mostly hidden. They were kept, which lowers Recall and MOTA for every configuration.
4. **Evaluation rules.** Distractor classes were not ignored as in the official MOTChallenge evaluation, so scores may be slightly lower than benchmark numbers.
5. **Hardware.** Speed was measured only on an NVIDIA T4 GPU in Google Colab, where timing varies between runs; results on CPUs or edge devices may differ, especially for the nano vs small comparison.
6. **Tracker settings.** Both trackers used detections with confidence ≥ 0.40, so ByteTrack's matching of low-confidence detections was not used.

**Future work.** Lower learning rate or a frozen backbone for fine-tuning; more varied training scenes (e.g. MOT20 or self-recorded mall footage with labels); speed tests on CPU and edge devices; ByteTrack with its full low-confidence matching; and calibration of person counts against manually counted mall footage.
