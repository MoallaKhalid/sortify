"""Binary Search: repeatedly halve a SORTED list to find the target."""


def is_sorted(data):
    """Return True if the list is in ascending order (duplicates are allowed)."""
    for index in range(len(data) - 1):
        if data[index] > data[index + 1]:
            return False
    return True


def binary_search(data, target, record_steps=False, check_sorted=True):
    """Search for target in a sorted list.

    If the list is not sorted, no search is done and an error message is returned.
    The benchmark passes check_sorted=False because it already knows the list
    is sorted, and the check itself would take O(n) time.
    We count one comparison for every middle element we inspect.
    If the target appears several times, any one matching index may be returned.
    """
    steps = []

    # Binary Search only works on sorted input
    if check_sorted and not is_sorted(data):
        return {"found": False, "index": -1, "comparisons": 0, "steps": steps,
                "error": "Binary Search needs a sorted array. Please sort the array first."}

    comparisons = 0
    low = 0
    high = len(data) - 1

    while low <= high:
        mid = (low + high) // 2
        comparisons += 1
        if record_steps:
            steps.append({
                "type": "compare",
                "indices": [mid],
                "low": low,
                "high": high,
                "message": f"Search range is {low} to {high}. Middle index {mid} holds {data[mid]}.",
            })

        if data[mid] == target:
            if record_steps:
                steps.append({
                    "type": "found",
                    "indices": [mid],
                    "low": low,
                    "high": high,
                    "message": f"Found {target} at index {mid}.",
                })
            return {"found": True, "index": mid, "comparisons": comparisons,
                    "steps": steps, "error": None}
        elif data[mid] < target:
            low = mid + 1   # target must be in the right half
        else:
            high = mid - 1  # target must be in the left half

    if record_steps:
        steps.append({
            "type": "not_found",
            "indices": [],
            "message": f"{target} is not in the list.",
        })
    return {"found": False, "index": -1, "comparisons": comparisons,
            "steps": steps, "error": None}