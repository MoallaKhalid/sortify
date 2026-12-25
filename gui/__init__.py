"""GUI package. Shared colors, font and small helper functions."""

import customtkinter as ctk

# Colors from the project palette
BACKGROUND = "#F0F7FC"
SIDEBAR = "#183B56"
PRIMARY = "#3498DB"
TURQUOISE = "#20BFA9"
CARD = "#FFFFFF"
TEXT = "#183247"
HIGHLIGHT = "#F39C4A"   # elements being compared
SORTED = "#27AE60"      # sorted elements

# Extra shades (hover colors, softer text, errors) that match the palette
SIDEBAR_HOVER = "#24557A"
PRIMARY_DARK = "#2C7FB8"
TURQUOISE_DARK = "#199C8A"
MUTED_TEXT = "#5B7488"
SECONDARY = "#E3EDF5"          # light buttons
SECONDARY_HOVER = "#D3E3EF"
ERROR = "#C0392B"

FONT = "Segoe UI"


def parse_numbers(text):
    """Turn text like '5, 3 -2 8' into the list [5, 3, -2, 8].

    Commas and spaces both work as separators.
    Raises ValueError with a friendly message if the text is not valid.
    """
    parts = text.replace(",", " ").split()
    if not parts:
        raise ValueError("Please enter at least one number.")

    numbers = []
    for part in parts:
        try:
            numbers.append(int(part))
        except ValueError:
            raise ValueError(f"'{part}' is not a whole number. "
                             "Use numbers separated by commas.") from None
    return numbers


def create_stat_box(parent, title):
    """Create a small white box with a title and a big value.

    Returns (box, value_label). The caller places the box and later
    changes the number with value_label.configure(text=...).
    """
    box = ctk.CTkFrame(parent, fg_color=CARD, corner_radius=14)

    name = ctk.CTkLabel(box, text=title, text_color=MUTED_TEXT,
                        font=(FONT, 12))
    name.pack(anchor="w", padx=16, pady=(10, 0))

    value = ctk.CTkLabel(box, text="-", text_color=TEXT,
                         font=(FONT, 22, "bold"))
    value.pack(anchor="w", padx=16, pady=(0, 10))

    return box, value