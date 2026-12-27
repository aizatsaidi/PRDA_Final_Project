# 21 [Report] Add the new experiments to the report

- **GitHub issue:** #21
- **Suggested owner:** Aizat
- **Depends on:** 17, 18, 19, 20
- **Status:** In progress (issue 17 part written)

## Description

Write the results of issues 17-20 into the report and rebuild the Word file.

## Tasks

- [ ] Methodology: improved fine-tuning set-ups, full ByteTrack, counting methods and line placement, HOTA and repeated speed runs
- [ ] Results: update every table and figure that uses the final weights, add the new results (fine-tuning comparison, full ByteTrack, counting, HOTA, speed spread) and discuss them
- [ ] Update the limitations, conclusion and abstract
- [ ] Rebuild `report/final_report.docx` and proofread it

## Outputs

- `report/*.md`
- `report/final_report.docx`

## Completion notes

- 26 Dec 2026, issue 17 part: Methodology 3.3 (three set-ups, new Table 2, choice rule) and the E0 row of 3.5; Results 4.1 (six-run Table 3, new Figure X2, interpretation) and 4.2 (final detector Tables 4-5, effect of the improved fine-tuning, speed variation).
- Figure Y redrawn from the final results as `report/figures/detector_comparison_final.png`.
- 26 Dec 2026, issue 18 part: Methodology 3.4 (full ByteTrack paragraph replaces the limitation) and the E2 row of 3.5; Results 4.4 rewritten with the final run (Tables 7-9, new Figure Z `report/figures/tracking_results_final.png`, full ByteTrack, fine-tuning vs pretrained), 4.5 rewritten with the final failure examples (E1-E4), 4.7 trade-offs, limitation 6 and future work updated.
- 27 Dec 2026, issues 19 and 20 (HOTA part): Methodology 3.6 (HOTA, official MOT17 rule, counting accuracy) and the E3 row of 3.5; Results 4.4 (Table 8b HOTA, HOTA tracker comparison, full ByteTrack under the official rule), 4.6 (visitor counting test, Table 10b, per-video errors instead of pooled totals), 4.7 (counting trade-off, limitations 4 and 7, future work); literature review 2.4 (HOTA now used); citation key [Luiten2021].
- 27 Dec 2026, issue 20 speed part: Table 7 FPS as mean ± SD of 5 runs, Figure Z panel (f) with error bars, tracker speed paragraph (order certain, ratio session-dependent: 4.7-4.9 vs 7.3-7.7), full ByteTrack speed, best configuration, 4.6 app speed, 4.7 trade-offs and limitation 5; methodology 3.6 speed paragraph.
- Still to do: conclusion, abstract and objectives O2/O3; add the Figure X2 images and the new tables to the Word build; rebuild `report/final_report.docx`.
