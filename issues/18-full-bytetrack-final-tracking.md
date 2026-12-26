# 18 [Evaluation] Full ByteTrack and final tracking run

- **GitHub issue:** #18
- **Suggested owner:** Ali
- **Depends on:** 09, 17 (code can be written and tested before 17 is done)
- **Status:** Done

## Description

In issue 09 both trackers only received detections with confidence of at least 0.40. ByteTrack's main idea, a second matching step that uses low-confidence boxes of partly hidden people, therefore had almost no boxes to work with (report Section 3.4, limitation 6). This issue adds a **full ByteTrack** configuration and re-runs the tracking evaluation with the final detector weights from issue 17.

Full ByteTrack keeps everything the same except one thing: the detector passes boxes down to confidence 0.1 to the tracker. ByteTrack still starts and first-matches tracks only with boxes of at least 0.40 (`track_high_thresh = new_track_thresh = 0.40`), and uses the boxes between 0.1 and 0.40 only in its second matching step.

## Tasks

- [x] Add an option to `run_tracking()` in `src/tracking.py`, for example `bytetrack_full=False`. When it is `True` (ByteTrack only), call `model.track(..., conf=BT_LOW_THRESH)` while the ByteTrack config keeps `track_high_thresh` and `new_track_thresh` at `conf` (0.40). The default behaviour must not change, so the app and the old results stay valid
- [x] Add a configuration `bytetrack_full` to `notebooks/09_tracking_evaluation.ipynb` (or a new `notebooks/18_final_tracking.ipynb`)
- [x] Run on the test split (MOT17-09 + MOT17-11) with the **final** weights (`yolo_nano_final.pt`, `yolo_small_final.pt`): DeepSORT, ByteTrack and full ByteTrack for both detectors (6 configurations), same scoring as issue 09
- [x] Save `results/tracking_results_final.csv` and `results/tracking_results_per_sequence_final.csv` (keep the old files) and the MOT result files in Drive `tracking_outputs/final/` (issue 20 needs them)
- [x] If the final weights differ from the issue 06 weights, regenerate the failure examples into `results/failure_examples_final/`
- [x] In the completion notes, answer: does full ByteTrack reduce missed people (FN), ID switches and fragmentation, and what does it cost in false positives and speed?

## Outputs

- `src/tracking.py` (new option, default unchanged)
- notebook changes (09 or new 18)
- `results/tracking_results_final.csv`, `results/tracking_results_per_sequence_final.csv`
- `results/failure_examples_final/` (only if the weights changed)
- Drive: `tracking_outputs/final/`

## Completion notes

- `src/tracking.py`: new option `run_tracking(..., tracker="bytetrack", bytetrack_full=True)`. The detector passes boxes down to 0.1 (`BT_LOW_THRESH`); `track_high_thresh` and `new_track_thresh` stay at 0.40. The default is unchanged, so the app and the issue 09 results stay valid.
- `notebooks/18_final_tracking.ipynb` (new) runs and scores the 6 configurations. **Real run done on 26 Dec 2026 in Colab** with `yolo_nano_final.pt` and `yolo_small_final.pt` on MOT17-09 + MOT17-11 (1,425 frames, 101 people), same scoring as issue 09.
- Results: `results/tracking_results_final.csv`, `results/tracking_results_per_sequence_final.csv`, `results/full_bytetrack_vs_bytetrack_final.csv`, `results/tracking_{mota,idf1,id_switches,fps}_final.png`, `results/failure_examples_final/`. The MOT files for issues 19 and 20 are in Drive `tracking_outputs/final/<config>/<sequence>.txt`.

| Configuration | MOTA | IDF1 | ID switches | FP | FN | Recall | MT | ML | Frag | FPS |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| nano + DeepSORT | 52.6 | 53.4 | 52 | 1,158 | 5,784 | 60.8 | 25 | 40 | 197 | 12.5 |
| nano + ByteTrack | 52.2 | 55.1 | 65 | 1,227 | 5,758 | 61.0 | 26 | 40 | 222 | 60.7 |
| nano + full ByteTrack | 54.1 | 54.7 | 58 | 1,482 | 5,242 | 64.5 | 29 | 37 | 115 | 59.9 |
| small + DeepSORT | 60.2 | 60.5 | 67 | 868 | 4,947 | 66.5 | 30 | 38 | 198 | 11.5 |
| small + ByteTrack | 59.8 | 62.4 | 67 | 955 | 4,909 | 66.7 | 32 | 34 | 201 | 54.3 |
| small + full ByteTrack | 59.1 | 61.2 | 70 | 1,409 | 4,552 | 69.2 | 38 | 32 | 124 | 54.2 |

**Does full ByteTrack help, and what does it cost?** (compared with normal ByteTrack, same detector)

- **Missed people: yes.** FN falls by 516 (-9%) with nano and 357 (-7%) with small, on both videos.
- **Fragmentation: yes, the clearest effect.** 222 to 115 (-48%) with nano and 201 to 124 (-38%) with small, on both videos.
- **ID switches: no consistent effect.** 65 to 58 with nano, 67 to 70 with small.
- **False positives: this is the cost.** +255 (+21%) with nano and +454 (+48%) with small.
- **Speed: no real cost** (59.9 vs 60.7 FPS and 54.2 vs 54.3 FPS; single runs, issue 20 repeats them).
- **Overall:** MOTA rises by 1.9 with nano, where the FN saved outnumber the added FP, and falls by 0.7 with small, where the added FP outnumber the FN saved. IDF1 is slightly lower with both (-0.4 and -1.2). Full ByteTrack is a trade-off, not a general improvement.

**For the report (issue 21): what changes compared with Section 4.4**

- **"DeepSORT has fewer ID switches" no longer holds in general.** With small, both trackers have 67, and the two videos disagree: MOT17-09 48 (DeepSORT) vs 29 (ByteTrack), MOT17-11 19 vs 38. With nano it is 52 vs 65, but the difference comes only from MOT17-11 (18 vs 33); on MOT17-09 it is 34 vs 32.
- ByteTrack still has the higher IDF1 overall, but by less than before: +1.7 with nano and +1.9 with small (issue 09: +9.1 and +6.1). With small on MOT17-11, DeepSORT is higher (65.1 vs 63.3).
- Small still beats nano clearly (7.6 points MOTA with both DeepSORT and ByteTrack, 5.0 with full ByteTrack), and ByteTrack is still 4.7-4.9 times faster than DeepSORT.
- **Final weights vs issue 09 weights:** MOTA rises by 1.1-1.5 points in all four shared configurations. Nano misses fewer people (FN about -200) with slightly more FP; small makes about 400 fewer FP but misses 217-246 more people.
- **Final weights vs pretrained** (pretrained rows from `results/tracking_results.csv`): small gains 6.2-6.6 points MOTA. Nano is only level with the pretrained model (52.6 vs 52.9 with DeepSORT, 52.2 vs 52.3 with ByteTrack), so fine-tuning still does not improve nano tracking.
- For a live system, small + ByteTrack is still the best compromise: highest IDF1 (62.4), MOTA within 0.4 of the best, 54.3 FPS. Full ByteTrack fits better when missing people is worse than false alarms.
- Each configuration was run once on two videos, so differences of 1-2 points should not be read as proof.

**Failure examples** (small detector, all from MOT17-09)

- ID switches: a person hidden behind the couple in front comes back with a new ID. The child (GT 21) gets ID 26 with ByteTrack (frame 139) and ID 26 with DeepSORT (frame 140); the woman with the pink jacket (GT 22) gets ID 31 with full ByteTrack (frame 168).
- `small_bytetrack_missed_small_frame9.png` and `small_bytetrack_full_missed_small_frame9.png` are the same picture: GT 16 is hidden behind the woman in green, and full ByteTrack misses this person too. Use only one of them.
- **Do not use `small_deepsort_missed_small_frame1.png` as a detection failure.** DeepSORT gives no output in the first two frames because a track needs 3 detections (`n_init = 3`), so everybody is "missed" in frame 1.
