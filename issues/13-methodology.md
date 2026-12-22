# 13 [Report] Methodology section

- **GitHub issue:** #13
- **Suggested owner:** All
- **Depends on:** 03, 06, 07
- **Status:** In progress (draft written; tracker and Gradio parts still TODO)

## Description

Write the Research Methodology section so another student could reproduce the work.

## Tasks

- [x] Dataset: source, labels, split and leakage control (from `data/README.md`)
- [x] Detector: YOLO versions, training settings (from `results/training_settings.csv`)
- [ ] Tracker: how DeepSORT and ByteTrack work, with the settings used
- [x] Evaluation metrics: define each metric with its equation (MOTA, IDF1, Precision, Recall, mAP)
- [ ] Gradio system description
- [x] A pipeline diagram saved to `report/figures/pipeline.png` and an 'Algorithm 1' box in the JICT style

## Outputs

- `report/methodology.md`
- `report/figures/pipeline.png`

## Completion notes

- Draft in `report/methodology.md` (22 Dec 2026): overview, Algorithm 1, dataset and split (3.2), detector and training settings (3.3), experimental design (3.5), metric equations (3.6) and implementation versions (3.7) are written.
- **Still TODO:** 3.4 trackers (Ali), 3.8 Gradio app (Izzuan). The pipeline diagram `report/figures/pipeline.png` (Figure 1) and the Algorithm 1 box are done. Each TODO in the file says exactly what is needed.
- Citation keys such as [Milan2016] must be replaced with IEEE numbers from `report/references.md` (issue 04).
