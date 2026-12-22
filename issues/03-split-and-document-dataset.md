# 03 [Dataset] Split by sequence and document the dataset

- **GitHub issue:** #3
- **Suggested owner:** Syabil
- **Depends on:** 02
- **Status:** Done

## Description

Split the converted dataset into train / validation / test **by sequence** (never by frame) to prevent data leakage, and document everything needed for the rubric's 'reproducible data source, labels, splits, leakage controls' criterion.

## Tasks

- [x] Choose the split (suggestion: 5 train, 1 validation, 1 test from the 7 MOT17 training sequences; the official MOT17 test set has no public labels so it cannot be used for evaluation)
- [x] Create `configs/mot17.yaml` (Ultralytics dataset config) pointing to the split folders in Drive in this format (the training notebook in issue 06 depends on it):

  ```yaml
  path: /content/drive/MyDrive/PRDA_Final_Project/data/mot17_yolo
  train: images/train
  val: images/val
  test: images/test
  names:
    0: person
  ```

  with matching `labels/train`, `labels/val`, `labels/test` folders next to `images/`
- [x] Fill in the split table and preprocessing steps in `data/README.md`, including frames and boxes per split
- [x] Explain in `data/README.md` why splitting by sequence prevents leakage

## Outputs

- `configs/mot17.yaml`
- `data/README.md`

## Completion notes

- **Split:** train = MOT17-02, 04, 05, 13; validation = MOT17-10; test = MOT17-09, 11.
- This is 4/1/2 instead of the suggested 5/1/1. MOT17-09 (shop entrance) and MOT17-11 (inside a shopping mall) are both close to our case study, and two test sequences give 101 people to track instead of 26.
- Created `configs/mot17.yaml`, `src/split_dataset.py` and `notebooks/03_split_dataset.ipynb`. Updated `data/README.md` with the split tables, preprocessing steps, leakage controls and limitations.
- Tested locally with the real MOT17 labels (placeholder images): frame and box counts match issue 02. The script can continue after an interruption, and it stops if a sequence is missing or is in two splits.
- **Remaining:** run `notebooks/03_split_dataset.ipynb` in Colab with the account that ran notebook 02 (CPU is enough). When it prints "Issue 03 split is complete in Drive.", set the status to Done.
- **For issue 06:** wait until the split is complete in Drive, then run the training notebook. It needs no changes.
- **For issues 05, 07, 08 and 09:** the test sequences are `["MOT17-09-FRCNN", "MOT17-11-FRCNN"]`. In notebook 09, set `TEST_SEQUENCES` to this list, or use `from src.split_dataset import SPLIT` and `SPLIT["test"]`. The original folders in `data/MOT17/train/` are not moved, so tracking still reads from there.
- **Checked on 22 Dec 2026 (Drive):** the split notebook has been run. `images/` and `labels/` each contain `train` (MOT17-02, 04, 05, 13), `val` (MOT17-10) and `test` (MOT17-09, 11), and no sequence folders are left outside the splits. Issue 06 can start.
