# 10 [Dataset] Get shopping complex demo clip (stock video or own recording)

- **GitHub issue:** #10
- **Suggested owner:** Izzuan
- **Depends on:** None
- **Parallel:** Can start anytime, no need to wait for other issues.
- **Status:** Not started

## Description

Get a short real-world video of people walking in a shopping complex. It is used only for the Gradio demo and qualitative discussion, **not** for training or quantitative evaluation.

Either option is fine:

- **Option A (easiest): free stock video.** Download one from a free stock site such as Pexels (https://www.pexels.com/search/videos/mall%20crowd/) or Pixabay. Only use sites whose license allows free use. Do **not** download videos from YouTube or social media.
- **Option B: own recording** in a shopping complex. Avoid close-up faces.

The clip Aizat used for testing (`DRIVE_ROOT/videos/sample_pedestrians.mp4`, eye-level camera) can be reused, but a clip filmed from a **high, fixed angle** (like a CCTV camera) gives a better demo because people block each other less.

## Tasks

- [ ] Choose or record a 30-60 second clip: several people walking, fixed camera, preferably a high CCTV-like angle
- [ ] Upload it to `DRIVE_ROOT/videos/demo_mall.mp4`
- [ ] Fill in the 'Real-World Demo Clip' section of `data/README.md`: source (stock site link + creator + license, **or** location and date if self-recorded), duration and resolution

## Outputs

- data/README.md (demo clip section)
- Drive: videos/demo_mall.mp4

## Completion notes

_To be filled in when the issue is done._
