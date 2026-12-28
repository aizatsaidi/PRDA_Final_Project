# 4. Experimental Results and Discussion

> **Draft status (22 Dec 2026).** Sections 4.1-4.3 use final results from issues 05, 06 and 08. Sections 4.4 and 4.5 were added on 23 Dec 2026 from issue 09 (Ali); Section 4.6 from issue 12 (Izzuan) and the Gradio limitation in Section 4.7 on 23 Dec 2026. Sections 4.1 and 4.2 were updated on 26 Dec 2026 with the final weights of issue 17. Sections 4.4, 4.5 and the trade-offs in 4.7 were updated on 26 Dec 2026 with the final tracking run of issue 18. HOTA, the official MOT17 rule (issue 20) and the visitor counting test (issue 19, Section 4.6) were added on 27 Dec 2026. The repeated speed runs (issue 20) were added on 27 Dec 2026. **The conclusion and the abstract are still to come.** Every number here comes from a file in `results/`; keep it that way. Figure and table numbers will be fixed in the final formatting (issue 15).

## 4.1 Detector training (validation split)

Both detectors were fine-tuned with the three set-ups of Table 2 and scored on the validation sequence MOT17-10 (654 frames, 12,837 boxes) after every epoch. The results of the best epoch of each run are given in Table 3.

**Table 3.** Validation results of the best epoch of each run (`results/training_settings.csv`)

| Model | Set-up | Epochs run | Best epoch | Precision | Recall | mAP@0.5 | mAP@0.5:0.95 | Training time |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| YOLO11 nano | Original | 11 / 30 | 1 | 0.749 | 0.475 | 0.569 | 0.274 | 12.7 min |
| YOLO11 nano | **A (final)** | 19 / 50 | 4 | 0.747 | **0.496** | **0.589** | **0.295** | 22.9 min |
| YOLO11 nano | B | 19 / 50 | 4 | **0.766** | 0.476 | 0.579 | 0.290 | 21.8 min |
| YOLO11 small | Original | 11 / 30 | 1 | 0.790 | 0.555 | 0.654 | 0.312 | 13.8 min |
| YOLO11 small | **A (final)** | 19 / 50 | 4 | **0.806** | 0.555 | 0.660 | **0.339** | 23.2 min |
| YOLO11 small | B | 17 / 50 | 2 | 0.767 | **0.568** | **0.665** | 0.336 | 19.9 min |

**Figure X.** Training curves of the original set-up: `results/yolo_nano_training_curves.png` and `results/yolo_small_training_curves.png` (box loss and validation mAP per epoch).

**Figure X2.** Training curves of set-up A (final weights): `results/yolo_nano_lr001_training_curves.png` and `results/yolo_small_lr001_training_curves.png`.

**Original set-up: early overfitting.** Both models reached their best validation score in the **first epoch**, and early stopping ended training after 11 epochs. The curves (Figure X) show the typical sign of **overfitting**: the training box loss keeps falling (nano 1.53 → 1.08, small 1.37 → 0.95), while the validation box loss stays flat or rises and validation mAP@0.5 drops (nano 0.569 → about 0.53, small 0.654 → about 0.60). Three causes are likely:

- **Little variety in the training data.** Only four training scenes are available, and MOT17-04 alone holds 56% of the training boxes (a high-angle street at night).
- **A different validation scene.** MOT17-10 is a shopping street at night with small people (median height 10.6% of the image), unlike most training frames.
- **Strong starting weights.** The COCO-pretrained models already detect people well. Fine-tuning with a learning rate of 0.01 may move the weights away from this good starting point faster than the small dataset can replace it.

**Gentler fine-tuning.** The third cause was tested with set-ups A and B. The 10 times lower learning rate (A) gave the best validation mAP@0.5:0.95 for both models: +2.1 points for nano (0.274 → 0.295) and +2.7 points for small (0.312 → 0.339), and the best epoch moved from 1 to 4. Freezing the backbone as well (B) gave no further gain on this measure (nano 0.290, small 0.336). Small B had the highest mAP@0.5 (0.665 vs 0.660), but this difference is small and the choice rule used mAP@0.5:0.95. Set-up A was therefore chosen as the final weights for both models.

The lower learning rate reduced the damage, but it did **not** remove the overfitting. With set-up A (Figure X2), the training box loss still falls steadily (nano 1.63 → 1.05, small 1.48 → 0.89) while the validation box loss stays flat (nano about 1.80-1.86, small about 1.66-1.73), and validation mAP slowly decreases after the best epoch until early stopping ends training after 19 epochs. The learning rate was therefore only part of the problem. The results point to the first two causes, too little variety in the training scenes and the gap to the night-time validation scene, as the main limit, which a different set-up cannot fix; more varied training data would be needed (Section 4.7).

With the final weights, the larger model is again better on almost every validation metric (+7.1 points mAP@0.5, +5.9 points Recall, +4.4 points mAP@0.5:0.95).

## 4.2 Detector comparison on the test split (Experiment E1)

**Table 4.** Detection accuracy and speed of the final detectors on the test split, MOT17-09 + MOT17-11 (`results/detector_results_final.csv`)

| Model | Precision | Recall | mAP@0.5 | mAP@0.5:0.95 | End-to-end FPS, median (range of 5 rounds) | Network time, batch 1 | Network time per image, batch 16 | Parameters | File size |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| YOLO11 nano | 0.861 | 0.669 | 0.754 | 0.519 | **83.5** (61.4-85.1) | **8.4 ms** | **2.7 ms** | 2.6 M | 5.5 MB |
| YOLO11 small | **0.913** | **0.706** | **0.803** | **0.563** | 71.7 (61.1-85.4) | 9.8 ms | 5.0 ms | 9.4 M | 19.2 MB |

**Table 5.** mAP@0.5 per test video (`results/detector_results_per_sequence_final.csv`)

| Test video | Scene | Nano | Small | Difference |
|---|---|---:|---:|---:|
| MOT17-09 | Shop entrance | 0.791 | **0.853** | +0.062 |
| MOT17-11 | Inside a shopping mall | 0.728 | **0.776** | +0.048 |

**Figure Y.** Final detectors on the test split (`report/figures/detector_comparison_final.png`, drawn from `results/detector_results_final.csv`): (a) accuracy metrics and (b) end-to-end FPS, median of 5 rounds; the error bars show the slowest and fastest round.

**Accuracy.** YOLO11 small is more accurate on every metric and on both test videos: +4.9 points mAP@0.5, +3.7 points Recall and +5.2 points Precision on the whole test split. The largest gain is at the shop entrance (+6.2 points mAP@0.5), mainly because nano makes many more false detections there (Precision 0.773 vs 0.916). Recall stays near 0.70 or below for both models; part of the reason is that about 24% of the ground-truth boxes in MOT17 are people who are mostly hidden.

**Effect of the improved fine-tuning.** Compared with the original weights of issue 06 (`results/detector_results.csv`), the final weights are better on the test split for both models: nano mAP@0.5 0.747 → 0.754 and mAP@0.5:0.95 0.492 → 0.519; small mAP@0.5 0.791 → 0.803 and mAP@0.5:0.95 0.523 → 0.563. The gain is largest for mAP@0.5:0.95, so the main effect is better-fitting boxes rather than finding more people (Recall +0.9 and +1.2 points). Small's Precision fell slightly (0.923 → 0.913). The test split was not used to choose the weights, so this is a fair check that the choice made on the validation video carries over.

**Speed.** The speed difference is much smaller than the difference in model size. Small has 3.6× more parameters, and when the GPU is fully busy (batch 16) it needs 1.85× more network time per image (5.0 vs 2.7 ms). One frame at a time, as in live tracking, both models spend most of the time on fixed work that does not depend on model size (resizing the image, copying it to the GPU, non-maximum suppression). In this run nano was 16% faster end-to-end (83.5 vs 71.7 FPS), while in the issue 08 run with the original weights it was only 7% faster (85.6 vs 79.7 FPS). The timing rounds of the two models overlap almost completely (61.4-85.1 vs 61.1-85.4 FPS), so the end-to-end difference on a T4 GPU is not reliable; repeated runs are needed to measure it.

**Test vs validation.** Both models score higher on the test split than on the validation split (e.g. small mAP@0.5 0.803 vs 0.660). The validation video (MOT17-10, night, small people) is harder than the two test videos, where people appear much larger in the image (median height 26.4% and 33.2% of the image vs 10.6%).

**Choice of detector.** Both detectors run well above the 25-30 FPS of a normal camera on a T4 GPU, so for a shopping-complex system with a GPU, **YOLO11 small is the better choice**: it is clearly more accurate at a small speed cost. On a CPU the picture changes (Table 5b).

**Table 5b.** Speed on the CPU in Colab, one thread, 150 test frames, confidence 0.40 (`results/cpu_speed.csv`)

| Detector | Detector alone, FPS (median of 3, range) | Detector + ByteTrack, FPS |
|---|---:|---:|
| Nano | 7.5 (7.3-7.5) | 7.1 |
| Small | 2.8 (2.7-2.9) | 2.9 |

Nano is 2.6 times faster than small on the CPU, both alone (7.5 vs 2.8 FPS) and with ByteTrack (7.1 vs 2.9 FPS), while on the T4 GPU the two were close. ByteTrack adds almost no time; the small model's pipeline value is even slightly above its detector value, which is within the spread of the rounds. Neither model reaches real time on one CPU thread, so a CPU-only system would have to process only some of the frames (for example every third or fourth frame with nano). Nano is therefore the better choice on a CPU or a small edge device, and small when a GPU is available. These numbers come from one Colab CPU with one thread; a modern desktop CPU with several threads would be faster, but the ratio between the models is likely to stay similar because both run the same network operations.

## 4.3 Baseline tracking: pretrained YOLO11 nano + DeepSORT

**Table 6.** Baseline tracking results on the test videos (`results/baseline_notes.md`)

| Test video | Frames | Real people | Track IDs | MOTA | IDF1 | ID switches | FP | FN | Precision | Recall | FPS |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| MOT17-09 (shop entrance) | 525 | 26 | 39 | 52.6% | 56.4% | 36 | 503 | 1,987 | 86.9% | 62.7% | 14.3 |
| MOT17-11 (inside a mall) | 900 | 75 | 51 | 53.1% | 60.7% | 14 | 449 | 3,962 | 92.4% | 58.0% | 12.2 |

- **Missed people are the main error.** False negatives (1,987 and 3,962) are 4-9 times more than false positives (about 450-500). The tracker rarely invents a person (Precision 87-92%) but misses about 40% of them (Recall 58-63%).
- **People counts are wrong in both directions.** At the shop entrance the tracker created 39 IDs for 26 real people (over-count), because people who were briefly hidden came back with a new ID (36 ID switches). Inside the mall it created only 51 IDs for 75 people (under-count), because many people were never detected. A footfall count based on track IDs would therefore need calibration before it could be used in a shopping complex.
- **DeepSORT is the speed bottleneck.** The detector alone runs at about 72-86 FPS (Table 4), but detection plus DeepSORT runs at only 12-14 FPS, below real time, because DeepSORT computes an appearance feature for every detected person in every frame.

## 4.4 Tracker comparison (Experiment E2)

Both final detectors were combined with DeepSORT, ByteTrack and full ByteTrack (six configurations) and scored on the two test videos together (101 people, 1,425 frames). All settings were identical (Table 2b), and each configuration was run once. The results are given in Table 7, Table 8 and Figure Z.

**Table 7.** Tracking results of the final detectors on the test split, MOT17-09 + MOT17-11 (`results/tracking_results_final.csv`)

| Detector | Tracker | MOTA | IDF1 | ID switches | FP | FN | Recall | MT | ML | Frag | FPS |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Nano | DeepSORT | 52.6 | 53.4 | **52** | 1,158 | 5,784 | 60.8 | 25 | 40 | 197 | 8.5 ± 0.1 |
| Nano | ByteTrack | 52.2 | 55.1 | 65 | 1,227 | 5,758 | 61.0 | 26 | 40 | 222 | **64.5 ± 1.4** |
| Nano | Full ByteTrack | 54.1 | 54.7 | 58 | 1,482 | 5,242 | 64.5 | 29 | 37 | 115 | 62.0 ± 2.8 |
| Small | DeepSORT | **60.2** | 60.5 | 67 | **868** | 4,947 | 66.5 | 30 | 38 | 198 | 7.9 ± 0.3 |
| Small | ByteTrack | 59.8 | **62.4** | 67 | 955 | 4,909 | 66.7 | 32 | 34 | 201 | 60.7 ± 2.7 |
| Small | Full ByteTrack | 59.1 | 61.2 | 70 | 1,409 | **4,552** | **69.2** | **38** | **32** | **124** | 60.8 ± 2.5 |

MT = people tracked for at least 80% of their path, ML = people tracked for less than 20%, Frag = number of times a track is interrupted. MOTA, IDF1, Recall in %. FPS = mean ± standard deviation of 5 runs in one session (`results/speed_repeats.csv`).

**Table 8.** Per test video (`results/tracking_results_per_sequence_final.csv`)

| Detector | Tracker | MOT17-09 MOTA | MOT17-09 IDF1 | MOT17-09 ID sw. | MOT17-11 MOTA | MOT17-11 IDF1 | MOT17-11 ID sw. |
|---|---|---:|---:|---:|---:|---:|---:|
| Nano | DeepSORT | 47.3 | 51.2 | 34 | 55.6 | 54.8 | 18 |
| Nano | ByteTrack | 46.8 | 52.0 | 32 | 55.3 | 57.0 | 33 |
| Nano | Full ByteTrack | 48.8 | 50.6 | 30 | 57.0 | 57.3 | 28 |
| Small | DeepSORT | 62.1 | 52.7 | 48 | 59.1 | 65.1 | 19 |
| Small | ByteTrack | 62.0 | 60.8 | 29 | 58.6 | 63.3 | 38 |
| Small | Full ByteTrack | 59.7 | 60.3 | 35 | 58.8 | 61.8 | 35 |

**Figure Z.** Tracking results of the final detectors (`report/figures/tracking_results_final.png`, drawn from `results/tracking_results_final.csv`): (a) MOTA, (b) IDF1, (c) ID switches, (d) missed people, (e) fragmentation and (f) speed (mean ± standard deviation of 5 runs).

**Table 8b.** HOTA of the final configurations, both test videos together (`results/hota_results.csv`)

| Detector | Tracker | HOTA | DetA | AssA | MOTA, official MOT17 rule |
|---|---|---:|---:|---:|---:|
| Nano | DeepSORT | 45.5 | 47.7 | 43.5 | 57.2 |
| Nano | ByteTrack | 47.0 | 48.1 | 46.1 | 56.9 |
| Nano | Full ByteTrack | 48.0 | 50.0 | 46.2 | 59.1 |
| Small | DeepSORT | 50.7 | 53.4 | 48.4 | 61.8 |
| Small | ByteTrack | **52.9** | 53.2 | **52.7** | 61.6 |
| Small | Full ByteTrack | 52.3 | **53.8** | 51.1 | **62.1** |

DetA = detection accuracy, AssA = association (identity) accuracy, both averaged over IoU thresholds from 0.05 to 0.95. The last column uses the official MOT17 rule, which ignores tracker boxes on distractors (Section 3.6).

**Does the better detector improve tracking?** Yes, clearly. Small beats nano by 7.6 points MOTA with both DeepSORT and ByteTrack and by 5.0 points with full ByteTrack. With small, about 15% fewer people are missed (FN 5,784 to 4,947 with DeepSORT and 5,758 to 4,909 with ByteTrack), there are 22-25% fewer false positives (1,158 to 868 and 1,227 to 955), and 5-6 more people are tracked for most of their path (MT). IDF1 rises by 7.1 (DeepSORT) and 7.3 (ByteTrack) points. The number of ID switches does not fall with the better detector (52 to 67 with DeepSORT, 65 to 67 with ByteTrack); a likely reason is that small finds more people in crowded and partly hidden situations, where IDs are easiest to lose, but this was not tested separately.

**Does the appearance model of DeepSORT reduce ID switches?** Not consistently. With small, DeepSORT and ByteTrack have exactly the same number of ID switches (67), and the two test videos disagree: DeepSORT has more at the shop entrance (MOT17-09: 48 vs 29) and fewer inside the mall (MOT17-11: 19 vs 38). With nano, DeepSORT has fewer overall (52 vs 65), but the whole difference comes from MOT17-11 (18 vs 33); at the shop entrance the two are almost equal (34 vs 32). With the issue 06 weights, DeepSORT had fewer ID switches in every case (Section 4.7 discusses this). The effect of the appearance model on ID switches therefore depends on the detector weights and the scene, and the data do not support a general claim in either direction. This matches the literature, where two published comparisons also disagree (Section 2.3).

**Which tracker is better in total?** DeepSORT and ByteTrack are almost equal in MOTA (0.4 points apart with both detectors) and in missed people (FN within 1%). DeepSORT has 6-9% fewer false positives (868 vs 955 with small, 1,158 vs 1,227 with nano); a likely reason is that it confirms a track only after three matched detections (`n_init = 3`), which filters out short false tracks. ByteTrack has the higher IDF1 with both detectors (55.1 vs 53.4 with nano, 62.4 vs 60.5 with small), but the margin is small (1.7-1.9 points) and it is reversed for small inside the mall (MOT17-11: DeepSORT 65.1 vs 63.3). HOTA separates the two trackers more clearly than MOTA (Table 8b). Their detection accuracy is almost equal (DetA 53.2 vs 53.4 with small, 48.1 vs 47.7 with nano), but ByteTrack has the higher association accuracy (AssA 52.7 vs 48.4 and 46.1 vs 43.5), so HOTA ranks ByteTrack above DeepSORT with both detectors (52.9 vs 50.7 and 47.0 vs 45.5). With small, most of this gap comes from the shop entrance (MOT17-09: HOTA 48.4 vs 43.3; MOT17-11: 55.3 vs 54.6). HOTA and IDF1 therefore agree that ByteTrack keeps identities slightly better over the whole video, even though the number of ID switches is the same. The clear difference is speed. In the repeated runs, ByteTrack reached 64.5 ± 1.4 FPS (nano) and 60.7 ± 2.7 FPS (small), against 8.5 ± 0.1 and 7.9 ± 0.3 FPS for DeepSORT, so the gap of more than 50 FPS is far larger than the run-to-run spread of at most 2.8 FPS. Only ByteTrack reaches real time (at least 25 FPS) on the T4 GPU. The size of the gap, however, depends on the Colab session: in the single run of the tracking evaluation ByteTrack was 4.7-4.9 times faster (60.7 and 54.3 against 12.5 and 11.5 FPS), and in the repeated runs 7.3-7.7 times faster, with the same code and the same GPU type. DeepSORT was 31-32% slower and ByteTrack 4-12% faster in the second session, while the spread within one session was only 1-5% of the mean. A likely reason is a different CPU or different package versions in Colab, because part of the DeepSORT work runs on the CPU; this was not tested. The order of the trackers is therefore certain, but the exact speed ratio is not. The speed is for detection and tracking only, without drawing or saving the video.

**Does full ByteTrack help?** Passing the low-confidence boxes to ByteTrack changes the type of errors more than the total (Table 7). Compared with normal ByteTrack and the same detector:

- **Fewer missed people:** FN falls by 516 (9.0%) with nano and by 357 (7.3%) with small, on both test videos. Recall rises by 3.5 and 2.5 points, and 3-6 more people are tracked for most of their path (MT 26 to 29 and 32 to 38).
- **Far fewer broken tracks:** fragmentation falls from 222 to 115 (48%) with nano and from 201 to 124 (38%) with small, again on both videos. This is the clearest effect: partly hidden people whose detection score drops below 0.40 are kept in their track instead of being dropped and found again.
- **More false positives:** FP rises by 255 (21%) with nano and by 454 (48%) with small, because some low-confidence boxes are background or duplicate boxes.
- **No consistent effect on identity:** ID switches change from 65 to 58 (nano) and from 67 to 70 (small), and IDF1 is slightly lower (-0.4 and -1.2 points).
- **No measurable speed cost:** 62.0 ± 2.8 vs 64.5 ± 1.4 FPS with nano and 60.8 ± 2.5 vs 60.7 ± 2.7 FPS with small; the ranges of the five runs overlap with both detectors.

The net effect on MOTA depends on which error dominates: with nano, the missed people saved outnumber the false positives added (MOTA +1.9), while with small it is the other way round (MOTA -0.7). This last result depends on the scoring rule. Under the official MOT17 rule, which ignores tracker boxes on distractors such as static people and reflections, full ByteTrack has the highest MOTA of the three small configurations (62.1 vs 61.6 for ByteTrack and 61.8 for DeepSORT), and its gain with nano grows to +2.2 (Table 8b). Many of its extra false positives therefore lie on people or reflections that the benchmark does not count, mostly at the shop entrance. HOTA puts full ByteTrack between the other two trackers with small (52.3) and first with nano (48.0). Full ByteTrack is therefore a trade-off, not a general improvement, and whether it lowers or raises MOTA with small cannot be decided from these data. It suits uses where losing a person is worse than a false alarm, for example counting people who cross a line, where an unbroken track matters.

**Table 9.** Detector weights compared in the tracking pipeline: pretrained COCO, issue 06 fine-tuning and final fine-tuning (same tracker settings and scoring; `results/tracking_results.csv`, `results/tracking_results_final.csv`)

| Detector | Weights | Tracker | MOTA | IDF1 | ID switches | FP | FN | Recall |
|---|---|---|---:|---:|---:|---:|---:|---:|
| Nano | Pretrained | DeepSORT | **52.9** | **59.1** | 50 | 952 | 5,949 | 59.7 |
| Nano | Issue 06 | DeepSORT | 51.4 | 49.8 | 55 | 1,130 | 5,988 | 59.4 |
| Nano | Final | DeepSORT | 52.6 | 53.4 | 52 | 1,158 | 5,784 | 60.8 |
| Nano | Pretrained | ByteTrack | **52.3** | 54.1 | 72 | 1,036 | 5,939 | 59.8 |
| Nano | Issue 06 | ByteTrack | 50.9 | **58.9** | 67 | 1,201 | 5,985 | 59.5 |
| Nano | Final | ByteTrack | 52.2 | 55.1 | 65 | 1,227 | 5,758 | 61.0 |
| Small | Pretrained | DeepSORT | 54.0 | 58.2 | 48 | 1,349 | 5,391 | 63.5 |
| Small | Issue 06 | DeepSORT | 59.1 | 56.8 | 71 | 1,259 | 4,701 | 68.2 |
| Small | Final | DeepSORT | **60.2** | **60.5** | 67 | **868** | 4,947 | 66.5 |
| Small | Pretrained | ByteTrack | 53.2 | 57.6 | 69 | 1,461 | 5,378 | 63.6 |
| Small | Issue 06 | ByteTrack | 58.3 | **62.9** | 93 | 1,372 | 4,692 | 68.2 |
| Small | Final | ByteTrack | **59.8** | 62.4 | 67 | **955** | 4,909 | 66.7 |

The pretrained nano + DeepSORT row reproduces the baseline of Table 6 exactly when the two test videos are added together (50 ID switches, 952 FP, 5,949 FN), so the evaluation notebooks give the same scores.

**Does fine-tuning help tracking?** Only for the small model, and the improved fine-tuning made this clearer. Final small gains 6.2-6.6 points MOTA over the pretrained detector (60.2 vs 54.0 with DeepSORT, 59.8 vs 53.2 with ByteTrack), mainly through 8-9% fewer missed people and 35-36% fewer false positives. Final nano is only level with the pretrained nano (52.6 vs 52.9 and 52.2 vs 52.3 MOTA), so fine-tuning on four MOT17 scenes does not improve nano tracking, in line with the overfitting seen in Section 4.1. Compared with the issue 06 weights, the final weights raise MOTA by 1.1-1.5 points in all four configurations, but in different ways: final nano misses about 200 fewer people with almost the same false positives, while final small makes about 400 fewer false positives but misses 217-246 more people. The final weights also reduced the ID switches of small + ByteTrack from 93 to 67. IDF1 changed in both directions (for example nano + ByteTrack 58.9 to 55.1, nano + DeepSORT 49.8 to 53.4).

**Best configuration.** For a live system, **small + ByteTrack** remains the best compromise: it has the highest IDF1 (62.4) and the highest HOTA (52.9) of all configurations, a MOTA only 0.4 points below the best (59.8 vs 60.2), and it runs at 60.7 ± 2.7 FPS. Small + DeepSORT has the highest MOTA and the fewest false positives, but runs at only 7.9 ± 0.3 FPS. Small + full ByteTrack follows the most people for most of their path (MT 38) with the fewest broken tracks (124), at the cost of 48% more false positives; it is the better choice when missing a person matters more than a false alarm.

**Is a confidence threshold of 0.40 a good choice?** All experiments used 0.40, so the threshold was checked on the validation video (MOT17-10) with the final small detector (Table 9b). The test videos were not used.

**Table 9b.** Confidence threshold check on the validation video MOT17-10, final small detector (`results/threshold_check.csv`)

| Tracker | Threshold | MOTA | IDF1 | ID switches | FP | FN | Precision | Recall | Track IDs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ByteTrack | 0.25 | 40.0 | 41.7 | 185 | 1,405 | 6,111 | 82.7 | 52.4 | 230 |
| ByteTrack | 0.40 | **40.4** | 41.2 | 145 | 992 | 6,512 | 86.4 | 49.3 | 175 |
| ByteTrack | 0.55 | 38.8 | **43.3** | **81** | **502** | 7,274 | 91.7 | 43.3 | 111 |
| DeepSORT | 0.25 | 38.3 | 46.6 | 175 | 2,018 | 5,730 | 77.9 | 55.4 | 93 |
| DeepSORT | 0.40 | **41.9** | 49.1 | 73 | 982 | 6,401 | 86.8 | 50.1 | 74 |
| DeepSORT | 0.55 | 39.7 | **49.5** | **38** | **437** | 7,271 | 92.7 | 43.4 | 57 |

With both trackers, 0.40 gives the highest MOTA. A lower threshold finds more people (FN falls by about 400-700) but adds even more false positives (FP rises by about 400-1,000), and a higher threshold does the opposite. A higher threshold also roughly halves the ID switches and gives a slightly higher IDF1 (+2.1 with ByteTrack, +0.4 with DeepSORT), because fewer uncertain boxes are matched to tracks, but it misses about 760-870 more people. The value of 0.40 is therefore a reasonable balance and does not favour one tracker: it is the best or close to the best on every metric except identity, where 0.55 is slightly better. MOT17-10 is a moving-camera street scene at night, which is why all scores are lower than on the test videos. Only one validation video and three values were tested, so the best threshold could lie anywhere between about 0.3 and 0.5.

**How reliable are these differences?** Every configuration was run once, on two test videos with 101 people. Changing only the detector weights from issue 06 to final changed the ID switch ranking of the trackers and moved IDF1 by up to 4 points (Table 9), so differences of 1-2 points between two configurations should not be read as proof. The scoring rule also matters: the official MOT17 rule changes the MOTA order of the three small configurations, while the HOTA and IDF1 orders stay the same. The effects that are large and hold on both test videos, with both detectors and under every metric are: the detector size (about 7.6 points MOTA), the speed advantage of ByteTrack over DeepSORT (5-8 times, depending on the session), and the lower fragmentation and fewer missed people of full ByteTrack.

## 4.5 Error analysis

The failure images were produced by the tracking evaluation notebook for the best final detector (small) with all three trackers. Green boxes are the ground truth ("GT" and the person number), orange boxes are the tracker output with its ID, and the thick green box marks the person involved in the error. The left image of each pair is the frame before the error. All examples come from the shop entrance video (MOT17-09).

**ID switches (Figures E1 to E3).** In all three cases a person who is hidden behind other people comes back with a new ID.

- **Figure E1** (`results/failure_examples_final/small_bytetrack_id_switch_frame139.png`, ByteTrack, frame 139) and **Figure E2** (`results/failure_examples_final/small_deepsort_id_switch_frame140.png`, DeepSORT, frame 140). A small child (GT 21) walks between an adult with a bag and a man in a blue shirt and is mostly hidden by them. In the frame before, the child has no track. When more of the child becomes visible, both trackers start a new track (ID 26 in both cases), which the metric counts as an ID switch because the child had a different ID earlier. ByteTrack and DeepSORT fail in the same frame range, so neither box overlap nor the appearance model kept this identity.
- **Figure E3** (`results/failure_examples_final/small_bytetrack_full_id_switch_frame168.png`, full ByteTrack, frame 168). A woman in a pink jacket (GT 22) is almost completely hidden behind the man in the blue shirt and is not tracked in frame 167. In frame 168 she gets a new ID (31). Even with the low-confidence boxes, full ByteTrack did not keep her track while she was hidden.

**Missed person (Figure E4).** `results/failure_examples_final/small_bytetrack_missed_small_frame9.png` (ByteTrack, frame 9): a person (GT 16) walks directly behind a woman in a green jacket (GT 19, ID 1), and only a small part of the body is visible. The detector gives one box for the woman only, so the person behind is missed. Full ByteTrack misses this person in the same frame (an identical image), because even a low-confidence box was not produced: a tracker cannot recover a person that the detector never sees.

An automatic example for DeepSORT in frame 1 was not used: DeepSORT reports no tracks in the first two frames because a track needs three matched detections (`n_init = 3`), so every person counts as missed there. This is a start-up effect, not a detection failure.

**What the examples show.**

1. The main cause of errors is **occlusion by other people**: a person hidden behind one or two others is either not detected at all or loses their ID while hidden. This matches the high number of missed people (FN) in Table 7 and the high share of heavily hidden ground-truth boxes (about 24%, Section 4.7).
2. **All three trackers fail in the same situations.** The appearance model of DeepSORT, the 30-frame memory and the low-confidence boxes of full ByteTrack did not keep the identity of a person who was fully hidden for several frames. Full ByteTrack helps while a person is partly visible (fewer broken tracks, Section 4.4), but not once the detector produces no box at all.
3. A tracker can only follow people that the detector finds. Most missed people are a detector problem, which is why the better detector improved tracking more than any change of tracker (Section 4.4).
4. These examples are chosen to show typical failures, not to measure how often they happen. They all come from one video, so they should not be taken as the complete list of failure types.

## 4.6 Gradio application test

All four configurations were run in the app (Section 3.8) on two inputs: the 40-second mall demo clip (1920 × 1080, 1,210 frames) and the MOT17-09 test video converted to a video file (525 frames, 26 labelled people). The confidence threshold was 0.40 in every run.

**Table 10.** Gradio app runs (`results/app_test_log.md`)

| Input | Detector | Tracker | Unique IDs | FPS |
|---|---|---|---:|---:|
| Mall demo clip | Nano | DeepSORT | 192 | 7.9 |
| Mall demo clip | Nano | ByteTrack | 296 | 44.0 |
| Mall demo clip | Small | DeepSORT | 252 | 4.1 |
| Mall demo clip | Small | ByteTrack | 404 | 40.2 |
| MOT17-09 | Nano | DeepSORT | 38 | 12.8 |
| MOT17-09 | Nano | ByteTrack | 53 | 46.5 |
| MOT17-09 | Small | DeepSORT | 47 | 11.8 |
| MOT17-09 | Small | ByteTrack | 76 | 43.7 |

All eight runs finished without errors and showed the annotated video, the count, the FPS and the summary table, and all four error cases in Table 2c showed the expected message.

**The unique ID count is not a headcount.** MOT17-09 has 26 labelled people, but the app reported between 38 and 76 IDs. Every time a track is lost and the person is found again with a new ID, the count goes up by one. The count is therefore a measure of how much the tracks break up, and it follows the ID switch results of Section 4.4: ByteTrack, which had more ID switches, gave more IDs than DeepSORT with both detectors (53 vs 38 with nano, 76 vs 47 with small), and small gave more IDs than nano. For footfall monitoring this means the raw count of the app would overestimate the number of visitors.

**Speed in the app.** ByteTrack ran at 40-47 FPS and DeepSORT at 4-13 FPS, so the ranking of Section 4.4 is the same. DeepSORT was slowest on the crowded high-resolution demo clip (4.1 FPS with small), because it computes an appearance feature for every detected person, and this clip has many people per frame. The app FPS differs from Table 7 (for example 46.5 vs 64.5 ± 1.4 FPS for nano + ByteTrack). The app runs were made in another Colab session, and the repeated speed runs showed that the speed of the same configuration can differ by up to about 30% between sessions (Section 4.4); within one session, two app runs of the same configuration gave 7.5 and 7.9 FPS. Only the large differences should be read from Table 10.

**Visitor counting test.** Because the raw ID count is not a headcount, three counting methods (Section 3.6) were compared with the true counts from the ground truth on all six final configurations. The lines chosen from the ground truth were a vertical line at 75% of the image width for MOT17-09 (20 crossings: 16 in, 4 out) and a horizontal line at half the image height for MOT17-11 (38 crossings: 27 in, 11 out).

**Table 10b.** Counting results per test video: count / true count (error) (`results/counting_results.csv`)

| Detector | Tracker | MOT17-09 raw | MOT17-09 filtered | MOT17-09 line | MOT17-11 raw | MOT17-11 filtered | MOT17-11 line | Mean error raw | Mean error filtered | Mean error line |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Nano | DeepSORT | 31/26 (19%) | 27/25 (8%) | 16/20 (20%) | 51/75 (32%) | 38/66 (42%) | 23/38 (40%) | 25.6% | **25.2%** | 29.8% |
| Nano | ByteTrack | 40/26 (54%) | 33/25 (32%) | 12/20 (40%) | 78/75 (4%) | 48/66 (27%) | 20/38 (47%) | **28.9%** | 29.6% | 43.7% |
| Nano | Full ByteTrack | 46/26 (77%) | 39/25 (56%) | 12/20 (40%) | 75/75 (0%) | 51/66 (23%) | 26/38 (32%) | 38.5% | 39.4% | **35.8%** |
| Small | DeepSORT | 42/26 (62%) | 29/25 (16%) | 16/20 (20%) | 70/75 (7%) | 40/66 (39%) | 36/38 (5%) | 34.1% | 27.7% | **12.7%** |
| Small | ByteTrack | 57/26 (119%) | 35/25 (40%) | 17/20 (15%) | 123/75 (64%) | 55/66 (17%) | 34/38 (10%) | 91.6% | 28.4% | **12.8%** |
| Small | Full ByteTrack | 60/26 (131%) | 46/25 (84%) | 17/20 (15%) | 118/75 (57%) | 63/66 (4%) | 36/38 (5%) | 94.1% | 44.2% | **10.2%** |

True counts: 26 and 75 people (raw), 25 and 66 people seen for at least 15 frames (filtered), 20 and 38 line crossings. Mean error = average of the two per-video errors.

**Which method counts best?** Averaged over all configurations and both videos, the line-crossing count has the smallest error (24.1%), followed by the filtered count (32.4%) and the raw count (52.1%). The result depends strongly on the detector. With the small detector, line crossing is clearly the best method (mean error 11.8%, against 33.4% filtered and 73.3% raw), and it is the best method for every small configuration. At the shop entrance, the only test video filmed with a fixed camera like a real surveillance camera, it misses only 3-4 of 20 crossings with small. With the nano detector, all three methods are poor (31-36% mean error) and line crossing is slightly the worst, because nano misses more people near the line.

**Why the raw count fails.** The raw count goes wrong in both directions. Broken tracks add IDs: small + ByteTrack reports 57 people for 26 at the shop entrance and 123 for 75 in the mall. Missed people remove them: nano + DeepSORT reports 51 for 75 in the mall. The filtered count removes most short, broken tracks and works well for ByteTrack, but with DeepSORT it falls well below the true count in the mall (38-40 for 66), because DeepSORT already discards short tracks (`n_init = 3`). Line crossing is robust to broken tracks, because a person is counted only when an ID moves across the line, and a track that breaks away from the line adds nothing. It undercounts in every configuration (by 2-18 crossings per video, and by only 2-4 with the small detector), most likely when a person is missed or their track breaks right at the line; this was not tested separately.

**Pooled totals hide errors.** Adding the two videos before comparing makes the filtered count look almost perfect for small + ByteTrack (90 vs 91 people, 1% error), but this is an over-count of 40% at the shop entrance cancelled by an under-count of 17% in the mall. Counting errors should therefore be reported per video or per camera, not as one total.

**Limits of this test.** MOT17-11 was filmed with a moving camera, so its line moves with the camera and its crossings are not real entries and exits; the comparison is still fair because the ground truth uses the same line, but MOT17-09 is the realistic case for a fixed mall camera. The test covers only two videos with 58 true crossings, and the line positions were chosen from the ground truth of the same videos, which a real system would have to do by hand. The app itself still shows the raw count; adding a line-crossing count to the app is future work.

## 4.7 Discussion and limitations

**Trade-offs.**

- *Detector size:* the larger detector gives clearly better accuracy for a small speed cost on a GPU (Section 4.2).
- *Fine-tuning:* a 10 times lower learning rate improved both detectors slightly (Section 4.1) and raised tracking MOTA by 1.1-1.5 points (Section 4.4), but did not remove the overfitting. In tracking, fine-tuning helps the small model (+6.2-6.6 MOTA over the pretrained detector) but not the nano model (level with the pretrained detector).
- *Tracker speed:* the appearance model of DeepSORT reduces speed from about 72-86 FPS (detector alone) to 8-13 FPS depending on the session (Sections 4.3 and 4.4). With the final weights it gives no consistent benefit in return: the same MOTA, fewer false positives, a slightly lower IDF1 and HOTA, and no consistent reduction in ID switches. ByteTrack (54-65 FPS) is the only tracker that reaches real time, so it is the better choice for a live system (Section 4.4).
- *Counting method:* the raw ID count of the app is off by 52% on average per video; a line-crossing count with the small detector is off by about 12% (Section 4.6).
- *Missed people vs false alarms:* full ByteTrack keeps partly hidden people in their tracks (7-9% fewer missed people, 38-48% fewer broken tracks) at the cost of 21-48% more false positives, with no speed cost (Section 4.4).
- *Stability of conclusions:* the ID switch ranking of DeepSORT and ByteTrack reversed when only the detector weights changed (issue 06 vs final, Table 9). Conclusions about small differences between trackers should therefore be tested with more than one set of weights and more test videos.

**Limitations.**

1. **Small dataset.** Only 7 labelled MOT17 sequences exist: 4 for training, 1 for validation and 2 for testing. Validation depends on one video and test results on two.
2. **Scene gap.** MOT17 contains streets, squares and only two shop or mall scenes; real shopping complexes have different camera heights, lighting and crowd density. The 40-second mall demo clip was used only qualitatively.
3. **Hidden people.** About 24% of ground-truth boxes are people who are mostly hidden. They were kept, which lowers Recall and MOTA for every configuration.
4. **Evaluation rules.** Distractors were not ignored in the main tables. Under the official MOT17 rule, MOTA is 1.6-5.1 points higher for the final configurations (mostly on MOT17-09) and the MOTA order of the three small configurations changes, while the HOTA and IDF1 orders do not (Table 8b).
5. **Hardware.** GPU speed was measured only on an NVIDIA T4 in Google Colab. Within one session the spread was small (1-5% of the mean over 5 runs), but between two sessions the speed of the same configuration changed by up to about 30%, so speed ratios are only approximate. CPU speed was measured on one Colab CPU with a single thread (Table 5b); edge devices such as a Jetson or a Raspberry Pi were not tested.
6. **Tracker settings.** The main comparison gave both trackers only detections with confidence of at least 0.40. This threshold was checked on one validation video with three values (Table 9b). ByteTrack's matching of low-confidence detections was tested separately (full ByteTrack, Section 4.4), but the trackers' other settings were not tuned, and DeepSORT used the default appearance model without retraining on people from shopping scenes.
7. **Person count.** The unique ID count shown by the app is not a reliable visitor count (52% mean error per video, Section 4.6). A line-crossing count is much better with the small detector, but it was tested on only two videos, one of them with a moving camera, and it is not yet part of the app.

**Future work.** More varied training scenes (e.g. MOT20 or self-recorded mall footage with labels), since a gentler fine-tuning alone did not stop the overfitting; an appearance model retrained on people for DeepSORT; tuning of the tracker settings on more than one validation video; speed tests on edge devices such as a Jetson; a line-crossing counter in the app, tested on fixed-camera mall footage with manual counts.
