"""
Gradio app for pedestrian detection and tracking.

Planned features:
- Upload a video
- Choose detector (YOLO nano / small) and tracker (DeepSORT / ByteTrack)
- Output: annotated video with IDs, unique person count, average FPS
- Clear error message for invalid input
"""

import gradio as gr


def track_video(video_path, detector, tracker):
    if video_path is None:
        raise gr.Error("Please upload a video first.")
    # Detection + tracking pipeline will be connected here.
    return video_path, 0, 0.0


demo = gr.Interface(
    fn=track_video,
    inputs=[
        gr.Video(label="Input Video"),
        gr.Dropdown(["YOLO nano", "YOLO small"], value="YOLO nano", label="Detector"),
        gr.Dropdown(["DeepSORT", "ByteTrack"], value="DeepSORT", label="Tracker"),
    ],
    outputs=[
        gr.Video(label="Tracked Video"),
        gr.Number(label="Unique Pedestrians"),
        gr.Number(label="Average FPS"),
    ],
    title="Pedestrian Monitoring with YOLO and DeepSORT",
)

if __name__ == "__main__":
    demo.launch()
