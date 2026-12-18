"""Convert MOT17 ground truth to YOLO format.

Input (original MOT17 layout):
    <mot_root>/train/MOT17-02-FRCNN/seqinfo.ini
    <mot_root>/train/MOT17-02-FRCNN/img1/000001.jpg
    <mot_root>/train/MOT17-02-FRCNN/gt/gt.txt

Output (one folder per sequence, so issue 03 can split by sequence by moving whole folders):
    <out_root>/images/MOT17-02-FRCNN/MOT17-02-FRCNN_000001.jpg
    <out_root>/labels/MOT17-02-FRCNN/MOT17-02-FRCNN_000001.txt

Each label line is: class centre_x centre_y width height (all normalised to 0-1).

Usage:
    python src/convert_mot17_to_yolo.py --mot-root data/MOT17 --out-root data/mot17_yolo
"""

import argparse
import configparser
import csv
import shutil
from pathlib import Path

PERSON_CLASS = 0          # the only YOLO class in this project
MOT_PEDESTRIAN = 1        # class number of "pedestrian" in MOT17
HEAVY_OCCLUSION = 0.25    # only used to report how many boxes are mostly hidden


def read_seqinfo(seq_dir):
    """Return image width, image height and number of frames from seqinfo.ini."""
    info = configparser.ConfigParser()
    if not info.read(seq_dir / "seqinfo.ini"):
        raise FileNotFoundError(f"seqinfo.ini not found in {seq_dir}")
    s = info["Sequence"]
    return int(s["imWidth"]), int(s["imHeight"]), int(s["seqLength"])


def mot_box_to_yolo(x, y, w, h, img_w, img_h):
    """Convert a MOT box (left, top, width, height in pixels) to a normalised YOLO box.

    MOT17 boxes may extend outside the image when a person is partly out of view.
    YOLO rejects such labels, so the box is cut at the image border first.
    Returns None if nothing of the box is inside the image.
    """
    x1, y1 = max(0.0, x), max(0.0, y)
    x2, y2 = min(float(img_w), x + w), min(float(img_h), y + h)
    if x2 <= x1 or y2 <= y1:
        return None
    return ((x1 + x2) / 2 / img_w, (y1 + y2) / 2 / img_h,
            (x2 - x1) / img_w, (y2 - y1) / img_h)


def convert_sequence(seq_dir, out_root):
    """Convert one sequence and return a dictionary of counts."""
    seq = seq_dir.name
    img_w, img_h, n_frames = read_seqinfo(seq_dir)

    # Every frame gets a list, so frames without people still get an (empty) label file
    labels = {frame: [] for frame in range(1, n_frames + 1)}
    rows = kept = clipped = outside = occluded = 0

    # gt.txt columns: frame, id, left, top, width, height, flag, class, visibility
    with open(seq_dir / "gt" / "gt.txt", newline="") as f:
        for row in csv.reader(f):
            if not row:
                continue
            rows += 1
            frame = int(row[0])
            x, y, w, h = (float(v) for v in row[2:6])
            flag, cls, visibility = int(float(row[6])), int(float(row[7])), float(row[8])
            if flag != 1 or cls != MOT_PEDESTRIAN:
                continue
            box = mot_box_to_yolo(x, y, w, h, img_w, img_h)
            if box is None:
                outside += 1
                continue
            if x < 0 or y < 0 or x + w > img_w or y + h > img_h:
                clipped += 1
            if visibility < HEAVY_OCCLUSION:
                occluded += 1
            labels[frame].append(f"{PERSON_CLASS} " + " ".join(f"{v:.6f}" for v in box))
            kept += 1

    img_out = out_root / "images" / seq
    lbl_out = out_root / "labels" / seq
    img_out.mkdir(parents=True, exist_ok=True)
    lbl_out.mkdir(parents=True, exist_ok=True)

    for frame, lines in labels.items():
        src = seq_dir / "img1" / f"{frame:06d}.jpg"
        if not src.exists():
            raise FileNotFoundError(f"Missing image: {src}")
        name = f"{seq}_{frame:06d}"
        shutil.copyfile(src, img_out / f"{name}.jpg")
        (lbl_out / f"{name}.txt").write_text("".join(line + "\n" for line in lines))

    return {
        "sequence": seq,
        "width": img_w,
        "height": img_h,
        "frames": n_frames,
        "empty_frames": sum(not lines for lines in labels.values()),
        "gt_rows": rows,
        "boxes_kept": kept,
        "boxes_clipped": clipped,
        "boxes_outside_image": outside,
        "boxes_visibility_below_0.25": occluded,
        "boxes_per_frame": round(kept / n_frames, 1),
    }


def convert_dataset(mot_root, out_root, detector="FRCNN"):
    """Convert all training sequences of one detector variant. Returns a list of counts.

    MOT17 stores every video three times (DPM, FRCNN, SDP) with identical images and
    ground truth. Only one variant is used, otherwise every image would be duplicated.
    """
    mot_root, out_root = Path(mot_root), Path(out_root)
    if (out_root / "images" / "train").exists():
        raise RuntimeError(f"{out_root} is already split into train/val/test (issue 03). "
                           "Converting again would add duplicate images.")
    seq_dirs = sorted((mot_root / "train").glob(f"MOT17-*-{detector}"))
    if not seq_dirs:
        raise FileNotFoundError(f"No MOT17-*-{detector} folders in {mot_root / 'train'}")

    stats = []
    for seq_dir in seq_dirs:
        row = convert_sequence(seq_dir, out_root)
        print(f"{row['sequence']}: {row['frames']} frames, {row['boxes_kept']} boxes")
        stats.append(row)
    print(f"Total: {len(stats)} sequences, {sum(r['frames'] for r in stats)} frames, "
          f"{sum(r['boxes_kept'] for r in stats)} boxes")
    return stats


def save_stats(stats, csv_path):
    """Save the per-sequence counts as a CSV table."""
    with open(csv_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(stats[0]))
        writer.writeheader()
        writer.writerows(stats)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Convert MOT17 ground truth to YOLO format")
    parser.add_argument("--mot-root", required=True, help="folder that contains train/")
    parser.add_argument("--out-root", required=True, help="output folder for images/ and labels/")
    parser.add_argument("--stats-csv", help="optional CSV file for the per-sequence counts")
    args = parser.parse_args()

    result = convert_dataset(args.mot_root, args.out_root)
    if args.stats_csv:
        save_stats(result, args.stats_csv)
