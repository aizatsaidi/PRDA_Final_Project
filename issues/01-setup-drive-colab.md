# 01 [Setup] Shared Google Drive folder and Colab environment

- **GitHub issue:** #1
- **Suggested owner:** Aizat
- **Depends on:** None
- **Status:** Done

## Description

Create the shared Google Drive folder used by the whole group and a base Colab notebook that every later notebook copies its setup from.

## Tasks

- [x] Create the Drive folder `PRDA_Final_Project/` with the subfolders listed in `AGENTS.md` section 4, and share it with all 4 members (each member adds a shortcut to their My Drive)
- [x] Create `notebooks/01_setup_colab.ipynb` that mounts Drive, sets `DRIVE_ROOT`, installs `requirements.txt`, checks the GPU, and checks that `ultralytics`, `deep_sort_realtime` and `gradio` import correctly
- [x] Add a short 'Google Drive setup' section to the main `README.md`

## Outputs

- `notebooks/01_setup_colab.ipynb`
- README.md (Drive setup section)

## Completion notes

- Created `notebooks/01_setup_colab.ipynb`. It checks the GPU, mounts Drive, creates all shared subfolders automatically (`data/MOT17`, `data/mot17_yolo`, `weights`, `tracking_outputs`, `videos`), clones the private repo into Colab using a read-only token stored as the Colab secret `GITHUB_TOKEN`, installs `requirements.txt`, and checks every import.
- The last cell of the notebook has a setup block to copy into every new notebook.
- Added a "Google Drive and Colab Setup" section to `README.md`.
- Notebook run successfully in Colab on 16 Dec 2026. Drive folder `MyDrive/PRDA_Final_Project` created with all subfolders and shared with all members as Editor.
- Verified environment (record this in the report's Methodology section):

| Item | Version |
|---|---|
| GPU | NVIDIA Tesla T4 (15 GB) |
| Python | 3.13.18 |
| PyTorch | 2.14.1+cu130 |
| Ultralytics | 8.4.240 |
| OpenCV | 4.14.0 |
| Gradio | 6.33.0 |
| motmetrics | 1.4.0 |
| deep_sort_realtime | imported OK |

- **For each other member:** open the shared `PRDA_Final_Project` folder in Google Drive, choose **Organize → Add shortcut → My Drive**, create your own read-only `GITHUB_TOKEN` (see README), then run `notebooks/01_setup_colab.ipynb` once to check your setup.
