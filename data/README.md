# Dataset

The dataset is **not** stored in this repository because it is too large for GitHub. Keep it in the group's shared Google Drive folder.

## Source

- **MOT17** - MOTChallenge benchmark: https://motchallenge.net/data/MOT17/
- Contents: pedestrian video sequences with per-frame bounding boxes and identity labels.

## Preparation Steps

1. Download MOT17 from the link above and upload it to the shared Google Drive folder.
2. Convert the ground-truth annotations to YOLO format (one `.txt` label file per frame, class `0 = person`).
3. Split the data **by sequence** into train / validation / test. Never put frames from the same sequence in different splits.
4. Record the final split (which sequence goes where) in the table below.

## Split

| Split | Sequences |
|---|---|
| Train | TBD |
| Validation | TBD |
| Test | TBD |

## Real-World Demo Clip

A short stock video of people walking in a shopping mall is used only for the Gradio demo and qualitative discussion. It is not used for training or quantitative evaluation.

- **File:** `DRIVE_ROOT/videos/demo_mall.mp4` (stored in Drive, not in this repository)
- **Source:** "Busy Shopping Mall in Canada with Shoppers" on Pexels: https://www.pexels.com/video/busy-shopping-mall-in-canada-with-shoppers-30243435/
- **Creator:** German Korb
- **License:** Pexels License (free to use, no attribution required)
- **Downloaded:** 18 December 2026
- **Duration:** 40 seconds
- **Resolution:** 1920 x 1080 at 30 fps (H.264 MP4)
- **Camera:** fixed, high angle, looking down on a mall walkway
