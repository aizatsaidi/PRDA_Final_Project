# 4. Experimental Results and Discussion

> **Draft status (22 Dec 2026).** Sections 4.1-4.3 use final results from issues 05, 06 and 08. Sections 4.4 and 4.5 were added on 23 Dec 2026 from issue 09 (Ali); Section 4.6 from issue 12 (Izzuan) and the Gradio limitation in Section 4.7 on 23 Dec 2026. Sections 4.1 and 4.2 were updated on 26 Dec 2026 with the final weights of issue 17. **Sections 4.3-4.7 still use the issue 06 weights and will be updated after issue 18 (and 19, 20).** Every number here comes from a file in `results/`; keep it that way. Figure and table numbers will be fixed in the final formatting (issue 15).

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

**Choice of detector.** Both detectors run well above the 25-30 FPS of a normal camera on a T4 GPU, so for a shopping-complex system with a GPU, **YOLO11 small is the better choice**: it is clearly more accurate at a small speed cost. Nano would only be preferred on weaker hardware (CPU or edge devices), where network time dominates; this was not measured.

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

Both fine-tuned detectors were combined with both trackers (four configurations) and scored on the two test videos together (101 people, 1,425 frames). All settings were identical (Table 2b). Each configuration was run once.

**Table 7.** Tracking results on the test split, MOT17-09 + MOT17-11 (`results/tracking_results.csv`)

| Detector | Tracker | MOTA | IDF1 | ID switches | FP | FN | Recall | MT | ML | FPS |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Nano | DeepSORT | 51.4 | 49.8 | **55** | **1,130** | 5,988 | 59.4 | 21 | 41 | 12.7 |
| Nano | ByteTrack | 50.9 | 58.9 | 67 | 1,201 | 5,985 | 59.5 | 22 | 41 | **59.2** |
| Small | DeepSORT | **59.1** | 56.8 | 71 | 1,259 | 4,701 | **68.2** | **35** | 34 | 11.3 |
| Small | ByteTrack | 58.3 | **62.9** | 93 | 1,372 | 4,692 | **68.2** | 34 | **32** | 55.8 |

MT = people tracked for at least 80% of their path, ML = people tracked for less than 20%. MOTA, IDF1, Recall in %.

**Table 8.** Per test video (`results/tracking_results_per_sequence.csv`)

| Detector | Tracker | MOT17-09 MOTA | MOT17-09 IDF1 | MOT17-09 ID sw. | MOT17-11 MOTA | MOT17-11 IDF1 | MOT17-11 ID sw. |
|---|---|---:|---:|---:|---:|---:|---:|
| Nano | DeepSORT | 46.8 | 49.2 | 33 | 54.0 | 50.1 | 22 |
| Nano | ByteTrack | 46.6 | 56.9 | 34 | 53.3 | 60.1 | 33 |
| Small | DeepSORT | 60.6 | 49.1 | 46 | 58.3 | 61.5 | 25 |
| Small | ByteTrack | 59.2 | 57.4 | 51 | 57.8 | 66.2 | 42 |

**Figure Z.** Tracking results of all configurations (`report/figures/tracking_results.png`, drawn from `results/tracking_results.csv`): (a) MOTA, (b) IDF1, (c) ID switches, (d) speed. The pretrained detectors are the reference rows of Table 9.

**Does the better detector improve tracking?** Yes, and more than the detection results suggest. Small beats nano by 7.7 points MOTA with DeepSORT and 7.4 with ByteTrack, and Recall rises from 59.4% to 68.2%. The number of missed people (FN) falls by about 21.5% with both trackers (5,988 to 4,701 and 5,985 to 4,692), and 14 more people are tracked for most of their path (MT 21 to 35 with DeepSORT). The gain is not free: small has more ID switches (55 to 71 with DeepSORT, 67 to 93 with ByteTrack). A likely reason is that it finds more people, including more people in crowded and partly hidden situations, so there are more chances to lose an ID; this was not tested separately.

**Does the appearance model of DeepSORT reduce ID switches?** Yes, consistently, but not by a large amount. DeepSORT has fewer ID switches than ByteTrack with both detectors (55 vs 67 with nano, 18% fewer; 71 vs 93 with small, 24% fewer), and also on each of the four video and detector combinations in Table 8. On MOT17-09 the differences are only 1 and 5 switches, so they are small; on MOT17-11 they are larger (22 vs 33 and 25 vs 42). For comparison, the pretrained baseline had 36 switches on MOT17-09 (Table 6). The fine-tuned nano detector gives 33-34 there, and the small detector 46-51, because it tracks more people.

**Which tracker is better in total?** The trackers are almost equal in MOTA (0.5 points apart with nano and 0.8 with small), and their FP and FN are nearly identical (for example FN 4,701 vs 4,692 with small). This is expected: both trackers receive the same detections, and MOTA is dominated by missed people and false detections, not by ID switches. IDF1 gives the opposite picture to ID switches: ByteTrack is higher with both fine-tuned detectors (58.9 vs 49.8 with nano, 62.9 vs 56.8 with small), and on both test videos. Fewer ID switches therefore did not lead to better identity consistency for DeepSORT. The reason was not tested. One possible cause is that DeepSORT needs three matches before it confirms a track (`n_init = 3`), so people who are only visible for a few frames get no ID at all and count against IDF1. Another is that appearance matching sometimes joins the wrong people in crowds. The comparison with the pretrained detectors in Table 9 shows that the IDF1 ranking is not stable: with the pretrained detectors DeepSORT is equal or better (59.1 vs 54.1 with nano, 58.2 vs 57.6 with small). The data therefore support "ByteTrack has higher IDF1 with the fine-tuned detectors", but not "ByteTrack has higher IDF1" in general. Published comparisons also disagree (Section 2.3). Du et al. [Du2023] found the same pattern as this study on the MOT17 test set: fewer ID switches for DeepSORT (1,821 vs 2,310) but a higher IDF1 for ByteTrack (77.2% vs 74.5%). The ByteTrack paper [Zhang2022] instead found fewer ID switches for ByteTrack on MOT17 validation data (159 vs 239). Both used a much larger detector than this study, which supports testing the trackers in the intended setting.

**How much faster is ByteTrack?** It runs 4.7 to 4.9 times faster: 59.2 and 55.8 FPS (nano, small) compared with 12.7 and 11.3 FPS for DeepSORT. Only ByteTrack reaches real time (at least 25 FPS) on the T4 GPU; DeepSORT is below real time with both detectors. The detector size changes the speed of the whole pipeline very little (59.2 vs 55.8 FPS, and 12.7 vs 11.3 FPS), which agrees with Section 4.2. The speed is for detection and tracking only, without drawing or saving the video.

**Table 9.** Fine-tuned detectors compared with the pretrained COCO detectors (same tracker settings and scoring; `results/tracking_results.csv`)

| Detector | Tracker | MOTA | IDF1 | ID switches | FP | FN | Recall | MT |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Nano, pretrained | DeepSORT | 52.9 | 59.1 | 50 | 952 | 5,949 | 59.7 | 21 |
| Nano, fine-tuned | DeepSORT | 51.4 | 49.8 | 55 | 1,130 | 5,988 | 59.4 | 21 |
| Nano, pretrained | ByteTrack | 52.3 | 54.1 | 72 | 1,036 | 5,939 | 59.8 | 23 |
| Nano, fine-tuned | ByteTrack | 50.9 | 58.9 | 67 | 1,201 | 5,985 | 59.5 | 22 |
| Small, pretrained | DeepSORT | 54.0 | 58.2 | 48 | 1,349 | 5,391 | 63.5 | 26 |
| Small, fine-tuned | DeepSORT | **59.1** | 56.8 | 71 | 1,259 | 4,701 | **68.2** | **35** |
| Small, pretrained | ByteTrack | 53.2 | 57.6 | 69 | 1,461 | 5,378 | 63.6 | 25 |
| Small, fine-tuned | ByteTrack | 58.3 | **62.9** | 93 | 1,372 | 4,692 | **68.2** | 34 |

The pretrained nano + DeepSORT row reproduces the baseline of Table 6 exactly when the two test videos are added together (50 ID switches, 952 FP, 5,949 FN), so both evaluation notebooks give the same scores.

**Does fine-tuning help?** Only for the small model. Fine-tuned small gains 5.1 points MOTA (59.1 vs 54.0 with DeepSORT, 58.3 vs 53.2 with ByteTrack), 4.6-4.7 points Recall, and 9 more people tracked for most of their path (MT 35 vs 26 with DeepSORT). Fine-tuned nano is not better than the pretrained nano: MOTA is 1.4-1.5 points lower, FP is higher (1,130 vs 952 with DeepSORT) and Recall is the same. This agrees with Section 4.1, where both models reached their best validation score in the first epoch and then overfitted. Fine-tuning also gave more ID switches in three of the four comparisons, and IDF1 changed in both directions (for example nano + DeepSORT 49.8 fine-tuned vs 59.1 pretrained, but nano + ByteTrack 58.9 vs 54.1).

**Best configuration.** For a live system, **small + ByteTrack** is the best compromise. It has the highest IDF1 of all eight configurations (62.9), a MOTA only 0.8 points below the best (58.3 vs 59.1), and it runs at 55.8 FPS. Small + DeepSORT is the alternative if the fewest ID switches matter more than speed, but it runs at only 11.3 FPS and still has 71 switches.

**How reliable are these differences?** Every configuration was run once, on two test videos with 101 people. The IDF1 of the same tracker changes by 5-10 points when only the detector weights change (see Table 9), so IDF1 differences of a few points between two configurations should not be read as proof. The larger effects are clear and consistent across both videos: the detector size (about 7 points MOTA), the speed difference between the trackers (about 4.8 times) and the lower number of ID switches of DeepSORT.

## 4.5 Error analysis

The failure images were produced by `notebooks/09_tracking_evaluation.ipynb` for the best fine-tuned detector (small) with both trackers. Green boxes are the ground truth ("GT" and the person number), orange boxes are the tracker output with its ID, and the thick green box marks the person involved in the error. The left image of each pair is the frame before the error. All examples come from the shop entrance video (MOT17-09); no automatic examples were produced for MOT17-11.

**ID switches (Figures E1 to E4).** In all four cases the ID changes when two or more people overlap in the image.

- **Figure E1** (`results/failure_examples/small_bytetrack_id_switch_frame36.png`, ByteTrack, frame 36) and **Figure E2** (`results/failure_examples/small_deepsort_id_switch_frame43.png`, DeepSORT, frame 43). A woman and a small child stand very close together in front of a shop. In E1 the woman (GT 22) has ID 3 in frame 35 and suddenly receives a new ID (13) in frame 36, while the child keeps ID 5 and the two boxes overlap. In E2 the box around the child stretches over part of the woman, so the child's identity and the woman's identity are mixed up. With a small child next to an adult, the two boxes overlap strongly, so box overlap (IoU) and the image crops used for appearance both contain parts of both people and are unreliable.
- **Figure E3** (`results/failure_examples/small_deepsort_id_switch_frame130.png`, DeepSORT, frame 130). Two people walk side by side (IDs 2 and 6) and a third person walks between and behind them. In frame 129 this third person (GT 23) is not tracked; one frame later DeepSORT starts a new track with ID 32 on this person, which the metric counts as an ID switch. The person is mostly hidden by the other two, so the detector produces a box only now and then. The track is then lost and restarted. The lost-track memory of 30 frames did not prevent the new ID; a likely reason is that the person was hidden for too long or looked too different when partly visible, but this was not tested.
- **Figure E4** (`results/failure_examples/small_bytetrack_id_switch_frame135.png`, ByteTrack, frame 135). The same group of people in a different moment. Three hidden people (GT 21, 22 and 23) are squeezed into a small area behind the woman's bag and next to the man. Their ground-truth boxes lie almost on top of each other, and the one tracker box (ID 4) is matched to a different person in frame 135 than in frame 134. Since ByteTrack uses only the overlap of boxes, it cannot tell people apart when their boxes overlap this strongly.

**Missed people (Figures E5 and E6).** The images originally searched for "small" people, but the clearest misses are people who are **hidden** behind another person, not people who are far away.

- **Figure E5** (`results/failure_examples/small_bytetrack_missed_small_frame39.png`, ByteTrack, frame 39). A person (GT 15, thick green box) walks directly behind the man in the blue shirt. Only a small part of the body is visible and the detector gives one box for the man only, so the person behind is missed. The tracker cannot recover a person that the detector never sees.
- **Figure E6** (`results/failure_examples/small_deepsort_missed_small_frame31.png`, DeepSORT, frame 31). The same hidden person (GT 15) is missed again. In the same frame there is a second error of another kind: a duplicate box (ID 13) on the woman overlaps her correct box (ID 2) and does not match any ground-truth person, so it counts as a false positive.

**What the examples show.**

1. The main cause of errors is **occlusion by other people**, especially when two or three people walk close together or a small person stands next to an adult. This matches the high number of missed people (FN) in Table 7 and the high share of heavily hidden ground-truth boxes (about 24%, Section 4.7).
2. **Both trackers fail in this situation**, but in different ways: ByteTrack, which uses only box overlap, hands an ID from one person to another when boxes overlap. DeepSORT loses a hidden person and starts a new track after they reappear. Neither the appearance model nor the 30-frame memory fixed these cases.
3. A tracker can only follow people that the detector finds. Most missed people are a detector problem, so a better detector (Section 4.4) helps more than a different tracker.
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

**Speed in the app.** ByteTrack ran at 40-47 FPS and DeepSORT at 4-13 FPS, so the ranking of Section 4.4 is the same. DeepSORT was slowest on the crowded high-resolution demo clip (4.1 FPS with small), because it computes an appearance feature for every detected person, and this clip has many people per frame. The app FPS is lower than in Table 7 (for example 46.5 vs 59.2 FPS for nano + ByteTrack); the runs were made in a different Colab session and timing varies between sessions (Section 4.7, limitation 5), and repeated runs of the same configuration gave 7.5 and 7.9 FPS. Only the large differences should be read from Table 10.

## 4.7 Discussion and limitations

**Trade-offs found so far.**

- *Detector size:* the larger detector gives clearly better accuracy for a small speed cost on a GPU (Section 4.2).
- *Fine-tuning:* fine-tuning on four MOT17 scenes did not improve the validation score after the first epoch (Section 4.1); a more careful fine-tuning set-up is needed to benefit from it. In tracking, fine-tuning improved MOTA by 5 points for the small model but not for the nano model (Section 4.4).
- *Tracker speed:* the appearance model of DeepSORT reduces speed from about 86 FPS (detector alone) to 11-13 FPS (Sections 4.3 and 4.4). It pays off only partly: DeepSORT has 18-24% fewer ID switches than ByteTrack with the fine-tuned detectors, but the same MOTA, a lower IDF1 with those detectors, and 4.7-4.9 times lower speed. ByteTrack (56-59 FPS) is the only tracker that reaches real time, so it is the better choice for a live system (Section 4.4).

**Limitations.**

1. **Small dataset.** Only 7 labelled MOT17 sequences exist: 4 for training, 1 for validation and 2 for testing. Validation depends on one video and test results on two.
2. **Scene gap.** MOT17 contains streets, squares and only two shop or mall scenes; real shopping complexes have different camera heights, lighting and crowd density. The 40-second mall demo clip was used only qualitatively.
3. **Hidden people.** About 24% of ground-truth boxes are people who are mostly hidden. They were kept, which lowers Recall and MOTA for every configuration.
4. **Evaluation rules.** Distractor classes were not ignored as in the official MOTChallenge evaluation, so scores may be slightly lower than benchmark numbers.
5. **Hardware.** Speed was measured only on an NVIDIA T4 GPU in Google Colab, where timing varies between runs; results on CPUs or edge devices may differ, especially for the nano vs small comparison.
6. **Tracker settings.** Both trackers used detections with confidence ≥ 0.40, so ByteTrack's matching of low-confidence detections was not used.
7. **Person count.** The unique ID count of the app overestimates the real number of people (38-76 IDs for 26 people on MOT17-09, Section 4.6), because broken tracks get new IDs. It cannot be used as a visitor count without correction.

**Future work.** Lower learning rate or a frozen backbone for fine-tuning; more varied training scenes (e.g. MOT20 or self-recorded mall footage with labels); speed tests on CPU and edge devices; ByteTrack with its full low-confidence matching; and calibration of person counts against manually counted mall footage.
