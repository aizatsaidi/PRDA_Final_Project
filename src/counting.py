"""
Visitor counting helpers (issue 19).

Three ways to count people from a table of tracks in MOTChallenge format
(columns: frame, id, x, y, w, h, ...). The same functions work for a tracker's
result file and for the MOT17 ground truth:

  1. raw_count       number of different track IDs (what the Gradio app shows)
  2. filtered_count  only IDs that were tracked for at least MIN_TRACK_FRAMES frames
  3. line_crossing   a virtual line; a person is counted when the bottom-centre of
                     their box moves from one side of the line to the other

Use src/evaluation.py load_mot_file() to read the files.
"""

import configparser
import os

import pandas as pd

MIN_TRACK_FRAMES = 15                  # about 0.5 s at 30 fps
LINE_FRACTIONS = (0.25, 0.50, 0.75)    # candidate line positions (share of image height or width)


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------
def tracks_to_frame(tracks):
    """Turn the 'tracks' list from tracking.run_tracking() into a table.

    Each item is (frame, id, x, y, w, h, conf)."""
    return pd.DataFrame(tracks, columns=["frame", "id", "x", "y", "w", "h", "conf"])


def read_image_size(seq_dir):
    """Read (width, height) of a MOT17 sequence from its seqinfo.ini file."""
    parser = configparser.ConfigParser()
    parser.read(os.path.join(seq_dir, "seqinfo.ini"))
    return int(parser["Sequence"]["imWidth"]), int(parser["Sequence"]["imHeight"])


def count_error(count, true_count):
    """Return (absolute error, percentage error) of a count against the true count."""
    absolute = abs(count - true_count)
    percent = 100.0 * absolute / true_count if true_count > 0 else float("nan")
    return absolute, round(percent, 1)


# ---------------------------------------------------------------------------
# Method 1 and 2: counting IDs
# ---------------------------------------------------------------------------
def raw_count(tracks):
    """Number of different track IDs."""
    if len(tracks) == 0:
        return 0
    return int(tracks["id"].nunique())


def filtered_count(tracks, min_frames=MIN_TRACK_FRAMES):
    """Number of IDs that appear in at least `min_frames` different frames."""
    if len(tracks) == 0:
        return 0
    frames_per_id = tracks.groupby("id")["frame"].nunique()
    return int((frames_per_id >= min_frames).sum())


# ---------------------------------------------------------------------------
# Method 3: line crossing
# ---------------------------------------------------------------------------
def line_crossing(tracks, orientation, position):
    """Count people who cross a virtual line.

    orientation : "h" = horizontal line (y = position), "v" = vertical line (x = position)
    position    : the line position in pixels

    The point that is checked is the centre of the bottom edge of the box.
    - Horizontal line: "in" = moving from above the line to below it, "out" = the opposite.
    - Vertical line:   "in" = moving from left to right, "out" = the opposite.
    Each ID is counted at most once per direction. total = in + out.
    """
    if len(tracks) == 0:
        return {"in": 0, "out": 0, "total": 0}

    px = tracks["x"] + tracks["w"] / 2           # bottom-centre of the box
    py = tracks["y"] + tracks["h"]
    value = py if orientation == "h" else px
    side = (value > position).astype(int) - (value < position).astype(int)   # -1, 0 or +1

    table = pd.DataFrame({"id": tracks["id"], "frame": tracks["frame"], "side": side})
    table = table.sort_values(["id", "frame"])

    counted_in, counted_out = set(), set()
    for track_id, group in table.groupby("id"):
        last_side = 0
        for s in group["side"]:
            if s == 0:                            # exactly on the line: wait for the next point
                continue
            if last_side == -1 and s == 1:
                counted_in.add(track_id)
            elif last_side == 1 and s == -1:
                counted_out.add(track_id)
            last_side = s

    return {"in": len(counted_in), "out": len(counted_out),
            "total": len(counted_in) + len(counted_out)}


def choose_line(gt_tracks, image_width, image_height, fractions=LINE_FRACTIONS):
    """Pick the line that most ground-truth people cross (use ground truth only).

    Tries horizontal lines at the given shares of the image height and vertical lines
    at the same shares of the image width.
    Returns (best_line, table). best_line is a dict with orientation, fraction and
    position (pixels); table lists every candidate with its crossing counts."""
    rows = []
    for orientation, size in (("h", image_height), ("v", image_width)):
        for fraction in fractions:
            position = fraction * size
            result = line_crossing(gt_tracks, orientation, position)
            rows.append({"orientation": orientation, "fraction": fraction,
                         "position": position, **result})
    table = pd.DataFrame(rows)
    best = table.sort_values("total", ascending=False, kind="stable").iloc[0]
    best_line = {"orientation": best["orientation"], "fraction": float(best["fraction"]),
                 "position": float(best["position"])}
    return best_line, table


# ---------------------------------------------------------------------------
# All three methods together
# ---------------------------------------------------------------------------
def count_all(tracks, line, min_frames=MIN_TRACK_FRAMES):
    """Apply the three methods. `line` is a dict with orientation and position."""
    crossing = line_crossing(tracks, line["orientation"], line["position"])
    return {"raw": raw_count(tracks),
            "filtered": filtered_count(tracks, min_frames),
            "line_in": crossing["in"],
            "line_out": crossing["out"],
            "line_total": crossing["total"]}

def crossing_events(tracks, orientation, position):
    """Like line_crossing(), but returns every counted crossing with its frame.

    Returns a list of (frame, id, direction) with direction "in" or "out", using the
    same rules as line_crossing() (bottom-centre point, each ID at most once per
    direction). Used by the Gradio app to show running counts on the video."""
    if len(tracks) == 0:
        return []
    px = tracks["x"] + tracks["w"] / 2
    py = tracks["y"] + tracks["h"]
    value = py if orientation == "h" else px
    side = (value > position).astype(int) - (value < position).astype(int)
    table = pd.DataFrame({"id": tracks["id"], "frame": tracks["frame"], "side": side})
    table = table.sort_values(["id", "frame"])

    events, seen = [], set()
    for track_id, group in table.groupby("id"):
        last_side = 0
        for frame, s in zip(group["frame"], group["side"]):
            if s == 0:
                continue
            direction = None
            if last_side == -1 and s == 1:
                direction = "in"
            elif last_side == 1 and s == -1:
                direction = "out"
            if direction and (track_id, direction) not in seen:
                seen.add((track_id, direction))
                events.append((int(frame), int(track_id), direction))
            last_side = s
    return sorted(events)
