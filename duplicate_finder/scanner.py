"""Core duplicate-detection logic: walk a folder, hash files, group exact duplicates."""

import hashlib
import os
from collections import defaultdict
from pathlib import Path

# Folders the app itself creates to store archived duplicates and reports.
# These are excluded from scanning so archived copies aren't re-flagged as
# duplicates of the files still in place.
IGNORED_DIR_NAMES = {"archive", "reports"}


def hash_file(path: Path, chunk_size: int = 65536) -> str:
    """Return the SHA-256 hex digest of a file's contents, read in chunks."""
    sha256 = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(chunk_size)
            if not chunk:
                break
            sha256.update(chunk)
    return sha256.hexdigest()


def find_duplicates(root_folder: str):
    """
    Walk root_folder and return a dict mapping hash -> list of Path objects,
    containing only groups of 2 or more files with identical content.

    Files are first bucketed by size (cheap) before any hashing is done,
    since files of different sizes can never be duplicates.
    """
    size_buckets = defaultdict(list)

    for dirpath, dirnames, filenames in os.walk(root_folder):
        dirnames[:] = [d for d in dirnames if d not in IGNORED_DIR_NAMES]
        for name in filenames:
            path = Path(dirpath) / name
            try:
                size = path.stat().st_size
            except OSError:
                continue
            size_buckets[size].append(path)

    hash_groups = defaultdict(list)
    for size, paths in size_buckets.items():
        if len(paths) < 2:
            continue
        for path in paths:
            try:
                file_hash = hash_file(path)
            except OSError:
                continue
            hash_groups[file_hash].append(path)

    return {h: paths for h, paths in hash_groups.items() if len(paths) >= 2}
