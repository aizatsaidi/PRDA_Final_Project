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
├── AGENTS.md           # Rules for AI assistants used by group members
├── app.py              # Gradio application
├── requirements.txt    # Python dependencies
├── issues/             # Full description of every task, in step order
├── docs/               # Project brief/rubric and JICT report template
├── configs/            # Dataset and experiment config files
├── data/               # Dataset (NOT committed - see data/README.md)
├── notebooks/          # Colab notebooks for training and evaluation
├── src/                # Reusable Python modules (detection, tracking, metrics)
├── results/            # Metric tables (CSV) and plots (PNG)
└── report/             # Report drafts and figures
```

## Dataset

We use **MOT17** from the MOTChallenge benchmark. The train/validation/test split is done **by video sequence** (not by frame) to prevent data leakage. See `data/README.md` for download and preparation steps.

## Google Drive and Colab Setup

The dataset, model weights and videos are stored in a shared Google Drive folder called `PRDA_Final_Project`, not in GitHub.

1. **Get access to the shared folder.** Aizat shares `PRDA_Final_Project` with everyone. Open it in Google Drive and choose **Organize → Add shortcut → My Drive**, so it appears at `MyDrive/PRDA_Final_Project` for every member.
2. **Run `notebooks/01_setup_colab.ipynb`** with a T4 GPU runtime. It mounts Drive, creates the shared folders, downloads the code and checks all packages. The repository is public, so no GitHub token is needed.

The Colab copy of the repository is only for running code. Make all changes in your local folder and commit them with GitHub Desktop.

## Setup

```bash
pip install -r requirements.txt
```

Training and evaluation are run in Google Colab (GPU). The dataset and trained weights are stored in the group's shared Google Drive folder and are not committed to this repository.

## Running the App

The app needs the final weights `yolo_small_final.pt` and `yolo_nano_final.pt` (shared Drive folder, `weights/`, made in issue 17). If they are missing, it falls back to `yolo_small_best.pt` and `yolo_nano_best.pt`.

**In Colab (recommended, GPU):** run the setup block from `notebooks/01_setup_colab.ipynb`, then run this in a new cell and open the public link:

```python
import app
app.demo.launch(share=True, debug=True)
```

**Locally:** put the `.pt` files in a folder called `weights/` next to `app.py`, then run:

```bash
pip install -r requirements.txt
python app.py
```

Then open the local URL shown in the terminal. Upload a video (or click the example video in Colab), choose a detector, a tracker and a confidence threshold, place the counting line across the walkway, then click **Run**. The app shows the tracked video with the counting line, the number of people crossing the line (in, out, total), the number of tracked people, a chart of people in view over time and a summary table.

## Workflow

Every task is a GitHub Issue, and each issue also has a full description file in `issues/`. Follow the **step number** order shown in `issues/README.md`.

1. In GitHub Desktop, click **Fetch origin** / **Pull origin** before starting.
2. Open this project folder with your AI assistant and say: **"Do issue NN"** (the step number).
3. Your AI follows `AGENTS.md`, does the work, updates the issue file and suggests a commit message.
4. Review the changes in GitHub Desktop, commit, and click **Push origin** yourself.

Rules:

- Only you commit and push. Your AI must never run git commit/push or appear as a contributor.
- Do not commit datasets, model weights (`*.pt`) or videos. They go in the shared Google Drive folder.
- Keep each person's work in separate files where possible to avoid merge conflicts.
