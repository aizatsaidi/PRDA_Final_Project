# 11 [Gradio] Build the Gradio app

- **GitHub issue:** #11
- **Suggested owner:** Izzuan
- **Depends on:** 07
- **Status:** Not started

## Description

Connect the tracking pipeline to the Gradio interface in `app.py`.

## Tasks

- [ ] Use `src/tracking.py` (do not duplicate the tracking code)
- [ ] Inputs: video upload, detector dropdown (YOLO nano / YOLO small), tracker dropdown (DeepSORT / ByteTrack), confidence slider
- [ ] Outputs: annotated video with boxes and IDs, unique pedestrian count, average FPS, and a small summary table
- [ ] Weights path configurable at the top of `app.py` so it works both in Colab and locally
- [ ] Add run instructions to `README.md`

## Outputs

- `app.py`
- README.md (Running the App section)

## Completion notes

_To be filled in when the issue is done._
