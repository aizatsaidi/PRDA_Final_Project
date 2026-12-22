# Dataset

The dataset is **not** stored in this repository because it is too large for GitHub. Keep it in the group's shared Google Drive folder.

## Source

- **MOT17** - MOTChallenge benchmark: https://motchallenge.net/data/MOT17/
- Contents: pedestrian video sequences with per-frame bounding boxes and identity labels.
- License: CC BY-NC-SA 3.0 (non-commercial use, credit required).
- Used here: the 7 official **training** sequences, `-FRCNN` copies only (5,316 frames, 112,295 person boxes). The official test sequences have no public labels, so they cannot be used for evaluation.

## Preparation Steps

1. **Download** (`notebooks/02_convert_dataset.ipynb`): get `MOT17.zip` from the official website and keep only the `-FRCNN` training sequences. MOT17 stores each video three times (DPM, FRCNN, SDP) with identical images, so the other copies would be duplicates.
2. **Filter:** keep only ground-truth rows with class 1 (pedestrian) and flag 1 (considered). This gives 112,297 boxes.
3. **Clean:** cut boxes at the image border, because YOLO rejects boxes that go outside the image. Two boxes in MOT17-10 were completely outside and were removed, which leaves 112,295.
4. **Convert:** write one YOLO label file per frame (`0 centre_x centre_y width height`, normalised to 0-1) with `src/convert_mot17_to_yolo.py`.
5. **Split** (`notebooks/03_split_dataset.ipynb`): move whole sequences into `train`, `val` and `test` with `src/split_dataset.py`. The sequence lists are defined only in that file.

Images are not resized or changed here. YOLO resizes them during training and testing.

## Split

| Split | Sequences | Frames | Boxes | People (IDs) | % of frames | % of boxes |
|---|---|---:|---:|---:|---:|---:|
| Train | MOT17-02, 04, 05, 13 | 3,237 | 84,697 | 388 | 60.9% | 75.4% |
| Validation | MOT17-10 | 654 | 12,837 | 57 | 12.3% | 11.4% |
| Test | MOT17-09, 11 | 1,425 | 14,761 | 101 | 26.8% | 13.1% |
| **Total** | **7 sequences** | **5,316** | **112,295** | **546** | **100%** | **100%** |

The YOLO config is `configs/mot17.yaml`. Details of each sequence:

| Sequence | Split | Scene | Frames | FPS | Boxes per frame | People (IDs) | Median person height (% of image) | Mostly hidden boxes* |
|---|---|---|---:|---:|---:|---:|---:|---:|
| MOT17-02 | Train | Town square, daytime | 600 | 30 | 31.0 | 62 | 9.4% | 49.4% |
| MOT17-04 | Train | Street at night, high camera angle | 1,050 | 30 | 45.3 | 83 | 15.8% | 16.3% |
| MOT17-05 | Train | Street crossing, daytime, 640 x 480 | 837 | 14 | 8.3 | 133 | 39.4% | 31.1% |
| MOT17-13 | Train | Road junction, daytime, small people | 750 | 25 | 15.5 | 110 | 7.8% | 13.9% |
| MOT17-10 | Validation | Shopping street at night | 654 | 30 | 19.6 | 57 | 10.6% | 17.8% |
| MOT17-09 | Test | Shop entrance | 525 | 30 | 10.1 | 26 | 26.4% | 29.7% |
| MOT17-11 | Test | Inside a shopping mall | 900 | 30 | 10.5 | 75 | 33.2% | 20.3% |

*Boxes with MOT17 visibility below 0.25. All sequences are 1920 x 1080 except MOT17-05.

### Why this split

- **Test (09 and 11):** these are the two sequences closest to our case study, a shop entrance and the inside of a shopping mall. Using two sequences gives 101 people instead of 26 with MOT17-09 alone, so the tracking scores depend less on one short video.
- **Train (02, 04, 05, 13):** varied scenes with day and night, high and low camera angles, and near and far people. It keeps MOT17-04, the sequence with the most boxes.
- **Validation (10):** a separate scene, used only to choose the best training epoch and for early stopping.

### How data leakage is prevented

- **Split by sequence, never by frame.** At 14 to 30 frames per second, neighbouring frames are almost identical and show the same people. A random split by frame would put near-copies of the training images in the test set, and the scores would look better than they really are.
- Each sequence, with all of its people and its background, is in one split only. `src/split_dataset.py` stops with an error if this is not true.
- Only one detector copy (`-FRCNN`) of each video is used, so the same image cannot appear in two splits.
- **The test split must not be used to choose** training settings, confidence thresholds or tracker settings. Use the validation split for that.

### Limitations

- There are only 7 labelled sequences, so the validation result depends on one video and the test result on two.
- MOT17-04 contains 56% of the training boxes, so training is weighted towards its high-angle night scene.
- People in the test sequences are larger in the image than in most training sequences. The test scores therefore say less about small, distant people.
- About 24% of all boxes are people who are mostly hidden. They are kept, which lowers Recall for every model.

## Real-World Demo Clip

A short stock video of people walking in a shopping mall is used only for the Gradio demo and qualitative discussion. It is not used for training or quantitative evaluation.

- **File:** `DRIVE_ROOT/videos/demo_mall.mp4` (stored in Drive, not in this repository)
- **Source:** "Busy Shopping Mall in Canada with Shoppers" on Pexels: https://www.pexels.com/video/busy-shopping-mall-in-canada-with-shoppers-30243435/
- **Creator:** German Korb
- **License:** Pexels License (free to use, no attribution required)
- **Downloaded:** 18 December 2026
- **Duration:** 40 seconds
- **Resolution:** 1920 x 1080 at 30 fps (H.264 MP4)
- **Camera:** fixed, high angle, looking down on a mall walkway
