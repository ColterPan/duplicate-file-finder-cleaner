"""
Generates a test_files/ folder containing a mix of unique and duplicate files,
so you can try out the Duplicate File Finder & Cleaner without hunting for
real duplicates on your own machine first.

Run: python create_test_files.py
"""

from pathlib import Path

TEST_ROOT = Path(__file__).parent / "test_files"


def write(path: Path, content: bytes):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)


def main():
    if TEST_ROOT.exists():
        print(f"'{TEST_ROOT}' already exists. Delete it first if you want a fresh set.")
        return

    # Unique text files.
    write(TEST_ROOT / "notes.txt", b"Meeting notes from Monday's standup.\n")
    write(TEST_ROOT / "todo.txt", b"1. Buy groceries\n2. Walk the dog\n")
    write(TEST_ROOT / "subfolder" / "unique_report.txt", b"Q3 sales were up 4% YoY.\n")

    # Duplicate text files: identical content, different names/locations.
    report_content = b"Annual report draft - do not share externally.\n" * 10
    write(TEST_ROOT / "report_final.txt", report_content)
    write(TEST_ROOT / "report_final_v2.txt", report_content)
    write(TEST_ROOT / "subfolder" / "report_backup.txt", report_content)

    memo_content = b"Reminder: submit timesheets by Friday.\n"
    write(TEST_ROOT / "memo.txt", memo_content)
    write(TEST_ROOT / "subfolder" / "memo_copy.txt", memo_content)

    # Duplicate "image" files. These are placeholder binary blobs with image
    # extensions (not real, viewable images) - real image generation would
    # require an extra dependency like Pillow. Since duplicate detection is
    # based on file content hashing, these work fine for demonstrating the tool.
    photo_content = b"\xff\xd8\xff\xe0FAKE_JPEG_BYTES_FOR_TESTING" * 50
    write(TEST_ROOT / "vacation_photo.jpg", photo_content)
    write(TEST_ROOT / "vacation_photo_copy.jpg", photo_content)
    write(TEST_ROOT / "subfolder" / "IMG_0001.jpg", photo_content)

    logo_content = b"\x89PNG\r\n\x1a\nFAKE_PNG_BYTES_FOR_TESTING" * 50
    write(TEST_ROOT / "logo.png", logo_content)
    write(TEST_ROOT / "logo_backup.png", logo_content)

    print(f"Created test files in: {TEST_ROOT}")
    print("Duplicate groups included:")
    print("  - report_final.txt / report_final_v2.txt / subfolder/report_backup.txt")
    print("  - memo.txt / subfolder/memo_copy.txt")
    print("  - vacation_photo.jpg / vacation_photo_copy.jpg / subfolder/IMG_0001.jpg")
    print("  - logo.png / logo_backup.png")
    print("Plus a few unique files that should NOT be flagged as duplicates.")
    print("\nNow run 'python main.py' and browse to the 'test_files' folder to try it out.")


if __name__ == "__main__":
    main()
