"""
Reusable pedestrian tracking module (issue 07).

One function, run_tracking(), runs YOLO detection followed by either
DeepSORT or ByteTrack on a video file or an image sequence, and returns
the tracks, the unique person count and the average FPS.

Both trackers use the SAME detector weights, the SAME confidence threshold,
the SAME image size and the SAME lost-track memory (30 frames), so the only
thing that changes between two runs is the tracker itself.

Optional "full ByteTrack" (issue 18): run_tracking(..., tracker="bytetrack", bytetrack_full=True)
lets the detector pass boxes down to confidence 0.1 to ByteTrack. ByteTrack still starts and
first-matches tracks only with boxes of at least CONF_THRESHOLD (0.40) and uses the boxes between
0.1 and 0.40 only in its second matching step. The default (bytetrack_full=False) is unchanged.

Results can be saved in MOTChallenge format:
    frame,id,x,y,w,h,conf,-1,-1,-1
"""

import configparser
import glob
import os
import random
import time

import cv2
import numpy as np

# ---------------------------------------------------------------------------
# Settings shared by every experiment (change them here only)
# ---------------------------------------------------------------------------
TRACKERS = ("deepsort", "bytetrack")

CONF_THRESHOLD = 0.40   # minimum detection confidence (same for both trackers)
IMG_SIZE = 640
SEED = 42
PERSON_CLASS = 0        # COCO / our fine-tuned single class: 0 = person

# Lost tracks are kept alive for this many frames (DeepSORT max_age = ByteTrack track_buffer)
MAX_LOST_FRAMES = 30

# DeepSORT only
DS_N_INIT = 3           # detections needed before a track is confirmed
DS_MAX_COSINE = 0.2     # appearance matching threshold

# ByteTrack only (Ultralytics defaults, except the ones tied to CONF_THRESHOLD)
BT_LOW_THRESH = 0.1
BT_MATCH_THRESH = 0.8

IMAGE_EXTENSIONS = (".jpg", ".jpeg", ".png", ".bmp")


# ---------------------------------------------------------------------------
# Reading frames
# ---------------------------------------------------------------------------
def _video_frames(path, max_frames=None):
    """Return (frame generator, source fps) for a video file."""
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        raise ValueError(f"Cannot open video (unsupported or corrupted file): {path}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0

    def gen():
        n = 0
        while True:
            ok, frame = cap.read()
            if not ok or (max_frames and n >= max_frames):
                break
            n += 1
            yield n, frame
        cap.release()

    return gen(), fps


def _image_sequence_frames(folder, max_frames=None):
    """Return (frame generator, source fps) for a MOT17 sequence or a folder of images.

    A MOT17 sequence folder has img1/ and seqinfo.ini. Any other folder is read
    directly and the frame number is the position in the sorted file list.
    """
    img_dir = os.path.join(folder, "img1") if os.path.isdir(os.path.join(folder, "img1")) else folder
    files = sorted(f for f in glob.glob(os.path.join(img_dir, "*"))
                   if f.lower().endswith(IMAGE_EXTENSIONS))
    if not files:
        raise ValueError(f"No image files found in {img_dir}")
    if max_frames:
        files = files[:max_frames]

    fps = 30.0
    ini = os.path.join(folder, "seqinfo.ini")
    if os.path.exists(ini):
        info = configparser.ConfigParser()
        info.read(ini)
        fps = float(info["Sequence"]["frameRate"])

    def gen():
        for i, f in enumerate(files, start=1):
            stem = os.path.splitext(os.path.basename(f))[0]
            frame_no = int(stem) if stem.isdigit() else i      # MOT17 names are 000001.jpg ...
            yield frame_no, cv2.imread(f)

    return gen(), fps


def open_source(source, max_frames=None):
    """Open a video file or an image-sequence folder."""
    if not os.path.exists(source):
        raise FileNotFoundError(f"Input not found: {source}")
    if os.path.isdir(source):
        return _image_sequence_frames(source, max_frames)
    return _video_frames(source, max_frames)


# ---------------------------------------------------------------------------
# Trackers
# ---------------------------------------------------------------------------
def _write_bytetrack_config(path, conf):
    """Write an Ultralytics ByteTrack config that matches our shared settings."""
    text = (
        "tracker_type: bytetrack\n"
        f"track_high_thresh: {conf}\n"
        f"track_low_thresh: {BT_LOW_THRESH}\n"
        f"new_track_thresh: {conf}\n"
        f"track_buffer: {MAX_LOST_FRAMES}\n"
        f"match_thresh: {BT_MATCH_THRESH}\n"
        "fuse_score: True\n"
    )
    with open(path, "w") as f:
        f.write(text)
    return path


class _DeepSortRunner:
    """YOLO detector + DeepSORT (deep_sort_realtime)."""

    def __init__(self, model, conf, imgsz, device):
        import torch
        from deep_sort_realtime.deepsort_tracker import DeepSort
        self.model, self.conf, self.imgsz, self.device = model, conf, imgsz, device
        use_gpu = torch.cuda.is_available()

        # deep_sort_realtime ships its MobileNet weights in an old file format. Newer PyTorch
        # versions refuse to load it unless weights_only=False. The file comes with the
        # package, so we allow it only while the tracker is being created.
        original_load = torch.load
        torch.load = lambda *a, **k: original_load(*a, **{**k, "weights_only": False})
        try:
            self.tracker = DeepSort(max_age=MAX_LOST_FRAMES, n_init=DS_N_INIT,
                                    max_cosine_distance=DS_MAX_COSINE, embedder="mobilenet",
                                    half=use_gpu, embedder_gpu=use_gpu)
        finally:
            torch.load = original_load

    def update(self, frame):
        """Return a list of (track_id, x, y, w, h, conf) for this frame."""
        res = self.model.predict(frame, classes=[PERSON_CLASS], conf=self.conf,
                                 imgsz=self.imgsz, device=self.device, verbose=False)[0]
        dets = []
        for (x1, y1, x2, y2), s in zip(res.boxes.xyxy.cpu().numpy(), res.boxes.conf.cpu().numpy()):
            dets.append(([float(x1), float(y1), float(x2 - x1), float(y2 - y1)], float(s), "person"))
        out = []
        for t in self.tracker.update_tracks(dets, frame=frame):
            if not t.is_confirmed() or t.time_since_update > 0:
                continue
            x, y, w, h = t.to_ltwh()
            score = t.det_conf if getattr(t, "det_conf", None) is not None else 1.0
            out.append((int(t.track_id), float(x), float(y), float(w), float(h), float(score)))
        return out


class _ByteTrackRunner:
    """YOLO detector + ByteTrack (built into Ultralytics)."""

    def __init__(self, model, conf, imgsz, device, config_path, detect_conf=None):
        # conf        : the confidence written into the ByteTrack config as track_high_thresh and
        #               new_track_thresh (tracks start and are first-matched with these boxes)
        # detect_conf : lowest confidence the detector passes to the tracker. None = conf (default).
        #               Full ByteTrack uses BT_LOW_THRESH so the second matching step gets boxes.
        self.model, self.conf, self.imgsz, self.device = model, conf, imgsz, device
        self.config_path = config_path
        self.detect_conf = conf if detect_conf is None else detect_conf

    def update(self, frame):
        res = self.model.track(frame, persist=True, tracker=self.config_path,
                               classes=[PERSON_CLASS], conf=self.detect_conf, imgsz=self.imgsz,
                               device=self.device, verbose=False)[0]
        out = []
        if res.boxes is None or res.boxes.id is None:
            return out
        for (x1, y1, x2, y2), tid, s in zip(res.boxes.xyxy.cpu().numpy(),
                                            res.boxes.id.int().cpu().numpy(),
                                            res.boxes.conf.cpu().numpy()):
            out.append((int(tid), float(x1), float(y1), float(x2 - x1), float(y2 - y1), float(s)))
        return out


# ---------------------------------------------------------------------------
# Drawing
# ---------------------------------------------------------------------------
def _id_color(track_id):
    rng = np.random.default_rng(int(track_id))
    return tuple(int(c) for c in rng.integers(60, 255, size=3))


def _draw(frame, tracks, n_unique):
    for tid, x, y, w, h, _ in tracks:
        c = _id_color(tid)
        cv2.rectangle(frame, (int(x), int(y)), (int(x + w), int(y + h)), c, 2)
        cv2.putText(frame, f"ID {tid}", (int(x), max(int(y) - 6, 12)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, c, 2)
    cv2.putText(frame, f"Unique people: {n_unique}", (15, 35),
                cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2)


# ---------------------------------------------------------------------------
# Main function
# ---------------------------------------------------------------------------
def run_tracking(source, weights, tracker, out_dir=None, seq_name=None, video_path=None,
                 conf=CONF_THRESHOLD, imgsz=IMG_SIZE, max_frames=None, device=None,
                 progress=None, bytetrack_full=False):
    """Detect and track pedestrians with YOLO + DeepSORT or YOLO + ByteTrack.

    Parameters
    ----------
    source     : path to a video file, or to an image-sequence folder (e.g. a MOT17 sequence)
    weights    : YOLO weights, e.g. "yolo11n.pt" or ".../yolo_nano_best.pt"
    tracker    : "deepsort" or "bytetrack"
    out_dir    : folder for the MOT-format result file (None = do not write a file)
    seq_name   : name of the result file (default: name of the source)
    video_path : where to save the annotated video (None = do not save a video)
    conf       : detection confidence threshold (same for both trackers)
    imgsz      : YOLO input size
    max_frames : stop after this many frames (None = whole input)
    device     : "cpu", "0", ... (None = let Ultralytics choose)
    progress   : optional function called as progress(frames_done)
    bytetrack_full : ByteTrack only. False (default) = the tracker only gets boxes with confidence
                 of at least `conf`. True = the detector passes boxes down to BT_LOW_THRESH (0.1);
                 ByteTrack still starts and first-matches tracks with boxes of at least `conf`
                 and uses the lower boxes only in its second matching step (issue 18).

    Returns
    -------
    dict with keys:
        tracks        list of (frame, id, x, y, w, h, conf)
        unique_count  number of different track IDs
        avg_fps       frames per second for detection + tracking (drawing and
                      video writing are not timed)
        n_frames      frames processed
        mot_file      path of the MOT result file (or None)
        video_path    path of the annotated video (or None)
    """
    tracker = str(tracker).lower()
    if tracker not in TRACKERS:
        raise ValueError(f"tracker must be one of {TRACKERS}, got '{tracker}'")
    if bytetrack_full and tracker != "bytetrack":
        raise ValueError("bytetrack_full=True only works with tracker='bytetrack'")

    random.seed(SEED)
    np.random.seed(SEED)

    from ultralytics import YOLO
    import torch
    torch.manual_seed(SEED)

    frames, src_fps = open_source(source, max_frames)
    # A fresh model object per run, so ByteTrack never carries state over from an earlier run
    model = YOLO(weights)

    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    if tracker == "deepsort":
        runner = _DeepSortRunner(model, conf, imgsz, device)
    else:
        cfg_dir = out_dir or os.getcwd()
        cfg = _write_bytetrack_config(os.path.join(cfg_dir, "bytetrack_config.yaml"), conf)
        runner = _ByteTrackRunner(model, conf, imgsz, device, cfg,
                                  detect_conf=min(BT_LOW_THRESH, conf) if bytetrack_full else None)

    all_tracks, unique_ids = [], set()
    writer = None
    n_frames, total_time = 0, 0.0

    try:
        for frame_no, frame in frames:
            if frame is None:               # unreadable image in a sequence
                continue
            t0 = time.perf_counter()
            frame_tracks = runner.update(frame)
            total_time += time.perf_counter() - t0
            n_frames += 1

            for tid, x, y, w, h, s in frame_tracks:
                unique_ids.add(tid)
                all_tracks.append((frame_no, tid, x, y, w, h, s))

            if video_path:
                _draw(frame, frame_tracks, len(unique_ids))
                if writer is None:
                    os.makedirs(os.path.dirname(video_path) or ".", exist_ok=True)
                    fh, fw = frame.shape[:2]
                    writer = cv2.VideoWriter(video_path, cv2.VideoWriter_fourcc(*"mp4v"),
                                             src_fps, (fw, fh))
                writer.write(frame)

            if progress:
                progress(n_frames)
    finally:
        if writer is not None:
            writer.release()

    if n_frames == 0:
        raise ValueError("No frames could be read from the input.")

    mot_file = None
    if out_dir:
        name = seq_name or os.path.splitext(os.path.basename(os.path.normpath(source)))[0]
        mot_file = os.path.join(out_dir, f"{name}.txt")
        with open(mot_file, "w") as f:
            for fr, tid, x, y, w, h, s in all_tracks:
                f.write(f"{fr},{tid},{x:.2f},{y:.2f},{w:.2f},{h:.2f},{s:.2f},-1,-1,-1\n")

    return {
        "tracks": all_tracks,
        "unique_count": len(unique_ids),
        "avg_fps": n_frames / total_time if total_time > 0 else 0.0,
        "n_frames": n_frames,
        "mot_file": mot_file,
        "video_path": video_path if (video_path and writer is not None) else None,
    }
