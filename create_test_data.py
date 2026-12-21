"""
create_test_data.py
-------------------
Creates a messy folder (default: ./messy_folder) with mixed file types and
flat log files containing emails and transaction IDs, so that
file_organizer.py can be tested.

Usage:  python create_test_data.py [folder]
"""

import sys
from pathlib import Path

LOG_1 = """\
2026-12-01 09:15:02 INFO  Payment received TXN-482913 from alice.smith@example.com amount=250.00
2026-12-01 09:17:45 WARN  Retry for TXN-482914, contact support@shop.pk
2026-12-01 09:20:10 INFO  Invoice sent to bilal_khan99@mail.co.uk
2026-12-01 09:21:00 DEBUG heartbeat ok
"""

LOG_2 = """\
2026-12-02 11:02:33 INFO  Refund issued TXN-500101 to sara.ahmed@university.edu.pk
2026-12-02 11:05:12 ERROR Failed TXN-500102 (user: invalid-email@) 
2026-12-02 11:06:48 INFO  Duplicate check: TXN-482913 seen again, notify admin@progree.com
"""

NOTES = """\
Meeting notes - contact falak.bano@gmail.com for the report.
Reference transaction TXN-777001 was approved.
Nothing else to report.
"""


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else "messy_folder")
    root.mkdir(parents=True, exist_ok=True)

    text_files = {
        "server_2026-12-01.log": LOG_1,
        "server_2026-12-02.log": LOG_2,
        "meeting_notes.txt": NOTES,
        "readme_draft.txt": "No emails or IDs here.\n",
        "customers.csv": "name,email\nAli,ali@example.com\n",
        "config.json": '{"debug": true}\n',
        "report.pdf": "%PDF-1.4 fake pdf\n",
        "resume.docx": "fake docx\n",
        "photo1.jpg": "fake image\n",
        "logo.PNG": "fake image\n",
        "song.mp3": "fake audio\n",
        "script.py": "print('hello')\n",
        "archive.zip": "fake zip\n",
        "mystery_file": "no extension\n",
    }
    for name, content in text_files.items():
        (root / name).write_text(content, encoding="utf-8")

    print(f"Created {len(text_files)} messy files in: {root.resolve()}")


if __name__ == "__main__":
    main()
