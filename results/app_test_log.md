# Gradio App Test Log (issue 12)

Tested on 23 Dec 2026 in Google Colab (T4 GPU) with `app.py`. Confidence threshold 0.40 for every run. Weights: `yolo_nano_best.pt` and `yolo_small_best.pt` from the shared Drive folder.

## 1. Error handling

| Case | How it was tested | Message shown | Result |
|---|---|---|---|
| No file uploaded | Submit with an empty video box | Please upload a video first. | Worked |
| Wrong file type | A `.txt` file | Unsupported file type '.txt'. Please upload an MP4, AVI, MOV, MKV or WEBM video. | Worked |
| Corrupted video | A `.mp4` file filled with random text | The video could not be read. The file may be corrupted. Please try another video. | Worked |
| Missing weights file | Weights folder set to a path that does not exist | Weights file not found: /nonexistent/yolo_nano_best.pt. Copy the .pt file into the weights folder (see README). | Worked |

## 2. All configurations on two inputs

Inputs:

- `demo_mall.mp4`: stock shopping mall clip (Pexels), 40 s, 1920 x 1080, 1,210 frames.
- `mot17_09_test.mp4`: MOT17-09-FRCNN (test split) frames joined into a 30 fps video, 525 frames. MOT17-09 has 26 labelled people.

| Input | Detector | Tracker | Worked | Unique IDs | Avg FPS |
|---|---|---|---|---|---|
| demo_mall.mp4 (stock clip) | YOLO nano | DeepSORT | Yes | 192 | 7.9 |
| demo_mall.mp4 (stock clip) | YOLO nano | ByteTrack | Yes | 296 | 44.0 |
| demo_mall.mp4 (stock clip) | YOLO small | DeepSORT | Yes | 252 | 4.1 |
| demo_mall.mp4 (stock clip) | YOLO small | ByteTrack | Yes | 404 | 40.2 |
| mot17_09_test.mp4 (MOT17-09) | YOLO nano | DeepSORT | Yes | 38 | 12.8 |
| mot17_09_test.mp4 (MOT17-09) | YOLO nano | ByteTrack | Yes | 53 | 46.5 |
| mot17_09_test.mp4 (MOT17-09) | YOLO small | DeepSORT | Yes | 47 | 11.8 |
| mot17_09_test.mp4 (MOT17-09) | YOLO small | ByteTrack | Yes | 76 | 43.7 |

## 3. Observations

- All 8 runs finished without errors, and the app showed the annotated video, the unique count, the average FPS and the summary table each time.
- ByteTrack was much faster than DeepSORT on both inputs (about 40 to 47 FPS against 4 to 13 FPS).
- YOLO small was slower than YOLO nano with both trackers. The gap was small with ByteTrack and larger with DeepSORT on the crowded demo clip (4.1 FPS against 7.9 FPS).
- The unique ID count is higher than the real number of people in every run. MOT17-09 has 26 labelled people but the app reported 38 to 76 IDs, so the same person often receives a new ID after being lost. The count is a measure of how much the tracks break up, not a headcount.
- On both inputs the ByteTrack runs gave more IDs than the DeepSORT runs, and YOLO small gave more IDs than YOLO nano.
- FPS changes a little between runs of the same configuration (nano + DeepSORT on the demo clip gave 7.5 and 7.9), so small differences should not be over-interpreted.
- Annotated videos are re-encoded to H.264 and play in the browser.

## 4. Upgraded app (issue 22)

Tested on 27 Dec 2026 in Google Colab (T4 GPU) with the upgraded `app.py`. Confidence threshold 0.40 for every run. Weights: `yolo_nano_final.pt` and `yolo_small_final.pt` (issue 17). The raw results are in `results/app_test_v2.csv`.

| Input | Detector | Tracker | Counting line | Crossed (in / out) | Tracked 15+ frames | Raw IDs | Peak / avg in view | Avg FPS |
|---|---|---|---|---|---|---|---|---|
| demo_mall.mp4 | small | ByteTrack | horizontal, 50% | 3 (1 / 2) | 256 | 382 | 48 / 30.1 | 28.3 |
| demo_mall.mp4 | small | Full ByteTrack | horizontal, 50% | 3 (1 / 2) | 275 | 327 | 55 / 38.2 | 38.0 |
| demo_mall.mp4 | small | DeepSORT | horizontal, 50% | 3 (1 / 2) | 191 | 260 | 47 / 29.8 | 3.9 |
| demo_mall.mp4 | nano | ByteTrack | horizontal, 50% | 0 | 205 | 319 | 34 / 19.2 | 40.4 |
| demo_mall.mp4 | nano | Full ByteTrack | horizontal, 50% | 0 | 240 | 294 | 41 / 25.6 | 37.9 |
| demo_mall.mp4 | nano | DeepSORT | horizontal, 50% | 0 | 157 | 216 | 33 / 19.0 | 6.4 |
| mot17_09_test.mp4 | small | ByteTrack | vertical, 75% | 17 (13 / 4) | 32 | 55 | 12 / 8.0 | 49.2 |
| mot17_09_test.mp4 | small | Full ByteTrack | vertical, 75% | 17 (13 / 4) | 38 | 56 | 13 / 8.5 | 48.2 |
| mot17_09_test.mp4 | small | DeepSORT | vertical, 75% | 17 (12 / 5) | 29 | 44 | 12 / 7.9 | 12.7 |
| demo_mall.mp4 (screenshot run) | small | ByteTrack | horizontal, 80% | 44 (25 / 19) | 256 | 382 | 48 / - | 32.5 |

Observations:

- All runs finished without errors. The app showed the tracked video with the counting line and running In / Out counter, the counts, the crowd chart and the summary table each time.
- On MOT17-09 the small + ByteTrack line count (17, 13 in / 4 out) is the same as in the counting test of issue 19, so the app and the counting code agree. The true number of crossings is 20.
- The line position matters a lot. On the demo clip a horizontal line at 50% height sits on the balcony edge where almost nobody crosses (3 crossings), while a line at 80% height across the lower walkway gives 44 crossings. Users should place the line across a walkway, as the app description says.
- The nano detector found no crossings at the 50% line and fewer people in view than small (peak 34 against 48), which agrees with its lower recall in Section 4.2.
- Full ByteTrack gave fewer raw IDs (327 against 382 with small) and a higher number of people in view, because it keeps partly hidden people. It was also faster here than ByteTrack in this session; FPS varies between Colab sessions, so this should not be read as a fixed difference.
- DeepSORT is still much slower (3.9 to 12.7 FPS) than the ByteTrack options (28 to 49 FPS).
- The screenshot of the screenshot run is saved as `report/figures/gradio_app.png`.

## 5. Heatmap and CSV export (issue 25)

Tested on 29 Dec 2026 in Google Colab without a GPU (CPU only). Demo clip, YOLO11 small + ByteTrack, confidence 0.40, horizontal line at 80%: 44 crossings (25 in, 19 out), 256 tracked people, 382 raw IDs, peak / average in view 48 / 30.1, 3.1 FPS. The counts are identical to the GPU run in Section 4. The walking heatmap, the crowd chart and both CSV files (`line_crossings.csv`, `people_in_view_per_second.csv`) were shown. The screenshot of this run is `report/figures/gradio_app.png`.
