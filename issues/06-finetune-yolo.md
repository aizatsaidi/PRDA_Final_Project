# 06 [Model] Fine-tune YOLO nano and YOLO small

- **GitHub issue:** #6
- **Suggested owner:** Aizat
- **Depends on:** 03, 05
- **Status:** Done

## Description

Fine-tune both YOLO model sizes on the training split with **identical** settings so the comparison is fair.

## Tasks

- [x] Create `notebooks/06_train_yolo.ipynb` that trains YOLO nano and YOLO small using `configs/mot17.yaml`
- [x] Use the same epochs, image size, batch size, optimiser and seed (42) for both runs
- [x] Save best weights to `DRIVE_ROOT/weights/` as `yolo_nano_best.pt` and `yolo_small_best.pt`
- [x] Record all training settings and training time in `results/training_settings.csv`
- [x] Save the training loss / mAP curves as PNG in `results/`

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

### Results (22 Dec 2026, Colab T4, validation = MOT17-10: 654 images, 12,837 boxes)

| Model | Epochs run | Best epoch | Val Precision | Val Recall | Val mAP@0.5 | Val mAP@0.5:0.95 | Training time |
|---|---:|---:|---:|---:|---:|---:|---:|
| YOLO11 nano | 11 / 30 | 1 | 0.749 | 0.475 | 0.569 | 0.274 | 12.7 min |
| YOLO11 small | 11 / 30 | 1 | 0.790 | 0.555 | 0.654 | 0.312 | 13.8 min |

- Files: `results/training_settings.csv`, `results/yolo_nano_training_curves.png`, `results/yolo_small_training_curves.png`. Weights in Drive: `weights/yolo_nano_best.pt`, `weights/yolo_small_best.pt`.
- **Small is better on every validation metric** (+8.5 points mAP@0.5, +8.0 points Recall). Whether the extra accuracy is worth the lower speed is measured on the test split in issues 08 and 09.
- **Both models reached their best validation score at epoch 1** and early stopping ended training at epoch 11. After epoch 1 the training box loss keeps falling while the validation box loss stays flat or rises and validation mAP drops: the models overfit to the 4 training scenes. Likely reasons for the report (issue 14): MOT17-04 alone holds 56% of the training boxes; the validation video is a different scene (shopping street at night); the COCO-pretrained weights already detect people well, so fine-tuning with lr0 = 0.01 moves them away from a good starting point. Possible improvements to mention as future work: a lower learning rate, freezing the backbone, or more varied training scenes.
- Recall is limited partly because about 24% of the ground-truth boxes are people who are mostly hidden (see issue 02).
- A bug in the first version of the notebook (re-running a finished model started a short training on the Ultralytics demo dataset) was fixed; it did not affect the weights or the training logs, and `training_settings.csv` is rebuilt from the real logs.
