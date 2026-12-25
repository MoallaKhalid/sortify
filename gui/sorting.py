"""Sorting page: Bubble, Selection, Merge and Quick Sort visualizer."""

import random
import time
import tkinter as tk

import customtkinter as ctk

from algorithms.bubble_sort import bubble_sort
from algorithms.selection_sort import selection_sort
from algorithms.merge_sort import merge_sort
from algorithms.quick_sort import quick_sort
from gui import (BACKGROUND, SIDEBAR, PRIMARY, PRIMARY_DARK, TURQUOISE,
                 TURQUOISE_DARK, SECONDARY, SECONDARY_HOVER, CARD, TEXT,
                 MUTED_TEXT, HIGHLIGHT, SORTED, ERROR, FONT, parse_numbers,
                 create_stat_box)

MAX_ELEMENTS = 40
# Delay in milliseconds for speed levels 1 (slowest) to 10 (fastest)
SPEED_DELAYS_MS = [900, 600, 400, 280, 200, 140, 90, 60, 35, 15]
READY_MESSAGE = "Enter numbers or generate a random array, then press Start."

SORT_FUNCTIONS = {
    "Bubble Sort": bubble_sort,
    "Selection Sort": selection_sort,
    "Merge Sort": merge_sort,
    "Quick Sort": quick_sort,
}

# Bar colors
BAR_COLOR = PRIMARY
COMPARE_COLOR = HIGHLIGHT
MOVE_COLOR = TURQUOISE
PIVOT_COLOR = SIDEBAR


class SortingPage(ctk.CTkFrame):
    """Page where the user watches a sorting algorithm step by step."""

    def __init__(self, parent):
        super().__init__(parent, fg_color=BACKGROUND, corner_radius=0)

        # Data and animation state
        self.numbers = []            # the array typed by the user
        self.display_array = []      # the array as it looks at this moment
        self.steps = []              # recorded steps from the algorithm
        self.step_number = 0
        self.final_result = None
        self.execution_time_text = "-"
        self.animation_job = None    # id returned by self.after()
        self.running = False
        self.paused = False

        # What the canvas should draw
        self.highlights = {}         # bar index -> color for this step
        self.sorted_indices = set()  # bars that are in their final place
        self.pivot_index = None      # Quick Sort pivot bar

        # Live counters
        self.comparisons = 0
        self.swaps = 0
        self.movements = 0

        self.algorithm_var = ctk.StringVar(value="Bubble Sort")

        title = ctk.CTkLabel(self, text="Sorting Visualizer", text_color=TEXT,
                             font=(FONT, 26, "bold"))
        title.pack(anchor="w", padx=30, pady=(24, 12))

        self.build_controls()
        self.build_visualization()
        self.build_statistics()
        self.reset()

    # ------------------------------------------------------------------
    # Building the screen
    # ------------------------------------------------------------------
    def build_controls(self):
        card = ctk.CTkFrame(self, fg_color=CARD, corner_radius=16)
        card.pack(fill="x", padx=30, pady=(0, 12))

        # Row 1: choose the algorithm
        row1 = ctk.CTkFrame(card, fg_color="transparent")
        row1.pack(fill="x", padx=20, pady=(16, 6))
        ctk.CTkLabel(row1, text="Algorithm:", text_color=TEXT,
                     font=(FONT, 14, "bold")).pack(side="left", padx=(0, 14))
        for name in SORT_FUNCTIONS:
            radio = ctk.CTkRadioButton(
                row1, text=name, variable=self.algorithm_var, value=name,
                command=self.reset, fg_color=PRIMARY, hover_color=PRIMARY_DARK,
                text_color=TEXT, font=(FONT, 14))
            radio.pack(side="left", padx=(0, 20))

        # Row 2: array input and random button
        row2 = ctk.CTkFrame(card, fg_color="transparent")
        row2.pack(fill="x", padx=20, pady=6)
        ctk.CTkLabel(row2, text="Array:", text_color=TEXT,
                     font=(FONT, 14, "bold")).pack(side="left")
        self.array_entry = ctk.CTkEntry(
            row2, width=430, height=36, font=(FONT, 14), fg_color=BACKGROUND,
            border_color="#C9DDEB", text_color=TEXT,
            placeholder_text="e.g. 45, 12, 78, -5, 33")
        self.array_entry.insert(0, "45, 12, 78, 23, 56, 9, 91, 34, 67, 5, 23")
        self.array_entry.pack(side="left", padx=(10, 16))
        self.array_entry.bind("<KeyRelease>", self.on_input_change)

        ctk.CTkButton(
            row2, text="Generate Random Array", width=190, height=36,
            corner_radius=10, fg_color=TURQUOISE, hover_color=TURQUOISE_DARK,
            text_color="white", font=(FONT, 14, "bold"),
            command=self.generate_random_array).pack(side="left")

        # Row 3: Start / Pause / Reset and the speed slider
        row3 = ctk.CTkFrame(card, fg_color="transparent")
        row3.pack(fill="x", padx=20, pady=(6, 16))

        self.start_button = ctk.CTkButton(
            row3, text="Start", width=100, height=38, corner_radius=10,
            fg_color=PRIMARY, hover_color=PRIMARY_DARK, text_color="white",
            font=(FONT, 14, "bold"), command=self.start_sorting)
        self.start_button.pack(side="left", padx=(0, 10))

        self.pause_button = ctk.CTkButton(
            row3, text="Pause", width=100, height=38, corner_radius=10,
            fg_color=SECONDARY, hover_color=SECONDARY_HOVER, text_color=TEXT,
            font=(FONT, 14, "bold"), state="disabled",
            command=self.toggle_pause)
        self.pause_button.pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            row3, text="Reset", width=100, height=38, corner_radius=10,
            fg_color=SECONDARY, hover_color=SECONDARY_HOVER, text_color=TEXT,
            font=(FONT, 14, "bold"), command=self.reset
        ).pack(side="left", padx=(0, 30))

        ctk.CTkLabel(row3, text="Speed:", text_color=TEXT,
                     font=(FONT, 14, "bold")).pack(side="left", padx=(0, 8))
        ctk.CTkLabel(row3, text="Slow", text_color=MUTED_TEXT,
                     font=(FONT, 12)).pack(side="left")
        self.speed_slider = ctk.CTkSlider(
            row3, from_=1, to=10, number_of_steps=9, width=180,
            progress_color=PRIMARY, button_color=PRIMARY,
            button_hover_color=PRIMARY_DARK)
        self.speed_slider.set(6)
        self.speed_slider.pack(side="left", padx=8)
        ctk.CTkLabel(row3, text="Fast", text_color=MUTED_TEXT,
                     font=(FONT, 12)).pack(side="left")

    def build_visualization(self):
        card = ctk.CTkFrame(self, fg_color=CARD, corner_radius=16)
        card.pack(fill="both", expand=True, padx=30, pady=(0, 12))

        # Color legend
        legend = ctk.CTkFrame(card, fg_color="transparent")
        legend.pack(fill="x", padx=22, pady=(12, 0))
        for color, label in ((BAR_COLOR, "Unsorted"),
                             (COMPARE_COLOR, "Comparing"),
                             (MOVE_COLOR, "Swapped / moved"),
                             (PIVOT_COLOR, "Pivot (Quick Sort)"),
                             (SORTED, "Sorted")):
            ctk.CTkLabel(legend, text=f"\u25CF {label}", text_color=color,
                         font=(FONT, 12, "bold")).pack(side="left", padx=(0, 18))

        # The canvas is the drawing area for the bars
        self.canvas = tk.Canvas(card, bg=CARD, highlightthickness=0, height=200)
        self.canvas.pack(fill="both", expand=True, padx=16, pady=(4, 0))
        self.canvas.bind("<Configure>", lambda event: self.draw())

        self.status_label = ctk.CTkLabel(
            card, text=READY_MESSAGE, text_color=TEXT, font=(FONT, 14),
            anchor="w", justify="left")
        self.status_label.pack(fill="x", padx=22, pady=(4, 14))

    def build_statistics(self):
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", padx=24, pady=(0, 20))
        for column in range(4):
            row.grid_columnconfigure(column, weight=1, uniform="stats")

        box, self.comparisons_value = create_stat_box(row, "Comparisons")
        box.grid(row=0, column=0, sticky="ew", padx=6)
        box, self.swaps_value = create_stat_box(row, "Swaps")
        box.grid(row=0, column=1, sticky="ew", padx=6)
        box, self.movements_value = create_stat_box(row, "Element Movements")
        box.grid(row=0, column=2, sticky="ew", padx=6)
        box, self.time_value = create_stat_box(row, "Execution Time")
        box.grid(row=0, column=3, sticky="ew", padx=6)

    # ------------------------------------------------------------------
    # Reading and checking the input
    # ------------------------------------------------------------------
    def read_array(self):
        """Read the array box. Raises ValueError if it is not valid."""
        numbers = parse_numbers(self.array_entry.get())
        if len(numbers) > MAX_ELEMENTS:
            raise ValueError(f"Please enter at most {MAX_ELEMENTS} numbers.")
        return numbers

    def on_input_change(self, event=None):
        """Update the bars while the user types a valid array."""
        if self.running:
            return
        try:
            self.read_array()
        except ValueError:
            return  # ignore half-typed input
        self.reset()

    # ------------------------------------------------------------------
    # Buttons
    # ------------------------------------------------------------------
    def generate_random_array(self):
        """Fill the array box with random numbers."""
        size = random.randint(12, 25)
        numbers = [random.randint(5, 99) for _ in range(size)]
        self.array_entry.delete(0, "end")
        self.array_entry.insert(0, ", ".join(str(n) for n in numbers))
        self.reset()

    def start_sorting(self):
        if self.running:
            return
        try:
            numbers = self.read_array()
        except ValueError as error:
            self.show_message(str(error), is_error=True)
            return

        self.stop_animation()
        self.reset_view(numbers)

        sort_function = SORT_FUNCTIONS[self.algorithm_var.get()]

        # 1) Measure the real execution time WITHOUT any animation steps
        start_time = time.perf_counter()
        sort_function(numbers)
        elapsed = time.perf_counter() - start_time
        self.execution_time_text = f"{elapsed * 1000:.4f} ms"

        # 2) Run again, this time recording the steps to animate
        self.final_result = sort_function(numbers, record_steps=True)
        self.steps = self.final_result["steps"]
        self.step_number = 0

        self.running = True
        self.paused = False
        self.start_button.configure(state="disabled")
        self.pause_button.configure(state="normal", text="Pause")
        self.play_next_step()

    def toggle_pause(self):
        """Pause the animation, or continue it if it is paused."""
        if not self.running:
            return
        if self.paused:
            self.paused = False
            self.pause_button.configure(text="Pause")
            self.play_next_step()
        else:
            self.paused = True
            if self.animation_job is not None:
                self.after_cancel(self.animation_job)
                self.animation_job = None
            self.pause_button.configure(text="Resume")

    def reset(self):
        """Stop the animation and show the original array again."""
        self.stop_animation()
        try:
            numbers = self.read_array()
            self.show_message(READY_MESSAGE)
        except ValueError as error:
            numbers = []
            self.show_message(str(error), is_error=True)
        self.reset_view(numbers)

    # ------------------------------------------------------------------
    # Animation
    # ------------------------------------------------------------------
    def get_delay(self):
        """Delay between steps, read from the slider every time."""
        level = int(round(self.speed_slider.get()))
        return SPEED_DELAYS_MS[level - 1]

    def play_next_step(self):
        """Show one recorded step, then schedule the next one."""
        self.animation_job = None
        if self.paused or not self.running:
            return

        step = self.steps[self.step_number]
        self.step_number += 1
        self.apply_step(step)

        if self.step_number >= len(self.steps):
            self.finish_sorting()
        else:
            self.animation_job = self.after(self.get_delay(), self.play_next_step)

    def apply_step(self, step):
        """Update the bars and the counters for one step."""
        kind = step["type"]
        indices = step["indices"]

        self.display_array = step["array"]
        self.highlights = {}

        if kind == "sorted":
            self.sorted_indices.update(indices)
            self.pivot_index = None
        elif kind == "pivot":
            self.pivot_index = indices[0]
        else:
            # compare, swap or move
            color = COMPARE_COLOR if kind == "compare" else MOVE_COLOR
            for index in indices:
                # Keep the pivot bar dark while it is being compared
                if kind == "compare" and index == self.pivot_index:
                    continue
                self.highlights[index] = color

            if kind == "compare":
                self.comparisons += 1
            elif kind == "swap":
                self.swaps += 1
            elif kind == "move":
                self.movements += 1
            self.update_stats()

        self.show_message(step["message"])
        self.draw()

    def finish_sorting(self):
        """Everything is sorted: show the final numbers and the time."""
        self.running = False
        self.paused = False
        self.highlights = {}
        self.pivot_index = None
        self.sorted_indices = set(range(len(self.display_array)))

        result = self.final_result
        self.comparisons = result["comparisons"]
        self.swaps = result["swaps"]
        self.movements = result["movements"]
        self.update_stats()
        self.time_value.configure(text=self.execution_time_text)

        self.start_button.configure(state="normal")
        self.pause_button.configure(state="disabled", text="Pause")
        self.show_message("Sorting complete! The array is sorted.")
        self.draw()

    def stop_animation(self):
        """Cancel a running animation and restore the buttons."""
        if self.animation_job is not None:
            self.after_cancel(self.animation_job)
            self.animation_job = None
        self.running = False
        self.paused = False
        self.start_button.configure(state="normal")
        self.pause_button.configure(state="disabled", text="Pause")

    # ------------------------------------------------------------------
    # Small helpers
    # ------------------------------------------------------------------
    def reset_view(self, numbers):
        """Show 'numbers' as plain bars and zero all counters."""
        self.numbers = numbers
        self.display_array = list(numbers)
        self.highlights = {}
        self.sorted_indices = set()
        self.pivot_index = None
        self.comparisons = 0
        self.swaps = 0
        self.movements = 0
        self.update_stats()
        self.time_value.configure(text="-")
        self.draw()

    def update_stats(self):
        self.comparisons_value.configure(text=str(self.comparisons))
        self.swaps_value.configure(text=str(self.swaps))
        self.movements_value.configure(text=str(self.movements))

    def show_message(self, text, is_error=False):
        self.status_label.configure(text=text,
                                    text_color=ERROR if is_error else TEXT)

    # ------------------------------------------------------------------
    # Drawing
    # ------------------------------------------------------------------
    def bar_color(self, index):
        """Choose the color of one bar."""
        if index in self.highlights:
            return self.highlights[index]
        if index in self.sorted_indices:
            return SORTED
        if index == self.pivot_index:
            return PIVOT_COLOR
        return BAR_COLOR

    def draw(self):
        """Draw all bars on the canvas."""
        canvas = self.canvas
        canvas.delete("all")
        width = canvas.winfo_width()
        height = canvas.winfo_height()
        if width < 50 or height < 50:
            return  # the canvas is not on screen yet

        values = self.display_array
        count = len(values)
        if count == 0:
            canvas.create_text(width / 2, height / 2,
                               text="Enter some numbers above to see the bars",
                               fill=MUTED_TEXT, font=(FONT, 14))
            return

        margin_x = 24
        top = 30
        bottom = 24
        chart_height = height - top - bottom
        gap = 4 if count <= 30 else 2
        bar_width = (width - 2 * margin_x - gap * (count - 1)) / count
        bar_width = max(1, min(60, bar_width))
        total_width = count * bar_width + gap * (count - 1)
        start_x = (width - total_width) / 2

        # The baseline is zero, so negative numbers hang below it
        lowest = min(0, min(values))
        highest = max(0, max(values))
        span = (highest - lowest) or 1

        def y_of(value):
            return top + (highest - value) / span * chart_height

        zero_y = y_of(0)
        canvas.create_line(margin_x, zero_y, width - margin_x, zero_y,
                           fill="#C5D0D8")

        for index, value in enumerate(values):
            x1 = start_x + index * (bar_width + gap)
            x2 = x1 + bar_width
            y1 = min(zero_y, y_of(value))
            y2 = max(zero_y, y_of(value))
            if y2 - y1 < 3:          # make zero-value bars visible
                y1 = y2 - 3

            canvas.create_rectangle(x1, y1, x2, y2, fill=self.bar_color(index),
                                    outline="")

            # Show the number above the bar (or below for negatives)
            if bar_width >= 22:
                label_y = y1 - 10 if value >= 0 else y2 + 10
                font_size = 12 if bar_width >= 34 else 10
                canvas.create_text((x1 + x2) / 2, label_y, text=str(value),
                                   fill=TEXT, font=(FONT, font_size))