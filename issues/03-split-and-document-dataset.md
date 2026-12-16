# 03 [Dataset] Split by sequence and document the dataset

- **GitHub issue:** #3
- **Suggested owner:** Syabil
- **Depends on:** 02
- **Status:** Not started

## Description

Split the converted dataset into train / validation / test **by sequence** (never by frame) to prevent data leakage, and document everything needed for the rubric's 'reproducible data source, labels, splits, leakage controls' criterion.

## Tasks

- [ ] Choose the split (suggestion: 5 train, 1 validation, 1 test from the 7 MOT17 training sequences; the official MOT17 test set has no public labels so it cannot be used for evaluation)
- [ ] Create `configs/mot17.yaml` (Ultralytics dataset config) pointing to the split folders in Drive in this format (the training notebook in issue 06 depends on it):

  ```yaml
  path: /content/drive/MyDrive/PRDA_Final_Project/data/mot17_yolo
  train: images/train
  val: images/val
  test: images/test
  names:
    0: person
  ```

  with matching `labels/train`, `labels/val`, `labels/test` folders next to `images/`
- [ ] Fill in the split table and preprocessing steps in `data/README.md`, including frames and boxes per split
- [ ] Explain in `data/README.md` why splitting by sequence prevents leakage

## Outputs

- `configs/mot17.yaml`
- `data/README.md`

## Completion notes

_To be filled in when the issue is done._
