# 26 [Evaluation] Hand count of the mall demo clip

- **GitHub issue:** #26
- **Suggested owner:** Two of Syabil, Ali and Izzuan (counters); anyone for Part 2
- **Depends on:** 22
- **Status:** Not started
- **Can start now:** yes, counting does not need any other issue

## Description

The counting test (issue 19) used MOT17 videos only, and the mall demo clip was used only to show the app. This issue checks the app's line-crossing count on the real shopping mall clip against counts made by hand. Two members count **separately**, so we also learn how much two people disagree, which tells us how accurate "manual counting" itself is.

In the app test (issue 22), YOLO11 small + ByteTrack with a horizontal line at 80% of the image height counted **44 crossings (25 in, 19 out)** on this clip. Is that right?

## Tasks

- [ ] Run Part 1 of `notebooks/26_hand_count.ipynb` (CPU is enough). It saves `videos/demo_mall_count_line80.mp4` in the shared Drive: the clip with the yellow counting line, a clock and the 5-second interval, but no tracking boxes
- [ ] Counter 1: copy `results/hand_count_template.csv` to `results/hand_count_<name>.csv` and fill in the in and out counts for every 5-second interval (rules in the notebook). Do not look at the app's output or the other counter's file first
- [ ] Counter 2: the same, in a separate file
- [ ] Run Part 2 of the notebook: it compares the app with the hand counts per interval and saves `results/hand_count_comparison.csv` and `results/hand_count_summary.csv`
- [ ] Write the results in the completion notes: app total vs hand total (error %), the mean error per 5-second interval, and how much the two counters differ

## Outputs

- `results/hand_count_<name>.csv` (one per counter)
- `results/hand_count_comparison.csv`, `results/hand_count_summary.csv`

## Completion notes

_To be filled in when the issue is done._
