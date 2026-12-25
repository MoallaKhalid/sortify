"""Home page: welcome banner with developer credit, algorithm cards and footer."""

import customtkinter as ctk

from gui import (BACKGROUND, PRIMARY, PRIMARY_DARK, TURQUOISE, TURQUOISE_DARK,
                 CARD, TEXT, MUTED_TEXT, FONT)

# Developer credit shown on the welcome page (edit the text here if needed)
DEVELOPER_NAME = "MOALLA KHALID"
DEVELOPER_PROGRAM = "BS Artificial Intelligence | 3rd Semester"
DEVELOPER_UNIVERSITY = "University of Layyah"
FOOTER_TEXT = "\u00a9 2026 Sortify | Built with Python"

# The credit card sits beside the welcome text when the banner is at least
# this wide (in pixels). On narrower windows it moves below the text.
CREDIT_BESIDE_MIN_WIDTH = 980

# (name, category, short description)
ALGORITHMS = [
    ("Linear Search", "Searching",
     "Checks every element one by one from left to right."),
    ("Binary Search", "Searching",
     "Repeatedly halves a sorted array to find the target."),
    ("Bubble Sort", "Sorting",
     "Swaps neighbouring elements that are in the wrong order."),
    ("Selection Sort", "Sorting",
     "Picks the smallest remaining value and places it first."),
    ("Merge Sort", "Sorting",
     "Splits the array, sorts each half and merges them."),
    ("Quick Sort", "Sorting",
     "Partitions around a pivot, then sorts both sides."),
]


class DashboardPage(ctk.CTkFrame):
    """The home page. 'navigate' is a function that switches pages."""

    def __init__(self, parent, navigate):
        super().__init__(parent, fg_color=BACKGROUND, corner_radius=0)
        self.navigate = navigate
        self.credit_beside = True   # is the credit card beside the welcome text?
        self.build_welcome_banner()
        # The footer is built before the cards so it always keeps its space
        self.build_footer()
        self.build_algorithm_cards()

    def build_welcome_banner(self):
        """Blue banner with the introduction, buttons and developer credit."""
        banner = ctk.CTkFrame(self, fg_color=PRIMARY, corner_radius=20)
        banner.pack(fill="x", padx=30, pady=(30, 15))
        banner.grid_columnconfigure(0, weight=1)

        # Left side: welcome text and navigation buttons
        content = ctk.CTkFrame(banner, fg_color="transparent")
        content.grid(row=0, column=0, sticky="w")

        title = ctk.CTkLabel(content, text="Welcome to SORTIFY",
                             text_color="white", font=(FONT, 30, "bold"))
        title.pack(anchor="w", padx=30, pady=(26, 4))

        intro = ctk.CTkLabel(
            content,
            text=("Learn searching and sorting algorithms by watching them "
                  "work step by step.\nEnter your own numbers, compare "
                  "algorithms and see how fast each one really is."),
            text_color="white", font=(FONT, 14), justify="left")
        intro.pack(anchor="w", padx=30)

        button_row = ctk.CTkFrame(content, fg_color="transparent")
        button_row.pack(anchor="w", padx=30, pady=(18, 26))

        for page_name, label in (("Searching", "Start Searching"),
                                 ("Sorting", "Start Sorting"),
                                 ("Performance", "Performance Analysis")):
            button = ctk.CTkButton(
                button_row, text=label, width=170, height=38, corner_radius=10,
                fg_color="white", hover_color="#EAF4FB", text_color=PRIMARY,
                font=(FONT, 14, "bold"),
                command=lambda name=page_name: self.navigate(name))
            button.pack(side="left", padx=(0, 12))

        # Right side: developer credit card
        self.credit_card = self.create_credit_card(banner)
        self.place_credit_card()
        banner.bind("<Configure>", self.on_banner_resize)

    def create_credit_card(self, parent):
        """Build the small white card with the developer information."""
        card = ctk.CTkFrame(parent, fg_color=CARD, corner_radius=16,
                            border_width=1, border_color="#D6E8F5")

        caption = ctk.CTkLabel(card, text="DESIGNED & DEVELOPED BY",
                               text_color=MUTED_TEXT, font=(FONT, 10, "bold"))
        caption.pack(anchor="w", padx=22, pady=(16, 0))

        # Short turquoise line as a subtle accent
        accent = ctk.CTkFrame(card, width=36, height=3, corner_radius=2,
                              fg_color=TURQUOISE)
        accent.pack(anchor="w", padx=22, pady=(6, 8))

        name = ctk.CTkLabel(card, text=DEVELOPER_NAME, text_color=TEXT,
                            font=(FONT, 22, "bold"))
        name.pack(anchor="w", padx=22)

        program = ctk.CTkLabel(card, text=DEVELOPER_PROGRAM,
                               text_color=PRIMARY_DARK, font=(FONT, 12, "bold"))
        program.pack(anchor="w", padx=22, pady=(4, 0))

        university = ctk.CTkLabel(card, text=DEVELOPER_UNIVERSITY,
                                  text_color=MUTED_TEXT, font=(FONT, 12))
        university.pack(anchor="w", padx=22, pady=(0, 16))

        return card

    def place_credit_card(self):
        """Put the credit card beside the text (wide) or below it (narrow)."""
        if self.credit_beside:
            self.credit_card.grid(row=0, column=1, columnspan=1, sticky="e",
                                  padx=(10, 30), pady=24)
        else:
            self.credit_card.grid(row=1, column=0, columnspan=2, sticky="w",
                                  padx=30, pady=(0, 26))

    def on_banner_resize(self, event):
        """Move the credit card when the window becomes wide or narrow."""
        beside = event.width >= CREDIT_BESIDE_MIN_WIDTH
        if beside != self.credit_beside:
            self.credit_beside = beside
            self.place_credit_card()

    def build_footer(self):
        """A thin divider line and the copyright text at the bottom."""
        footer = ctk.CTkFrame(self, fg_color="transparent")
        footer.pack(side="bottom", fill="x", padx=30, pady=(0, 8))

        line = ctk.CTkFrame(footer, height=1, fg_color="#D6E3EE")
        line.pack(fill="x")

        text = ctk.CTkLabel(footer, text=FOOTER_TEXT, text_color=MUTED_TEXT,
                            font=(FONT, 11))
        text.pack(pady=(6, 0))

    def build_algorithm_cards(self):
        """A grid of six white cards, three per row."""
        heading = ctk.CTkLabel(self, text="Algorithms", text_color=TEXT,
                               font=(FONT, 20, "bold"))
        heading.pack(anchor="w", padx=30, pady=(10, 0))

        grid = ctk.CTkFrame(self, fg_color="transparent")
        grid.pack(fill="both", expand=True, padx=22, pady=(0, 20))

        for column in range(3):
            grid.grid_columnconfigure(column, weight=1, uniform="cards")
        for row in range(2):
            grid.grid_rowconfigure(row, weight=1, uniform="cards")

        for number, (name, category, description) in enumerate(ALGORITHMS):
            row = number // 3
            column = number % 3
            self.create_card(grid, name, category, description, row, column)

    def create_card(self, parent, name, category, description, row, column):
        """Build one algorithm card."""
        # Searching cards are turquoise, sorting cards are blue
        if category == "Searching":
            color, hover = TURQUOISE, TURQUOISE_DARK
        else:
            color, hover = PRIMARY, PRIMARY_DARK

        card = ctk.CTkFrame(parent, fg_color=CARD, corner_radius=16)
        card.grid(row=row, column=column, sticky="nsew", padx=8, pady=8)

        tag = ctk.CTkLabel(card, text=f"  {category}  ", fg_color=color,
                           text_color="white", corner_radius=8,
                           font=(FONT, 11, "bold"))
        tag.pack(anchor="w", padx=18, pady=(18, 8))

        title = ctk.CTkLabel(card, text=name, text_color=TEXT,
                             font=(FONT, 18, "bold"))
        title.pack(anchor="w", padx=18)

        text = ctk.CTkLabel(card, text=description, text_color=MUTED_TEXT,
                            font=(FONT, 13), wraplength=200, justify="left")
        text.pack(anchor="w", padx=18, pady=(4, 0))

        open_button = ctk.CTkButton(
            card, text="Open visualizer", height=32, corner_radius=8,
            fg_color=color, hover_color=hover, text_color="white",
            font=(FONT, 13, "bold"),
            command=lambda: self.navigate(category))
        open_button.pack(anchor="w", padx=18, pady=(12, 16))