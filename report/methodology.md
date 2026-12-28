# 3. Research Methodology

> **Draft status (22 Dec 2026).** Sections 3.1-3.3, 3.5-3.7 are written from finished work (issues 02, 03, 05, 06, 08). Section 3.4 was added on 23 Dec 2026 (Ali, issues 07/09) and Section 3.8 on 23 Dec 2026 (from issues 11/12). Section 3.3 and the E0 row of Section 3.5 were updated on 26 Dec 2026 with the improved fine-tuning (issue 17); the full ByteTrack paragraph in 3.4 and the E2 row with issue 18; HOTA, the official MOT17 rule and counting accuracy in 3.6 and the E3 row with issues 19 and 20 (27 Dec 2026). Citation keys in square brackets, e.g. [Milan2016], must be replaced by IEEE numbers from `report/references.md` (issue 04). Do not add numbers that are not in `results/`.

## 3.1 Overview

The system detects pedestrians in each video frame with a YOLO detector, then links the detections over time with a multi-object tracker so that every person keeps one identity (ID). The number of unique IDs gives a count of people, and the tracks can be used for footfall monitoring in a shopping complex.

The study is designed as two controlled comparisons, each changing only one part of the pipeline:

1. **Detector size:** YOLO11 nano vs YOLO11 small, with the tracker fixed to DeepSORT.
2. **Tracker:** DeepSORT vs ByteTrack, with the detector fixed.

A pretrained (not fine-tuned) YOLO11 nano + DeepSORT pipeline is used as the **baseline**.

**Figure 1.** Pedestrian detection and tracking pipeline (`report/figures/pipeline.png`). The detector is fine-tuned offline on the MOT17 training split; at run time each frame passes through the YOLO11 detector and the tracker, which produce tracks with person IDs, a unique person count and the processing speed. The outputs are scored in the evaluation and shown in the Gradio app.

**Algorithm 1.** Pedestrian detection and tracking (format as a JICT algorithm box)

```
Input:  video V = {f_1, ..., f_T}, detector weights W, tracker type K ∈ {DeepSORT, ByteTrack},
        confidence threshold τ = 0.40, image size 640
Output: set of tracks Tr, unique person count N, average FPS

1:  load YOLO detector with weights W; create tracker of type K (lost-track memory = 30 frames)
2:  Tr ← ∅, IDs ← ∅
3:  for t = 1 to T do
4:      D_t ← YOLO(f_t, class = person, conf ≥ τ)          ▷ boxes (x, y, w, h) and scores
5:      S_t ← K.update(D_t, f_t)                            ▷ match detections to existing tracks
6:      for each confirmed track s in S_t do
7:          Tr ← Tr ∪ {(t, s.id, s.box)};  IDs ← IDs ∪ {s.id}
8:      end for
9:  end for
10: N ← |IDs|;  FPS ← T / (total detection + tracking time)
11: return Tr, N, FPS
```

## 3.2 Dataset

**Source.** The MOT17 benchmark from MOTChallenge [Milan2016] was used. It contains street, square and shopping-area videos with a bounding box and an identity label for every pedestrian in every frame. Only the 7 official training sequences can be used, because the official test sequences have no public labels. MOT17 stores each video three times (DPM, FRCNN and SDP copies) with identical images; only the FRCNN copy was kept so that no image appears twice. This gives **5,316 frames and 112,295 person boxes** (license CC BY-NC-SA 3.0).

**Pre-processing.**

1. Only ground-truth boxes with class 1 (pedestrian) and flag 1 ("considered") were kept (112,297 boxes).
2. Boxes partly outside the image were cut at the image border, because YOLO rejects labels outside the image. Two boxes completely outside the image were removed (112,295 boxes left).
3. Each frame received one YOLO label file (`0 centre_x centre_y width height`, normalised to 0-1).
4. Images were not resized or changed; YOLO resizes them to 640 px during training and testing.

About 24% of the kept boxes are people who are mostly hidden (MOT17 visibility below 0.25). They were kept so that the evaluation reflects real crowded scenes.

**Split by sequence.** Neighbouring frames of a 14-30 FPS video are almost identical, so a random split by frame would place near-copies of training images in the test set (data leakage). Whole sequences were therefore assigned to one split only (Table 1). The two test sequences were chosen because they are closest to the case study: a shop entrance (MOT17-09) and the inside of a shopping mall (MOT17-11). The validation sequence was used only to choose the best training epoch (early stopping); the test sequences were not used to choose any setting.

**Table 1.** Dataset split (MOT17, FRCNN copies)

| Split | Sequences | Frames | Boxes | People (IDs) |
|---|---|---:|---:|---:|
| Train | MOT17-02, 04, 05, 13 | 3,237 | 84,697 | 388 |
| Validation | MOT17-10 (shopping street at night) | 654 | 12,837 | 57 |
| Test | MOT17-09 (shop entrance), MOT17-11 (inside a mall) | 1,425 | 14,761 | 101 |
| **Total** | 7 sequences | **5,316** | **112,295** | **546** |

Per-sequence details (scene, frame rate, people per frame, person size, share of hidden people) are in `data/README.md` and can be added as an appendix table.

**Real-world demo clip.** A 40-second stock video of a shopping mall filmed from a high, fixed camera ("Busy Shopping Mall in Canada with Shoppers", German Korb, Pexels License, 1920 × 1080, 30 FPS) was used only for the Gradio demonstration and qualitative discussion, not for training or scoring.

## 3.3 Detector: YOLO11 nano and small

YOLO11 [Jocher2024] is a one-stage object detector that predicts boxes and class scores in a single pass, which makes it suitable for real-time video. Two sizes were compared: **nano** (2.6 M parameters, 5.5 MB) and **small** (9.4 M parameters, 19.2 MB). Both started from COCO-pretrained weights, in which "person" is already a class, and were fine-tuned on the MOT17 training split as a single class (person).

Each model was fine-tuned with three set-ups (Table 2). The first (**original**) used SGD with an initial learning rate of 0.01. Because both models overfitted after the first epoch with this set-up (Section 4.1), two gentler set-ups were then tested: **A**, a 10 times lower learning rate (0.001), and **B**, the same lower learning rate with the first 10 layers (the backbone) frozen, so that they keep their COCO features. All other settings were identical for both models and all set-ups, so only the model size or the set-up changes between two runs.

**Table 2.** Training set-ups

| Setting | Original | A: lower learning rate | B: lower learning rate + frozen backbone |
|---|---|---|---|
| Initial learning rate (SGD) | 0.01 | 0.001 | 0.001 |
| Frozen layers | none | none | first 10 (backbone) |
| Epochs (maximum) | 30 | 50 | 50 |
| Early stopping patience | 10 epochs | 15 epochs | 15 epochs |
| Starting weights | COCO-pretrained `yolo11n.pt` / `yolo11s.pt` | same | same |
| Image size, batch size | 640 × 640, 16 | same | same |
| Optimiser, random seed | SGD, 42 (deterministic mode) | same | same |
| Classes | 1 (person) | same | same |
| Hardware | NVIDIA Tesla T4 (Google Colab) | same | same |

For every run, the weights from the epoch with the best validation mAP@0.5:0.95 were kept (`best.pt`). For each model, the set-up with the highest validation mAP@0.5:0.95 was then chosen as the **final detector**. The test split was not used for this choice. Set-up A was chosen for both models (Section 4.1), and all detection and tracking results in Section 4 use these final weights unless stated otherwise.

## 3.4 Trackers: DeepSORT and ByteTrack

A tracker links the detections of consecutive frames into tracks, so that each person keeps the same ID while they move through the video. Two trackers were compared. They differ in one main point: whether they look at what a person looks like (appearance) or only at where the person is (motion).

**DeepSORT** [Wojke2017] extends the SORT tracker. A Kalman filter predicts where each existing track will be in the next frame. Every detection is then matched to a track by the Hungarian algorithm, using a cost that combines the distance in position (motion) with the cosine distance between appearance features. The appearance feature is a vector computed by a small CNN from the image crop of each detected person; here the default MobileNet embedder of the `deep_sort_realtime` package was used, without retraining. Because of the appearance feature, a person who was hidden for a short time can get the old ID back when they reappear. A new track is confirmed only after it has been matched in `n_init = 3` frames, which filters out one-frame false detections but delays the start of real tracks. The cost is speed: the CNN must run on every detected person in every frame.

**ByteTrack** [Zhang2022] uses no appearance model. It also uses a Kalman filter, but matches detections to tracks only by the overlap (IoU) of their boxes, which is very cheap to compute. Its main idea is to keep low-confidence detections instead of discarding them: it first matches the high-confidence detections to the tracks, and then uses the low-confidence detections to match the tracks that are still unmatched. This helps to keep people who are partly hidden, because their detection scores drop but they are still there. The built-in ByteTrack of Ultralytics was used.

Both trackers were run on the output of the same detector with the same settings (Table 2b).

**Table 2b.** Tracker settings (from `src/tracking.py`)

| Setting | DeepSORT | ByteTrack |
|---|---|---|
| Minimum detection confidence | 0.40 | 0.40 |
| Image size | 640 | 640 |
| Lost-track memory (frames) | 30 | 30 |
| Matching | motion + appearance, `max_cosine_distance = 0.2` | IoU only, `match_thresh = 0.8` |
| Track confirmation | `n_init = 3` | `track_high_thresh = new_track_thresh = 0.40` |
| Low-confidence matching | not used | `track_low_thresh = 0.1` (see limitation) |
| Random seed | 42 | 42 |

**Full ByteTrack.** In the main comparison both trackers receive only detections with confidence of at least 0.40. This keeps the comparison controlled (both trackers see exactly the same detections), but for ByteTrack it means that the second matching step for low-confidence boxes has almost no boxes to work with. A third configuration, **full ByteTrack**, was therefore added. It changes one thing: the detector passes boxes down to confidence 0.1 to ByteTrack. Tracks are still started and first matched only with boxes of at least 0.40 (`track_high_thresh = new_track_thresh = 0.40`), and the boxes between 0.1 and 0.40 are used only in the second matching step. All other settings are those of Table 2b.

## 3.5 Experimental design

| Experiment | Changed | Kept the same | Data | Issue |
|---|---|---|---|---|
| E0: fine-tuning set-up | original vs A vs B (Table 2), for each model | data, image size, batch size, optimiser, seed | training split; chosen on the validation split | 06, 17 |
| Baseline | - | pretrained YOLO11 nano + DeepSORT | test split | 05 |
| E1: detector size (detection) | nano vs small | training settings, image size, test data | test split | 08 |
| E2: tracker (tracking) | DeepSORT vs ByteTrack vs full ByteTrack, for each detector | detector weights, confidence 0.40 for starting tracks, image size, lost-track memory | test split | 09, 18, 20 |
| E3: counting method | raw vs filtered vs line-crossing count, for each E2 configuration | tracker outputs of E2; line per video chosen from the ground truth | test split | 19 |
| E4: confidence threshold | 0.25 vs 0.40 vs 0.55, with DeepSORT and ByteTrack | final small detector, all other tracker settings | validation video (MOT17-10) | 23 |
| E5: CPU speed | nano vs small, detector alone and detector + ByteTrack | 150 frames from the two test videos, confidence 0.40, batch 1 | test frames (speed only) | 23 |

All experiments except E5 were run on an NVIDIA Tesla T4 GPU in Google Colab. E4 uses the validation video, not the test videos, so that choosing the threshold does not use test data.

## 3.6 Evaluation metrics

A predicted box and a ground-truth box are matched when their **Intersection over Union** is at least 0.5:

$$\mathrm{IoU}(A, B) = \frac{|A \cap B|}{|A \cup B|}$$

**Detection metrics** (issue 08, computed by Ultralytics):

$$\mathrm{Precision} = \frac{TP}{TP + FP}, \qquad \mathrm{Recall} = \frac{TP}{TP + FN}$$

Average Precision (AP) is the area under the precision-recall curve. **mAP@0.5** is AP at IoU 0.5 (one class, so mAP = AP), and **mAP@0.5:0.95** is the mean AP over the IoU thresholds 0.50, 0.55, ..., 0.95, which also rewards precise box positions. Precision and Recall are reported at the confidence that gives the best F1 score.

**Tracking metrics** (issues 05 and 09, computed with `motmetrics`). The CLEAR MOT accuracy [Bernardin2008]:

$$\mathrm{MOTA} = 1 - \frac{\sum_t \left( FN_t + FP_t + IDSW_t \right)}{\sum_t GT_t}$$

where $FN_t$, $FP_t$ and $IDSW_t$ are missed people, false detections and identity switches in frame $t$, and $GT_t$ is the number of ground-truth people in frame $t$. The identity F1 score [Ristani2016] measures how consistently each person keeps the same ID:

$$\mathrm{IDF1} = \frac{2\,IDTP}{2\,IDTP + IDFP + IDFN}$$

An **ID switch** is counted each time a ground-truth person is matched to a different track ID than before. Ground truth for tracking uses the same filter as training (pedestrians, flag 1). Unlike the official MOTChallenge tool, distractor classes (e.g. static persons, reflections) are not ignored, so scores can be slightly lower than official benchmark numbers.

**Speed.** Detector speed (issue 08) was measured one frame at a time (batch 1), as in live video, at confidence 0.40, with images already in memory. Both models were warmed up with 50 frames and then timed in 5 alternating rounds of 200 frames; the median round is reported. Both end-to-end time (pre-processing, network and non-maximum suppression) and network-only time were recorded. Tracking speed (issues 05 and 09) is frames per second for detection plus tracking, without drawing or saving video. For the final configurations, every configuration was run 5 times on both test videos in one Colab session, alternating the configurations, and the mean and standard deviation are reported (issue 20). CPU speed (issue 23) was measured in a Colab session without a GPU. Each detector was warmed up with 5 frames and then timed on the same 150 frames (the first 75 of each test video) in 3 alternating rounds; the median round is reported. The full pipeline (detector + ByteTrack) was run once per detector on the same frames. PyTorch used a single CPU thread in this session.

**HOTA** [Luiten2021] combines detection and identity in one score that gives both equal weight. For an IoU threshold $\alpha$, it is the geometric mean of the detection accuracy (DetA) and the association accuracy (AssA), and the final score is averaged over 19 thresholds from 0.05 to 0.95:

$$\text{HOTA} = \frac{1}{19}\sum_{\alpha} \sqrt{\text{DetA}_\alpha \cdot \text{AssA}_\alpha}$$

HOTA, DetA and AssA were computed with the official TrackEval code from the same tracker files and the same ground truth (pedestrians marked as considered). MOTA, IDF1 and ID switches from TrackEval agreed with the motmetrics values (IDF1 identical, MOTA within 0.1 points), so the report uses the motmetrics values everywhere else. TrackEval also gives scores under the **official MOT17 rule**, which removes tracker boxes that match a distractor (for example static people or reflections); these are reported where they change a conclusion.

**Counting accuracy.** The visitor count was measured in three ways on every tracker output: the **raw count** (number of different track IDs, as shown by the app), the **filtered count** (only IDs tracked for at least 15 frames, about 0.5 s) and the **line-crossing count** (people whose bottom-centre point moves across a virtual line, each ID counted at most once per direction). The true count of each method is the same method applied to the ground truth. The line was placed per video using the ground truth only: of six candidate lines (horizontal and vertical at 25%, 50% and 75% of the image), the one crossed by the most ground-truth people was used for every tracker. The error is $|N_\text{count} - N_\text{true}| / N_\text{true}$ per video. Errors are averaged over the two videos instead of being computed from the summed counts, because an over-count on one video and an under-count on the other would otherwise cancel.

## 3.7 Implementation

| Item | Version |
|---|---|
| GPU | NVIDIA Tesla T4, 15 GB (Google Colab) |
| Python | 3.13.18 |
| PyTorch | 2.14.1 (CUDA 13.0) |
| Ultralytics (YOLO11) | 8.4.253 for training and evaluation (8.4.240 at setup) |
| deep_sort_realtime | DeepSORT with MobileNet appearance embedder |
| motmetrics | 1.4.0 |
| Gradio | 6.33.0 |

All code, notebooks and settings are in the project repository (`notebooks/`, `src/`, `configs/`), and every experiment uses seed 42.

## 3.8 Gradio application

The pipeline was packaged as a web application with Gradio (`app.py`), so that a user without programming knowledge, such as a mall manager, can run it on their own video. The app has no tracking code of its own: it calls the same `run_tracking()` function in `src/tracking.py` that produced the results in Section 4. The app and the experiments therefore use the same detectors, trackers and settings (Table 2b).

**Inputs.** The user uploads a video (MP4, AVI, MOV, MKV or WEBM) and chooses the detector (fine-tuned YOLO11 nano or small), the tracker (DeepSORT or ByteTrack) and the detection confidence threshold with a slider from 0.10 to 0.90. The slider starts at 0.40, the value used in all experiments.

**Outputs.** After processing, the app shows (1) the annotated video with a box and an ID for every tracked person, (2) the number of unique IDs, (3) the average speed in FPS for detection and tracking, and (4) a summary table with the chosen settings, the number of frames, the unique ID count and the FPS. A progress bar shows which frame is being processed. The output video is re-encoded to H.264 with ffmpeg so that it plays in any web browser.

**Error handling.** Wrong input stops the app with a clear message instead of a crash (Table 2c). Any other failure during tracking is caught and shown as a general error message.

**Table 2c.** Error cases handled by the app (tested, `results/app_test_log.md`)

| Case | Message shown to the user |
|---|---|
| No file uploaded | Please upload a video first. |
| Wrong file type (e.g. `.txt`) | Unsupported file type. Please upload an MP4, AVI, MOV, MKV or WEBM video. |
| Corrupted or unreadable video | The video could not be read. The file may be corrupted. Please try another video. |
| Weights file missing | Weights file not found, with the expected path. |

**Running the app.** The app runs in Google Colab with a T4 GPU, using the weights in the shared Drive folder, and opens through a public Gradio link (`demo.launch(share=True)`). It can also run on a local computer when the two weight files are copied into a `weights/` folder. The steps are in the README ("Running the App"). The test of all four configurations is reported in Section 4.6.

**Figure 2.** The Gradio application after a finished run on the mall demo clip with YOLO11 nano and DeepSORT (`report/figures/gradio_app.png`). The inputs are on the left; the tracked video with IDs, the unique ID count, the average FPS and the summary table are on the right.
