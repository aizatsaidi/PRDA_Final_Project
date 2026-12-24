# 1. Introduction

> **Draft status (23 Dec 2026).** The objectives O1-O4 match the Conclusion (Section 5); keep them in the same words. Citation keys in square brackets must be replaced by IEEE numbers from `report/references.md` (issue 04). Sources [1] and [2] of the reference list are cited in the first paragraph.

Shopping complexes need to know how many people visit, where they walk and when areas become crowded. This information helps managers plan staff, manage queues and crowd safety, and judge which shop locations attract visitors [Schrijvers2020], [Paolanti2020]. Counting by hand is slow and covers only short periods, while most complexes already have fixed surveillance cameras that record all day. Computer vision can turn these recordings into visitor data automatically, without extra hardware.

Two steps are needed. A **detector** finds every person in each video frame, and a **multi-object tracker** links these detections from frame to frame so that each person keeps one identity (ID). From the tracks, the system can count unique visitors and follow their movement. Modern one-stage detectors such as YOLO [Jocher2024] are fast enough for real-time video, and tracking-by-detection methods such as DeepSORT [Wojke2017] and ByteTrack [Zhang2022] are widely used on pedestrian benchmarks such as MOTChallenge [Milan2016].

Shopping complexes are a difficult setting for these methods. People walk in groups, stand close together and pass behind each other, so they are often partly hidden. A hidden person may be missed by the detector, or the tracker may lose them and give them a new ID when they reappear, which breaks the track and inflates the visitor count. Practical systems must also choose between accuracy and speed: a larger detector or a tracker with an appearance model can be more accurate, but may be too slow for live video. It is therefore not obvious which combination of detector and tracker suits a shopping complex, and how far the resulting counts can be trusted.

**Research problem.** This study asks which combination of YOLO detector size and tracker gives the best balance of tracking accuracy, identity consistency and speed for pedestrian monitoring in shopping complexes, and which errors limit such a system in crowded indoor scenes.

**Objectives.** The study has four objectives:

- **O1: Compare a small and a large YOLO11 detector for person detection.** Fine-tune YOLO11 nano and YOLO11 small on the MOT17 training split with identical settings, and compare them on the test split by Precision, Recall, mAP@0.5, mAP@0.5:0.95 and speed (FPS).
- **O2: Compare DeepSORT and ByteTrack.** Combine each tracker with both detectors under identical settings, and compare them by MOTA, IDF1, ID switches and speed (FPS), including whether real-time speed (at least 25 FPS) is reached.
- **O3: Identify the main errors and limitations.** Analyse failure examples (ID switches and missed people) to find the situations in which the pipeline fails, and state the limits of the evaluation.
- **O4: Build an interactive application.** Develop a Gradio application in which a user uploads a video, chooses the detector, tracker and confidence threshold, and receives the tracked video, the unique person count and the speed.

**Case study and scope.** The study uses the MOT17 benchmark [Milan2016], which has a box and an identity label for every person in every frame. The two test videos are the scenes closest to the case study: a shop entrance (MOT17-09) and the inside of a shopping mall (MOT17-11). A stock video of a busy shopping mall is used only to demonstrate the application. Experiments were run on an NVIDIA T4 GPU in Google Colab.

**Contributions.** The study (1) provides a controlled comparison in which only one part of the pipeline changes at a time, so that the effect of detector size and tracker type can be separated; (2) compares fine-tuned with pretrained detectors in the full tracking pipeline; (3) explains the main failure cases with examples from the shop entrance video; and (4) tests whether the unique ID count of the application can be used as a visitor count, which matters for footfall monitoring.

**Organisation.** Section 2 reviews related work. Section 3 describes the dataset, detectors, trackers, metrics and application. Section 4 presents and discusses the results, and Section 5 concludes and suggests future work.
