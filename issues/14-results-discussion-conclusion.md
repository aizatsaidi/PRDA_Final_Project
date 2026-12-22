# 14 [Report] Results, discussion and conclusion

- **GitHub issue:** #14
- **Suggested owner:** All
- **Depends on:** 08, 09
- **Status:** In progress (draft for detection and baseline written; tracker results TODO)

## Description

Write the Experimental Results and Discussion, and the Conclusion. This carries the most marks (25 + 15).

## Tasks

- [ ] Present the tables and plots from `results/` with captions
- [ ] Interpret the trade-offs: accuracy vs speed (nano vs small), ID switches under occlusion (DeepSORT vs ByteTrack)
- [ ] Discuss error patterns using the failure examples
- [ ] Discuss limitations: MOT17 scenes vs real shopping complexes, dataset size, compute limits
- [ ] Conclusion: answer each objective using the evidence; suggest future work
- [ ] Write the Abstract last

## Outputs

- `report/results_discussion.md`
- `report/conclusion.md`
- `report/abstract.md`

## Completion notes

- Draft in `report/results_discussion.md` (22 Dec 2026): 4.1 detector training (validation, overfitting), 4.2 detector comparison on the test split (E1), 4.3 baseline tracking, and 4.6 discussion and limitations are written from `results/`.
- **Still TODO:** 4.4 tracker comparison and 4.5 error analysis (after issue 09), conclusion and abstract.
