"""Theoretical time and space complexity of the six algorithms."""

COMPLEXITY = {
    "Linear Search": {
        "best": "O(1)", "average": "O(n)", "worst": "O(n)", "space": "O(1)"},
    "Binary Search": {
        "best": "O(1)", "average": "O(log n)", "worst": "O(log n)", "space": "O(1)"},
    "Bubble Sort": {
        "best": "O(n)", "average": "O(n²)", "worst": "O(n²)", "space": "O(1)"},
    "Selection Sort": {
        "best": "O(n²)", "average": "O(n²)", "worst": "O(n²)", "space": "O(1)"},
    "Merge Sort": {
        "best": "O(n log n)", "average": "O(n log n)", "worst": "O(n log n)",
        "space": "O(n)"},
    "Quick Sort": {
        "best": "O(n log n)", "average": "O(n log n)", "worst": "O(n²)",
        "space": "O(log n)"},
}


def complexity_rows():
    """Return the table as a list of rows: [name, best, average, worst, space]."""
    rows = []
    for name, info in COMPLEXITY.items():
        rows.append([name, info["best"], info["average"],
                     info["worst"], info["space"]])
    return rows