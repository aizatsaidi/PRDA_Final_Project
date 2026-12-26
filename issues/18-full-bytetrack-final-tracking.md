# 18 [Evaluation] Full ByteTrack and final tracking run

- **GitHub issue:** #18
- **Suggested owner:** Ali
- **Depends on:** 09, 17 (code can be written and tested before 17 is done)
- **Status:** Not started

## Description

In issue 09 both trackers only received detections with confidence of at least 0.40. ByteTrack's main idea, a second matching step that uses low-confidence boxes of partly hidden people, therefore had almost no boxes to work with (report Section 3.4, limitation 6). This issue adds a **full ByteTrack** configuration and re-runs the tracking evaluation with the final detector weights from issue 17.

Full ByteTrack keeps everything the same except one thing: the detector passes boxes down to confidence 0.1 to the tracker. ByteTrack still starts and first-matches tracks only with boxes of at least 0.40 (`track_high_thresh = new_track_thresh = 0.40`), and uses the boxes between 0.1 and 0.40 only in its second matching step.

## Tasks

- [ ] Add an option to `run_tracking()` in `src/tracking.py`, for example `bytetrack_full=False`. When it is `True` (ByteTrack only), call `model.track(..., conf=BT_LOW_THRESH)` while the ByteTrack config keeps `track_high_thresh` and `new_track_thresh` at `conf` (0.40). The default behaviour must not change, so the app and the old results stay valid
- [ ] Add a configuration `bytetrack_full` to `notebooks/09_tracking_evaluation.ipynb` (or a new `notebooks/18_final_tracking.ipynb`)
- [ ] Run on the test split (MOT17-09 + MOT17-11) with the **final** weights (`yolo_nano_final.pt`, `yolo_small_final.pt`): DeepSORT, ByteTrack and full ByteTrack for both detectors (6 configurations), same scoring as issue 09
- [ ] Save `results/tracking_results_final.csv` and `results/tracking_results_per_sequence_final.csv` (keep the old files) and the MOT result files in Drive `tracking_outputs/final/` (issue 20 needs them)
- [ ] If the final weights differ from the issue 06 weights, regenerate the failure examples into `results/failure_examples_final/`
- [ ] In the completion notes, answer: does full ByteTrack reduce missed people (FN), ID switches and fragmentation, and what does it cost in false positives and speed?

## Outputs

- `src/tracking.py` (new option, default unchanged)
- notebook changes (09 or new 18)
- `results/tracking_results_final.csv`, `results/tracking_results_per_sequence_final.csv`
- `results/failure_examples_final/` (only if the weights changed)
- Drive: `tracking_outputs/final/`

## Completion notes

_To be filled in when the issue is done._
