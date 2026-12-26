# 20 [Evaluation] HOTA metric and repeated speed runs

- **GitHub issue:** #20
- **Suggested owner:** Syabil
- **Depends on:** 18 (code can be written and tested on the old tracking outputs before 18 is done)
- **Status:** Done

## Description

Two gaps in the evaluation, both named in the report. (1) HOTA [17] is the newer metric that balances detection and identity, and the literature review says that not using it is a limitation (Section 2.4). (2) Every speed number comes from a single run, while Colab timings change between runs (Sections 4.6 and 4.7). This issue adds HOTA for all tracking configurations and repeats the speed measurement.

## Tasks

- [x] Compute HOTA, DetA (detection accuracy) and AssA (association accuracy) with the official TrackEval code (`pip install git+https://github.com/JonathonLuiten/TrackEval.git`) for every configuration in Drive `tracking_outputs/final/` from issue 18, on MOT17-09 and MOT17-11 and both together. Use the same ground truth as issue 09 and write down any setting that differs from `src/evaluation.py`
- [x] Check one configuration against issue 18: the MOTA and IDF1 from TrackEval should be close to the motmetrics values; explain any difference
- [x] Repeat the tracking speed measurement 5 times per configuration on the test split (detection + tracking only, as in `src/tracking.py`), in one Colab session, alternating the configurations; report the mean, standard deviation, minimum and maximum FPS
- [x] Create `notebooks/20_hota_speed.ipynb`
- [x] Save `results/hota_results.csv` and `results/speed_repeats.csv`
- [x] In the completion notes, answer: does HOTA rank the configurations the same way as MOTA and IDF1, and are the speed differences larger than the run-to-run spread?

## Outputs

- `notebooks/20_hota_speed.ipynb`
- `results/hota_results.csv`, `results/speed_repeats.csv`

## Completion notes

- `notebooks/20_hota_speed.ipynb` (new) computes HOTA and repeats the speed runs. `requirements.txt` now lists TrackEval, fixed to one version.
- **HOTA is done** (27 Dec 2026): `results/hota_results.csv`, computed from the 12 files in Drive `tracking_outputs/final/`. A local run and the Colab run gave the same table.
- **Speed is done** (27 Dec 2026): `results/speed_repeats.csv`, 5 runs per configuration in one Colab session on a Tesla T4, 1,425 frames per run.

| Configuration | HOTA | DetA | AssA | MOTA | IDF1 |
|---|---:|---:|---:|---:|---:|
| nano + DeepSORT | 45.5 | 47.7 | 43.5 | 52.6 | 53.4 |
| nano + ByteTrack | 47.0 | 48.1 | 46.1 | 52.2 | 55.1 |
| nano + full ByteTrack | 48.0 | 50.0 | 46.2 | 54.0 | 54.7 |
| small + DeepSORT | 50.7 | 53.4 | 48.4 | 60.2 | 60.5 |
| small + ByteTrack | **52.9** | 53.2 | **52.7** | 59.8 | **62.4** |
| small + full ByteTrack | 52.3 | **53.8** | 51.1 | 59.1 | 61.2 |

(TrackEval values, MOT17-09 + MOT17-11 together.)

**Settings compared with `src/evaluation.py`:** same ground truth (pedestrians with flag 1), distractors not ignored (`DO_PREPROC = False`), IoU 0.5 for MOTA, IDF1 and ID switches. Only HOTA, DetA and AssA are different: they are averaged over 19 IoU thresholds from 0.05 to 0.95. The `_official` columns use the official MOT17 rule, which removes tracker boxes that match a distractor (static people, reflections and so on).

**Check against issue 18 (all configurations and both videos):** IDF1 is identical and MOTA differs by at most 0.1 points. FP and FN differ by at most 3 boxes and ID switches by -1 to +3. The likely reason is that the two programs sometimes match boxes differently when several boxes overlap. Keep the issue 18 ID switches in the report, so that all tables use one program.

**Does HOTA rank the configurations the same way as MOTA and IDF1?**

- **Detector: yes.** All three metrics put every small configuration above every nano configuration.
- **HOTA and IDF1: almost the same order.** Small + ByteTrack is best in both. Only nano + ByteTrack and nano + full ByteTrack change places (HOTA 47.0 and 48.0, IDF1 55.1 and 54.7).
- **HOTA and MOTA: not the same for the trackers.** MOTA puts DeepSORT slightly above ByteTrack (60.2 vs 59.8 with small, 52.6 vs 52.2 with nano). HOTA puts DeepSORT last with both detectors (50.7 vs 52.9 and 45.5 vs 47.0). The detection part is nearly equal (DetA within 0.4), so the gap comes from association (AssA 48.4 vs 52.7 with small, 43.5 vs 46.1 with nano).
- With small, most of that gap comes from MOT17-09 (HOTA 43.3 vs 48.4). On MOT17-11 it is only 54.6 vs 55.3.

**With the official MOT17 rule:** the HOTA order and the IDF1 order do not change. The MOTA order of the three small configurations does: small + full ByteTrack becomes the best (62.1, DeepSORT 61.8, ByteTrack 61.6). Issue 18 found that full ByteTrack lowers MOTA with small by 0.7; with the official rule it is 0.5 **higher**. This conclusion depends on the scoring rule, so the report should not present it as certain.

**Are the speed differences larger than the run-to-run spread?**

| Configuration | Mean FPS | Std | Min | Max | Issue 18 (single run) |
|---|---:|---:|---:|---:|---:|
| nano + DeepSORT | 8.5 | 0.1 | 8.4 | 8.6 | 12.5 |
| nano + ByteTrack | 64.5 | 1.4 | 63.1 | 66.6 | 60.7 |
| nano + full ByteTrack | 62.0 | 2.8 | 57.6 | 64.3 | 59.9 |
| small + DeepSORT | 7.9 | 0.3 | 7.5 | 8.2 | 11.5 |
| small + ByteTrack | 60.7 | 2.7 | 56.8 | 63.0 | 54.3 |
| small + full ByteTrack | 60.8 | 2.5 | 58.0 | 63.5 | 54.2 |

- **ByteTrack vs DeepSORT: yes, clearly.** Both ByteTrack versions are 7.3-7.7 times faster than DeepSORT with the same detector (more than 50 FPS apart), while the standard deviation is at most 2.8 FPS.
- **Normal vs full ByteTrack: no.** The ranges overlap with both detectors (means 64.5 vs 62.0 with nano, 60.7 vs 60.8 with small). This supports "no measurable speed cost" from issue 18.
- **Nano vs small: only a small difference.** Nano is 0.6 FPS faster with DeepSORT and 3.8 FPS faster with ByteTrack. The ByteTrack ranges almost touch (nano minimum 63.1, small maximum 63.0). With full ByteTrack they overlap.
- **The difference between two Colab sessions is much larger than the spread inside one session.** Inside this session the standard deviation is 1-5% of the mean. Compared with issue 18, DeepSORT was 31-32% slower and ByteTrack 4-12% faster, with the same `src/tracking.py` and the same GPU type. The cause was not found. One possible reason is a different CPU or different package versions in Colab, because part of the DeepSORT work runs on the CPU.
- **For the report:** use the mean and standard deviation from this table. Do not present "4.7-4.9 times faster" (issue 18) or "7.6 times faster" (here) as a fixed number: the order is the same in both sessions, but the size of the gap depends on the session. In both sessions DeepSORT stays below real time (8-13 FPS) and ByteTrack stays far above 30 FPS.

The HOTA scores come from two videos and one tracking run per configuration, so differences of 1-2 points are not proof.
