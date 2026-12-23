# 14 [Report] Results, discussion and conclusion

- **GitHub issue:** #14
- **Suggested owner:** All
- **Depends on:** 08, 09
- **Status:** Done (draft complete; final check in issue 15)

## Description

Write the Experimental Results and Discussion, and the Conclusion. This carries the most marks (25 + 15).

## Tasks

- [x] Present the tables and plots from `results/` with captions
- [x] Interpret the trade-offs: accuracy vs speed (nano vs small), ID switches under occlusion (DeepSORT vs ByteTrack)
- [x] Discuss error patterns using the failure examples
- [x] Discuss limitations: MOT17 scenes vs real shopping complexes, dataset size, compute limits
- [x] Conclusion: answer each objective using the evidence; suggest future work
- [x] Write the Abstract last

## Outputs

- `report/results_discussion.md`
- `report/conclusion.md`
- `report/abstract.md`

## Completion notes

- Draft in `report/results_discussion.md` (22 Dec 2026): 4.1 detector training (validation, overfitting), 4.2 detector comparison on the test split (E1), 4.3 baseline tracking, and 4.6 discussion and limitations are written from `results/`.
- **Still TODO:** 4.4 tracker comparison and 4.5 error analysis (after issue 09), conclusion and abstract.
- 23 Dec 2026: 4.4 and 4.5 written by Ali (issue 09). Added 4.6 Gradio application test (Table 10, from `results/app_test_log.md`), renamed the discussion to 4.7 and added limitation 7 (unique ID count is not a headcount). Wrote `report/conclusion.md` (answers objectives O1-O4, future work) and `report/abstract.md` (with keywords). The Introduction must state the same objectives O1-O4.
