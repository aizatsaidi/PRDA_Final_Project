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

_TODO: paste the results table for the MOT17 test-split sequence (MOTA, IDF1, ID switches, FP, FN, Precision, Recall, FPS)._

## Observations

Video mode (pipeline check):

- The full pipeline (YOLO detection, DeepSORT tracking, MOT-format export, annotated video) runs end to end without errors on a T4 GPU.
- 44 unique track IDs were produced in about 13 seconds of a crowded aisle. This is probably higher than the real number of people, which suggests ID switches and track fragmentation when people overlap or are partly hidden by trolleys. This cannot be confirmed without ground truth, so it must be measured on MOT17 (IDF1 and ID switches).
- Speed is about 10 FPS for detection plus DeepSORT. The appearance embedder runs once per detected person, so speed drops in crowded frames. This is a useful point for the DeepSORT vs ByteTrack comparison.
- The camera is at eye level, so people block each other often. A high CCTV-style angle should be easier to track.

_TODO (after issue 02/03): add observations from the MOT17 run._

## Notes

- Ground truth is filtered to pedestrians (class 1) that MOT17 marks as considered (flag 1). Distractor classes are not ignored as in the official MOTChallenge evaluation, so scores may be slightly lower than official benchmark numbers.
