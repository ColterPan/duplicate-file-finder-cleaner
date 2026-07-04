# Duplicate File Finder & Cleaner

A beginner-friendly desktop tool for finding and safely removing duplicate files. Pick a folder, scan it, review the duplicate files it finds, and clean them up to reclaim disk space — without permanently deleting anything by accident.

Built for situations like a shared drive or NAS that's filling up with copies of the same files (photos re-saved in multiple places, duplicated reports, etc.).

## How it works

Files are compared by their **content**, not their name. The tool:

1. Walks through every file in the folder you select (including subfolders).
2. Groups files by size first (a cheap first pass — files of different sizes can never be duplicates).
3. For files that share a size, computes a SHA-256 hash of the file's contents.
4. Files with the same hash are byte-for-byte identical, regardless of filename or location.

This means it only catches **exact duplicates**. Two similar-but-not-identical photos (different resolution, re-compressed, edited) will **not** be flagged — only true copies are.

## Safety first: nothing is permanently deleted

When you archive duplicates, they're **moved** into a timestamped `archive/` subfolder inside the scanned directory — not deleted. If you change your mind, just move the files back. A CSV report is also saved alongside, listing every file that was scanned and whether it was kept or archived.

## Getting started

Requires Python 3.9+ (uses only the standard library — no `pip install` needed for the core app; Tkinter ships with most Python installs).

```bash
# 1. (Optional) generate some sample duplicate files to try the tool on
python create_test_files.py
# 2. Launch the app
python main.py
```

In the app:

1. Click **Browse Folder** and select a folder (e.g. the generated `test_files/` folder).
2. Click **Scan**. Duplicate files will appear grouped together in the table.
3. Within each group, the first file is marked `KEEP` and the rest are pre-checked `[x]` for removal. Click the "Remove?" cell on any row to toggle whether that file will be archived.
4. Click **Archive Selected Duplicates** to move the checked files into `archive/<timestamp>/` inside the scanned folder, and save a CSV report to `reports/`.
5. Use **Export Report (CSV)** any time to save a snapshot of the current scan results without archiving anything.

## Project structure

```
duplicate_finder/
  scanner.py   # hashing + duplicate-detection logic
  cleaner.py   # archive (safe move) logic + CSV report writer
  gui.py       # Tkinter desktop interface
main.py                # entry point
create_test_files.py   # generates a sample folder with known duplicates for testing
```

## Notes

- This project intentionally uses only Python's standard library (`hashlib`, `os`, `csv`, `shutil`, `tkinter`) to keep setup as simple as possible — no dependency installation required.
- `create_test_files.py` generates placeholder `.jpg`/`.png` files with dummy binary content (not real, viewable images) purely to demonstrate that duplicate detection works across file types, not just text.

## License

MIT — see [LICENSE](LICENSE).
