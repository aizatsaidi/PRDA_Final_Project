"""
Gradio app for pedestrian detection and tracking (issues 11 and 12).

The user uploads a video, chooses a detector (YOLO nano / small), a tracker
(DeepSORT / ByteTrack) and a confidence threshold. The app runs the shared
pipeline in src/tracking.py and shows:
- the annotated video (boxes and IDs)
- the unique pedestrian count
- the average FPS (detection + tracking only)
- a small summary table

Run it with:  python app.py
"""

import os
import shutil
import subprocess
import tempfile

import cv2
import gradio as gr
import pandas as pd

from src import tracking

# ---------------------------------------------------------------------------
# Settings (change them here only)
# ---------------------------------------------------------------------------
# Colab: the shared Drive folder is mounted here.
DRIVE_ROOT = "/content/drive/MyDrive/PRDA_Final_Project"

# Weights folder: the Drive folder in Colab, otherwise a folder called "weights"
# next to this file (copy yolo_nano_best.pt and yolo_small_best.pt into it).
IN_COLAB = os.path.isdir(DRIVE_ROOT)
WEIGHTS_DIR = os.path.join(DRIVE_ROOT, "weights") if IN_COLAB else "weights"

DETECTORS = {
    "YOLO nano": "yolo_nano_best.pt",
    "YOLO small": "yolo_small_best.pt",
}
TRACKERS = {
    "DeepSORT": "deepsort",
    "ByteTrack": "bytetrack",
}

# Video types the app accepts
ALLOWED_EXTENSIONS = (".mp4", ".avi", ".mov", ".mkv", ".webm")


# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------
def count_frames(video_path):
    """Number of frames in the video (used for the progress bar)."""
    cap = cv2.VideoCapture(video_path)
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) if cap.isOpened() else 0
    cap.release()
    return total


def check_video(video_path):
    """Stop early with a clear message if the file is not a readable video."""
    extension = os.path.splitext(video_path)[1].lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise gr.Error(f"Unsupported file type '{extension}'. "
                       "Please upload an MP4, AVI, MOV, MKV or WEBM video.")
    cap = cv2.VideoCapture(video_path)
    readable = cap.isOpened() and cap.read()[0]
    cap.release()
    if not readable:
        raise gr.Error("The video could not be read. The file may be corrupted. "
                       "Please try another video.")


def to_browser_video(path):
    """The pipeline saves mp4v video, which some browsers cannot play.
    Re-encode it to H.264 when ffmpeg is available (it is in Colab)."""
    if shutil.which("ffmpeg") is None:
        return path
    out_path = path.replace(".mp4", "_h264.mp4")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", path,
           "-vcodec", "libx264", "-pix_fmt", "yuv420p", out_path]
    result = subprocess.run(cmd)
    if result.returncode == 0 and os.path.exists(out_path):
        return out_path
    return path


# ---------------------------------------------------------------------------
# Main function used by Gradio
# ---------------------------------------------------------------------------
def track_video(video_path, detector, tracker, conf, progress=gr.Progress()):
    if video_path is None:
        raise gr.Error("Please upload a video first.")

    check_video(video_path)

    weights = os.path.join(WEIGHTS_DIR, DETECTORS[detector])
    if not os.path.exists(weights):
        raise gr.Error(f"Weights file not found: {weights}. "
                       "Copy the .pt file into the weights folder (see README).")

    total_frames = count_frames(video_path)
    work_dir = tempfile.mkdtemp(prefix="tracking_")
    out_video = os.path.join(work_dir, "tracked.mp4")

    def show_progress(frames_done):
        if total_frames > 0:
            progress(min(frames_done / total_frames, 1.0),
                     desc=f"Tracking frame {frames_done} of {total_frames}")

    try:
        result = tracking.run_tracking(
            source=video_path,
            weights=weights,
            tracker=TRACKERS[tracker],
            out_dir=work_dir,
            video_path=out_video,
            conf=conf,
            progress=show_progress,
        )
    except (FileNotFoundError, ValueError) as error:
        raise gr.Error(str(error))
    except Exception as error:
        raise gr.Error(f"Something went wrong while tracking: {error}")

    shown_video = to_browser_video(result["video_path"])

    summary = pd.DataFrame({
        "Item": ["Detector", "Tracker", "Confidence threshold",
                 "Frames processed", "Unique pedestrians", "Average FPS"],
        "Value": [detector, tracker, f"{conf:.2f}",
                  str(result["n_frames"]), str(result["unique_count"]),
                  f"{result['avg_fps']:.1f}"],
    })

    return shown_video, result["unique_count"], round(result["avg_fps"], 1), summary


# ---------------------------------------------------------------------------
# Interface
# ---------------------------------------------------------------------------
demo = gr.Interface(
    fn=track_video,
    inputs=[
        gr.Video(label="Input Video"),
        gr.Dropdown(list(DETECTORS), value="YOLO nano", label="Detector"),
        gr.Dropdown(list(TRACKERS), value="DeepSORT", label="Tracker"),
        gr.Slider(0.1, 0.9, value=tracking.CONF_THRESHOLD, step=0.05,
                  label="Confidence threshold",
                  info="0.40 is the value used in all our experiments"),
    ],
    outputs=[
        gr.Video(label="Tracked Video"),
        gr.Number(label="Unique Pedestrians"),
        gr.Number(label="Average FPS"),
        gr.Dataframe(label="Summary"),
    ],
    title="Pedestrian Monitoring with YOLO and DeepSORT",
    description="Upload a video, choose a detector and a tracker, then click Submit.",
)

if __name__ == "__main__":
    # In Colab a public link is needed to open the app from your own browser.
    demo.launch(share=IN_COLAB)
