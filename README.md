# SORTIFY - Searching & Sorting Algorithm Visualizer

A desktop application that visually demonstrates six searching and sorting
algorithms with step-by-step animations, live statistics, complexity
information and real performance charts.

Built with Python, CustomTkinter and Matplotlib for a Data Structures course.

## Algorithms (all implemented manually)

| Algorithm      | Best       | Average    | Worst      | Space    |
|----------------|------------|------------|------------|----------|
| Linear Search  | O(1)       | O(n)       | O(n)       | O(1)     |
| Binary Search  | O(1)       | O(log n)   | O(log n)   | O(1)     |
| Bubble Sort    | O(n)       | O(n^2)     | O(n^2)     | O(1)     |
| Selection Sort | O(n^2)     | O(n^2)     | O(n^2)     | O(1)     |
| Merge Sort     | O(n log n) | O(n log n) | O(n log n) | O(n)     |
| Quick Sort     | O(n log n) | O(n log n) | O(n^2)     | O(log n) |

Bubble Sort is the optimized version (it stops when a pass makes no swaps),
which gives it an O(n) best case. Binary Search only works on sorted input.

## Features

- Home dashboard with navigation and six algorithm cards
- Searching visualizer (Linear and Binary Search) with custom input
- Sorting visualizer (Bubble, Selection, Merge, Quick Sort) shown as bars,
  with Pause, Reset, speed control and random array generation
- Live comparisons, swaps and element movements
- Performance page: complexity table, measured results and Matplotlib charts
- Execution time is measured separately from the animation

## How to Run

1. Install Python 3.10 or newer.
2. Open a terminal in the project folder and run:

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

## Project Structure

```
Sortify/
    main.py
    requirements.txt
    README.md
    algorithms/   (the six algorithm implementations)
    gui/          (dashboard, searching, sorting and performance pages)
    utils/        (benchmark and complexity helpers)
    assets/images/
```