"""
download_dataset.py
-------------------
Downloads the rice plant diseases dataset from Kaggle using kagglehub,
auto-detects the folder structure, and organizes images into:
    ml/data/train/
    ml/data/validation/
    ml/data/test/

Run: python dataset/download_dataset.py
"""

import os
import shutil
import random
from pathlib import Path
from PIL import Image
import kagglehub

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
DATASET_ID   = "jay7080dev/rice-plant-diseases-dataset"
OUTPUT_DIR   = Path(__file__).resolve().parent.parent / "data"  # ml/data/
TRAIN_RATIO  = 0.75
VAL_RATIO    = 0.15
TEST_RATIO   = 0.10   # must sum to 1.0
IMAGE_EXTS   = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
RANDOM_SEED  = 42

random.seed(RANDOM_SEED)


# ---------------------------------------------------------------------------
# Step 1 – Download via kagglehub
# ---------------------------------------------------------------------------
def download():
    print(f"[Download] Fetching dataset: {DATASET_ID}")
    path = kagglehub.dataset_download(DATASET_ID)
    print(f"[Download] Path to dataset files: {path}")
    return Path(path)


# ---------------------------------------------------------------------------
# Step 2 – Auto-detect class folders
# Kaggle datasets vary in nesting; this walks until it finds class folders
# (directories that contain image files directly).
# ---------------------------------------------------------------------------
def find_class_dirs(root: Path) -> dict[str, Path]:
    """
    Returns { class_name: folder_path } for every leaf folder that
    contains at least one image file.
    """
    class_dirs = {}
    for folder in sorted(root.rglob("*")):
        if not folder.is_dir():
            continue
        images = [f for f in folder.iterdir() if f.suffix.lower() in IMAGE_EXTS]
        if images:
            # Use only the immediate folder name as the class label
            label = folder.name
            class_dirs[label] = folder
    return class_dirs


# ---------------------------------------------------------------------------
# Step 3 – Validate images (skip corrupt files)
# ---------------------------------------------------------------------------
def is_valid_image(path: Path) -> bool:
    try:
        with Image.open(path) as img:
            img.verify()
        return True
    except Exception:
        return False


# ---------------------------------------------------------------------------
# Step 4 – Split and copy into train / validation / test
# ---------------------------------------------------------------------------
def split_and_copy(class_dirs: dict[str, Path], output_dir: Path):
    splits = ["train", "validation", "test"]
    ratios = [TRAIN_RATIO, VAL_RATIO, TEST_RATIO]

    all_stats = {}

    for label, folder in class_dirs.items():
        images = [
            f for f in folder.iterdir()
            if f.suffix.lower() in IMAGE_EXTS and is_valid_image(f)
        ]
        if not images:
            print(f"[Skip] '{label}' — no valid images found.")
            continue

        random.shuffle(images)
        n = len(images)
        n_train = int(n * TRAIN_RATIO)
        n_val   = int(n * VAL_RATIO)

        buckets = {
            "train":      images[:n_train],
            "validation": images[n_train : n_train + n_val],
            "test":       images[n_train + n_val :],
        }

        all_stats[label] = {}
        for split, files in buckets.items():
            dest_dir = output_dir / split / label
            dest_dir.mkdir(parents=True, exist_ok=True)
            for src in files:
                shutil.copy2(src, dest_dir / src.name)
            all_stats[label][split] = len(files)
            print(f"  [{split:>10}] {label}: {len(files)} images → {dest_dir}")

    return all_stats


# ---------------------------------------------------------------------------
# Step 5 – Print summary
# ---------------------------------------------------------------------------
def print_summary(stats: dict):
    print("\n" + "=" * 60)
    print("DATASET SPLIT SUMMARY")
    print("=" * 60)
    print(f"{'Class':<40} {'Train':>6} {'Val':>6} {'Test':>6}")
    print("-" * 60)
    totals = {"train": 0, "validation": 0, "test": 0}
    for label, counts in sorted(stats.items()):
        tr = counts.get("train", 0)
        v  = counts.get("validation", 0)
        te = counts.get("test", 0)
        print(f"{label:<40} {tr:>6} {v:>6} {te:>6}")
        totals["train"]      += tr
        totals["validation"] += v
        totals["test"]       += te
    print("-" * 60)
    print(f"{'TOTAL':<40} {totals['train']:>6} {totals['validation']:>6} {totals['test']:>6}")
    print("=" * 60)

    # Save class list for later use by training scripts
    labels_file = OUTPUT_DIR / "class_names.txt"
    labels_file.write_text("\n".join(sorted(stats.keys())))
    print(f"\n[Saved] Class names → {labels_file}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    raw_path = download()

    print("\n[Detect] Scanning for class folders...")
    class_dirs = find_class_dirs(raw_path)
    if not class_dirs:
        raise RuntimeError("No image folders detected. Check dataset structure.")
    print(f"[Detect] Found {len(class_dirs)} classes: {list(class_dirs.keys())}")

    print(f"\n[Split] Copying files to {OUTPUT_DIR} ...")
    stats = split_and_copy(class_dirs, OUTPUT_DIR)
    print_summary(stats)
    print("\n[Done] Dataset ready for training.")
