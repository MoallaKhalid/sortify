"""Searching page: Linear Search and Binary Search visualizer."""

import tkinter as tk

import customtkinter as ctk

from algorithms.linear_search import linear_search
from algorithms.binary_search import binary_search
from algorithms.merge_sort import merge_sort
from gui import (BACKGROUND, PRIMARY, PRIMARY_DARK, TURQUOISE, TURQUOISE_DARK,
                 SECONDARY, SECONDARY_HOVER, CARD, TEXT, MUTED_TEXT, HIGHLIGHT,
                 SORTED, ERROR, FONT, parse_numbers, create_stat_box)

MAX_ELEMENTS = 20        # more boxes would be too small to read
STEP_DELAY_MS = 800      # pause between animation steps
READY_MESSAGE = "Enter your numbers and a target, then press Start Search."

# Colors of the number boxes
BOX_FILL = "#EAF4FB"
DIMMED_FILL = "#E3E8EC"
DIMMED_OUTLINE = "#C5D0D8"
DIMMED_TEXT = "#9AA9B5"

SEARCH_FUNCTIONS = {
    "Linear Search": linear_search,
    "Binary Search": binary_search,
}


def rounded_rectangle(canvas, x1, y1, x2, y2, radius, **options):
    """Draw a rectangle with rounded corners on a canvas."""
    points = [x1 + radius, y1, x1 + radius, y1, x2 - radius, y1, x2 - radius, y1,
              x2, y1, x2, y1 + radius, x2, y1 + radius, x2, y2 - radius,
              x2, y2 - radius, x2, y2, x2 - radius, y2, x2 - radius, y2,
              x1 + radius, y2, x1 + radius, y2, x1, y2, x1, y2 - radius,
              x1, y2 - radius, x1, y1 + radius, x1, y1 + radius, x1, y1]
    return canvas.create_polygon(points, smooth=True, **options)


class SearchingPage(ctk.CTkFrame):
    """Page where the user watches Linear or Binary Search step by step."""

    def __init__(self, parent):
        super().__init__(parent, fg_color=BACKGROUND, corner_radius=0)

        # Data and animation state
        self.numbers = []            # the array shown on screen
        self.steps = []              # recorded steps from the algorithm
        self.step_number = 0         # which step plays next
        self.result = None           # the final result dictionary
        self.comparisons = 0         # live comparison counter
        self.animation_job = None    # id returned by self.after()
        self.running = False
        self.clear_view()

        self.algorithm_var = ctk.StringVar(value="Linear Search")

        title = ctk.CTkLabel(self, text="Searching Visualizer", text_color=TEXT,
                             font=(FONT, 26, "bold"))
        title.pack(anchor="w", padx=30, pady=(24, 12))

        self.build_controls()
        self.build_visualization()
        self.build_results()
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
        for name in SEARCH_FUNCTIONS:
            radio = ctk.CTkRadioButton(
                row1, text=name, variable=self.algorithm_var, value=name,
                command=self.reset, fg_color=PRIMARY, hover_color=PRIMARY_DARK,
                text_color=TEXT, font=(FONT, 14))
            radio.pack(side="left", padx=(0, 20))
        ctk.CTkLabel(row1, text="Binary Search needs a sorted array",
                     text_color=MUTED_TEXT, font=(FONT, 12)).pack(side="right")

        # Row 2: array and target inputs
        row2 = ctk.CTkFrame(card, fg_color="transparent")
        row2.pack(fill="x", padx=20, pady=6)
        ctk.CTkLabel(row2, text="Array:", text_color=TEXT,
                     font=(FONT, 14, "bold")).pack(side="left")
        self.array_entry = ctk.CTkEntry(
            row2, width=400, height=36, font=(FONT, 14), fg_color=BACKGROUND,
            border_color="#C9DDEB", text_color=TEXT,
            placeholder_text="e.g. 3, 7, 9, 12, 18")
        self.array_entry.insert(0, "3, 7, 9, 12, 18, 25, 31, 40")
        self.array_entry.pack(side="left", padx=(10, 24))
        self.array_entry.bind("<KeyRelease>", self.on_input_change)

        ctk.CTkLabel(row2, text="Target:", text_color=TEXT,
                     font=(FONT, 14, "bold")).pack(side="left")
        self.target_entry = ctk.CTkEntry(
            row2, width=100, height=36, font=(FONT, 14), fg_color=BACKGROUND,
            border_color="#C9DDEB", text_color=TEXT)
        self.target_entry.insert(0, "18")
        self.target_entry.pack(side="left", padx=10)

        # Row 3: buttons
        row3 = ctk.CTkFrame(card, fg_color="transparent")
        row3.pack(fill="x", padx=20, pady=(6, 16))
        self.start_button = ctk.CTkButton(
            row3, text="Start Search", width=140, height=38, corner_radius=10,
            fg_color=PRIMARY, hover_color=PRIMARY_DARK, text_color="white",
            font=(FONT, 14, "bold"), command=self.start_search)
        self.start_button.pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            row3, text="Reset", width=100, height=38, corner_radius=10,
            fg_color=SECONDARY, hover_color=SECONDARY_HOVER, text_color=TEXT,
            font=(FONT, 14, "bold"), command=self.reset
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            row3, text="Sort Array", width=120, height=38, corner_radius=10,
            fg_color=TURQUOISE, hover_color=TURQUOISE_DARK, text_color="white",
            font=(FONT, 14, "bold"), command=self.sort_input_array
        ).pack(side="left")

    def build_visualization(self):
        card = ctk.CTkFrame(self, fg_color=CARD, corner_radius=16)
        card.pack(fill="both", expand=True, padx=30, pady=(0, 12))

        # A canvas is a drawing area. We draw the number boxes on it.
        self.canvas = tk.Canvas(card, bg=CARD, highlightthickness=0, height=170)
        self.canvas.pack(fill="both", expand=True, padx=16, pady=(14, 0))
        self.canvas.bind("<Configure>", lambda event: self.draw())

        self.status_label = ctk.CTkLabel(
            card, text=READY_MESSAGE, text_color=TEXT, font=(FONT, 14),
            anchor="w", justify="left")
        self.status_label.pack(fill="x", padx=22, pady=(4, 14))

    def build_results(self):
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", padx=24, pady=(0, 20))
        for column in range(3):
            row.grid_columnconfigure(column, weight=1, uniform="stats")

        box, self.comparisons_value = create_stat_box(row, "Comparisons")
        box.grid(row=0, column=0, sticky="ew", padx=6)
        box, self.index_value = create_stat_box(row, "Element Index")
        box.grid(row=0, column=1, sticky="ew", padx=6)
        box, self.result_value = create_stat_box(row, "Result")
        box.grid(row=0, column=2, sticky="ew", padx=6)

    # ------------------------------------------------------------------
    # Reading and checking the input
    # ------------------------------------------------------------------
    def read_array(self):
        """Read the array box. Raises ValueError if it is not valid."""
        numbers = parse_numbers(self.array_entry.get())
        if len(numbers) > MAX_ELEMENTS:
            raise ValueError(f"Please enter at most {MAX_ELEMENTS} numbers.")
        return numbers

    def read_target(self):
        """Read the target box. Raises ValueError if it is not valid."""
        text = self.target_entry.get().strip()
        if text == "":
            raise ValueError("Please enter a target number.")
        try:
            return int(text)
        except ValueError:
            raise ValueError("The target must be a whole number.") from None

    def on_input_change(self, event=None):
        """Update the picture while the user types a valid array."""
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
    def start_search(self):
        if self.running:
            return
        try:
            numbers = self.read_array()
            target = self.read_target()
        except ValueError as error:
            self.show_message(str(error), is_error=True)
            return

        self.stop_animation()
        self.numbers = numbers
        self.clear_view()
        self.reset_stats()

        search = SEARCH_FUNCTIONS[self.algorithm_var.get()]
        result = search(numbers, target, record_steps=True)

        # Binary Search refuses unsorted input and returns an error message
        if result["error"] is not None:
            self.draw()
            self.show_message(result["error"], is_error=True)
            self.result_value.configure(text="Not searched", text_color=ERROR)
            return

        self.result = result
        self.steps = result["steps"]
        self.step_number = 0
        self.running = True
        self.start_button.configure(state="disabled")
        self.play_next_step()

    def reset(self):
        """Stop the animation and show the plain array again."""
        self.stop_animation()
        self.clear_view()
        self.reset_stats()
        try:
            self.numbers = self.read_array()
            self.show_message(READY_MESSAGE)
        except ValueError as error:
            self.numbers = []
            self.show_message(str(error), is_error=True)
        self.draw()

    def sort_input_array(self):
        """Sort the typed array (handy before using Binary Search)."""
        if self.running:
            return
        try:
            numbers = self.read_array()
        except ValueError as error:
            self.show_message(str(error), is_error=True)
            return
        sorted_numbers = merge_sort(numbers)["sorted_array"]
        self.array_entry.delete(0, "end")
        self.array_entry.insert(0, ", ".join(str(n) for n in sorted_numbers))
        self.reset()

    # ------------------------------------------------------------------
    # Animation
    # ------------------------------------------------------------------
    def play_next_step(self):
        """Show one recorded step, then schedule the next one."""
        self.animation_job = None
        step = self.steps[self.step_number]
        self.step_number += 1
        self.apply_step(step)

        # The last step is always "found" or "not_found"
        if step["type"] in ("found", "not_found"):
            self.finish_search()
        else:
            self.animation_job = self.after(STEP_DELAY_MS, self.play_next_step)

    def apply_step(self, step):
        """Update the picture and the counters for one step."""
        kind = step["type"]
        indices = step["indices"]
        count = len(self.numbers)

        # Work out which boxes are already ruled out (shown in grey)
        if "low" in step:
            # Binary Search: everything outside the search range is ruled out
            dimmed = {i for i in range(count)
                      if i < step["low"] or i > step["high"]}
        elif kind == "not_found":
            dimmed = set(range(count))
        else:
            # Linear Search: everything before the current box was checked
            dimmed = set(range(indices[0]))

        self.view = {
            "current": indices[0] if kind == "compare" else None,
            "found": indices[0] if kind == "found" else None,
            "dimmed": dimmed,
        }

        if kind == "compare":
            self.comparisons += 1
            self.comparisons_value.configure(text=str(self.comparisons))

        self.show_message(step["message"])
        self.draw()

    def finish_search(self):
        """Show the final result."""
        self.running = False
        self.start_button.configure(state="normal")
        result = self.result
        self.comparisons_value.configure(text=str(result["comparisons"]))
        if result["found"]:
            self.index_value.configure(text=str(result["index"]))
            self.result_value.configure(text="Found", text_color=SORTED)
        else:
            self.index_value.configure(text="-")
            self.result_value.configure(text="Not found", text_color=ERROR)

    def stop_animation(self):
        """Cancel a running animation."""
        if self.animation_job is not None:
            self.after_cancel(self.animation_job)
            self.animation_job = None
        self.running = False
        self.start_button.configure(state="normal")

    # ------------------------------------------------------------------
    # Small helpers
    # ------------------------------------------------------------------
    def clear_view(self):
        self.view = {"current": None, "found": None, "dimmed": set()}

    def reset_stats(self):
        self.comparisons = 0
        self.comparisons_value.configure(text="0")
        self.index_value.configure(text="-")
        self.result_value.configure(text="-", text_color=TEXT)

    def show_message(self, text, is_error=False):
        self.status_label.configure(text=text,
                                    text_color=ERROR if is_error else TEXT)

    # ------------------------------------------------------------------
    # Drawing
    # ------------------------------------------------------------------
    def box_colors(self, index):
        """Return (fill, outline, text color) for one number box."""
        if index == self.view["found"]:
            return SORTED, SORTED, "white"
        if index == self.view["current"]:
            return HIGHLIGHT, HIGHLIGHT, "white"
        if index in self.view["dimmed"]:
            return DIMMED_FILL, DIMMED_OUTLINE, DIMMED_TEXT
        return BOX_FILL, PRIMARY, TEXT

    def draw(self):
        """Draw all number boxes on the canvas."""
        canvas = self.canvas
        canvas.delete("all")
        width = canvas.winfo_width()
        height = canvas.winfo_height()
        if width < 50 or height < 50:
            return  # the canvas is not on screen yet

        count = len(self.numbers)
        if count == 0:
            canvas.create_text(width / 2, height / 2,
                               text="Enter some numbers above to see them here",
                               fill=MUTED_TEXT, font=(FONT, 14))
            return

        gap = 8
        box_size = (width - 40 - gap * (count - 1)) / count
        box_size = max(14, min(64, box_size))
        total_width = count * box_size + gap * (count - 1)
        start_x = (width - total_width) / 2
        top = max(10, (height - box_size - 24) / 2)

        if box_size >= 44:
            font_size = 16
        elif box_size >= 30:
            font_size = 12
        else:
            font_size = 9
        radius = min(10, box_size / 4)

        for index, value in enumerate(self.numbers):
            x1 = start_x + index * (box_size + gap)
            x2 = x1 + box_size
            y1 = top
            y2 = top + box_size
            fill, outline, text_color = self.box_colors(index)

            rounded_rectangle(canvas, x1, y1, x2, y2, radius,
                              fill=fill, outline=outline, width=2)
            canvas.create_text((x1 + x2) / 2, (y1 + y2) / 2, text=str(value),
                               fill=text_color, font=(FONT, font_size, "bold"))
            # Index number under the box
            canvas.create_text((x1 + x2) / 2, y2 + 14, text=str(index),
                               fill=MUTED_TEXT, font=(FONT, 10))