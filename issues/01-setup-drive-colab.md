# 01 [Setup] Shared Google Drive folder and Colab environment

- **GitHub issue:** #1
- **Suggested owner:** Aizat
- **Depends on:** None
- **Status:** Not started

## Description

Create the shared Google Drive folder used by the whole group and a base Colab notebook that every later notebook copies its setup from.

## Tasks

- [ ] Create the Drive folder `PRDA_Final_Project/` with the subfolders listed in `AGENTS.md` section 4, and share it with all 4 members (each member adds a shortcut to their My Drive)
- [ ] Create `notebooks/01_setup_colab.ipynb` that mounts Drive, sets `DRIVE_ROOT`, installs `requirements.txt`, checks the GPU, and checks that `ultralytics`, `deep_sort_realtime` and `gradio` import correctly
- [ ] Add a short 'Google Drive setup' section to the main `README.md`

## Outputs

- `notebooks/01_setup_colab.ipynb`
- README.md (Drive setup section)

## Completion notes

_To be filled in when the issue is done._
