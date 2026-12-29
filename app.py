"""
Gradio app for pedestrian detection, tracking and counting (issues 11, 12 and 22).

The user uploads a video, chooses a detector (YOLO11 nano / small), a tracker
(DeepSORT / ByteTrack / full ByteTrack), a confidence threshold and a counting line.
The app runs the shared pipeline in src/tracking.py and shows:
- the annotated video (boxes, IDs, the counting line and running in/out counts)
- three visitor counts: line crossings (in, out, total), tracked people
  (IDs seen for at least 15 frames) and raw track IDs
- a chart of the number of people in view over time
- a heatmap of where people walk (foot positions of all tracks)
- the average FPS (detection + tracking only) and a summary table
- CSV downloads: every line crossing with its time, and people in view per second

The line-crossing count was the most reliable counting method in our tests
(report Section 4.6); the raw ID count over-counts when tracks break.

Run it with:  python app.py
"""

import os
import shutil
import subprocess
import tempfile

import cv2
import gradio as gr
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from src import counting, tracking

# ---------------------------------------------------------------------------
# Settings (change them here only)
# ---------------------------------------------------------------------------
# Colab: the shared Drive folder is mounted here.
DRIVE_ROOT = "/content/drive/MyDrive/PRDA_Final_Project"

# Weights folder: the Drive folder in Colab, otherwise a folder called "weights"
# next to this file. The final weights of issue 17 are used; the issue 06 weights
# are used only if the final ones are missing.
IN_COLAB = os.path.isdir(DRIVE_ROOT)
WEIGHTS_DIR = os.path.join(DRIVE_ROOT, "weights") if IN_COLAB else "weights"

DETECTORS = {
    "YOLO11 small (recommended)": ("yolo_small_final.pt", "yolo_small_best.pt"),
    "YOLO11 nano": ("yolo_nano_final.pt", "yolo_nano_best.pt"),
}
# label -> (tracker name for src/tracking.py, use full ByteTrack)
TRACKERS = {
    "ByteTrack (recommended, real time)": ("bytetrack", False),
    "Full ByteTrack (keeps partly hidden people)": ("bytetrack", True),
    "DeepSORT (appearance model, slow)": ("deepsort", False),
}
LINE_DIRECTIONS = {
    "Horizontal (people walk up or down)": "h",
    "Vertical (people walk left or right)": "v",
}

# Example video for the demo (shown only if the file exists)
EXAMPLE_VIDEO = os.path.join(DRIVE_ROOT, "videos", "demo_mall.mp4") if IN_COLAB \
    else os.path.join("videos", "demo_mall.mp4")

ALLOWED_EXTENSIONS = (".mp4", ".avi", ".mov", ".mkv", ".webm")
MIN_TRACK_FRAMES = counting.MIN_TRACK_FRAMES      # 15 frames, about 0.5 s

LINE_COLOR = (0, 215, 255)                          # yellow (BGR)
IN_COLOR = (80, 220, 80)                            # green
OUT_COLOR = (80, 80, 255)                           # red


# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------
def video_info(video_path):
    """(frame count, fps, width, height) of a video."""
    cap = cv2.VideoCapture(video_path)
    info = (int(cap.get(cv2.CAP_PROP_FRAME_COUNT)), cap.get(cv2.CAP_PROP_FPS) or 30.0,
            int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)))
    cap.release()
    return info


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


def find_weights(detector):
    """Path of the final weights, or of the issue 06 weights if the final ones are missing."""
    for name in DETECTORS[detector]:
        path = os.path.join(WEIGHTS_DIR, name)
        if os.path.exists(path):
            return path
    raise gr.Error(f"Weights file not found: {os.path.join(WEIGHTS_DIR, DETECTORS[detector][0])}. "
                   "Copy the .pt file into the weights folder (see README).")


def line_endpoints(direction, position, width, height):
    """Two end points of the counting line in pixels."""
    if direction == "h":
        y = int(round(position))
        return (0, y), (width - 1, y)
    x = int(round(position))
    return (x, 0), (x, height - 1)


def draw_counting_overlay(src_path, dst_path, events, direction, position):
    """Copy the annotated video and add the counting line and running in/out counts."""
    cap = cv2.VideoCapture(src_path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    writer = cv2.VideoWriter(dst_path, cv2.VideoWriter_fourcc(*"mp4v"), fps, (width, height))
    p1, p2 = line_endpoints(direction, position, width, height)
    scale = max(width, 640) / 1280                 # text size follows the video size
    n_in = n_out = 0
    k = 0
    frame_no = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        frame_no += 1                              # tracks are numbered from frame 1
        while k < len(events) and events[k][0] <= frame_no:
            if events[k][2] == "in":
                n_in += 1
            else:
                n_out += 1
            k += 1
        cv2.line(frame, p1, p2, LINE_COLOR, max(2, int(3 * scale)))
        box_w, box_h = int(330 * scale), int(110 * scale)
        x0, y0 = width - box_w - int(15 * scale), int(15 * scale)
        cv2.rectangle(frame, (x0, y0), (x0 + box_w, y0 + box_h), (0, 0, 0), -1)
        cv2.putText(frame, f"In: {n_in}", (x0 + int(15 * scale), y0 + int(45 * scale)),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.1 * scale, IN_COLOR, max(1, int(2 * scale)))
        cv2.putText(frame, f"Out: {n_out}", (x0 + int(175 * scale), y0 + int(45 * scale)),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.1 * scale, OUT_COLOR, max(1, int(2 * scale)))
        cv2.putText(frame, f"Crossed: {n_in + n_out}", (x0 + int(15 * scale), y0 + int(92 * scale)),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.1 * scale, (255, 255, 255), max(1, int(2 * scale)))
        writer.write(frame)
    cap.release()
    writer.release()
    return dst_path


def to_browser_video(path):
    """OpenCV saves mp4v video, which some browsers cannot play.
    Re-encode it to H.264 when ffmpeg is available (it is in Colab)."""
    if shutil.which("ffmpeg") is None:
        return path
    out_path = path.replace(".mp4", "_h264.mp4")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", path,
           "-vcodec", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", out_path]
    result = subprocess.run(cmd)
    if result.returncode == 0 and os.path.exists(out_path):
        return out_path
    return path


def crowd_chart(tracks, n_frames, fps):
    """Line chart of the number of tracked people in view in each frame."""
    per_frame = tracks.groupby("frame")["id"].nunique() if len(tracks) else pd.Series(dtype=int)
    per_frame = per_frame.reindex(range(1, max(n_frames, 1) + 1), fill_value=0)
    seconds = (per_frame.index - 1) / fps
    fig, ax = plt.subplots(figsize=(7, 2.8), dpi=110)
    ax.plot(seconds, per_frame.values, color="#257de0", lw=1.6)
    ax.fill_between(seconds, per_frame.values, color="#257de0", alpha=0.12)
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("People in view")
    ax.set_title("Crowd level over time")
    ax.set_ylim(bottom=0)
    ax.grid(axis="y", color="#e6e6e6", lw=0.6)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    fig.tight_layout()
    peak = int(per_frame.max()) if len(per_frame) else 0
    average = float(per_frame.mean()) if len(per_frame) else 0.0
    return fig, peak, average


def walking_heatmap(video_path, tracks, direction, position):
    """Heatmap of where people walk, drawn over a frame from the middle of the video.

    Each tracked box adds its foot point (bottom centre) once per frame, so places where
    many people walk or stand for a long time become hot. The counting line is drawn too.
    """
    cap = cv2.VideoCapture(video_path)
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    cap.set(cv2.CAP_PROP_POS_FRAMES, max(n // 2, 0))
    ok, frame = cap.read()
    cap.release()
    if not ok:
        return None
    height, width = frame.shape[:2]
    density = np.zeros((height, width), np.float32)
    if len(tracks):
        fx = np.clip((tracks["x"] + tracks["w"] / 2).round().astype(int), 0, width - 1)
        fy = np.clip((tracks["y"] + tracks["h"]).round().astype(int), 0, height - 1)
        np.add.at(density, (fy.values, fx.values), 1.0)
        sigma = max(width, height) / 60
        density = cv2.GaussianBlur(density, (0, 0), sigma)
    background = cv2.addWeighted(frame, 0.55, np.zeros_like(frame), 0.45, 0)
    if density.max() > 0:
        norm = density / density.max()
        colour = cv2.applyColorMap((norm * 255).astype(np.uint8), cv2.COLORMAP_TURBO)
        alpha = np.clip(norm * 1.6, 0, 0.75)[..., None]
        background = (background * (1 - alpha) + colour * alpha).astype(np.uint8)
    p1, p2 = line_endpoints(direction, position, width, height)
    cv2.line(background, p1, p2, LINE_COLOR, max(2, width // 400))
    return cv2.cvtColor(background, cv2.COLOR_BGR2RGB)


def write_csv_files(work_dir, events, tracks, n_frames, fps):
    """Two CSV files for a spreadsheet: every line crossing, and people in view per second."""
    crossings = pd.DataFrame(events, columns=["frame", "track_id", "direction"])
    crossings.insert(0, "time_s", ((crossings["frame"] - 1) / fps).round(2))
    crossings_path = os.path.join(work_dir, "line_crossings.csv")
    crossings.to_csv(crossings_path, index=False)

    per_frame = tracks.groupby("frame")["id"].nunique() if len(tracks) else pd.Series(dtype=int)
    per_frame = per_frame.reindex(range(1, max(n_frames, 1) + 1), fill_value=0)
    second = ((per_frame.index - 1) // max(int(round(fps)), 1)).astype(int)
    crowd = per_frame.groupby(second).agg(["mean", "max"]).round(1)
    crowd.columns = ["people_in_view_mean", "people_in_view_max"]
    crowd.index.name = "second"
    crowd_path = os.path.join(work_dir, "people_in_view_per_second.csv")
    crowd.to_csv(crowd_path)
    return [crossings_path, crowd_path]


# ---------------------------------------------------------------------------
# Main function used by Gradio
# ---------------------------------------------------------------------------
def track_video(video_path, detector, tracker, conf, line_direction, line_position,
                progress=gr.Progress()):
    if video_path is None:
        raise gr.Error("Please upload a video first.")
    check_video(video_path)
    weights = find_weights(detector)

    total_frames, _, width, height = video_info(video_path)
    tracker_name, full = TRACKERS[tracker]
    direction = LINE_DIRECTIONS[line_direction]
    position = line_position * (height if direction == "h" else width)

    work_dir = tempfile.mkdtemp(prefix="tracking_")
    tracked_video = os.path.join(work_dir, "tracked.mp4")

    def show_progress(frames_done):
        if total_frames > 0:
            progress(min(frames_done / total_frames, 1.0) * 0.9,
                     desc=f"Tracking frame {frames_done} of {total_frames}")

    try:
        result = tracking.run_tracking(
            source=video_path, weights=weights, tracker=tracker_name, out_dir=work_dir,
            video_path=tracked_video, conf=conf, progress=show_progress, bytetrack_full=full,
        )
    except (FileNotFoundError, ValueError) as error:
        raise gr.Error(str(error))
    except Exception as error:
        raise gr.Error(f"Something went wrong while tracking: {error}")

    # Counting (same functions as the counting test of issue 19)
    progress(0.92, desc="Counting people")
    tracks = counting.tracks_to_frame(result["tracks"])
    events = counting.crossing_events(tracks, direction, position)
    n_in = sum(1 for e in events if e[2] == "in")
    n_out = len(events) - n_in
    filtered = counting.filtered_count(tracks, MIN_TRACK_FRAMES)
    raw = counting.raw_count(tracks)

    # Video with the counting line, then a browser-friendly copy
    progress(0.95, desc="Preparing the video")
    shown_video = tracked_video
    if result["video_path"]:
        shown_video = draw_counting_overlay(result["video_path"],
                                            os.path.join(work_dir, "tracked_line.mp4"),
                                            events, direction, position)
        shown_video = to_browser_video(shown_video)

    fps_video = video_info(video_path)[1]
    chart, peak, average = crowd_chart(tracks, result["n_frames"], fps_video)
    heatmap = walking_heatmap(video_path, tracks, direction, position)
    csv_files = write_csv_files(work_dir, events, tracks, result["n_frames"], fps_video)

    counts_md = (
        f"### People crossing the line: **{n_in + n_out}**  (in {n_in}, out {n_out})\n"
        f"Tracked people (seen for at least {MIN_TRACK_FRAMES} frames): **{filtered}**  ·  "
        f"Raw track IDs: {raw}  ·  Peak in view: {peak}  ·  "
        f"Average speed: {result['avg_fps']:.1f} FPS\n\n"
        "The line-crossing count is the most reliable visitor count in our tests. "
        "The raw ID count is usually too high, because a person who is hidden for a moment "
        "can come back with a new ID."
    )

    summary = pd.DataFrame({
        "Item": ["Detector", "Tracker", "Confidence threshold", "Counting line",
                 "Frames processed", "Crossed the line (in / out)", "Tracked people (15+ frames)",
                 "Raw track IDs", "Peak / average people in view", "Average FPS"],
        "Value": [detector, tracker, f"{conf:.2f}",
                  f"{'horizontal' if direction == 'h' else 'vertical'}, at {line_position:.0%}",
                  str(result["n_frames"]), f"{n_in + n_out} ({n_in} / {n_out})", str(filtered),
                  str(raw), f"{peak} / {average:.1f}", f"{result['avg_fps']:.1f}"],
    })
    progress(1.0)
    return shown_video, counts_md, chart, heatmap, summary, csv_files


# ---------------------------------------------------------------------------
# Interface
# ---------------------------------------------------------------------------
with gr.Blocks(title="Pedestrian Monitoring in Shopping Complexes") as demo:
    gr.Markdown(
        "# Pedestrian Monitoring in Shopping Complexes\n"
        "Detect, track and count people in a video with YOLO11 and DeepSORT or ByteTrack. "
        "Upload a video, choose the settings and place the counting line across the walkway, "
        "then click **Run**."
    )
    with gr.Row():
        with gr.Column(scale=1):
            video_in = gr.Video(label="Input video")
            detector_in = gr.Dropdown(list(DETECTORS), value=list(DETECTORS)[0], label="Detector")
            tracker_in = gr.Dropdown(list(TRACKERS), value=list(TRACKERS)[0], label="Tracker")
            conf_in = gr.Slider(0.1, 0.9, value=tracking.CONF_THRESHOLD, step=0.05,
                                label="Confidence threshold",
                                info="0.40 is the value used in all our experiments")
            with gr.Group():
                direction_in = gr.Radio(list(LINE_DIRECTIONS), value=list(LINE_DIRECTIONS)[0],
                                        label="Counting line")
                position_in = gr.Slider(0.05, 0.95, value=0.5, step=0.05, label="Line position",
                                        info="Share of the image height (horizontal) or width (vertical)")
            run_btn = gr.Button("Run", variant="primary")
            if os.path.exists(EXAMPLE_VIDEO):
                gr.Examples(examples=[[EXAMPLE_VIDEO]], inputs=[video_in], label="Example video")
        with gr.Column(scale=2):
            video_out = gr.Video(label="Tracked video (yellow line = counting line)")
            counts_out = gr.Markdown()
            with gr.Row():
                chart_out = gr.Plot(label="People in view over time")
                heatmap_out = gr.Image(label="Where people walk (red = busiest)", type="numpy")
            summary_out = gr.Dataframe(label="Summary", headers=["Item", "Value"])
            files_out = gr.File(label="Download the counts (CSV)", file_count="multiple")

    run_btn.click(track_video,
                  inputs=[video_in, detector_in, tracker_in, conf_in, direction_in, position_in],
                  outputs=[video_out, counts_out, chart_out, heatmap_out, summary_out, files_out])

if __name__ == "__main__":
    # In Colab a public link is needed to open the app from your own browser.
    demo.launch(share=IN_COLAB)
