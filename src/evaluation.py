"""
Tracking evaluation helpers (issue 09).

Scores MOT-format tracker output against MOT17 ground truth with `motmetrics`,
finds typical failure frames (ID switches, missed people) and draws them.

Scoring rules (the same as in the baseline notebook, issue 05):
  - Ground truth: only pedestrians (class 1) that MOT17 marks as "considered" (flag 1).
  - A prediction is correct when its IoU with a ground-truth box is at least 0.5.
  - Distractor classes (static persons, reflections, ...) are NOT ignored the way the
    official MOTChallenge tool does, so scores can be slightly lower than benchmark numbers.
"""

import os

import cv2
import numpy as np
import pandas as pd

# motmetrics 1.4 still calls np.asfarray, which was removed in NumPy 2.0
if not hasattr(np, "asfarray"):
    np.asfarray = lambda a, dtype=float: np.asarray(a, dtype=dtype)
import motmetrics as mm  # noqa: E402

IOU_THRESHOLD = 0.5
MOT_COLUMNS = ["frame", "id", "x", "y", "w", "h", "conf", "cls", "vis", "z"]
BOX = ["x", "y", "w", "h"]

# motmetrics name -> column name used in our tables
METRICS = {
    "mota": "MOTA",
    "idf1": "IDF1",
    "num_switches": "ID_switches",
    "num_false_positives": "FP",
    "num_misses": "FN",
    "precision": "Precision",
    "recall": "Recall",
    "mostly_tracked": "MT",
    "mostly_lost": "ML",
    "num_fragmentations": "Frag",
    "num_unique_objects": "GT_people",
    "num_frames": "Frames",
}
PERCENT_COLUMNS = ["MOTA", "IDF1", "Precision", "Recall"]


# ---------------------------------------------------------------------------
# Loading and scoring
# ---------------------------------------------------------------------------
def load_mot_file(path, is_gt=False):
    """Read a MOTChallenge text file (frame,id,x,y,w,h,conf,cls,vis,...).

    For ground truth, keep only pedestrians (class 1) that are marked as considered (flag 1).
    A prediction file may be empty (no tracks at all), which gives an empty table.
    """
    if not os.path.exists(path):
        raise FileNotFoundError(f"MOT file not found: {path}")
    if os.path.getsize(path) == 0:
        return pd.DataFrame(columns=MOT_COLUMNS)
    df = pd.read_csv(path, header=None)
    df = df.iloc[:, :10]
    df.columns = MOT_COLUMNS[:df.shape[1]]
    if is_gt:
        df = df[(df["cls"] == 1) & (df["conf"] == 1)]
    return df.reset_index(drop=True)


def build_accumulator(gt, hyp, iou_threshold=IOU_THRESHOLD):
    """Match predictions to ground truth frame by frame and return a motmetrics accumulator."""
    acc = mm.MOTAccumulator(auto_id=False)
    gt_by_frame = {f: g for f, g in gt.groupby("frame")}
    hyp_by_frame = {f: h for f, h in hyp.groupby("frame")}
    empty = gt.iloc[0:0]
    for fr in sorted(set(gt_by_frame) | set(hyp_by_frame)):
        g = gt_by_frame.get(fr, empty)
        h = hyp_by_frame.get(fr, empty)
        dist = mm.distances.iou_matrix(g[BOX].values, h[BOX].values, max_iou=1.0 - iou_threshold)
        acc.update(g["id"].values, h["id"].values, dist, frameid=int(fr))
    return acc


def score_sequences(pairs, iou_threshold=IOU_THRESHOLD, max_frame=None):
    """Score several sequences for ONE configuration.

    pairs     : dict {sequence name: (gt_path, hyp_path)}
    max_frame : only score frames up to this number. Use it when the tracker was run on
                the first N frames only (quick tests), otherwise every later frame would
                count as missed people. None = score the whole sequence.
    Returns (table, accumulators)
      table        : one row per sequence plus an OVERALL row (percent values for MOTA etc.)
      accumulators : dict {sequence name: accumulator} (needed to find failure frames)
    """
    if not pairs:
        raise ValueError("No sequences to score.")
    accs, names = {}, []
    for seq, (gt_path, hyp_path) in pairs.items():
        gt = load_mot_file(gt_path, is_gt=True)
        hyp = load_mot_file(hyp_path, is_gt=False)
        if max_frame:
            gt = gt[gt["frame"] <= max_frame]
            hyp = hyp[hyp["frame"] <= max_frame]
        if gt.empty:
            raise ValueError(f"No usable ground truth in {gt_path}")
        accs[seq] = build_accumulator(gt, hyp, iou_threshold)
        names.append(seq)

    mh = mm.metrics.create()
    summary = mh.compute_many(list(accs.values()), metrics=list(METRICS), names=names,
                              generate_overall=len(names) > 1)
    table = summary.rename(columns=METRICS)
    for col in PERCENT_COLUMNS:
        table[col] = (table[col] * 100).round(1)
    int_cols = ["ID_switches", "FP", "FN", "MT", "ML", "Frag", "GT_people", "Frames"]
    table[int_cols] = table[int_cols].round().astype(int)
    table.index.name = "sequence"
    return table.reset_index(), accs


# ---------------------------------------------------------------------------
# Failure examples
# ---------------------------------------------------------------------------
def find_failure_events(acc, gt, hyp, max_each=3, min_gap=30, small_height=80):
    """Pick typical failures from an accumulator.

    Returns a list of dicts: {"kind": "id_switch" | "missed_small", "frame": int, "gt_id": int}
      id_switch    : the tracker gave a known person a new ID
      missed_small : a small ground-truth person (box height below `small_height` px) that
                     no prediction matched
    Events closer than `min_gap` frames (for the same kind) are skipped so the examples differ.
    """
    ev = acc.mot_events.reset_index()          # columns: FrameId, Event, Type, OId, HId, D
    picked = []

    def choose(df, kind):
        last_frames = []
        for _, row in df.iterrows():
            fr = int(row["FrameId"])
            if any(abs(fr - f) < min_gap for f in last_frames):
                continue
            last_frames.append(fr)
            picked.append({"kind": kind, "frame": fr, "gt_id": int(row["OId"])})
            if len(last_frames) >= max_each:
                break

    switches = ev[ev["Type"] == "SWITCH"].sort_values("FrameId")
    choose(switches, "id_switch")

    misses = ev[ev["Type"] == "MISS"][["FrameId", "OId"]].copy()
    sizes = gt.rename(columns={"frame": "FrameId", "id": "OId"})[["FrameId", "OId", "h"]]
    misses = misses.merge(sizes, on=["FrameId", "OId"], how="left")
    misses = misses[misses["h"] < small_height].sort_values("FrameId")
    choose(misses, "missed_small")
    return picked


def _draw_boxes(img, gt_f, hyp_f, focus_gt_id=None):
    """Green = ground truth (with its ID), orange = tracker prediction (with its ID)."""
    for _, r in gt_f.iterrows():
        thick = 3 if focus_gt_id is not None and int(r["id"]) == focus_gt_id else 1
        p1, p2 = (int(r["x"]), int(r["y"])), (int(r["x"] + r["w"]), int(r["y"] + r["h"]))
        cv2.rectangle(img, p1, p2, (0, 200, 0), thick)
        cv2.putText(img, f"GT {int(r['id'])}", (p1[0], max(p1[1] - 4, 10)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 200, 0), 1)
    for _, r in hyp_f.iterrows():
        p1, p2 = (int(r["x"]), int(r["y"])), (int(r["x"] + r["w"]), int(r["y"] + r["h"]))
        cv2.rectangle(img, p1, p2, (0, 140, 255), 2)
        cv2.putText(img, f"ID {int(r['id'])}", (p1[0], p2[1] + 16),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 140, 255), 2)
    return img


def _crop_around(img, gt_row, pad_factor=3.0, min_size=240):
    """Crop a window around a ground-truth box so the failure is easy to see."""
    H, W = img.shape[:2]
    cx, cy = gt_row["x"] + gt_row["w"] / 2, gt_row["y"] + gt_row["h"] / 2
    size = int(max(min_size, pad_factor * max(gt_row["w"], gt_row["h"])))
    x1, y1 = int(max(0, min(cx - size / 2, W - size))), int(max(0, min(cy - size / 2, H - size)))
    return img[y1:y1 + size, x1:x1 + size].copy()


def save_failure_example(event, seq_dir, gt, hyp, out_path):
    """Save one failure example as a PNG.

    id_switch    : two panels, the frame before the switch and the frame where it happens.
    missed_small : one panel with the missed person highlighted (no orange box on them).
    Returns the saved path, or None if the frame image could not be read.
    """
    def frame_panel(fr):
        path = os.path.join(seq_dir, "img1", f"{fr:06d}.jpg")
        img = cv2.imread(path)
        if img is None:
            return None, None
        g = gt[gt["frame"] == fr]
        h = hyp[hyp["frame"] == fr]
        row = g[g["id"] == event["gt_id"]]
        if row.empty:
            return None, None
        img = _draw_boxes(img, g, h, focus_gt_id=event["gt_id"])
        return _crop_around(img, row.iloc[0]), fr

    frames = [event["frame"] - 1, event["frame"]] if event["kind"] == "id_switch" else [event["frame"]]
    panels = []
    for fr in frames:
        panel, _ = frame_panel(fr)
        if panel is None:
            continue
        label = f"frame {fr}" + (" (before)" if event["kind"] == "id_switch" and fr != event["frame"] else "")
        cv2.rectangle(panel, (0, 0), (panel.shape[1], 24), (0, 0, 0), -1)
        cv2.putText(panel, label, (6, 17), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)
        panels.append(panel)
    if not panels:
        return None
    size = min(p.shape[0] for p in panels)
    panels = [cv2.resize(p, (size, size)) for p in panels]
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    cv2.imwrite(out_path, np.hstack(panels))
    return out_path


# ---------------------------------------------------------------------------
# Plots
# ---------------------------------------------------------------------------
def plot_metric_bars(results, metric, out_path, ylabel, title=None, percent=False):
    """Bar chart of one metric for every configuration (results: DataFrame with a 'config' column)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(max(7, 1.1 * len(results)), 4.5))
    colors = ["#4C72B0", "#DD8452", "#55A868", "#C44E52", "#8172B3", "#937860", "#DA8BC3", "#8C8C8C"]
    bars = ax.bar(results["config"], results[metric], color=colors[:len(results)])
    for b, v in zip(bars, results[metric]):
        ax.text(b.get_x() + b.get_width() / 2, b.get_height(), f"{v:g}", ha="center", va="bottom", fontsize=9)
    ax.set_xlabel("Configuration (detector + tracker)")
    ax.set_ylabel(ylabel)
    ax.set_title(title or f"{metric} per configuration")
    if percent:
        ax.set_ylim(0, 100)
    ax.tick_params(axis="x", labelrotation=15)
    fig.tight_layout()
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    fig.savefig(out_path, dpi=150)
    plt.close(fig)
    return out_path
