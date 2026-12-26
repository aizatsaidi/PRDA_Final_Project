# 19 [Evaluation] Visitor counting test: raw ID count vs line-crossing count

- **GitHub issue:** #19
- **Suggested owner:** Izzuan
- **Depends on:** 12, 18 (code can be written and tested on the old weights before 18 is done)
- **Status:** Not started

## Description

The case study is footfall monitoring, but the app's unique ID count overestimates the number of people (38-76 IDs for 26 people on MOT17-09, report Section 4.6). This issue measures how wrong the count is and tests two simple ways to make it more reliable, using the MOT17 ground truth as the true count.

## Tasks

- [ ] Create `src/counting.py` with functions for three counting methods applied to a tracker's MOT result file:
  - **Raw count:** number of different track IDs (what the app shows now)
  - **Filtered count:** only IDs that were tracked for at least `MIN_TRACK_FRAMES` frames (start with 15, about 0.5 s), so very short broken tracks are not counted
  - **Line-crossing count:** a virtual line across the image; a person is counted when the centre of the bottom edge of their box moves from one side of the line to the other (count each ID at most once per direction; report in, out and total)
- [ ] Apply the same three methods to the **ground truth** of MOT17-09 and MOT17-11 to get the true counts (pedestrian class only)
- [ ] Choose the line position per video from the ground truth only: try a few horizontal and vertical lines (for example at 25%, 50% and 75% of the height and width) and keep the one that most ground-truth people cross. Use the same line for every tracker
- [ ] Create `notebooks/19_visitor_counting.ipynb` that scores all tracking configurations of issue 18 (final weights) with the three methods: count, true count, absolute error and % error, per video and in total
- [ ] Save `results/counting_results.csv` and one chart `results/counting_error.png` (error per method and configuration)
- [ ] Optional: add a "Count people crossing a line" option to the Gradio app (line position as a slider), showing the line-crossing count next to the raw count. Add the test to `results/app_test_log.md`
- [ ] In the completion notes, answer: how large is the error of each method, and which method is closest to the true count?

## Outputs

- `src/counting.py`
- `notebooks/19_visitor_counting.ipynb`
- `results/counting_results.csv`, `results/counting_error.png`
- optional: `app.py`, `results/app_test_log.md`

## Completion notes

_To be filled in when the issue is done._
