"""
Confidence intervals for the tracking results (issue 24).

Every configuration was run once on two test videos, so a difference of 1-2 points
between two configurations may be chance. This module estimates how much MOTA and
IDF1 would vary if the test videos had contained other, similar stretches of video.

Method: paired block bootstrap over frames.
  1. Score every configuration once, exactly like src/evaluation.py (same ground-truth
     filter, IoU >= 0.5), and split the errors into per-frame counts:
       MOTA : missed people (FN), false positives (FP), ID switches and ground-truth boxes
       IDF1 : identity true positives (IDTP), ground-truth boxes and predicted boxes,
              using one global ID matching per video (as in the IDF1 definition)
  2. Cut each test video into blocks of BLOCK frames (default 30 frames = 1 second),
     because neighbouring frames are not independent.
  3. Draw blocks with replacement, separately for each video, so that every resample
     keeps the same number of blocks per video. The SAME blocks are used for every
     configuration (paired), so the difference between two configurations is measured
     on identical video content.
  4. Recompute MOTA and IDF1 from the summed counts. Repeat N_BOOT times. The 2.5% and
     97.5% percentiles give a 95% interval.

The global ID matching of IDF1 is kept fixed while resampling, so the IDF1 interval
is slightly too narrow; the MOTA interval has no such approximation.
"""

import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment

from src import evaluation as ev

BLOCK = 30
N_BOOT = 2000
SEED = 0


def _iou(a, b):
    """IoU matrix between boxes a (n,4) and b (m,4) given as x, y, w, h."""
    if len(a) == 0 or len(b) == 0:
        return np.zeros((len(a), len(b)))
    ax2, ay2 = a[:, 0] + a[:, 2], a[:, 1] + a[:, 3]
    bx2, by2 = b[:, 0] + b[:, 2], b[:, 1] + b[:, 3]
    iw = np.clip(np.minimum(ax2[:, None], bx2[None]) - np.maximum(a[:, 0][:, None], b[:, 0][None]), 0, None)
    ih = np.clip(np.minimum(ay2[:, None], by2[None]) - np.maximum(a[:, 1][:, None], b[:, 1][None]), 0, None)
    inter = iw * ih
    union = (a[:, 2] * a[:, 3])[:, None] + (b[:, 2] * b[:, 3])[None] - inter
    return inter / np.maximum(union, 1e-9)


def per_frame_counts(gt_path, hyp_path, iou_threshold=ev.IOU_THRESHOLD):
    """Per-frame error counts of one configuration on one video.

    Returns a DataFrame indexed by frame with columns
    GT, FN, FP, IDSW (for MOTA) and IDTP, HYP (for IDF1).
    """
    gt = ev.load_mot_file(gt_path, is_gt=True)
    hyp = ev.load_mot_file(hyp_path, is_gt=False)
    n_frames = int(max(gt["frame"].max(), hyp["frame"].max() if len(hyp) else 0))
    frames = np.arange(1, n_frames + 1)

    # MOTA parts: the same motmetrics matching as the main evaluation
    acc = ev.build_accumulator(gt, hyp, iou_threshold)
    events = acc.mot_events.reset_index()
    counts = pd.crosstab(events["FrameId"], events["Type"]).reindex(frames, fill_value=0)
    out = pd.DataFrame(index=frames)
    for col, typ in [("FN", "MISS"), ("FP", "FP"), ("IDSW", "SWITCH"), ("MATCH", "MATCH")]:
        out[col] = counts[typ] if typ in counts else 0
    out["GT"] = out["MATCH"] + out["IDSW"] + out["FN"]

    # IDF1 parts: one global assignment of ground-truth IDs to predicted IDs per video
    gt_ids, hyp_ids = np.unique(gt["id"]), np.unique(hyp["id"])
    gi = {v: i for i, v in enumerate(gt_ids)}
    hi = {v: i for i, v in enumerate(hyp_ids)}
    overlap = np.zeros((len(gt_ids), len(hyp_ids)))
    pairs_by_frame = {}
    gt_by_frame = {f: g for f, g in gt.groupby("frame")}
    hyp_by_frame = {f: h for f, h in hyp.groupby("frame")}
    for fr in frames:
        g = gt_by_frame.get(fr)
        h = hyp_by_frame.get(fr)
        if g is None or h is None:
            continue
        good = _iou(g[ev.BOX].values.astype(float), h[ev.BOX].values.astype(float)) >= iou_threshold
        r, c = np.nonzero(good)
        gidx = np.array([gi[v] for v in g["id"].values])[r]
        hidx = np.array([hi[v] for v in h["id"].values])[c]
        np.add.at(overlap, (gidx, hidx), 1)
        pairs_by_frame[fr] = (gidx, hidx)
    rows, cols = linear_sum_assignment(-overlap)
    assigned = np.full(len(gt_ids), -1)
    assigned[rows] = cols
    idtp = np.zeros(len(frames), dtype=int)
    for fr, (gidx, hidx) in pairs_by_frame.items():
        idtp[fr - 1] = int(np.sum(assigned[gidx] == hidx))
    out["IDTP"] = idtp
    out["HYP"] = hyp.groupby("frame").size().reindex(frames, fill_value=0).values
    return out


def scores(c):
    """MOTA and IDF1 (percent) from summed counts (works on 1-D or bootstrap 2-D arrays)."""
    mota = 100 * (1 - (c["FN"] + c["FP"] + c["IDSW"]) / c["GT"])
    idf1 = 100 * 2 * c["IDTP"] / (c["GT"] + c["HYP"])
    return mota, idf1


def block_bootstrap(frame_tables, block=BLOCK, n_boot=N_BOOT, seed=SEED):
    """Paired block bootstrap.

    frame_tables : {config: {video: per-frame DataFrame}} (all configs have the same videos)
    Returns {config: {"MOTA": array(n_boot), "IDF1": array(n_boot)}}
    """
    rng = np.random.default_rng(seed)
    configs = list(frame_tables)
    videos = list(frame_tables[configs[0]])
    cols = ["GT", "FN", "FP", "IDSW", "IDTP", "HYP"]

    # block sums per config and video: array (n_blocks, n_cols)
    block_sums = {cfg: {} for cfg in configs}
    for v in videos:
        n = len(frame_tables[configs[0]][v])
        edges = np.arange(0, n, block)
        for cfg in configs:
            arr = frame_tables[cfg][v][cols].values
            block_sums[cfg][v] = np.add.reduceat(arr, edges, axis=0)

    # the same block draws for every configuration
    draws = {v: rng.integers(0, len(block_sums[configs[0]][v]), size=(n_boot, len(block_sums[configs[0]][v])))
             for v in videos}
    result = {}
    for cfg in configs:
        total = sum(block_sums[cfg][v][draws[v]].sum(axis=1) for v in videos)   # (n_boot, n_cols)
        mota, idf1 = scores({c: total[:, i] for i, c in enumerate(cols)})
        result[cfg] = {"MOTA": mota, "IDF1": idf1}
    return result


def interval_table(frame_tables, boot):
    """95% interval of MOTA and IDF1 for each configuration."""
    rows = []
    for cfg, tables in frame_tables.items():
        total = pd.concat(tables.values()).sum()
        mota, idf1 = scores(total)
        rows.append({"config": cfg,
                     "MOTA": round(mota, 1),
                     "MOTA_low": round(np.percentile(boot[cfg]["MOTA"], 2.5), 1),
                     "MOTA_high": round(np.percentile(boot[cfg]["MOTA"], 97.5), 1),
                     "IDF1": round(idf1, 1),
                     "IDF1_low": round(np.percentile(boot[cfg]["IDF1"], 2.5), 1),
                     "IDF1_high": round(np.percentile(boot[cfg]["IDF1"], 97.5), 1)})
    return pd.DataFrame(rows)


def difference_table(frame_tables, boot, comparisons):
    """95% interval of the difference A - B for each (A, B) pair.

    'share_above_0' is the share of resamples in which A is better than B.
    A difference is called clear when its interval does not contain 0.
    """
    rows = []
    for a, b in comparisons:
        for metric in ["MOTA", "IDF1"]:
            ta = scores(pd.concat(frame_tables[a].values()).sum())
            tb = scores(pd.concat(frame_tables[b].values()).sum())
            obs = (ta[0] - tb[0]) if metric == "MOTA" else (ta[1] - tb[1])
            d = boot[a][metric] - boot[b][metric]
            lo, hi = np.percentile(d, [2.5, 97.5])
            rows.append({"A": a, "B": b, "metric": metric, "difference": round(obs, 1),
                         "low": round(lo, 1), "high": round(hi, 1),
                         "share_A_better": round(float(np.mean(d > 0)), 3),
                         "clear": bool(lo > 0 or hi < 0)})
    return pd.DataFrame(rows)


# The comparisons discussed in the report: detector size, tracker type, full ByteTrack
COMPARISONS = [
    ("small_deepsort", "nano_deepsort"),
    ("small_bytetrack", "nano_bytetrack"),
    ("small_bytetrack_full", "nano_bytetrack_full"),
    ("nano_bytetrack", "nano_deepsort"),
    ("small_bytetrack", "small_deepsort"),
    ("nano_bytetrack_full", "nano_bytetrack"),
    ("small_bytetrack_full", "small_bytetrack"),
    ("small_bytetrack_full", "small_deepsort"),
]
