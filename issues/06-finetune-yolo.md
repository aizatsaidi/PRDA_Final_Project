# 06 [Model] Fine-tune YOLO nano and YOLO small

- **GitHub issue:** #6
- **Suggested owner:** Aizat
- **Depends on:** 03, 05
- **Status:** In progress (nano trained; small still to train)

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

### YOLO nano result (22 Dec 2026, Colab T4)

| Model | Epochs run | Best epoch | Val Precision | Val Recall | Val mAP@0.5 | Val mAP@0.5:0.95 | Training time |
|---|---:|---:|---:|---:|---:|---:|---:|
| nano | 11 / 30 | 1 | 0.749 | 0.475 | 0.569 | 0.274 | about 13 min |

- Validation = MOT17-10 (654 images, 12,837 boxes). Weights: `DRIVE_ROOT/weights/yolo_nano_best.pt`.
- Training stopped early (patience 10) because the best validation score came at **epoch 1**. After that the training loss kept falling but validation mAP slowly dropped (mAP@0.5 from 0.569 at epoch 1 to about 0.53 at epoch 11). This is a sign of overfitting to the 4 training scenes: MOT17-04 alone holds 56% of the training boxes, and the validation video is a different scene (shopping street at night). Discuss this in issue 14.
- Recall is low (0.47) partly because about 24% of the ground-truth boxes are people who are mostly hidden (see issue 02).
- **Bug fixed in the notebook:** running "Run all" a second time after training had finished made Ultralytics try to resume a finished run, which silently started a 1-minute training on its built-in demo dataset (coco8). It saved nothing to Drive, but it wrote a wrong training time into `training_settings.csv`. The notebook now skips training for a finished model, and section 5 rebuilds `training_settings.csv` from the real training logs (`results.csv`) of every trained model, so the table corrects itself on the next run.
- **Next:** set `MODEL_TO_TRAIN = "small"` and run all. Keep every other setting the same as nano.
