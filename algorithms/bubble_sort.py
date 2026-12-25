
"""Bubble Sort (optimized): swap neighbours that are in the wrong order.

If a full pass makes no swaps, the list is already sorted and we stop early.
That early stop gives the O(n) best case.
"""


def bubble_sort(data, record_steps=False):
    """Sort a copy of data. Returns sorted_array, comparisons, swaps, movements, steps."""
    arr = list(data)  # work on a copy
    n = len(arr)
    comparisons = 0
    swaps = 0
    steps = []

    def add_step(kind, indices, message):
        """Save one animation step (only when record_steps is True)."""
        if record_steps:
            steps.append({"type": kind, "indices": indices,
                          "array": arr[:], "message": message})

    for pass_number in range(n - 1):
        swapped = False
        # After each pass, the largest remaining value is in its final place
        for j in range(n - 1 - pass_number):
            comparisons += 1
            add_step("compare", [j, j + 1],
                     f"Comparing {arr[j]} and {arr[j + 1]}")
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swaps += 1
                swapped = True
                add_step("swap", [j, j + 1],
                         f"Swapped {arr[j + 1]} and {arr[j]}")

        add_step("sorted", [n - 1 - pass_number],
                 f"{arr[n - 1 - pass_number]} is now in its final position")

        if not swapped:
            break  # no swaps means the list is already sorted

    if n > 0:
        add_step("sorted", list(range(n)), "Array is sorted")

    return {"sorted_array": arr, "comparisons": comparisons, "swaps": swaps,
            "movements": 0, "steps": steps}