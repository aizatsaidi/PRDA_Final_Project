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
