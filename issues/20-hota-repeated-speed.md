# 20 [Evaluation] HOTA metric and repeated speed runs

- **GitHub issue:** #20
- **Suggested owner:** Syabil
- **Depends on:** 18 (code can be written and tested on the old tracking outputs before 18 is done)
- **Status:** Not started

## Description

Two gaps in the evaluation, both named in the report. (1) HOTA [17] is the newer metric that balances detection and identity, and the literature review says that not using it is a limitation (Section 2.4). (2) Every speed number comes from a single run, while Colab timings change between runs (Sections 4.6 and 4.7). This issue adds HOTA for all tracking configurations and repeats the speed measurement.

## Tasks

- [ ] Compute HOTA, DetA (detection accuracy) and AssA (association accuracy) with the official TrackEval code (`pip install git+https://github.com/JonathonLuiten/TrackEval.git`) for every configuration in Drive `tracking_outputs/final/` from issue 18, on MOT17-09 and MOT17-11 and both together. Use the same ground truth as issue 09 and write down any setting that differs from `src/evaluation.py`
- [ ] Check one configuration against issue 18: the MOTA and IDF1 from TrackEval should be close to the motmetrics values; explain any difference
- [ ] Repeat the tracking speed measurement 5 times per configuration on the test split (detection + tracking only, as in `src/tracking.py`), in one Colab session, alternating the configurations; report the mean, standard deviation, minimum and maximum FPS
- [ ] Create `notebooks/20_hota_speed.ipynb`
- [ ] Save `results/hota_results.csv` and `results/speed_repeats.csv`
- [ ] In the completion notes, answer: does HOTA rank the configurations the same way as MOTA and IDF1, and are the speed differences larger than the run-to-run spread?

## Outputs

- `notebooks/20_hota_speed.ipynb`
- `results/hota_results.csv`, `results/speed_repeats.csv`

## Completion notes

_To be filled in when the issue is done._
