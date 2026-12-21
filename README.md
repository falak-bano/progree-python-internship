# Progree Python Programming Internship

This repository contains my work for the **Remote Python Programming Internship** at **Progree** (December 2026 – January 2027).

**Intern:** Falak Bano

**Program:** BSIT, Government College University Hyderabad

**LinkedIn:** [linkedin.com/in/falak-bano](https://www.linkedin.com/in/falak-bano)

## Tasks

| Task | Description | Folder | Status |
|------|-------------|--------|--------|
| Task 1 | Professional LinkedIn announcement | `task1/` | Completed |
| Task 2 | Fibonacci generation module | `task2/` | Completed |
| Task 3 | File organizer and text-parsing script | `task3/` | Completed |
| Task 4 | Rule-based multi-intent chatbot | `task4/` | Completed |

## Task 1: LinkedIn Announcement

Shared my official internship offer letter on LinkedIn, with my learning goals, a tag for Progree, and the hashtags `#pythonprogramming #scripting #software #progree`. Screenshots are in `task1/`.

## Task 2: Fibonacci Module

A Python module that generates Fibonacci sequences.

**Features**
- `fibonacci_terms(n)` returns the first `n` Fibonacci numbers as a list
- `fibonacci_upto(limit)` returns all Fibonacci numbers up to a limit
- Input validation: negative numbers raise `ValueError`; non-integers raise `TypeError`
- Runtime benchmarks using the `timeit` module

**How to run**

```
cd task2
python fibonacci.py
```

## Task 3: File Organizer and Text Parser

A script that organizes a messy folder and extracts data from log files.

**Features**
- Sorts files into subfolders by extension (Images, Documents, Logs, Code, Audio, Archives, Spreadsheets, Others)
- Never overwrites files with the same name
- Uses regular expressions to extract email addresses and transaction IDs (`TXN-123456`)
- Writes all matches to a master CSV file (`master_log.csv`)
- Keeps an activity log (`organizer.log`)
- `--dry-run` option to preview changes without moving files

**How to run**

```
cd task3
python create_test_data.py
python file_organizer.py messy_folder --dry-run
python file_organizer.py messy_folder
```

## Task 4: Rule-Based Chatbot (PyBot)

A terminal chatbot that handles multiple intents using plain Python.

**Features**
- Text normalization (lowercase, punctuation removal, whitespace cleanup)
- Intent detection with keyword scoring
- Dictionary-based handler routing
- Nested help menus (Main Menu, Python Help, Common Errors, Internship Info, Tech Support)
- Session state: remembers the user's name and current menu
- Graceful fallback messages that escalate to the menu

**How to run**

```
cd task4
python chatbot.py
python chatbot.py --demo
```

## Requirements

- Python 3.8 or higher
- No external libraries (standard library only)
