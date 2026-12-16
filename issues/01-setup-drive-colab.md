# 01 [Setup] Shared Google Drive folder and Colab environment

- **GitHub issue:** #1
- **Suggested owner:** Aizat
- **Depends on:** None
- **Status:** In progress

## Description

Create the shared Google Drive folder used by the whole group and a base Colab notebook that every later notebook copies its setup from.

## Tasks

- [ ] Create the Drive folder `PRDA_Final_Project/` with the subfolders listed in `AGENTS.md` section 4, and share it with all 4 members (each member adds a shortcut to their My Drive)
- [x] Create `notebooks/01_setup_colab.ipynb` that mounts Drive, sets `DRIVE_ROOT`, installs `requirements.txt`, checks the GPU, and checks that `ultralytics`, `deep_sort_realtime` and `gradio` import correctly
- [x] Add a short 'Google Drive setup' section to the main `README.md`

## Outputs

- `notebooks/01_setup_colab.ipynb`
- README.md (Drive setup section)

## Completion notes

- Created `notebooks/01_setup_colab.ipynb`. It checks the GPU, mounts Drive, creates all shared subfolders automatically (`data/MOT17`, `data/mot17_yolo`, `weights`, `tracking_outputs`, `videos`), clones the private repo into Colab using a read-only token stored as the Colab secret `GITHUB_TOKEN`, installs `requirements.txt`, and checks every import.
- The last cell of the notebook has a setup block to copy into every new notebook.
- Added a "Google Drive and Colab Setup" section to `README.md`.
- **Remaining (manual):** Aizat runs the notebook once in Colab to create the Drive folder, then shares `PRDA_Final_Project` with all members (Editor). Each member adds a shortcut to My Drive and creates their own `GITHUB_TOKEN`. Tick the first task and set Status to Done after that.
