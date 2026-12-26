# 17 [Model] Improved fine-tuning (fix early overfitting)

- **GitHub issue:** #17
- **Suggested owner:** Aizat
- **Depends on:** 06, 08
- **Status:** In progress (notebook written; training not run yet)

## Description

In issue 06 both models reached their best validation score in the **first epoch** and then got worse (overfitting), and the fine-tuned nano detector tracked worse than the pretrained one (report Sections 4.1 and 4.4). A likely cause is a learning rate (SGD, 0.01) that is too high for weights that are already pretrained on COCO. This issue retrains both models with gentler settings and keeps whichever version is better on the **validation** split. The test split must not be used to choose the weights.

## Tasks

- [x] Add a settings switch to `notebooks/06_train_yolo.ipynb` (or create `notebooks/17_improved_finetuning.ipynb`) so the original run is not overwritten
- [ ] Train both models with two new set-ups, everything else identical to issue 06 (same data, image size 640, batch 16, seed 42, SGD):
  - **A:** initial learning rate 0.001 (10x lower), maximum 50 epochs, patience 15
  - **B:** as A, plus a frozen backbone (`freeze=10`, the first 10 layers are not trained)
- [ ] Save the weights in Drive as `weights/yolo_{nano,small}_lr001_best.pt` and `weights/yolo_{nano,small}_freeze_best.pt` (do not overwrite `yolo_*_best.pt`)
- [ ] Save the training curves (`results/yolo_{nano,small}_{lr001,freeze}_training_curves.png`) and add the new runs to `results/training_settings.csv` (one row per run, with the best epoch and the training time)
- [ ] Compare the three versions of each model (original, A, B) by **validation** mAP@0.5:0.95 in `results/finetuning_comparison.csv`
- [ ] Choose the final weights per model by the highest validation mAP@0.5:0.95. Copy them in Drive to `weights/yolo_nano_final.pt` and `weights/yolo_small_final.pt` and write the choice and the reason in `results/final_weights.md`
- [ ] Re-run `notebooks/08_detector_evaluation.ipynb` on the test split with the two final weights and save the results as `results/detector_results_final.csv` and `results/detector_results_per_sequence_final.csv` (keep the old files)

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
- Not run yet.
