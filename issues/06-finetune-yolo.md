# 06 [Model] Fine-tune YOLO nano and YOLO small

- **GitHub issue:** #6
- **Suggested owner:** Aizat
- **Depends on:** 03, 05
- **Status:** Not started

## Description

Fine-tune both YOLO model sizes on the training split with **identical** settings so the comparison is fair.

## Tasks

- [ ] Create `notebooks/06_train_yolo.ipynb` that trains YOLO nano and YOLO small using `configs/mot17.yaml`
- [ ] Use the same epochs, image size, batch size, optimiser and seed (42) for both runs
- [ ] Save best weights to `DRIVE_ROOT/weights/` as `yolo_nano_best.pt` and `yolo_small_best.pt`
- [ ] Record all training settings and training time in `results/training_settings.csv`
- [ ] Save the training loss / mAP curves as PNG in `results/`

## Outputs

- `notebooks/06_train_yolo.ipynb`
- `results/training_settings.csv`
- `results/*training_curves.png`
- Drive: weights/

## Completion notes

_To be filled in when the issue is done._
