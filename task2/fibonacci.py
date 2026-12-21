"""
fibonacci.py
============
Core algorithmic Fibonacci generation module.

Features
--------
* fibonacci_terms(n)  -> first n Fibonacci numbers as a list
* fibonacci_upto(limit) -> all Fibonacci numbers <= limit as a list
* Input sanitization (rejects negatives, non-integers, booleans)
* Runtime benchmarks using the timeit framework

Run:  python fibonacci.py
"""

import timeit


def _validate_bound(value, name="value"):
    """Sanitize an integer bound.

    Raises
    ------
    TypeError  : if value is not an int (floats, strings, None, bool).
    ValueError : if value is negative.
    """
    # bool is a subclass of int in Python, so reject it explicitly.
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(
            f"{name} must be an integer, got {type(value).__name__}."
        )
    if value < 0:
        raise ValueError(f"{name} must not be negative, got {value}.")
    return value


def fibonacci_terms(n):
    """Return the first `n` Fibonacci numbers as a list.

    >>> fibonacci_terms(8)
    [0, 1, 1, 2, 3, 5, 8, 13]
    >>> fibonacci_terms(0)
    []
    """
    n = _validate_bound(n, "n")

    sequence = []
    a, b = 0, 1
    for _ in range(n):
        sequence.append(a)
        a, b = b, a + b
    return sequence


def fibonacci_upto(limit):
    """Return all Fibonacci numbers less than or equal to `limit`.

    >>> fibonacci_upto(50)
    [0, 1, 1, 2, 3, 5, 8, 13, 21, 34]
    >>> fibonacci_upto(0)
    [0]
    """
    limit = _validate_bound(limit, "limit")

    sequence = []
    a, b = 0, 1
    while a <= limit:
        sequence.append(a)
        a, b = b, a + b
    return sequence


def benchmark(func, arg, runs=10_000):
    """Benchmark `func(arg)` with timeit and return (total, per_call) seconds."""
    total = timeit.timeit(lambda: func(arg), number=runs)
    return total, total / runs


def _demo_validation():
    """Show how invalid inputs are handled."""
    bad_inputs = [-5, 3.5, "abc", None, True]
    print("\n--- Input validation tests ---")
    for bad in bad_inputs:
        try:
            fibonacci_terms(bad)
        except (TypeError, ValueError) as err:
            print(f"fibonacci_terms({bad!r:>6}) -> {type(err).__name__}: {err}")


def main():
    print("=== Fibonacci Module ===")

    print("\n--- First n terms ---")
    print("fibonacci_terms(10)  =", fibonacci_terms(10))

    print("\n--- All values up to a limit ---")
    print("fibonacci_upto(100)  =", fibonacci_upto(100))

    _demo_validation()

    print("\n--- Runtime benchmarks (timeit, 10,000 runs each) ---")
    for label, func, arg in [
        ("fibonacci_terms(10)", fibonacci_terms, 10),
        ("fibonacci_terms(100)", fibonacci_terms, 100),
        ("fibonacci_terms(1000)", fibonacci_terms, 1000),
        ("fibonacci_upto(10**6)", fibonacci_upto, 10**6),
    ]:
        total, per_call = benchmark(func, arg)
        print(f"{label:<24} total: {total:.4f}s | per call: {per_call * 1e6:.2f} µs")


if __name__ == "__main__":
    main()
