# 25 [Gradio] Walking heatmap and CSV export in the app

- **GitHub issue:** #25
- **Suggested owner:** Aizat
- **Depends on:** 22
- **Status:** In progress (code written and tested with a synthetic video; Colab test still to do)

## Description

The introduction says that shopping complexes want to know where people walk, but the app showed only counts and a crowd chart. This issue adds a heatmap of where people walk and lets the user download the counts for a spreadsheet.

## Tasks

- [x] Heatmap: the foot point (bottom centre of the box) of every track in every frame, smoothed and drawn over a frame from the middle of the video, with the counting line
- [x] CSV downloads: `line_crossings.csv` (time, frame, track ID, direction of every crossing) and `people_in_view_per_second.csv` (mean and maximum people in view per second)
- [x] Update the docstring, `README.md` and the report (Section 3.8)
- [ ] Test in Colab on the demo clip and save a new screenshot as `report/figures/gradio_app.png`

## Outputs

- `app.py`
- `report/figures/gradio_app.png`

## Completion notes

- 29 Dec 2026: `walking_heatmap()` and `write_csv_files()` added to `app.py`; the outputs are shown next to the crowd chart and below the summary table. Tested here with a synthetic video and simulated tracks (heatmap image, both CSV files, empty tracks).
