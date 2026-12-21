# Progree Python Programming Internship

This repository contains my work for the **Remote Python Programming Internship** at **Progree** (December 2026 – January 2027).

**Intern:** Falak Bano

**Program:** BSIT, Government College University Hyderabad

**LinkedIn:** [linkedin.com/in/falak-bano](https://www.linkedin.com/in/falak-bano)

## Tasks

| Task | Description | Status |
|------|-------------|--------|
| Task 1 | Professional LinkedIn announcement | Completed |
| Task 2 | Fibonacci generation module (`task2/`) | Completed |
| Task 3 | File organizer and text-parsing script (`task3/`) | In progress |
| Task 4 | Rule-based multi-intent chatbot (`task4/`) | In progress |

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

**Sample output**

```
fibonacci_terms(10)  = [0, 1, 1, 2, 3, 5, 8, 13, 21, 34]
fibonacci_upto(100)  = [0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89]
```

## Requirements

- Python 3.8 or higher
- No external libraries (standard library only)
