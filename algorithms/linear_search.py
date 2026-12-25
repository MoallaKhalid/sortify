

"""Linear Search: check every element one by one from left to right."""


def linear_search(data, target, record_steps=False):
    """Search for target in data. Works on sorted or unsorted lists.

    Returns a dictionary with: found, index, comparisons, steps, error.
    """
    comparisons = 0
    steps = []

    for index in range(len(data)):
        comparisons += 1  # one comparison for every element we check
        if record_steps:
            steps.append({
                "type": "compare",
                "indices": [index],
                "message": f"Checking index {index}: is {data[index]} equal to {target}?",
            })

        if data[index] == target:
            if record_steps:
                steps.append({
                    "type": "found",
                    "indices": [index],
                    "message": f"Found {target} at index {index}.",
                })
            return {"found": True, "index": index, "comparisons": comparisons,
                    "steps": steps, "error": None}

    # We checked every element and found nothing (also true for an empty list)
    if record_steps:
        steps.append({
            "type": "not_found",
            "indices": [],
            "message": f"{target} is not in the list.",
        })
    return {"found": False, "index": -1, "comparisons": comparisons,
            "steps": steps, "error": None}