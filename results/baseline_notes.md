# Baseline Results: Pretrained YOLO + DeepSORT (Issue 05)

Purpose: confirm the full detection + tracking pipeline works before training, and give a "before fine-tuning" reference point for the later comparisons.

## Settings

| Setting | Value |
|---|---|
| Detector | `yolo11n.pt` (pretrained on COCO, person class only) |
| Confidence threshold | 0.40 |
| Image size | 640 |
| Tracker | DeepSORT (`deep_sort_realtime`), MobileNet appearance embedder |
| max_age / n_init / max_cosine | 30 / 3 / 0.2 |
| GPU | NVIDIA Tesla T4 (Google Colab) |

## Results

### Video mode (pipeline check)

Run on 16 Dec 2026 with a free stock video of a busy shopping-mall aisle (eye-level camera, ~30 fps, 393 frames ≈ 13 s), stored as `DRIVE_ROOT/videos/sample_pedestrians.mp4`.

| Run | Source | Frames | Unique track IDs | FPS (detection + tracking) |
|---|---|---:|---:|---:|
| baseline_video_yolo11n_deepsort | sample_pedestrians | 393 | 44 | 10.3 |

Output video: `DRIVE_ROOT/videos/baseline_video_yolo11n_deepsort.mp4`

### MOT17 mode (scored against ground truth)

Run on 22 Dec 2026 on both test-split sequences (issue 03), Colab Tesla T4, same settings as above. Ground truth = MOT17 pedestrians (class 1, flag 1), IoU >= 0.5.

| Sequence | Scene | Frames | GT people | Track IDs | MOTA | IDF1 | ID switches | FP | FN | Precision | Recall | FPS (detection + DeepSORT) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| MOT17-09 | Shop entrance | 525 | 26 | 39 | 52.6% | 56.4% | 36 | 503 | 1,987 | 86.9% | 62.7% | 14.3 |
| MOT17-11 | Inside a shopping mall | 900 | 75 | 51 | 53.1% | 60.7% | 14 | 449 | 3,962 | 92.4% | 58.0% | 12.2 |

Raw table: `DRIVE_ROOT/tracking_outputs/baseline_results.csv`. Tracker output: `DRIVE_ROOT/tracking_outputs/baseline_mot17_yolo11n_deepsort/`.

## Observations

Video mode (pipeline check):

- The full pipeline (YOLO detection, DeepSORT tracking, MOT-format export, annotated video) runs end to end without errors on a T4 GPU.
- 44 unique track IDs were produced in about 13 seconds of a crowded aisle. This is probably higher than the real number of people, which suggests ID switches and track fragmentation when people overlap or are partly hidden by trolleys. This cannot be confirmed without ground truth, so it must be measured on MOT17 (IDF1 and ID switches).
- Speed is about 10 FPS for detection plus DeepSORT. The appearance embedder runs once per detected person, so speed drops in crowded frames. This is a useful point for the DeepSORT vs ByteTrack comparison.
- The camera is at eye level, so people block each other often. A high CCTV-style angle should be easier to track.

MOT17 mode (scored):

- The pretrained (not fine-tuned) nano detector + DeepSORT reaches about **53% MOTA** and **56-61% IDF1** on both test videos. This is the "before fine-tuning" reference point for issue 09.
- **Missed people (FN) are the biggest error** (1,987 and 3,962), far more than false detections (FP about 450-500). Recall is only 58-63% while Precision is 87-92%: the tracker rarely invents people, but it misses many, especially people who are mostly hidden (about 24% of MOT17 boxes, see issue 02).
- **Counting people is unreliable in both directions.** At the shop entrance (MOT17-09) the tracker created 39 IDs for 26 real people (over-count), because people who were briefly hidden got a new ID (36 ID switches). Inside the mall (MOT17-11) it created only 51 IDs for 75 real people (under-count), because many people were never detected at all. A shopping-complex footfall count built on this would need careful calibration.
- **Speed: DeepSORT is the bottleneck.** The detector alone runs at about 86 FPS on the T4 (issue 08), but detection + DeepSORT runs at only 12-14 FPS, because DeepSORT computes an appearance feature for every detected person. This is below a 25-30 FPS camera, so it is not real-time in this setup. Compare with ByteTrack (no appearance model) in issue 09.

## Notes

- Scores use `motmetrics` with the same rules as `src/evaluation.py` (issue 09), so they can be compared directly with the fine-tuned results.
- Ground truth is filtered to pedestrians (class 1) that MOT17 marks as considered (flag 1). Distractor classes are not ignored as in the official MOTChallenge evaluation, so scores may be slightly lower than official benchmark numbers.
