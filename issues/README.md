# Issues

Each file here is the full description of one GitHub issue. Work through them in **step order** (the number at the start of the file name). The GitHub issue number is different for steps 07 and 08 - always use the step number when talking to your AI.

To start an issue, tell your AI: **"Do issue 05"** (replace with your step number). The AI follows `AGENTS.md`.

| Step | GitHub # | Issue | Suggested owner | Depends on | File |
|---|---|---|---|---|---|
| 01 | #1 | [Setup] Shared Google Drive folder and Colab environment | Aizat | None | [01-setup-drive-colab.md](01-setup-drive-colab.md) |
| 02 | #2 | [Dataset] Download MOT17 and convert to YOLO format | Syabil | 01 | [02-download-convert-mot17.md](02-download-convert-mot17.md) |
| 03 | #3 | [Dataset] Split by sequence and document the dataset | Syabil | 02 | [03-split-and-document-dataset.md](03-split-and-document-dataset.md) |
| 04 | #4 | [Report] Literature review **(can start anytime)** | Syabil | None | [04-literature-review.md](04-literature-review.md) |
| 05 | #5 | [Model] Baseline: pretrained YOLO + DeepSORT on one MOT17 sequence | Aizat, Ali | 02 | [05-baseline-yolo-deepsort.md](05-baseline-yolo-deepsort.md) |
| 06 | #6 | [Model] Fine-tune YOLO nano and YOLO small | Aizat | 03, 05 | [06-finetune-yolo.md](06-finetune-yolo.md) |
| 07 | #8 | [Tracking] DeepSORT and ByteTrack pipeline **(can run with 06)** | Ali | 05 | [07-tracking-pipeline.md](07-tracking-pipeline.md) |
| 08 | #7 | [Evaluation] Detector comparison: Precision, Recall, mAP@0.5, FPS | Aizat | 06 | [08-detector-comparison.md](08-detector-comparison.md) |
| 09 | #9 | [Evaluation] Tracking metrics: MOTA, IDF1, ID switches, FPS | Ali | 06, 07 | [09-tracking-metrics.md](09-tracking-metrics.md) |
| 10 | #10 | [Dataset] Get shopping complex demo clip (stock video or own recording) **(can start anytime)** | Izzuan | None | [10-record-demo-clip.md](10-record-demo-clip.md) |
| 11 | #11 | [Gradio] Build the Gradio app | Izzuan | 07 | [11-build-gradio-app.md](11-build-gradio-app.md) |
| 12 | #12 | [Gradio] Error handling and testing | Izzuan | 10, 11 | [12-gradio-error-handling.md](12-gradio-error-handling.md) |
| 13 | #13 | [Report] Methodology section | All | 03, 06, 07 | [13-methodology.md](13-methodology.md) |
| 14 | #14 | [Report] Results, discussion and conclusion | All | 08, 09 | [14-results-discussion-conclusion.md](14-results-discussion-conclusion.md) |
| 15 | #15 | [Report] Final formatting and references | Aizat | 04, 13, 14 | [15-final-formatting-references.md](15-final-formatting-references.md) |
| 16 | #16 | [Presentation] Slides and live demo rehearsal | All | 12, 14 | [16-presentation-demo.md](16-presentation-demo.md) |
| 17 | #17 | [Model] Improved fine-tuning (fix early overfitting) | Aizat | 06, 08 | [17-improved-finetuning.md](17-improved-finetuning.md) |
| 18 | #18 | [Evaluation] Full ByteTrack and final tracking run | Ali | 09, 17 | [18-full-bytetrack-final-tracking.md](18-full-bytetrack-final-tracking.md) |
| 19 | #19 | [Evaluation] Visitor counting test **(code can start now)** | Izzuan | 12, 18 | [19-visitor-counting.md](19-visitor-counting.md) |
| 20 | #20 | [Evaluation] HOTA metric and repeated speed runs **(code can start now)** | Syabil | 18 | [20-hota-repeated-speed.md](20-hota-repeated-speed.md) |
| 21 | #21 | [Report] Add the new experiments to the report | Aizat | 17-20 | [21-report-update-new-experiments.md](21-report-update-new-experiments.md) |
| 22 | #22 | [Gradio] Visitor counting in the app | Aizat | 12, 17-19 | [22-app-counting-upgrade.md](22-app-counting-upgrade.md) |
| 23 | #23 | [Evaluation] Confidence threshold check and CPU speed | Aizat | 17, 18 | [23-threshold-cpu-speed.md](23-threshold-cpu-speed.md) |
| 24 | #24 | [Evaluation] Confidence intervals and accuracy-speed figure | Aizat | 18, 20, 23 | [24-confidence-intervals.md](24-confidence-intervals.md) |
| 25 | #25 | [Gradio] Walking heatmap and CSV export in the app | Aizat | 22 | [25-app-heatmap-export.md](25-app-heatmap-export.md) |
| 26 | #26 | [Evaluation] Hand count of the mall demo clip **(can start now)** | Two counters | 22 | [26-hand-count-mall-clip.md](26-hand-count-mall-clip.md) |

## Can Start Without Waiting

- **04** Literature review - anytime
- **10** Get demo clip (stock video or own recording) - anytime
- **07** Tracking pipeline - together with 06 (after 05)
- **26** Hand count of the mall clip - now (two members count separately)
- **18, 19, 20** - write and test the code now on the old weights and tracking outputs; do the final run once issue 17 has made `yolo_nano_final.pt` and `yolo_small_final.pt` (and, for 19 and 20, once 18 has made the final tracking outputs)

## Workflow for Each Member

1. In GitHub Desktop, click **Fetch origin** / **Pull origin** to get the latest work from the group.
2. Open the project folder with your AI and say: "Do issue NN".
3. Review the changes in GitHub Desktop (Changes tab).
4. Commit with the message the AI suggests (`Closes #N: ...`) and click **Push origin**.
5. Only you commit and push. Your AI must never commit, push, or appear as a contributor.
