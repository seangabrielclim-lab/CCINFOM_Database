import customtkinter as ctk
from tkinter import ttk
from frontend import THEMES as theme

from inventory_records import InventoryRecords
from drug_lookup_form import InventoryForm
from inventory_reports import InventoryReports
from drug_reference import DrugReference


class InventoryDashboard(ctk.CTkToplevel):

    def __init__(self, master, db):
        super().__init__(master)

        self.db = db
        self.login_window = master

        self.title("PharmaFlow - Inventory Dashboard")
        self.geometry("1280x800")
        self.minsize(900, 600)
        self.configure(fg_color=theme.THEME_BG)

        ttk.Style(self).theme_use("clam")

        self.columnconfigure(0, weight=0)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(1, weight=1)

        self.protocol(
            "WM_DELETE_WINDOW",
            self.logout
        )

        # Header
        self.header = ctk.CTkFrame(
            self,
            fg_color=theme.THEME_PRIMARY,
            corner_radius=12
        )

        self.header.grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="ew",
            padx=15,
            pady=15
        )

        ctk.CTkLabel(
            self.header,
            text="PharmaFlow",
            font=(theme.THEME_FONT_FAMILY, 25, "bold"),
            text_color="#ffffff"
        ).pack(side="left", padx=25, pady=15)

        ctk.CTkLabel(
            self.header,
            text="Inventory Management System",
            text_color="#ffffff"
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            self.header,
            text="Logout",
            width=110,
            height=35,
            fg_color="#a84f4f",
            hover_color="#873f3f",
            command=self.logout
        ).pack(side="right", padx=20, pady=10)

        # Sidebar
        self.sidebar = ctk.CTkFrame(
            self,
            width=220,
            fg_color=theme.THEME_CARD_BG,
            corner_radius=12
        )

        self.sidebar.grid(
            row=1,
            column=0,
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
            "Manage Records",
            "Record Form",
            "Generate Reports"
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
            text="Database Connected",
            text_color=theme.THEME_SUCCESS
        ).pack(side="bottom")

        # Main content
        self.content = ctk.CTkFrame(
            self,
            fg_color=theme.THEME_CARD_BG,
            corner_radius=12
        )

        self.content.grid(
            row=1,
            column=1,
            sticky="nsew",
            padx=(10, 15),
            pady=(0, 15)
        )

        self.content.columnconfigure(0, weight=1)
        self.content.rowconfigure(0, weight=1)

        # Manage Records tabs
        self.manage_records = ctk.CTkTabview(
            self.content,
            fg_color=theme.THEME_CARD_BG,
            segmented_button_selected_color=theme.THEME_PRIMARY,
            segmented_button_selected_hover_color=theme.THEME_PRIMARY_HOVER
        )

        self.manage_records.add("Drug Classifications")
        self.manage_records.add("Lawful Inventory")

        # Drug classification records
        self.reference_page = DrugReference(
            self.manage_records.tab("Drug Classifications"),
            self.db
        )

        self.reference_page.pack(
            fill="both",
            expand=True
        )

        # Lawful inventory records
        self.records_page = InventoryRecords(
            self.manage_records.tab("Lawful Inventory"),
            self.db
        )

        self.records_page.pack(
            fill="both",
            expand=True
        )

        self.manage_records.set("Drug Classifications")

        # Record Form container
        self.form_page = ctk.CTkScrollableFrame(
            self.content,
            fg_color=theme.THEME_CARD_BG
        )

        # Single drug lookup form
        self.lookup_form = InventoryForm(
            self.form_page,
            self.db
        )

        self.lookup_form.pack(
            fill="x",
            padx=10,
            pady=10
        )

        # Application pages
        self.pages = {
            "Manage Records": self.manage_records,

            "Record Form": self.form_page,

            "Generate Reports": InventoryReports(
                self.content,
                self.db
            )
        }

        for page in self.pages.values():

            page.grid(
                row=0,
                column=0,
                sticky="nsew",
                padx=10,
                pady=10
            )

            page.grid_remove()

        self.show_page("Manage Records")

    def show_page(self, name):

        for page in self.pages.values():
            page.grid_remove()

        for button in self.buttons.values():
            button.configure(
                fg_color="#4f4f4f"
            )

        self.pages[name].grid()

        self.buttons[name].configure(
            fg_color=theme.THEME_PRIMARY
        )

    def logout(self):

        if self.db.is_connected():
            self.db.close()

        self.login_window.db = None

        self.destroy()

        self.login_window.username.configure(
            state="normal"
        )

        self.login_window.password.configure(
            state="normal"
        )

        self.login_window.login.configure(
            state="normal"
        )

        self.login_window.status.configure(
            text="Logged out successfully.",
            text_color=theme.THEME_SUCCESS
        )

        self.login_window.deiconify()