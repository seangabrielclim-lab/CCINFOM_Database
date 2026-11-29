import customtkinter as ctk
from tkinter import ttk
from frontend import THEMES as theme


class RecordTable(ctk.CTkFrame):

    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)

        self.configure(
            fg_color=theme.THEME_CARD_BG,
            corner_radius=theme.THEME_CORNER_RADIUS
        )

        # Table heading
        ctk.CTkLabel(
            self,
            text="Record Table",
            font=(theme.THEME_FONT_FAMILY, 22, "bold"),
            text_color=theme.THEME_TEXT
        ).pack(anchor="w", padx=20, pady=(20, 5))

        ctk.CTkLabel(
            self,
            text="Sample record preview",
            text_color=theme.THEME_MUTED
        ).pack(anchor="w", padx=20, pady=(0, 15))

        # Table container
        self.container = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        self.container.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=10
        )

        self.container.rowconfigure(0, weight=1)
        self.container.columnconfigure(0, weight=1)

        # Table styling
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Preview.Treeview",
            background=theme.THEME_CARD_BG,
            foreground=theme.THEME_TEXT,
            fieldbackground=theme.THEME_CARD_BG,
            rowheight=38,
            borderwidth=0,
            font=(theme.THEME_FONT_FAMILY, 12)
        )

        style.configure(
            "Preview.Treeview.Heading",
            background=theme.THEME_PRIMARY,
            foreground="#ffffff",
            relief="flat",
            font=(theme.THEME_FONT_FAMILY, 12, "bold"),
            padding=10
        )

        style.map(
            "Preview.Treeview",
            background=[("selected", theme.THEME_PRIMARY_HOVER)],
            foreground=[("selected", "#ffffff")]
        )

        style.map(
            "Preview.Treeview.Heading",
            background=[("active", theme.THEME_PRIMARY_HOVER)]
        )

        # Table columns
        columns = ("id", "name", "description")

        self.table = ttk.Treeview(
            self.container,
            columns=columns,
            show="headings",
            style="Preview.Treeview"
        )

        self.table.heading("id", text="Record ID")
        self.table.heading("name", text="Name")
        self.table.heading("description", text="Description")

        self.table.column(
            "id", width=120, anchor="center"
        )

        self.table.column(
            "name", width=200, anchor="w"
        )

        self.table.column(
            "description", width=350, anchor="w"
        )

        # Alternating row colors
        self.table.tag_configure(
            "even", background="#2b2b2b"
        )

        self.table.tag_configure(
            "odd", background="#333333"
        )

        # Vertical scrollbar
        self.scrollbar = ttk.Scrollbar(
            self.container,
            orient="vertical",
            command=self.table.yview
        )

        # Horizontal scrollbar
        self.horizontal_scrollbar = ttk.Scrollbar(
            self.container,
            orient="horizontal",
            command=self.table.xview
        )

        self.table.configure(
            yscrollcommand=self.scrollbar.set,
            xscrollcommand=self.horizontal_scrollbar.set
        )

        self.table.grid(
            row=0, column=0, sticky="nsew"
        )

        self.scrollbar.grid(
            row=0, column=1, sticky="ns"
        )

        self.horizontal_scrollbar.grid(
            row=1, column=0, sticky="ew"
        )

        # Fictional preview data only
        samples = [
            ("001", "Sample A", "Demo record"),
            ("002", "Sample B", "Demo record"),
            ("003", "Sample C", "Demo record"),
            ("004", "Sample D", "Demo record"),
            ("005", "Sample E", "Demo record")
        ]

        for index, record in enumerate(samples):
            tag = "even" if index % 2 == 0 else "odd"

            self.table.insert(
                "",
                "end",
                values=record,
                tags=(tag,)
            )

        # Footer
        self.status = ctk.CTkLabel(
            self,
            text=(
                f"Showing {len(samples)} sample records"
                if samples else "No records to display"
            ),
            text_color=theme.THEME_MUTED
        )

        self.status.pack(
            anchor="w", padx=20, pady=(5, 15)
        )


if __name__ == "__main__":
    ctk.set_appearance_mode("dark")

    root = ctk.CTk()
    root.title("Record Table Preview")
    root.geometry("900x550")
    root.configure(fg_color=theme.THEME_BG)

    table = RecordTable(root)

    table.pack(
        fill="both",
        expand=True,
        padx=20,
        pady=20
    )

    root.mainloop()