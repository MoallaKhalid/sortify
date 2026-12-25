"""SORTIFY - main window with sidebar navigation."""

import customtkinter as ctk

from gui import (BACKGROUND, SIDEBAR, SIDEBAR_HOVER, PRIMARY, PRIMARY_DARK, FONT)
from gui.dashboard import DashboardPage
from gui.searching import SearchingPage
from gui.sorting import SortingPage
from gui.performance import PerformancePage


class SortifyApp(ctk.CTk):
    """The main application window."""

    def __init__(self):
        super().__init__()
        self.title("SORTIFY - Searching & Sorting Visualizer")
        self.geometry("1100x700")
        self.minsize(1000, 650)
        self.configure(fg_color=BACKGROUND)

        # The window has two columns: sidebar (fixed) and content (stretches)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.nav_buttons = {}   # page name -> sidebar button
        self.pages = {}         # page name -> page frame
        self.current_page = None

        self.build_sidebar()
        self.build_pages()
        self.show_page("Home")

    def build_sidebar(self):
        """Create the navy sidebar with the logo and navigation buttons."""
        sidebar = ctk.CTkFrame(self, width=230, corner_radius=0, fg_color=SIDEBAR)
        sidebar.grid(row=0, column=0, sticky="ns")
        sidebar.pack_propagate(False)  # keep the fixed width

        logo = ctk.CTkLabel(sidebar, text="SORTIFY", text_color="white",
                            font=(FONT, 30, "bold"))
        logo.pack(anchor="w", padx=24, pady=(34, 0))

        tagline = ctk.CTkLabel(sidebar, text="Searching & Sorting\nVisualizer",
                               text_color="#9FB8CC", font=(FONT, 12),
                               justify="left")
        tagline.pack(anchor="w", padx=24, pady=(0, 30))

        for page_name in ("Home", "Searching", "Sorting", "Performance"):
            button = ctk.CTkButton(
                sidebar, text=page_name, anchor="w", height=44,
                corner_radius=10, border_spacing=14,
                fg_color="transparent", hover_color=SIDEBAR_HOVER,
                text_color="white", font=(FONT, 15),
                # name=page_name saves the current name for this button
                command=lambda name=page_name: self.show_page(name))
            button.pack(fill="x", padx=14, pady=4)
            self.nav_buttons[page_name] = button

        footer = ctk.CTkLabel(sidebar, text="Data Structures Project",
                              text_color="#9FB8CC", font=(FONT, 11))
        footer.pack(side="bottom", pady=20)

    def build_pages(self):
        """Create every page once. Only one is shown at a time."""
        container = ctk.CTkFrame(self, fg_color=BACKGROUND, corner_radius=0)
        container.grid(row=0, column=1, sticky="nsew")

        self.pages["Home"] = DashboardPage(container, self.show_page)
        self.pages["Searching"] = SearchingPage(container)
        self.pages["Sorting"] = SortingPage(container)
        self.pages["Performance"] = PerformancePage(container)

    def show_page(self, page_name):
        """Show one page, hide the old one and highlight the active button."""
        if self.current_page is not None:
            self.current_page.pack_forget()

        self.current_page = self.pages[page_name]
        self.current_page.pack(fill="both", expand=True)

        # Active button is blue, all the others are transparent
        for name, button in self.nav_buttons.items():
            if name == page_name:
                button.configure(fg_color=PRIMARY, hover_color=PRIMARY_DARK)
            else:
                button.configure(fg_color="transparent", hover_color=SIDEBAR_HOVER)


def main():
    ctk.set_appearance_mode("light")
    app = SortifyApp()
    app.mainloop()


if __name__ == "__main__":
    main()

