# 20 [Evaluation] HOTA metric and repeated speed runs

- **GitHub issue:** #20
- **Suggested owner:** Syabil
- **Depends on:** 18 (code can be written and tested on the old tracking outputs before 18 is done)
- **Status:** In progress (HOTA done; the 5 speed runs still have to be run in Colab)

## Description

Two gaps in the evaluation, both named in the report. (1) HOTA [17] is the newer metric that balances detection and identity, and the literature review says that not using it is a limitation (Section 2.4). (2) Every speed number comes from a single run, while Colab timings change between runs (Sections 4.6 and 4.7). This issue adds HOTA for all tracking configurations and repeats the speed measurement.

## Tasks

- [x] Compute HOTA, DetA (detection accuracy) and AssA (association accuracy) with the official TrackEval code (`pip install git+https://github.com/JonathonLuiten/TrackEval.git`) for every configuration in Drive `tracking_outputs/final/` from issue 18, on MOT17-09 and MOT17-11 and both together. Use the same ground truth as issue 09 and write down any setting that differs from `src/evaluation.py`
- [x] Check one configuration against issue 18: the MOTA and IDF1 from TrackEval should be close to the motmetrics values; explain any difference
- [ ] Repeat the tracking speed measurement 5 times per configuration on the test split (detection + tracking only, as in `src/tracking.py`), in one Colab session, alternating the configurations; report the mean, standard deviation, minimum and maximum FPS
- [x] Create `notebooks/20_hota_speed.ipynb`
- [ ] Save `results/hota_results.csv` and `results/speed_repeats.csv`
- [ ] In the completion notes, answer: does HOTA rank the configurations the same way as MOTA and IDF1, and are the speed differences larger than the run-to-run spread?

## Outputs

- `notebooks/20_hota_speed.ipynb`
- `results/hota_results.csv`, `results/speed_repeats.csv`

## Completion notes

- `notebooks/20_hota_speed.ipynb` (new) computes HOTA and repeats the speed runs. `requirements.txt` now lists TrackEval, fixed to one version.
- **HOTA is done** (27 Dec 2026): `results/hota_results.csv`, computed with the notebook's own code on a local computer from the 12 files in Drive `tracking_outputs/final/`. It needs no GPU. The Colab run computes it again and should give the same table.
- **TODO: speed.** The 5 repeated runs need the Colab T4 GPU. The code was tested on a CPU with 6 frames per video only; no speed result exists yet.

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

**Are the speed differences larger than the run-to-run spread?** TODO after the Colab run.

As in issue 18, these are two videos and one tracking run, so differences of 1-2 points are not proof.
