# 22 [Gradio] Visitor counting in the app

- **GitHub issue:** #22
- **Suggested owner:** Aizat
- **Depends on:** 12, 17, 18, 19
- **Status:** Done

## Description

The report shows that the app's raw ID count is not a reliable visitor count (52% mean error per video), while a line-crossing count with the small detector is off by about 12% (report Section 4.6). The app should show the more reliable count and use the final weights and trackers.

## Tasks

- [x] Use the final weights of issue 17 (`yolo_*_final.pt`, with the issue 06 weights as fallback)
- [x] Add full ByteTrack as a tracker option (issue 18)
- [x] Add a counting line (horizontal or vertical, position slider) and show people crossing it (in, out, total), drawn on the video with running counts
- [x] Show the filtered count (IDs seen for at least 15 frames) and the raw ID count, with a short note on which count to trust
- [x] Add a chart of people in view over time (crowd level), peak and average
- [x] Add the demo clip as an example video (if it exists in Drive)
- [x] Keep the error messages of issue 12
- [x] Test all trackers on the demo clip and MOT17-09 in Colab and add the runs to `results/app_test_log.md`
- [x] Save a new screenshot as `report/figures/gradio_app.png`

## Outputs

- `app.py`, `src/counting.py` (new `crossing_events()`), `README.md`
- `results/app_test_log.md` (new section)
- `report/figures/gradio_app.png`

## Completion notes

- 27 Dec 2026: `app.py` rebuilt with `gr.Blocks` (inputs on the left, results on the right). The counting uses the same functions as the counting test of issue 19; `crossing_events()` was added to `src/counting.py` and gives the same totals as `line_crossing()`. Tested here with a synthetic video and simulated tracks: the counts, the line overlay, the chart, the summary table and the error messages (no file, wrong type, missing weights) work. Not yet tested with real tracking in Colab.
- 27 Dec 2026: tested in Colab with the final weights on the demo clip (all six detector and tracker pairs) and MOT17-09 (small with the three trackers). All runs worked; results are in `results/app_test_log.md` Section 4 and `results/app_test_v2.csv`. The MOT17-09 line count matches issue 19. New screenshot saved as `report/figures/gradio_app.png` (demo clip, small + ByteTrack, horizontal line at 80%: 44 crossings, 25 in and 19 out).
