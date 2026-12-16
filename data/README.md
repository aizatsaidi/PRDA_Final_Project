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

A short shopping-complex video (free stock footage or our own recording) is used only for the Gradio demo and qualitative discussion. It is not used for training or quantitative evaluation.

| Item | Value |
|---|---|
| File | `DRIVE_ROOT/videos/demo_mall.mp4` |
| Source | TBD (stock site link, creator and license, or "own recording") |
| Location / date | TBD (if own recording) |
| Duration | TBD |
| Resolution / fps | TBD |
