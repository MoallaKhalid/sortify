
"""Selection Sort: repeatedly pick the smallest remaining value and place it first."""


def selection_sort(data, record_steps=False):
    """Sort a copy of data. Returns sorted_array, comparisons, swaps, movements, steps."""
    arr = list(data)  # work on a copy
    n = len(arr)
    comparisons = 0
    swaps = 0
    steps = []

    def add_step(kind, indices, message):
        if record_steps:
            steps.append({"type": kind, "indices": indices,
                          "array": arr[:], "message": message})

    for i in range(n - 1):
        min_index = i  # assume the first unsorted value is the smallest

        for j in range(i + 1, n):
            comparisons += 1
            add_step("compare", [min_index, j],
                     f"Is {arr[j]} smaller than the current minimum {arr[min_index]}?")
            if arr[j] < arr[min_index]:
                min_index = j  # found a new smallest value

        # Swap only if the smallest value is not already in place
        if min_index != i:
            arr[i], arr[min_index] = arr[min_index], arr[i]
            swaps += 1
            add_step("swap", [i, min_index],
                     f"Swapped {arr[min_index]} and {arr[i]}")

        add_step("sorted", [i], f"{arr[i]} is now in its final position")

    if n > 0:
        add_step("sorted", list(range(n)), "Array is sorted")

    return {"sorted_array": arr, "comparisons": comparisons, "swaps": swaps,
            "movements": 0, "steps": steps}