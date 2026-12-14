# 02 [Dataset] Download MOT17 and convert to YOLO format

- **GitHub issue:** #2
- **Suggested owner:** Syabil
- **Depends on:** 01
- **Status:** Not started

## Description

Download the MOT17 dataset into the shared Drive and convert its ground-truth annotations to YOLO format so YOLO can be trained on it.

## Tasks

- [ ] Download MOT17 from https://motchallenge.net/data/MOT17/ into `DRIVE_ROOT/data/MOT17/`
- [ ] Write `src/convert_mot17_to_yolo.py`: read each sequence's `gt/gt.txt`, keep only pedestrian boxes (class 1) that are marked as considered (flag = 1), convert to YOLO format (class `0 = person`, normalised centre x, centre y, width, height), and write one `.txt` per frame
- [ ] Use only one detector variant folder per sequence (e.g. the `-FRCNN` copies) to avoid duplicate images
- [ ] Create `notebooks/02_convert_dataset.ipynb` that runs the script and draws boxes on a few random frames to visually check the conversion
- [ ] Record the number of sequences, frames and boxes

## Outputs

- `src/convert_mot17_to_yolo.py`
- `notebooks/02_convert_dataset.ipynb`
- Drive: data/mot17_yolo/

## Completion notes

_To be filled in when the issue is done._
