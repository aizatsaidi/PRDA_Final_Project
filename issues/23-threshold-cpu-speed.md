# 23 [Evaluation] Confidence threshold check and CPU speed

- **GitHub issue:** #23
- **Suggested owner:** Aizat
- **Depends on:** 17, 18
- **Status:** Done

## Description

Two claims in the report were not tested: that a detection confidence of 0.40 is a sensible choice, and that nano would be preferred on weaker hardware (CPU). This issue tests both, using the validation video only for the threshold so the test results stay fair.

## Tasks

- [x] Create `notebooks/23_threshold_cpu_speed.ipynb`
- [x] Part A: small + ByteTrack and small + DeepSORT on MOT17-10 at confidence 0.25, 0.40 and 0.55; MOTA, IDF1, ID switches, FP, FN, FPS -> `results/threshold_check.csv`
- [x] Part B: nano vs small on the CPU (detector alone and detector + ByteTrack) -> `results/cpu_speed.csv`
- [x] In the completion notes, answer: is 0.40 a reasonable threshold, and how much faster is nano than small on a CPU?

## Outputs

- `notebooks/23_threshold_cpu_speed.ipynb`
- `results/threshold_check.csv`, `results/cpu_speed.csv`

## Completion notes

- 28 Dec 2026: run in Colab. No GPU was available in this session, so the whole notebook ran on the CPU (one PyTorch thread). This does not change the accuracy results of Part A; its FPS column is CPU speed.
- **Is 0.40 a reasonable threshold?** Yes. On the validation video MOT17-10 it gives the highest MOTA with both trackers (ByteTrack 40.4 vs 40.0 at 0.25 and 38.8 at 0.55; DeepSORT 41.9 vs 38.3 and 39.7). A lower threshold adds more false positives than it saves missed people; a higher one halves the ID switches and gives a slightly higher IDF1 (+2.1 ByteTrack, +0.4 DeepSORT) but misses about 760-870 more people. Results: `results/threshold_check.csv`, report Table 9b.
- **How much faster is nano on a CPU?** 2.6 times: detector alone 7.5 vs 2.8 FPS (median of 3 rounds), detector + ByteTrack 7.1 vs 2.9 FPS. Neither is real time on one CPU thread. Results: `results/cpu_speed.csv`, report Table 5b.
- Report updated: Section 3.5 (E4, E5), Section 3.6 (CPU speed method), Section 4.2 (Table 5b), Section 4.4 (Table 9b), limitations 5 and 6 and future work in Section 4.7.
