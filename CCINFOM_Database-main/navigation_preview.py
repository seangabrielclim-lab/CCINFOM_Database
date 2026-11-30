import customtkinter as ctk
from tkinter import ttk
from frontend import THEMES as theme

from frontend.frames.record_table import RecordTable
from frontend.frames.record_form import RecordForm
from frontend.frames.report_frame import ReportFrame


class NavigationPreview(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("PharmaFlow - Navigation Preview")
        self.geometry("1280x800")
        self.minsize(900, 600)
        self.configure(fg_color=theme.THEME_BG)

        ttk.Style(self).theme_use("clam")

        self.columnconfigure(0, weight=0)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(1, weight=1)

        # Header
        self.header = ctk.CTkFrame(
            self,
            fg_color=theme.THEME_PRIMARY,
            corner_radius=12
        )

        self.header.grid(
            row=0, column=0, columnspan=2,
            sticky="ew", padx=15, pady=15
        )

        ctk.CTkLabel(
            self.header,
            text="PharmaFlow",
            font=(theme.THEME_FONT_FAMILY, 25, "bold"),
            text_color="#ffffff"
        ).pack(side="left", padx=25, pady=15)

        ctk.CTkLabel(
            self.header,
            text="Academic Preview",
            text_color="#ffffff"
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            self.header,
            text="Exit Preview",
            width=110,
            height=35,
            fg_color="#a84f4f",
            hover_color="#873f3f",
            command=self.destroy
        ).pack(side="right", padx=20, pady=10)

        # Sidebar
        self.sidebar = ctk.CTkFrame(
            self,
            width=220,
            fg_color=theme.THEME_CARD_BG,
            corner_radius=12
        )

        self.sidebar.grid(
            row=1, column=0,
            sticky="ns",
            padx=(15, 5),
            pady=(0, 15)
        )

        self.sidebar.pack_propagate(False)

        ctk.CTkLabel(
            self.sidebar,
            text="NAVIGATION",
            font=(theme.THEME_FONT_FAMILY, 13, "bold"),
            text_color=theme.THEME_MUTED
        ).pack(anchor="w", padx=20, pady=(25, 15))

        self.buttons = {}

        sections = [
            "Record Table",
            "Record Form",
            "Report Preview"
        ]

        for section in sections:

            button = ctk.CTkButton(
                self.sidebar,
                text=section,
                width=190,
                height=45,
                anchor="w",
                fg_color="#4f4f4f",
                hover_color=theme.THEME_PRIMARY_HOVER,
                font=(theme.THEME_FONT_FAMILY, 14),
                command=lambda name=section: self.show_page(name)
            )

            button.pack(padx=15, pady=5)
            self.buttons[section] = button

        # Sidebar footer
        ctk.CTkLabel(
            self.sidebar,
            text="CCINFOM | Group 9",
            text_color=theme.THEME_MUTED
        ).pack(side="bottom", pady=(5, 20))

        ctk.CTkLabel(
            self.sidebar,
            text="GUI Demonstration",
            text_color=theme.THEME_MUTED
        ).pack(side="bottom")

        # Main content area
        self.content = ctk.CTkFrame(
            self,
            fg_color=theme.THEME_CARD_BG,
            corner_radius=12
        )

        self.content.grid(
            row=1, column=1,
            sticky="nsew",
            padx=(10, 15),
            pady=(0, 15)
        )

        self.content.columnconfigure(0, weight=1)
        self.content.rowconfigure(0, weight=1)

        # Standalone fictional preview components
        self.pages = {
            "Record Table": RecordTable(self.content),
            "Record Form": RecordForm(self.content),
            "Report Preview": ReportFrame(self.content)
        }

        for page in self.pages.values():
            page.grid(
                row=0, column=0,
                sticky="nsew",
                padx=10, pady=10
            )
            page.grid_remove()

        # Default page
        self.show_page("Record Table")

    def show_page(self, name):

        for page in self.pages.values():
            page.grid_remove()

        for button in self.buttons.values():
            button.configure(fg_color="#4f4f4f")

        self.pages[name].grid()

        self.buttons[name].configure(
            fg_color=theme.THEME_PRIMARY
        )


if __name__ == "__main__":

    ctk.set_appearance_mode("dark")

    app = NavigationPreview()
    app.mainloop()