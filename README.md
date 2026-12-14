# Multi-Object Tracking Using YOLO and DeepSORT for Pedestrian Monitoring in Shopping Complexes

STTHK3013 Pattern Recognition and Analysis (A261) - Group Final Project

## Group Members

| Name | Matric No. |
|---|---|
| Muhammad Syabil Bin Sahul Hamid | 308234 |
| Muhammad Aizat bin Saidi | 306768 |
| Ali bin Noor Azizi | 306552 |
| Izzuan Iskandar bin Mohd Ghazali | 306660 |

## Project Overview

This project detects and tracks pedestrians in video using a YOLO detector combined with the DeepSORT multi-object tracker. Each person receives a persistent ID, which allows the system to count unique pedestrians in a scene such as a shopping complex.

The main goal is evaluation. We compare:

1. **Detector size**: YOLO nano vs YOLO small (tracker fixed to DeepSORT)
2. **Tracker**: DeepSORT vs ByteTrack (detector fixed)

Metrics:

- **Detection**: Precision, Recall, mAP@0.5
- **Tracking**: MOTA, IDF1, ID switches
- **Speed**: FPS

A Gradio web app is used to demonstrate the system on uploaded videos.

## Repository Structure

```
PRDA_Final_Project/
├── app.py              # Gradio application
├── requirements.txt    # Python dependencies
├── data/               # Dataset (NOT committed - see data/README.md)
├── notebooks/          # Colab notebooks for training and evaluation
├── src/                # Reusable Python modules (detection, tracking, metrics)
├── results/            # Metric tables (CSV) and plots (PNG)
└── report/             # Report drafts and figures
```

## Dataset

We use **MOT17** from the MOTChallenge benchmark. The train/validation/test split is done **by video sequence** (not by frame) to prevent data leakage. See `data/README.md` for download and preparation steps.

## Setup

```bash
pip install -r requirements.txt
```

Training and evaluation are run in Google Colab (GPU). The dataset and trained weights are stored in the group's shared Google Drive folder and are not committed to this repository.

## Running the App

```bash
python app.py
```

Then open the local URL shown in the terminal.

## Workflow

- Work is tracked through GitHub Issues. Assign yourself to an issue before starting it.
- Keep each person's work in separate files where possible to avoid merge conflicts.
- Pull before you start working and push when you finish.
- Do not commit datasets, model weights (`*.pt`) or output videos.
