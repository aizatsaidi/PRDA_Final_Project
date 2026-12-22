# 02 [Dataset] Download MOT17 and convert to YOLO format

- **GitHub issue:** #2
- **Suggested owner:** Syabil
- **Depends on:** 01
- **Status:** Done

## Description

Download the MOT17 dataset into the shared Drive and convert its ground-truth annotations to YOLO format so YOLO can be trained on it.

## Tasks

- [x] Download MOT17 from https://motchallenge.net/data/MOT17/ into `DRIVE_ROOT/data/MOT17/`
- [x] Write `src/convert_mot17_to_yolo.py`: read each sequence's `gt/gt.txt`, keep only pedestrian boxes (class 1) that are marked as considered (flag = 1), convert to YOLO format (class `0 = person`, normalised centre x, centre y, width, height), and write one `.txt` per frame
- [x] Use only one detector variant folder per sequence (e.g. the `-FRCNN` copies) to avoid duplicate images
- [x] Create `notebooks/02_convert_dataset.ipynb` that runs the script and draws boxes on a few random frames to visually check the conversion
- [x] Record the number of sequences, frames and boxes

## Outputs

- `src/convert_mot17_to_yolo.py`
- `notebooks/02_convert_dataset.ipynb`
- Drive: data/mot17_yolo/

## Completion notes

- Created `src/convert_mot17_to_yolo.py`, `notebooks/02_convert_dataset.ipynb` and `results/mot17_conversion_stats.csv`.
- **Remaining:** run `notebooks/02_convert_dataset.ipynb` in Colab (a CPU runtime is enough). It downloads MOT17 (5.9 GB zip), converts it and copies the result to the shared Drive. When the last cell prints "Issue 02 dataset is complete in Drive.", tick the download task, set the status to Done, and copy `mot17_label_check.png` from the Drive `results/` folder into the local `results/` folder.
- Counts from the real MOT17 ground-truth files (only the `-FRCNN` copies):

| Sequence | Frames | Boxes | Boxes with visibility below 0.25 |
|---|---:|---:|---:|
| MOT17-02 | 600 | 18,581 | 9,188 |
| MOT17-04 | 1,050 | 47,557 | 7,736 |
| MOT17-05 | 837 | 6,917 | 2,150 |
| MOT17-09 | 525 | 5,325 | 1,580 |
| MOT17-10 | 654 | 12,837 | 2,277 |
| MOT17-11 | 900 | 9,436 | 1,918 |
| MOT17-13 | 750 | 11,642 | 1,618 |
| **Total (7)** | **5,316** | **112,295** | **26,467** |

- The ground truth has 112,297 matching boxes. Two boxes in MOT17-10 are completely outside the image, so they were removed. Boxes partly outside the image are cut at the border because YOLO rejects them otherwise.
- **For issue 03:** the output has one folder per sequence (`images/MOT17-02-FRCNN/`, `labels/MOT17-02-FRCNN/`). Make the split by moving whole sequence folders into `images/train/`, `images/val/`, `images/test/` and the matching `labels/` folders. The script refuses to run again after the split, to avoid duplicate images.
- **For the report:** about 24% of the boxes (49% in MOT17-02) are people who are mostly hidden (visibility below 0.25). They are kept, as this issue specifies, but they will lower Recall for every detector. Mention this in the limitations.
- Only the 7 training sequences are stored in Drive, because the official test sequences have no public labels.
- **Checked on 22 Dec 2026 (Drive):** `data/MOT17/train/` holds all 7 original `-FRCNN` sequences, and `data/mot17_yolo/images/` and `labels/` each hold all 7 sequence folders. Spot checks: MOT17-04 has 1,050 / 1,050 images, MOT17-09 has 525 / 525 images and 525 / 525 label files, with no empty files. Issue 03 can start.
- `mot17_label_check.png` has not been copied into the local `results/` folder yet. It is only a visual check, so it can be added later.
