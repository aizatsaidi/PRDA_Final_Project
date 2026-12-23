# 11 [Gradio] Build the Gradio app

- **GitHub issue:** #11
- **Suggested owner:** Izzuan
- **Depends on:** 07
- **Status:** Done

## Description

Connect the tracking pipeline to the Gradio interface in `app.py`.

## Tasks

- [x] Use `src/tracking.py` (do not duplicate the tracking code)
- [x] Inputs: video upload, detector dropdown (YOLO nano / YOLO small), tracker dropdown (DeepSORT / ByteTrack), confidence slider
- [x] Outputs: annotated video with boxes and IDs, unique pedestrian count, average FPS, and a small summary table
- [x] Weights path configurable at the top of `app.py` so it works both in Colab and locally
- [x] Add run instructions to `README.md`

## Outputs

- `app.py`
- README.md (Running the App section)

## Completion notes

Rebuilt app.py around src/tracking.py (run_tracking). Inputs: video, detector (YOLO nano / small), tracker (DeepSORT / ByteTrack), confidence slider (default 0.40). Outputs: annotated video, unique pedestrian count, average FPS and a summary table. Weights folder is set at the top of app.py (Drive in Colab, local weights/ folder otherwise). The result video is re-encoded to H.264 with ffmpeg so it plays in the browser. Tested in Colab (T4) on demo_mall.mp4: nano+DeepSORT 7.5 FPS, nano+ByteTrack 39.4 FPS, small+ByteTrack 36.4 FPS. Small+DeepSORT is still to be tested in issue 12. Unique ID counts are higher than the real headcount because of track fragmentation in the crowded scene.
