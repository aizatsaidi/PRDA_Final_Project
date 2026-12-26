# Final detector weights (issue 17)

Chosen per model by the highest **validation** mAP@0.5:0.95 (MOT17-10). The test videos were not used.

| Model | Chosen run | lr0 | Frozen layers | Best epoch | Val mAP@0.5 | Val mAP@0.5:0.95 |
|---|---|---|---|---|---|---|
| nano | lr001 | 0.001 | 0 | 4 | 0.589 | 0.295 |
|  | (not chosen: original) | 0.01 | 0 | 1 | 0.569 | 0.274 |
|  | (not chosen: freeze) | 0.001 | 10 | 4 | 0.579 | 0.290 |
| small | lr001 | 0.001 | 0 | 4 | 0.660 | 0.339 |
|  | (not chosen: original) | 0.01 | 0 | 1 | 0.654 | 0.312 |
|  | (not chosen: freeze) | 0.001 | 10 | 2 | 0.665 | 0.336 |

Files in Drive: `weights/yolo_nano_final.pt`, `weights/yolo_small_final.pt`. Issues 18, 19 and 20 use these.
