"""Merge Sort: split the list in halves, sort each half, then merge them.

Merge Sort does not swap. It writes values back into the array, so we count
those writes as "movements".
"""


def merge_sort(data, record_steps=False):
    """Sort a copy of data. Returns sorted_array, comparisons, swaps, movements, steps."""
    arr = list(data)  # work on a copy
    counts = {"comparisons": 0, "movements": 0}
    steps = []

    def add_step(kind, indices, message, view=None):
        """Save one animation step (only when record_steps is True).

        'view' is a function that builds the picture to show. It is only
        called when we record steps, so the benchmark stays fast.
        """
        if record_steps:
            picture = view() if view is not None else arr[:]
            steps.append({"type": kind, "indices": indices,
                          "array": picture, "message": message})

    def merge(left, mid, right):
        """Merge the sorted parts arr[left..mid] and arr[mid+1..right]."""
        left_part = arr[left:mid + 1]
        right_part = arr[mid + 1:right + 1]
        i = 0       # position in left_part
        j = 0       # position in right_part
        k = left    # position in arr where the next value is written

        def merged_view(next_k):
            """The picture for the animation: the merged part, then what is
            left of the left half, then what is left of the right half."""
            return arr[:next_k] + left_part[i:] + right_part[j:] + arr[right + 1:]

        while i < len(left_part) and j < len(right_part):
            counts["comparisons"] += 1
            # In the picture, the next left value sits at position k and the
            # next right value sits right after the remaining left values.
            add_step("compare", [k, k + len(left_part) - i],
                     f"Comparing {left_part[i]} and {right_part[j]}",
                     lambda: merged_view(k))
            if left_part[i] <= right_part[j]:  # <= keeps equal values in order
                arr[k] = left_part[i]
                i += 1
            else:
                arr[k] = right_part[j]
                j += 1
            counts["movements"] += 1
            add_step("move", [k], f"Placed {arr[k]} at position {k}",
                     lambda: merged_view(k + 1))
            k += 1

        # Copy whatever is left in either part
        while i < len(left_part):
            arr[k] = left_part[i]
            i += 1
            counts["movements"] += 1
            add_step("move", [k], f"Placed {arr[k]} at position {k}",
                     lambda: merged_view(k + 1))
            k += 1

        while j < len(right_part):
            arr[k] = right_part[j]
            j += 1
            counts["movements"] += 1
            add_step("move", [k], f"Placed {arr[k]} at position {k}",
                     lambda: merged_view(k + 1))
            k += 1

    def sort_range(left, right):
        """Recursively sort arr[left..right]."""
        if left >= right:
            return  # zero or one element is already sorted
        mid = (left + right) // 2
        sort_range(left, mid)
        sort_range(mid + 1, right)
        merge(left, mid, right)

    sort_range(0, len(arr) - 1)

    if len(arr) > 0:
        add_step("sorted", list(range(len(arr))), "Array is sorted")

    return {"sorted_array": arr, "comparisons": counts["comparisons"],
            "swaps": 0, "movements": counts["movements"], "steps": steps}