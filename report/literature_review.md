# 2. Literature Review

> **Draft status (24 Dec 2026).** Complete draft (issue 04). Citation numbers follow `report/references.md`. Every number was checked against the cited paper. Results from different papers use different detectors, data and hardware, so they must not be compared directly with Section 4. Table L1 gets its final number in issue 15.

## 2.1 Monitoring people in shops

Video analysis in shops has two main uses: counting visitors and studying how they move. Schrijvers et al. [1] combined an optimised YOLOv3 detector with an optical flow tracker on a small embedded computer. Using security camera images from a real shop, they reached an average precision of 81.59% at 10 frames per second (FPS). Paolanti et al. [2] placed depth cameras above the shoppers and reported 99.5% accuracy for people counting. A view from above avoids most occlusion, but it needs special cameras, while most shopping complexes already have ordinary surveillance cameras. Shili et al. [7] used YOLOv5 and DeepSORT to draw heatmaps of customer movement and reported 93.4% accuracy, 91.8% precision and 89.5% recall. They also observed that the system can lose a customer who is blocked by another person or an object.

These studies show that the application is useful, but their evaluation leaves an important question open. All three report detection, counting or classification accuracy. None of them reports MOTA, IDF1 or the number of ID switches, which measure whether each person keeps the same identity. A system can therefore look accurate in these studies and still count one visitor several times.

## 2.2 YOLO object detectors

Redmon et al. [8] introduced YOLO, which predicts all boxes and classes in one pass through a single network. The base model ran at 45 FPS and made fewer false detections on background than the two-stage detectors of that time. Its weaknesses were less precise box positions and difficulty with small objects in groups. The second weakness matters here, because distant shoppers often appear as a group of small objects.

Later versions improved accuracy and offer several model sizes. YOLO11 [3] is available from nano to extra-large. On the COCO dataset, its developers report 39.5% mAP@0.5:0.95 for nano (2.6 million parameters) and 47.0% for small (9.4 million parameters). These figures have two limits for our purpose. They cover 80 object classes instead of people in crowds, and they come from the developers, who have not published a formal research paper on YOLO11. They also do not show how much a larger detector improves the tracking that follows it.

## 2.3 Tracking by detection

Most practical trackers follow the tracking-by-detection approach: a detector finds people in every frame, and a tracker links the boxes over time. SORT [9] does this with a Kalman filter for motion and the Hungarian algorithm for matching boxes by overlap. The tracking step ran at 260 Hz, and the authors showed that changing the detector alone could improve tracking by up to 18.9%. SORT is fast, but it does not try to recognise a person who returns after a long occlusion.

DeepSORT [4] addresses this weakness by adding an appearance feature from a neural network trained to re-identify people. On MOT16, it reduced ID switches from 1,423 to 781, about 45% fewer than SORT. The improvement had costs. False positives rose from 8,698 to 12,852, and about half of the processing time was spent on computing appearance features.

ByteTrack [5] takes a different view. It argues that people are lost because trackers throw away low-confidence boxes, which often belong to partly hidden people. It matches high-confidence boxes first and then uses the low-confidence boxes for the remaining tracks, without an appearance model. It reached 80.3% MOTA and 77.3% IDF1 on the MOT17 test set at 30 FPS. This result depends on a very large detector (YOLOX-X) with 1440 × 800 input and extra training data, running on a V100 GPU. A smaller system should not be expected to reach the same scores.

Newer trackers improve both ideas. StrongSORT [10] updates DeepSORT with a stronger detector and appearance model and reached 78.3% MOTA and 78.5% IDF1 on MOT17, but at only 7.5 FPS. OC-SORT [11] improves the motion model for occlusion and irregular movement. With the same detections as ByteTrack, it had a slightly higher IDF1 (77.5% against 77.3%) but a lower MOTA (78.0% against 80.3%). No tracker is best on every measure.

**Do appearance features help?** The published evidence disagrees. In the ByteTrack paper [5], DeepSORT had more ID switches than ByteTrack on the MOT17 validation data (239 against 159) and a lower IDF1 (77.2% against 79.3%). The authors explain that appearance features become unreliable when people are heavily hidden. In the StrongSORT paper [10], the authors ran both trackers on the MOT17 test set and found fewer ID switches for DeepSORT (1,821 against 2,310), although its IDF1 was still lower (74.5% against 77.2%). Both papers agree on speed: DeepSORT ran at about half the FPS of ByteTrack (13.5 against 29.6 and 13.8 against 29.6). The effect on identity therefore depends on the detector, the settings and the data, so it has to be tested for the intended use.

## 2.4 Benchmarks and evaluation metrics

MOTChallenge provides shared data and rules for comparing trackers. MOT16 [6] introduced carefully labelled pedestrian videos with a visibility value for every person. MOT17 uses the same videos with improved labels [12]. MOT20 [13] adds very crowded scenes, where trackers score lower: ByteTrack falls from 80.3% to 77.8% MOTA [5], [11]. Most of these videos show streets and squares. IndoorCrowd [14] was created because indoor scenes are under-represented. In its tests, a larger detector improved every tracker, and the authors concluded that detection quality, more than the matching method, was the main limit. Small YOLOv8n with ByteTrack ran at 108.2 FPS with 48.5% MOTA, while the larger RT-DETR-L with ByteTrack reached 51.4% MOTA at 31.4 FPS. However, the data come from one university campus, DeepSORT was not tested, and the two detectors have different designs, so the effect of model size alone is not clear.

The choice of metric also affects the conclusion. MOTA [15] combines missed people, false detections and ID switches in one score. Missed people and false detections are usually far more common than ID switches, so MOTA mainly reflects the detector. IDF1 [16] measures how consistently each person keeps one identity, which is closer to what visitor counting needs. HOTA [17] was proposed because earlier metrics give too much weight to either detection or association. No single number is enough, so this study reports MOTA, IDF1, ID switches and FPS together, and adds HOTA as a check on the tracker ranking.

## 2.5 Comparison of the reviewed studies

Table L1 summarises the main studies by method, data, key result and main limitation for this project.

**Table L1.** Summary of the main studies

| Study | Method | Data | Key result | Main limitation for this project |
|---|---|---|---|---|
| Schrijvers et al., 2020 [1] | YOLOv3 + optical flow tracker | Security camera images from one shop | 81.59% average precision at 10 FPS on a Jetson TX2 | Identity errors not measured |
| Paolanti et al., 2020 [2] | Three CNNs on overhead depth video | Shop datasets (TVHeads, HaDa, TVPR2) | 99.5% people-counting accuracy | Needs overhead depth cameras |
| Jocher and Qiu, 2024 [3] | YOLO11, five sizes | COCO | mAP@0.5:0.95: nano 39.5%, small 47.0% | Developer figures, not specific to crowds |
| Wojke et al., 2017 [4] | DeepSORT: SORT + appearance | MOT16 | 45% fewer ID switches than SORT; 61.4% MOTA | More false positives; appearance step is slow |
| Zhang et al., 2022 [5] | ByteTrack: uses low-confidence boxes | MOT17, MOT20 and others | MOT17: 80.3% MOTA, 77.3% IDF1, 30 FPS | Very large detector and extra training data |
| Shili et al., 2024 [7] | YOLOv5 + DeepSORT, heatmaps | Shop video | 93.4% accuracy, 91.8% precision, 89.5% recall | No MOTA, IDF1 or ID switches |
| Redmon et al., 2016 [8] | YOLO, one-stage detector | PASCAL VOC | 45 FPS, few background errors | Weak on small objects in groups |
| Bewley et al., 2016 [9] | SORT: motion and box overlap | MOT15 | 260 Hz; detector choice changes tracking by up to 18.9% | Loses identities after long occlusion |
| Du et al., 2023 [10] | StrongSORT: improved DeepSORT | MOT17, MOT20 and others | MOT17: 78.3% MOTA, 78.5% IDF1 | 7.5 FPS, not real time |
| Cao et al., 2023 [11] | OC-SORT: improved motion model | MOT17, MOT20 and others | MOT17: 78.0% MOTA, 77.5% IDF1 | No appearance information; same large detector as ByteTrack |
| Nae et al., 2026 [14] | YOLOv8n and RT-DETR-L with three trackers | IndoorCrowd, four campus scenes | 48.5-56.2% MOTA overall | DeepSORT not tested; no shop scenes; preprint |

## 2.6 Research gap

Three gaps remain in the studies reviewed here.

1. **Identity is not evaluated in shops.** The shop studies [1], [2], [7] do not report MOTA, IDF1 or ID switches, so it is unclear how far their visitor data can be trusted.
2. **The evidence on DeepSORT and ByteTrack conflicts.** The two comparisons above disagree on which tracker has fewer ID switches [5], [10]. Both used a very large detector, which does not show what happens with the small detectors that a low-cost system would use.
3. **The effect of detector size is mixed with other changes.** IndoorCrowd [14] shows that the detector matters, but it compares two different designs. The effect of size within one YOLO family on tracking was not isolated.

This study addresses these gaps with a controlled comparison. It tests two sizes of the same detector (YOLO11 nano and small) with two trackers (DeepSORT and ByteTrack) under identical settings. The test videos show a shop entrance and the inside of a shopping mall, and detection, identity and speed are all measured. The study does not propose a new tracker. Its contribution is evidence for choosing a detector and tracker for this setting.

## 2.7 Justification of the selected techniques

**Why YOLO11?** Live monitoring needs a fast detector, and one-stage detectors were designed for speed [8]. YOLO11 offers nano and small models from the same family, so model size can be changed while the design stays the same. Its COCO-pretrained weights already include the class "person", which is useful because only seven labelled MOT17 videos are available. Newer versions such as YOLO26 exist [3]. The aim here is to compare model sizes fairly, and this does not require the newest version.

**Why DeepSORT?** Shoppers often pass behind each other, and DeepSORT was designed to keep identities through occlusion [4]. It is also the tracker used with YOLO in an earlier shop study [7], which makes it a relevant baseline for this application.

**Why compare it with ByteTrack?** ByteTrack handles the same problem in the opposite way. It uses no appearance model and relies on motion and low-confidence boxes [5]. Comparing the two shows whether the extra computing cost of appearance features is worthwhile. StrongSORT and OC-SORT were not selected because they refine these two approaches, and StrongSORT is too slow for live video in its published form [10]. One restriction applies: this study uses a confidence threshold of 0.40 for both trackers, so ByteTrack receives almost no low-confidence boxes (Section 3.4). Its results here may therefore underestimate the full method.
