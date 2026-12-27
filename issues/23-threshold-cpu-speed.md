# 23 [Evaluation] Confidence threshold check and CPU speed

- **GitHub issue:** #23
- **Suggested owner:** Aizat
- **Depends on:** 17, 18
- **Status:** In progress (notebook written; not run yet)

## Description

Two claims in the report were not tested: that a detection confidence of 0.40 is a sensible choice, and that nano would be preferred on weaker hardware (CPU). This issue tests both, using the validation video only for the threshold so the test results stay fair.

## Tasks

- [x] Create `notebooks/23_threshold_cpu_speed.ipynb`
- [ ] Part A: small + ByteTrack and small + DeepSORT on MOT17-10 at confidence 0.25, 0.40 and 0.55; MOTA, IDF1, ID switches, FP, FN, FPS -> `results/threshold_check.csv`
- [ ] Part B: nano vs small on the CPU (detector alone and detector + ByteTrack) -> `results/cpu_speed.csv`
- [ ] In the completion notes, answer: is 0.40 a reasonable threshold, and how much faster is nano than small on a CPU?

## Outputs

- `notebooks/23_threshold_cpu_speed.ipynb`
- `results/threshold_check.csv`, `results/cpu_speed.csv`

## Completion notes

_To be filled in when the issue is done._
