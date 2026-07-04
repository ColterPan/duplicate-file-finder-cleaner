"""Safe removal (archive, not delete) of duplicate files, and CSV reporting."""

import csv
import shutil
from pathlib import Path


def archive_files(files_to_remove, archive_root: Path):
    """
    Move each file in files_to_remove into archive_root.
    Returns a list of (original_path, new_path) tuples.
    If a name collision occurs in the archive folder, a numeric suffix is added.
    """
    archive_root.mkdir(parents=True, exist_ok=True)
    moves = []

    for path in files_to_remove:
        path = Path(path)
        destination = archive_root / path.name
        counter = 1
        while destination.exists():
            destination = archive_root / f"{path.stem}_{counter}{path.suffix}"
            counter += 1
        shutil.move(str(path), str(destination))
        moves.append((path, destination))

    return moves


def write_report(groups, removed_paths, report_path: Path):
    """
    Write a CSV report of every file seen during the scan.

    groups: dict of hash -> list of original Path objects (as found during scan)
    removed_paths: set of Path objects that were archived (moved out)
    """
    removed_set = {str(p) for p in removed_paths}

    report_path.parent.mkdir(parents=True, exist_ok=True)
    with open(report_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["group_id", "hash", "file_path", "size_bytes", "status"])
        for group_id, (file_hash, paths) in enumerate(groups.items(), start=1):
            for path in paths:
                try:
                    size = path.stat().st_size if path.exists() else ""
                except OSError:
                    size = ""
                status = "archived" if str(path) in removed_set else "kept"
                writer.writerow([group_id, file_hash, str(path), size, status])
