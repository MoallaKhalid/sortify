
"""Quick Sort: pick a pivot, put smaller values before it and larger after it,
then sort both sides. This version uses the last element as the pivot.
"""


def quick_sort(data, record_steps=False):
    """Sort a copy of data. Returns sorted_array, comparisons, swaps, movements, steps."""
    arr = list(data)  # work on a copy
    counts = {"comparisons": 0, "swaps": 0}
    steps = []

    def add_step(kind, indices, message):
        if record_steps:
            steps.append({"type": kind, "indices": indices,
                          "array": arr[:], "message": message})

    def partition(low, high):
        """Place the pivot in its final position and return that position."""
        pivot = arr[high]
        add_step("pivot", [high], f"Pivot is {pivot}")
        i = low - 1  # end of the "smaller than pivot" area

        for j in range(low, high):
            counts["comparisons"] += 1
            add_step("compare", [j, high],
                     f"Comparing {arr[j]} with pivot {pivot}")
            if arr[j] <= pivot:
                i += 1
                if i != j:
                    arr[i], arr[j] = arr[j], arr[i]
                    counts["swaps"] += 1
                    add_step("swap", [i, j],
                             f"Swapped {arr[j]} and {arr[i]}")

        pivot_position = i + 1
        if pivot_position != high:
            arr[pivot_position], arr[high] = arr[high], arr[pivot_position]
            counts["swaps"] += 1
            add_step("swap", [pivot_position, high],
                     f"Moved pivot {pivot} to position {pivot_position}")

        add_step("sorted", [pivot_position],
                 f"Pivot {pivot} is now in its final position")
        return pivot_position

    def sort_range(low, high):
        """Recursively sort arr[low..high]."""
        if low < high:
            pivot_position = partition(low, high)
            sort_range(low, pivot_position - 1)
            sort_range(pivot_position + 1, high)
        elif low == high:
            add_step("sorted", [low], f"{arr[low]} is in its final position")

    sort_range(0, len(arr) - 1)

    if len(arr) > 0:
        add_step("sorted", list(range(len(arr))), "Array is sorted")

    return {"sorted_array": arr, "comparisons": counts["comparisons"],
            "swaps": counts["swaps"], "movements": 0, "steps": steps}