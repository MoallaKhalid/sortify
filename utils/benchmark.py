"""Benchmark helpers: measure real execution time, comparisons and swaps.

Everything here runs WITHOUT animation steps (record_steps is left False),
so the times are the real speed of the algorithms.
"""

import random
import time

from algorithms.linear_search import linear_search
from algorithms.binary_search import binary_search
from algorithms.bubble_sort import bubble_sort
from algorithms.selection_sort import selection_sort
from algorithms.merge_sort import merge_sort
from algorithms.quick_sort import quick_sort

SORT_FUNCTIONS = {
    "Bubble Sort": bubble_sort,
    "Selection Sort": selection_sort,
    "Merge Sort": merge_sort,
    "Quick Sort": quick_sort,
}

SEARCH_FUNCTIONS = {
    "Linear Search": linear_search,
    "Binary Search": binary_search,
}

SORT_NAMES = list(SORT_FUNCTIONS)
SEARCH_NAMES = list(SEARCH_FUNCTIONS)
DATASET_TYPES = ["Random", "Already sorted", "Reverse sorted"]


def make_dataset(size, kind="Random"):
    """Create one dataset (with duplicates and negative numbers)."""
    numbers = [random.randint(-1000, 1000) for _ in range(size)]
    if kind == "Already sorted":
        return merge_sort(numbers)["sorted_array"]
    if kind == "Reverse sorted":
        return merge_sort(numbers)["sorted_array"][::-1]
    return numbers


def make_sorted_copy(data):
    """Return a sorted copy of data (used for the searching benchmark)."""
    return merge_sort(data)["sorted_array"]


def time_function(function, repeats, *arguments, **options):
    """Run a function several times.

    Returns (fastest time in milliseconds, result of the last run).
    The fastest run is used because slower runs are usually disturbed
    by other programs running on the computer.
    """
    best_seconds = None
    result = None
    for _ in range(repeats):
        start_time = time.perf_counter()
        result = function(*arguments, **options)
        elapsed = time.perf_counter() - start_time
        if best_seconds is None or elapsed < best_seconds:
            best_seconds = elapsed
    return best_seconds * 1000, result


def measure_sort(name, data, repeats=5):
    """Measure one sorting algorithm on data."""
    time_ms, result = time_function(SORT_FUNCTIONS[name], repeats, data)
    return {"time_ms": time_ms,
            "comparisons": result["comparisons"],
            "swaps": result["swaps"],
            "movements": result["movements"]}


def measure_search(name, sorted_data, target, repeats=5):
    """Measure one searching algorithm on sorted data."""
    options = {}
    if name == "Binary Search":
        # We already know the data is sorted, so skip the O(n) sorted check
        options["check_sorted"] = False
    time_ms, result = time_function(SEARCH_FUNCTIONS[name], repeats,
                                    sorted_data, target, **options)
    return {"time_ms": time_ms,
            "comparisons": result["comparisons"],
            "swaps": None,
            "movements": None}