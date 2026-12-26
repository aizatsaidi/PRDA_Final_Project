# 17 [Model] Improved fine-tuning (fix early overfitting)

- **GitHub issue:** #17
- **Suggested owner:** Aizat
- **Depends on:** 06, 08
- **Status:** Done

## Description

In issue 06 both models reached their best validation score in the **first epoch** and then got worse (overfitting), and the fine-tuned nano detector tracked worse than the pretrained one (report Sections 4.1 and 4.4). A likely cause is a learning rate (SGD, 0.01) that is too high for weights that are already pretrained on COCO. This issue retrains both models with gentler settings and keeps whichever version is better on the **validation** split. The test split must not be used to choose the weights.

## Tasks

- [x] Add a settings switch to `notebooks/06_train_yolo.ipynb` (or create `notebooks/17_improved_finetuning.ipynb`) so the original run is not overwritten
- [x] Train both models with two new set-ups, everything else identical to issue 06 (same data, image size 640, batch 16, seed 42, SGD):
  - **A:** initial learning rate 0.001 (10x lower), maximum 50 epochs, patience 15
  - **B:** as A, plus a frozen backbone (`freeze=10`, the first 10 layers are not trained)
- [x] Save the weights in Drive as `weights/yolo_{nano,small}_lr001_best.pt` and `weights/yolo_{nano,small}_freeze_best.pt` (do not overwrite `yolo_*_best.pt`)
- [x] Save the training curves (`results/yolo_{nano,small}_{lr001,freeze}_training_curves.png`) and add the new runs to `results/training_settings.csv` (one row per run, with the best epoch and the training time)
- [x] Compare the three versions of each model (original, A, B) by **validation** mAP@0.5:0.95 in `results/finetuning_comparison.csv`
- [x] Choose the final weights per model by the highest validation mAP@0.5:0.95. Copy them in Drive to `weights/yolo_nano_final.pt` and `weights/yolo_small_final.pt` and write the choice and the reason in `results/final_weights.md`
- [x] Re-run `notebooks/08_detector_evaluation.ipynb` on the test split with the two final weights and save the results as `results/detector_results_final.csv` and `results/detector_results_per_sequence_final.csv` (keep the old files)

## Outputs

- notebook changes (06 or new 17)
- `results/training_settings.csv` (new rows), `results/finetuning_comparison.csv`, `results/final_weights.md`
- `results/yolo_*_{lr001,freeze}_training_curves.png`
- `results/detector_results_final.csv`, `results/detector_results_per_sequence_final.csv`
- Drive: `weights/yolo_*_lr001_best.pt`, `weights/yolo_*_freeze_best.pt`, `weights/yolo_*_final.pt`

## Notes

- Issues 18, 19 and 20 use `yolo_nano_final.pt` and `yolo_small_final.pt`. Tell the group as soon as they exist.
- If the original weights are still the best, that is a valid result: copy them as the final weights and say so in `results/final_weights.md`.

## Completion notes

- Created `notebooks/17_improved_finetuning.ipynb` (26 Dec 2026). It trains the four new runs (skips finished runs and resumes unfinished ones), rebuilds `results/training_settings.csv` with all six runs (new columns `setup` and `freeze_layers`), writes `results/finetuning_comparison.csv`, chooses and copies the final weights by validation mAP@0.5:0.95, saves the new training curves, and tests the final weights on the test split with the same settings as issue 08.
- **Run done (26 Dec 2026, Colab T4).** All four new runs finished; results are in `results/training_settings.csv` (six rows; the two issue 06 rows are reproduced exactly), `results/finetuning_comparison.csv`, `results/final_weights.md`, `results/yolo_*_{lr001,freeze}_training_curves.png`, `results/detector_results_final.csv` and `results/detector_results_per_sequence_final.csv`.
- **Validation (MOT17-10), best epoch, mAP@0.5 / mAP@0.5:0.95:** nano original 1, 0.569 / 0.274; nano lr001 4, 0.589 / 0.295; nano freeze 4, 0.579 / 0.290; small original 1, 0.654 / 0.312; small lr001 4, 0.660 / 0.339; small freeze 2, 0.665 / 0.336.
- **Final weights: lr001 for both models** (highest validation mAP@0.5:0.95). Saved in Drive as `weights/yolo_nano_final.pt` and `weights/yolo_small_final.pt`. Small freeze had a slightly higher mAP@0.5 (0.665) but a lower mAP@0.5:0.95, so the rule chose lr001.
- **Test split (MOT17-09 + MOT17-11), issue 08 -> final:** nano mAP@0.5 0.747 -> 0.754, mAP@0.5:0.95 0.492 -> 0.519, Precision 0.857 -> 0.861, Recall 0.660 -> 0.669; small mAP@0.5 0.791 -> 0.803, mAP@0.5:0.95 0.523 -> 0.563, Precision 0.923 -> 0.913, Recall 0.694 -> 0.706. The gain is largest for mAP@0.5:0.95 (tighter boxes).
- **Speed (end-to-end, median of 5 rounds):** nano 83.5 FPS, small 71.7 FPS. The round ranges overlap almost completely (nano 61.4-85.1, small 61.1-85.4), so the speed difference is not reliable (issue 20 repeats the speed runs).
- **For the report:** the lower learning rate helped, but it did not remove the overfitting. The best epoch moved only from 1 to 2-4, the validation box loss stayed flat while the training loss kept falling, and validation mAP slowly decreased after the best epoch (see the training curves). Freezing the backbone gave no extra benefit. A likely reason is the gap between the four training scenes and the night-time validation scene; more varied training data would be needed for a larger gain.
- **Next:** issues 18, 19 and 20 can now do their final runs with `yolo_nano_final.pt` and `yolo_small_final.pt`.
