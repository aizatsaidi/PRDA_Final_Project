# 04 [Report] Literature review

- **GitHub issue:** #4
- **Suggested owner:** Syabil
- **Depends on:** None
- **Parallel:** Can start anytime, no need to wait for other issues.
- **Status:** Done (draft; final numbering and formatting in issue 15)

## Description

Write the Literature Review section. It must critically compare studies (strengths, weaknesses, results), not just summarise them, and end with the research gap this project addresses and why YOLO + DeepSORT is a justified choice.

## Tasks

- [x] Find 8-12 relevant, real, citable studies (YOLO versions, SORT, DeepSORT, ByteTrack, pedestrian tracking in crowded/indoor scenes, MOTChallenge benchmarks)
- [x] Write a comparison table: study, method, dataset, key result, limitation
- [x] Write the critical discussion and the research gap
- [x] Write the technique justification (why YOLO + DeepSORT, why compare against ByteTrack)
- [x] Add all references in IEEE format to `report/references.md`

## Outputs

- `report/literature_review.md`
- `report/references.md`

## Completion notes

- Created `report/literature_review.md` (Section 2: shop monitoring, YOLO, trackers, benchmarks and metrics, comparison table of 11 studies, research gap, technique justification) and `report/references.md` (17 references, IEEE).
- Publication details were checked against Crossref, arXiv and the Ultralytics documentation. Quoted results were checked in the papers.
- **Research gap:** (1) the reviewed shop studies do not report MOTA, IDF1 or ID switches; (2) published comparisons of DeepSORT and ByteTrack disagree on ID switches; (3) the effect of detector size within one YOLO family on tracking was not isolated.
- **For issue 15:**
  - Replace the citation keys in `introduction.md` and `methodology.md` with numbers, using the table at the end of `references.md`.
  - Add [1] and [2] to the first paragraph of the Introduction. The numbering assumes this.
  - Give Table L1 its final number, and ask the lecturer about IEEE or APA 7.
- **Suggestion for Section 4.4:** our result (DeepSORT has fewer ID switches, ByteTrack has a higher IDF1 with the fine-tuned detectors) follows the same pattern as the StrongSORT paper [10] (ID switches 1,821 vs 2,310; IDF1 74.5% vs 77.2%), but not the ID switch result in the ByteTrack paper [5] (239 vs 159). Citing this would strengthen the discussion.
- [6], [13] and [14] are arXiv papers, and [3] is software documentation because no formal YOLO11 paper exists.
