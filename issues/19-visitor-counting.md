# 19 [Evaluation] Visitor counting test: raw ID count vs line-crossing count

- **GitHub issue:** #19
- **Suggested owner:** Izzuan
- **Depends on:** 12, 18 (code can be written and tested on the old weights before 18 is done)
- **Status:** Done (optional Gradio line-crossing option not added)

## Description

The case study is footfall monitoring, but the app's unique ID count overestimates the number of people (38-76 IDs for 26 people on MOT17-09, report Section 4.6). This issue measures how wrong the count is and tests two simple ways to make it more reliable, using the MOT17 ground truth as the true count.

## Tasks

- [x] Create `src/counting.py` with functions for three counting methods applied to a tracker's MOT result file:
  - **Raw count:** number of different track IDs (what the app shows now)
  - **Filtered count:** only IDs that were tracked for at least `MIN_TRACK_FRAMES` frames (start with 15, about 0.5 s), so very short broken tracks are not counted
  - **Line-crossing count:** a virtual line across the image; a person is counted when the centre of the bottom edge of their box moves from one side of the line to the other (count each ID at most once per direction; report in, out and total)
- [x] Apply the same three methods to the **ground truth** of MOT17-09 and MOT17-11 to get the true counts (pedestrian class only)
- [x] Choose the line position per video from the ground truth only: try a few horizontal and vertical lines (for example at 25%, 50% and 75% of the height and width) and keep the one that most ground-truth people cross. Use the same line for every tracker
- [x] Create `notebooks/19_visitor_counting.ipynb` that scores all tracking configurations of issue 18 (final weights) with the three methods: count, true count, absolute error and % error, per video and in total
- [x] Save `results/counting_results.csv` and one chart `results/counting_error.png` (error per method and configuration)
- [ ] Optional: add a "Count people crossing a line" option to the Gradio app (line position as a slider), showing the line-crossing count next to the raw count. Add the test to `results/app_test_log.md`
- [x] In the completion notes, answer: how large is the error of each method, and which method is closest to the true count?

## Outputs

- `src/counting.py`
- `notebooks/19_visitor_counting.ipynb`
- `results/counting_results.csv`, `results/counting_error.png`
- optional: `app.py`, `results/app_test_log.md`

## Completion notes

- Created `src/counting.py` (raw_count, filtered_count with MIN_TRACK_FRAMES = 15, line_crossing, choose_line, count_all, count_error) and `notebooks/19_visitor_counting.ipynb`. The notebook scores the 6 final configurations of issue 18 (`tracking_outputs/final/`) on MOT17-09 and MOT17-11, pedestrians only (same rule as `src/evaluation.py`). Every method is applied to the tracker output and to the ground truth; the ground-truth result is the true count of that method. Run on 26 Dec 2026 in Colab (no GPU needed).
- Lines chosen from the ground truth only and used for every tracker: MOT17-09 vertical line at 75% of the width (x = 1440 px, 16 in, 4 out); MOT17-11 horizontal line at 50% of the height (y = 540 px, 27 in, 11 out).
- True counts (both videos): 101 people (raw), 91 (filtered), 58 line crossings (43 in, 15 out).
- Results are saved in `results/counting_results.csv`, `results/counting_lines.csv` and `results/counting_error.png`.
- Error of each method compared with its true count (both videos together): raw count 10.9% to 78.2% (average 36.8%), filtered count 1.1% to 28.6% (average 14.3%), line crossing 8.6% to 44.8% (average 23.8%).
- Closest on average: the filtered count. It is not best in every configuration: it is best for nano + ByteTrack, nano + full ByteTrack and small + ByteTrack; line crossing is best for small + DeepSORT and small + full ByteTrack; the raw count is best for nano + DeepSORT.
- The raw count is not always too high: it is too low with nano + DeepSORT (82 vs 101) and too high with small + ByteTrack (180 vs 101). The filtered count removes the inflated IDs of ByteTrack, but with DeepSORT it falls below the true count (65 and 69 vs 91). Line crossing is below the true count in every configuration (5 to 26 too few) and is much closer with the small detector (5 to 7 off) than with nano (19 to 26 off). The reasons were not tested.
- A count can be close to the truth for the wrong reasons, because missed people lower the count and broken IDs raise it, so the two can cancel.
- The optional Gradio line-crossing option was not added.
