# 06 [Model] Fine-tune YOLO nano and YOLO small

- **GitHub issue:** #6
- **Suggested owner:** Aizat
- **Depends on:** 03, 05
- **Status:** In progress (notebook ready, waiting for issue 03)

## Description

Fine-tune both YOLO model sizes on the training split with **identical** settings so the comparison is fair.

## Tasks

- [x] Create `notebooks/06_train_yolo.ipynb` that trains YOLO nano and YOLO small using `configs/mot17.yaml`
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

- Created `notebooks/06_train_yolo.ipynb` in advance. It is ready to run once issue 03 has created `configs/mot17.yaml`.
- Models: `yolo11n.pt` (nano) and `yolo11s.pt` (small), the same family as the baseline in issue 05, both starting from COCO-pretrained weights.
- Shared settings for both runs: 30 epochs, image size 640, batch 16, SGD, lr0 0.01, early-stopping patience 10, seed 42, deterministic, single class.
- Run one model at a time by changing only `MODEL_TO_TRAIN` ("nano", then "small"). Checkpoints go to `DRIVE_ROOT/runs_train/` so a Colab disconnect can be resumed by running all cells again.
- The dataset is copied from Drive to the Colab disk before training (much faster than reading from Drive).
- Outputs: `DRIVE_ROOT/weights/yolo_nano_best.pt` and `yolo_small_best.pt`; `DRIVE_ROOT/results/training_settings.csv` and `yolo_<model>_training_curves.png`. Copy the CSV and PNGs into the local `results/` folder and commit them.
- Assumption for issue 03: `configs/mot17.yaml` must have a `path:` entry pointing to `/content/drive/MyDrive/PRDA_Final_Project/data/mot17_yolo`, with `train`, `val` and `test` relative to it.
