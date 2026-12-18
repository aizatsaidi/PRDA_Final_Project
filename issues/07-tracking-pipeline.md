# 07 [Tracking] DeepSORT and ByteTrack pipeline

- **GitHub issue:** #8
- **Suggested owner:** Ali
- **Depends on:** 05
- **Parallel:** Can run together with 06, no need to wait. Develop with pretrained weights first, then switch to the fine-tuned weights from 06 when they are ready.
- **Status:** Done

## Description

Build a reusable tracking module that runs either DeepSORT or ByteTrack on top of the same YOLO detector, and exports results in MOTChallenge format so they can be scored.

## Tasks

- [x] Create `src/tracking.py` with one function that takes a video or image sequence, a weights path and a tracker name (`deepsort` or `bytetrack`) and returns the tracks, the unique person count and the average FPS
- [x] Use `deep_sort_realtime` for DeepSORT and Ultralytics' built-in ByteTrack for ByteTrack, with the same detection confidence threshold for both
- [x] Write MOT-format result files (`frame,id,x,y,w,h,conf,-1,-1,-1`) to `DRIVE_ROOT/tracking_outputs/<config_name>/`
- [x] Create `notebooks/07_tracking_pipeline.ipynb` that demonstrates both trackers on one test sequence

## Outputs

- `src/tracking.py`
- `notebooks/07_tracking_pipeline.ipynb`

## Completion notes

- Created `src/tracking.py` with `run_tracking(source, weights, tracker, ...)`. `source` is a video file or an image-sequence folder (a MOT17 sequence works directly). It returns `tracks`, `unique_count`, `avg_fps`, `n_frames`, the MOT file path and the annotated video path. Optional `out_dir`, `video_path`, `max_frames` and a `progress` callback (useful for the Gradio app in issue 11). It raises clear errors for a missing input, an unreadable video or an unknown tracker name.
- Shared settings are constants at the top of the file (conf 0.40, image size 640, lost-track memory 30 frames, seed 42), so both trackers always run with identical values. DeepSORT: `deep_sort_realtime` (max_age 30, n_init 3, max_cosine 0.2, MobileNet embedder), as in issue 05. ByteTrack: Ultralytics built-in, using a config written at run time with `track_buffer` 30 and `track_high_thresh` / `new_track_thresh` equal to the shared confidence.
- FPS counts detection + tracking only (drawing and video writing are not timed), the same way as issue 05.
- MOT-format result files are written to `DRIVE_ROOT/tracking_outputs/<config_name>/<sequence>.txt`; the notebook names the folder `<weights>_<tracker>` (e.g. `yolo11n_deepsort`).
- Created `notebooks/07_tracking_pipeline.ipynb`. Video mode (default, `demo_mall.mp4`) works now; set `MODE = "mot17"` after issue 03 to create the files that issue 09 scores. To use fine-tuned weights, change `WEIGHTS` once issue 06 is done.
- Tested on CPU with a short test clip (video file and image folder): both trackers produced valid MOT files and the error cases raised the expected messages. Not yet run on a Colab T4 or on MOT17 data.
- Fix included: newer PyTorch refuses to load the MobileNet weights bundled with `deep_sort_realtime` (old file format, `weights_only=True` error). `run_tracking` allows the load only while DeepSORT is being created.
- Things to remember for the report (issue 09 / 14):
  - DeepSORT only outputs a track after `n_init = 3` detections, so its first output is on frame 3; ByteTrack outputs from frame 1. This can lower DeepSORT's recall and MOTA slightly on short sequences.
  - Both trackers get detections at the same 0.40 threshold, so ByteTrack never sees low-confidence boxes. ByteTrack's second matching step for low-confidence boxes is therefore not used. This is the price of a controlled comparison and should be stated as a limitation.
  - In the quick test ByteTrack ran about twice as fast as DeepSORT (CPU, 30 frames), as expected because it has no appearance embedder. Measure this properly on the T4 in issue 09.
  - Annotated videos use the `mp4v` codec, which some browsers cannot play. If the Gradio app (issue 11) cannot show them, re-encode to H.264 with ffmpeg.
