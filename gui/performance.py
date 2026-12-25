"""Performance page: complexity table, measured results and Matplotlib charts."""

import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from gui import (BACKGROUND, SIDEBAR, SIDEBAR_HOVER, PRIMARY, PRIMARY_DARK,
                 TURQUOISE, TURQUOISE_DARK, CARD, TEXT, MUTED_TEXT, HIGHLIGHT,
                 FONT)
from utils.benchmark import (SORT_NAMES, SEARCH_NAMES, DATASET_TYPES,
                             make_dataset, make_sorted_copy, measure_sort,
                             measure_search)
from utils.complexity import complexity_rows

ARRAY_SIZES = ["50", "100", "200", "300", "500"]
SHORT_NAMES = {"Bubble Sort": "Bubble", "Selection Sort": "Selection",
               "Merge Sort": "Merge", "Quick Sort": "Quick"}
CHART_COLORS = [PRIMARY, TURQUOISE, HIGHLIGHT, SIDEBAR]

COMPLEXITY_NOTES = (
    "\u2022 Optimized Bubble Sort stops when a full pass makes no swaps, "
    "so its best case is O(n).\n"
    "\u2022 Quick Sort (last element as pivot) is O(n\u00b2) on already sorted "
    "input. Its space is the recursion stack: O(log n) on average, "
    "O(n) in the worst case.\n"
    "\u2022 Merge Sort needs O(n) extra space for merging.\n"
    "\u2022 Binary Search works only on a sorted array."
)


def fill_table(frame, headers, rows):
    """Draw a table inside frame (old content is removed first)."""
    for widget in frame.winfo_children():
        widget.destroy()

    for column in range(len(headers)):
        frame.grid_columnconfigure(column, weight=1, uniform="column")

    for column, header in enumerate(headers):
        label = ctk.CTkLabel(frame, text=header, fg_color=PRIMARY,
                             text_color="white", corner_radius=6, height=34,
                             font=(FONT, 13, "bold"))
        label.grid(row=0, column=column, sticky="nsew", padx=2, pady=2)

    for row_number, row in enumerate(rows, start=1):
        shade = BACKGROUND if row_number % 2 == 1 else CARD
        for column, value in enumerate(row):
            font = (FONT, 13, "bold") if column == 0 else (FONT, 13)
            label = ctk.CTkLabel(frame, text=value, fg_color=shade,
                                 text_color=TEXT, corner_radius=6, height=34,
                                 font=font)
            label.grid(row=row_number, column=column, sticky="nsew",
                       padx=2, pady=2)


class PerformancePage(ctk.CTkFrame):
    """Complexity information, real measurements and charts."""

    def __init__(self, parent):
        super().__init__(parent, fg_color=BACKGROUND, corner_radius=0)

        self.results = {}          # algorithm name -> measured numbers
        self.jobs = []             # algorithms still waiting to be measured
        self.running = False
        self.dataset = []
        self.search_data = []
        self.search_target = 0
        self.dataset_label = ""

        title = ctk.CTkLabel(self, text="Performance Analysis", text_color=TEXT,
                             font=(FONT, 26, "bold"))
        title.pack(anchor="w", padx=30, pady=(24, 12))

        self.build_controls()
        self.build_tabs()
        self.show_complexity_tab()
        self.show_results_placeholder()
        self.draw_charts()

    # ------------------------------------------------------------------
    # Building the screen
    # ------------------------------------------------------------------
    def build_controls(self):
        card = ctk.CTkFrame(self, fg_color=CARD, corner_radius=16)
        card.pack(fill="x", padx=30, pady=(0, 12))

        row = ctk.CTkFrame(card, fg_color="transparent")
        row.pack(fill="x", padx=20, pady=(16, 4))

        ctk.CTkLabel(row, text="Array size:", text_color=TEXT,
                     font=(FONT, 14, "bold")).pack(side="left", padx=(0, 8))
        self.size_menu = ctk.CTkOptionMenu(
            row, values=ARRAY_SIZES, width=90, height=34, fg_color=PRIMARY,
            button_color=PRIMARY_DARK, button_hover_color=PRIMARY_DARK,
            text_color="white", dropdown_fg_color=CARD,
            dropdown_text_color=TEXT, dropdown_hover_color=BACKGROUND,
            font=(FONT, 14))
        self.size_menu.set("100")
        self.size_menu.pack(side="left", padx=(0, 24))

        ctk.CTkLabel(row, text="Dataset:", text_color=TEXT,
                     font=(FONT, 14, "bold")).pack(side="left", padx=(0, 8))
        self.dataset_menu = ctk.CTkOptionMenu(
            row, values=DATASET_TYPES, width=170, height=34, fg_color=PRIMARY,
            button_color=PRIMARY_DARK, button_hover_color=PRIMARY_DARK,
            text_color="white", dropdown_fg_color=CARD,
            dropdown_text_color=TEXT, dropdown_hover_color=BACKGROUND,
            font=(FONT, 14))
        self.dataset_menu.set("Random")
        self.dataset_menu.pack(side="left", padx=(0, 24))

        self.run_button = ctk.CTkButton(
            row, text="Run Comparison", width=170, height=38, corner_radius=10,
            fg_color=TURQUOISE, hover_color=TURQUOISE_DARK, text_color="white",
            font=(FONT, 14, "bold"), command=self.run_comparison)
        self.run_button.pack(side="left")

        self.status_label = ctk.CTkLabel(
            card, text="Choose a size and a dataset, then press Run Comparison.",
            text_color=MUTED_TEXT, font=(FONT, 13), anchor="w")
        self.status_label.pack(fill="x", padx=22, pady=(0, 14))

    def build_tabs(self):
        self.tabs = ctk.CTkTabview(
            self, fg_color=CARD, corner_radius=16,
            segmented_button_fg_color=BACKGROUND,
            segmented_button_selected_color=PRIMARY,
            segmented_button_selected_hover_color=PRIMARY_DARK,
            segmented_button_unselected_color=SIDEBAR,
            segmented_button_unselected_hover_color=SIDEBAR_HOVER,
            text_color="white")
        self.tabs.pack(fill="both", expand=True, padx=30, pady=(0, 20))
        for name in ("Complexity", "Measured Results", "Charts"):
            self.tabs.add(name)

        # Tab 1: theoretical complexity
        tab = self.tabs.tab("Complexity")
        self.complexity_table = ctk.CTkFrame(tab, fg_color="transparent")
        self.complexity_table.pack(fill="x", padx=8, pady=(8, 6))
        ctk.CTkLabel(tab, text=COMPLEXITY_NOTES, text_color=MUTED_TEXT,
                     font=(FONT, 12), anchor="w", justify="left",
                     wraplength=780).pack(fill="x", padx=14, pady=(4, 0))

        # Tab 2: measured results
        tab = self.tabs.tab("Measured Results")
        self.results_table = ctk.CTkFrame(tab, fg_color="transparent")
        self.results_table.pack(fill="x", padx=8, pady=(8, 6))
        self.results_summary = ctk.CTkLabel(
            tab, text="", text_color=TEXT, font=(FONT, 13, "bold"),
            anchor="w", justify="left", wraplength=780)
        self.results_summary.pack(fill="x", padx=14, pady=(4, 2))
        self.results_note = ctk.CTkLabel(
            tab, text="", text_color=MUTED_TEXT, font=(FONT, 12),
            anchor="w", justify="left", wraplength=780)
        self.results_note.pack(fill="x", padx=14)

        # Tab 3: Matplotlib charts (drawn inside the window)
        tab = self.tabs.tab("Charts")
        self.figure = Figure(figsize=(8, 3.2), dpi=100, facecolor=CARD,
                             layout="tight")
        self.chart_canvas = FigureCanvasTkAgg(self.figure, master=tab)
        chart_widget = self.chart_canvas.get_tk_widget()
        chart_widget.configure(bg=CARD, highlightthickness=0)
        chart_widget.pack(fill="both", expand=True)

    def show_complexity_tab(self):
        fill_table(self.complexity_table,
                   ["Algorithm", "Best case", "Average case", "Worst case",
                    "Space"],
                   complexity_rows())

    def show_results_placeholder(self):
        for widget in self.results_table.winfo_children():
            widget.destroy()
        message = ctk.CTkLabel(
            self.results_table,
            text="No results yet. Press 'Run Comparison' to measure all "
                 "algorithms on your computer.",
            text_color=MUTED_TEXT, font=(FONT, 14))
        message.pack(pady=40)

    # ------------------------------------------------------------------
    # Running the benchmark (one algorithm at a time, so the window
    # stays responsive)
    # ------------------------------------------------------------------
    def run_comparison(self):
        if self.running:
            return

        size = int(self.size_menu.get())
        kind = self.dataset_menu.get()

        # One dataset for every algorithm, so the comparison is fair
        self.dataset = make_dataset(size, kind)
        self.search_data = make_sorted_copy(self.dataset)
        # A target that is NOT in the array = worst case for searching
        self.search_target = max(self.search_data) + 1
        self.dataset_label = f"{kind} array with {size} elements"

        self.results = {}
        self.jobs = SORT_NAMES + SEARCH_NAMES
        self.running = True
        self.run_button.configure(state="disabled")
        self.run_next_job()

    def run_next_job(self):
        if not self.jobs:
            self.finish_comparison()
            return
        name = self.jobs[0]
        self.jobs = self.jobs[1:]
        self.status_label.configure(text=f"Measuring {name}...")
        # Wait a moment so the window can repaint the status text
        self.after(30, self.measure_job, name)

    def measure_job(self, name):
        if name in SORT_NAMES:
            self.results[name] = measure_sort(name, self.dataset)
        else:
            self.results[name] = measure_search(name, self.search_data,
                                                self.search_target)
        self.run_next_job()

    def finish_comparison(self):
        self.running = False
        self.run_button.configure(state="normal")
        self.status_label.configure(text=f"Finished: {self.dataset_label}.")
        self.show_results()
        self.draw_charts()
        self.tabs.set("Measured Results")

    # ------------------------------------------------------------------
    # Showing the results
    # ------------------------------------------------------------------
    def show_results(self):
        rows = []
        for name in SORT_NAMES + SEARCH_NAMES:
            data = self.results[name]
            swaps = "-" if data["swaps"] is None else f"{data['swaps']:,}"
            movements = ("-" if data["movements"] is None
                         else f"{data['movements']:,}")
            rows.append([name, f"{data['time_ms']:.4f}",
                         f"{data['comparisons']:,}", swaps, movements])
        fill_table(self.results_table,
                   ["Algorithm", "Time (ms)", "Comparisons", "Swaps",
                    "Movements"], rows)

        fastest = min(SORT_NAMES, key=lambda n: self.results[n]["time_ms"])
        fewest = min(SORT_NAMES, key=lambda n: self.results[n]["comparisons"])
        self.results_summary.configure(
            text=(f"Fastest sort: {fastest} "
                  f"({self.results[fastest]['time_ms']:.4f} ms).   "
                  f"Fewest comparisons: {fewest} "
                  f"({self.results[fewest]['comparisons']:,})."))
        self.results_note.configure(
            text=("Times are the fastest of 5 runs, measured without any "
                  "animation. The searching rows use the sorted version of "
                  "the same data and a target that is not in the array "
                  "(worst case)."))

    def draw_charts(self):
        figure = self.figure
        figure.clear()

        if not self.results:
            figure.text(0.5, 0.5,
                        "Press 'Run Comparison' to see the charts.",
                        ha="center", va="center", color=MUTED_TEXT,
                        fontsize=12)
            self.chart_canvas.draw()
            return

        names = [SHORT_NAMES[name] for name in SORT_NAMES]
        times = [self.results[n]["time_ms"] for n in SORT_NAMES]
        comparisons = [self.results[n]["comparisons"] for n in SORT_NAMES]
        # Bubble, Selection and Quick Sort swap; Merge Sort moves values
        work = [self.results[n]["swaps"] + self.results[n]["movements"]
                for n in SORT_NAMES]

        charts = [
            ("Execution time (ms)", times, [f"{v:.3f}" for v in times]),
            ("Comparisons", comparisons, [f"{v:,}" for v in comparisons]),
            ("Swaps / movements", work, [f"{v:,}" for v in work]),
        ]

        for position, (title, values, labels) in enumerate(charts, start=1):
            axis = figure.add_subplot(1, 3, position)
            bars = axis.bar(names, values, color=CHART_COLORS)
            axis.bar_label(bars, labels=labels, fontsize=8, padding=2,
                           color=TEXT)
            axis.set_title(title, fontsize=11, color=TEXT, fontweight="bold")
            axis.set_facecolor(CARD)
            axis.margins(y=0.18)
            axis.tick_params(axis="x", labelsize=9, colors=TEXT)
            axis.tick_params(axis="y", labelsize=8, colors=MUTED_TEXT)
            axis.spines[["top", "right"]].set_visible(False)

        self.chart_canvas.draw()