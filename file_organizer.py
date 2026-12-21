"""
file_organizer.py
=================
Automated file operating and text-parsing utility.

What it does
------------
1. Scans a folder and sorts every file into a subdirectory based on its
   extension (Images, Documents, Logs, Code, ...).
2. Reads the log / text files and uses regular expressions to extract
   email addresses and transaction IDs (format: TXN-123456).
3. Writes every match to a clean master CSV file (master_log.csv).
4. Writes an activity log (organizer.log) so every action is traceable.

Libraries: os, shutil, re, pathlib, csv, logging, argparse (standard library)

Usage
-----
    python file_organizer.py messy_folder
    python file_organizer.py messy_folder --dry-run
"""

import argparse
import csv
import logging
import os
import re
import shutil
from datetime import datetime
from pathlib import Path

# ----------------------------------------------------------------------------
# Configuration
# ----------------------------------------------------------------------------

# Extension -> destination subfolder
CATEGORIES = {
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp"},
    "Documents": {".pdf", ".doc", ".docx", ".txt", ".odt", ".rtf", ".pptx"},
    "Spreadsheets": {".csv", ".xls", ".xlsx"},
    "Logs": {".log"},
    "Code": {".py", ".js", ".html", ".css", ".java", ".cpp", ".json"},
    "Audio": {".mp3", ".wav", ".aac", ".flac"},
    "Video": {".mp4", ".mkv", ".avi", ".mov"},
    "Archives": {".zip", ".rar", ".7z", ".tar", ".gz"},
}
OTHERS = "Others"

# Only these file types are scanned for emails / transaction IDs
PARSEABLE_EXTENSIONS = {".log", ".txt"}

# Regular expressions
EMAIL_PATTERN = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
TXN_PATTERN = re.compile(r"\bTXN-\d{6}\b")

MASTER_CSV = "master_log.csv"
ACTIVITY_LOG = "organizer.log"
CSV_HEADERS = ["source_file", "line_number", "match_type", "value", "extracted_at"]


# ----------------------------------------------------------------------------
# Step 1: sort files into subdirectories
# ----------------------------------------------------------------------------

def category_for(path: Path) -> str:
    """Return the subfolder name for a file based on its extension."""
    ext = path.suffix.lower()
    for category, extensions in CATEGORIES.items():
        if ext in extensions:
            return category
    return OTHERS


def unique_destination(dest: Path) -> Path:
    """If dest already exists, append _1, _2, ... so nothing is overwritten."""
    if not dest.exists():
        return dest
    counter = 1
    while True:
        candidate = dest.with_name(f"{dest.stem}_{counter}{dest.suffix}")
        if not candidate.exists():
            return candidate
        counter += 1


def organize_files(folder: Path, dry_run: bool = False) -> dict:
    """Move files in `folder` into category subfolders.

    Returns a dict {category: count}.
    """
    skip_names = {MASTER_CSV, ACTIVITY_LOG}
    summary = {}

    # Only top-level files; existing subfolders are left alone.
    files = [p for p in folder.iterdir() if p.is_file() and p.name not in skip_names]

    for file in sorted(files):
        category = category_for(file)
        target_dir = folder / category
        destination = unique_destination(target_dir / file.name)

        if dry_run:
            logging.info("[DRY RUN] %s -> %s/", file.name, category)
        else:
            target_dir.mkdir(exist_ok=True)
            try:
                shutil.move(str(file), str(destination))
                logging.info("Moved %s -> %s/", file.name, category)
            except (OSError, shutil.Error) as err:
                logging.error("Could not move %s: %s", file.name, err)
                continue
        summary[category] = summary.get(category, 0) + 1

    return summary


# ----------------------------------------------------------------------------
# Step 2: extract text patterns with regular expressions
# ----------------------------------------------------------------------------

def extract_matches(file: Path) -> list:
    """Return a list of CSV rows for every email / transaction ID in a file."""
    rows = []
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    try:
        with file.open("r", encoding="utf-8", errors="replace") as handle:
            for line_number, line in enumerate(handle, start=1):
                for email in EMAIL_PATTERN.findall(line):
                    rows.append([file.name, line_number, "email", email, timestamp])
                for txn in TXN_PATTERN.findall(line):
                    rows.append([file.name, line_number, "transaction_id", txn, timestamp])
    except OSError as err:
        logging.error("Could not read %s: %s", file, err)

    return rows


def collect_all_matches(folder: Path) -> list:
    """Walk the (already organized) folder and parse every .log / .txt file."""
    all_rows = []
    for root, _dirs, filenames in os.walk(folder):
        for name in sorted(filenames):
            path = Path(root) / name
            if name in (ACTIVITY_LOG, MASTER_CSV):
                continue  # skip the script's own output files
            if path.suffix.lower() in PARSEABLE_EXTENSIONS:
                rows = extract_matches(path)
                logging.info("Parsed %s: %d match(es)", name, len(rows))
                all_rows.extend(rows)
    return all_rows


# ----------------------------------------------------------------------------
# Step 3: write the master CSV
# ----------------------------------------------------------------------------

def write_master_csv(rows: list, csv_path: Path) -> None:
    """Write all extracted rows to one clean CSV file."""
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(CSV_HEADERS)
        writer.writerows(rows)
    logging.info("Master CSV written: %s (%d rows)", csv_path.name, len(rows))


# ----------------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Organize files by extension and extract emails / transaction IDs."
    )
    parser.add_argument("folder", help="Path to the unorganized folder")
    parser.add_argument(
        "--dry-run", action="store_true",
        help="Show what would happen without moving files or writing the CSV",
    )
    args = parser.parse_args()

    folder = Path(args.folder)
    if not folder.is_dir():
        raise SystemExit(f"Error: '{folder}' is not a valid folder.")

    handlers = [logging.StreamHandler()]
    if not args.dry_run:
        handlers.append(logging.FileHandler(folder / ACTIVITY_LOG, encoding="utf-8"))
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%H:%M:%S", handlers=handlers,
    )

    logging.info("Organizing folder: %s", folder.resolve())
    summary = organize_files(folder, dry_run=args.dry_run)

    if args.dry_run:
        logging.info("Dry run finished. No files were changed.")
        return

    rows = collect_all_matches(folder)
    write_master_csv(rows, folder / MASTER_CSV)

    print("\n=== Summary ===")
    for category, count in sorted(summary.items()):
        print(f"  {category:<13} {count} file(s)")
    emails = sum(1 for r in rows if r[2] == "email")
    txns = sum(1 for r in rows if r[2] == "transaction_id")
    print(f"  Emails found: {emails} | Transaction IDs found: {txns}")
    print(f"  Master CSV: {folder / MASTER_CSV}")


if __name__ == "__main__":
    main()
