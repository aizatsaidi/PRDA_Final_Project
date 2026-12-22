"""Split the converted MOT17 dataset into train / val / test by sequence (issue 03).

Whole sequence folders are moved, never single frames:
    images/MOT17-02-FRCNN/  ->  images/train/MOT17-02-FRCNN/
    labels/MOT17-02-FRCNN/  ->  labels/train/MOT17-02-FRCNN/

Neighbouring video frames are almost identical, so a random split by frame would put
near-copies of the training images in the test set (data leakage).

Usage:
    python src/split_dataset.py --yolo-root data/mot17_yolo
"""

import argparse
from pathlib import Path

# The one place where the split is defined. Other notebooks can import it:
#     from src.split_dataset import SPLIT
SPLIT = {
    "train": ["MOT17-02-FRCNN", "MOT17-04-FRCNN", "MOT17-05-FRCNN", "MOT17-13-FRCNN"],
    "val": ["MOT17-10-FRCNN"],
    "test": ["MOT17-09-FRCNN", "MOT17-11-FRCNN"],
}


def split_dataset(yolo_root, split=SPLIT):
    """Move every sequence folder into its split. Safe to run again if interrupted."""
    yolo_root = Path(yolo_root)

    # First check that every folder exists, so nothing is moved if something is missing
    moves = []
    for kind in ("images", "labels"):
        for name, sequences in split.items():
            for seq in sequences:
                source = yolo_root / kind / seq
                target = yolo_root / kind / name / seq
                if source.exists() and target.exists():
                    raise RuntimeError(f"{seq} exists both in {source.parent} and {target.parent}")
                if not source.exists() and not target.exists():
                    raise FileNotFoundError(f"{seq} not found in {yolo_root / kind}. Run issue 02 first.")
                if source.exists():
                    moves.append((source, target))

    for source, target in moves:
        target.parent.mkdir(parents=True, exist_ok=True)
        source.rename(target)
    print(f"{len(moves)} folders moved" if moves else "Dataset is already split, nothing to move")


def check_split(yolo_root, split=SPLIT):
    """Check the split on disk and return one row of counts per sequence.

    Raises an error if a sequence is in more than one split, if a folder is in the wrong
    place, or if images and labels do not match.
    """
    yolo_root = Path(yolo_root)
    all_sequences = [seq for sequences in split.values() for seq in sequences]
    if len(all_sequences) != len(set(all_sequences)):
        raise ValueError("A sequence is listed in more than one split")

    rows = []
    for name, sequences in split.items():
        for kind in ("images", "labels"):
            found = sorted(p.name for p in (yolo_root / kind / name).iterdir() if p.is_dir())
            if found != sorted(sequences):
                raise ValueError(f"{kind}/{name} contains {found}, expected {sorted(sequences)}")
        for seq in sequences:
            images = {p.stem for p in (yolo_root / "images" / name / seq).glob("*.jpg")}
            labels = list((yolo_root / "labels" / name / seq).glob("*.txt"))
            if not images or images != {p.stem for p in labels}:
                raise ValueError(f"Images and labels do not match for {seq}")
            boxes = sum(len(p.read_text().splitlines()) for p in labels)
            rows.append({"split": name, "sequence": seq, "frames": len(images), "boxes": boxes})
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Split the converted MOT17 dataset by sequence")
    parser.add_argument("--yolo-root", required=True, help="folder that contains images/ and labels/")
    args = parser.parse_args()

    split_dataset(args.yolo_root)
    for row in check_split(args.yolo_root):
        print(row)
