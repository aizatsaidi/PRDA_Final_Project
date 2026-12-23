# 12 [Gradio] Error handling and testing

- **GitHub issue:** #12
- **Suggested owner:** Izzuan
- **Depends on:** 10, 11
- **Status:** Done

## Description

Make the app robust for the live demo (the rubric checks 'error handling').

## Tasks

- [x] Show clear messages for: no file uploaded, wrong file type, corrupted video, missing weights file
- [x] Test on the demo clip and on one MOT17 test sequence with all 4 configurations
- [x] Record test results (input, configuration, worked or not, FPS) in `results/app_test_log.md`

## Outputs

- `app.py`
- `results/app_test_log.md`

## Completion notes

Added clear error messages in app.py for no file, wrong file type, corrupted video and missing weights (check_video plus a weights check), and a general message for unexpected failures. Tested in Colab (T4): all 4 error cases show the expected message, and all 4 configurations (nano/small x DeepSORT/ByteTrack) ran without errors on the demo clip and on MOT17-09 (test split, converted to a video). Results are in results/app_test_log.md. Unique ID counts are higher than the real headcount in every run because of track fragmentation (MOT17-09 has 26 people but 38 to 76 IDs were reported).
