# 07 [Tracking] DeepSORT and ByteTrack pipeline

- **GitHub issue:** #8
- **Suggested owner:** Ali
- **Depends on:** 05
- **Parallel:** Can run together with 06, no need to wait. Develop with pretrained weights first, then switch to the fine-tuned weights from 06 when they are ready.
- **Status:** Not started

## Description

Build a reusable tracking module that runs either DeepSORT or ByteTrack on top of the same YOLO detector, and exports results in MOTChallenge format so they can be scored.

## Tasks

- [ ] Create `src/tracking.py` with one function that takes a video or image sequence, a weights path and a tracker name (`deepsort` or `bytetrack`) and returns the tracks, the unique person count and the average FPS
- [ ] Use `deep_sort_realtime` for DeepSORT and Ultralytics' built-in ByteTrack for ByteTrack, with the same detection confidence threshold for both
- [ ] Write MOT-format result files (`frame,id,x,y,w,h,conf,-1,-1,-1`) to `DRIVE_ROOT/tracking_outputs/<config_name>/`
- [ ] Create `notebooks/07_tracking_pipeline.ipynb` that demonstrates both trackers on one test sequence

## Outputs

- `src/tracking.py`
- `notebooks/07_tracking_pipeline.ipynb`

## Completion notes

_To be filled in when the issue is done._
