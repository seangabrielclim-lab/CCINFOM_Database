import customtkinter as ctk
from tkinter import ttk
from frontend import THEMES as themes


class ReportFrame(ctk.CTkFrame):

    def __init__(
        self,
        master,
        report_title="Summary Report",
        **kwargs
    ):
        super().__init__(master, **kwargs)

        self.report_title = report_title

        self.configure(
            fg_color=themes.THEME_CARD_BG,
            corner_radius=themes.THEME_CORNER_RADIUS
        )

        self.columnconfigure(0, weight=1)
        self.rowconfigure(4, weight=1)

        # Report title
        self.title = ctk.CTkLabel(
            self,
            text=self.report_title,
            font=(themes.THEME_FONT_FAMILY, 24, "bold"),
            text_color=themes.THEME_TEXT
        )

        self.title.grid(
            row=0, column=0,
            sticky="w", padx=25, pady=(25, 5)
        )

        # Subtitle
        ctk.CTkLabel(
            self,
            text="View fictional sample report results.",
            text_color=themes.THEME_MUTED
        ).grid(
            row=1, column=0,
            sticky="w", padx=25, pady=(0, 15)
        )

        # Controls
        self.controls = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        self.controls.grid(
            row=2, column=0,
            sticky="ew", padx=25, pady=10
        )

        # Preview button
        self.generate_button = ctk.CTkButton(
            self.controls,
            text="Preview Report",
            width=170,
            height=40,
            fg_color=themes.THEME_PRIMARY,
            hover_color=themes.THEME_PRIMARY_HOVER,
            font=(themes.THEME_FONT_FAMILY, 14, "bold"),
            command=self.generate_preview
        )

        self.generate_button.pack(
            side="left", padx=(0, 10)
        )

        # Clear button
        self.clear_button = ctk.CTkButton(
            self.controls,
            text="Clear",
            width=120,
            height=40,
            fg_color="#585858",
            hover_color="#484848",
            command=self.clear_preview
        )

        self.clear_button.pack(
            side="left", padx=5
        )

        # Status message
        self.status = ctk.CTkLabel(
            self,
            text="No preview generated yet.",
            text_color=themes.THEME_MUTED
        )

        self.status.grid(
            row=3, column=0,
            sticky="w", padx=25, pady=10
        )

        # Results container
        self.results_frame = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        self.results_frame.grid(
            row=4, column=0,
            sticky="nsew", padx=25, pady=(5, 15)
        )

        self.results_frame.columnconfigure(0, weight=1)
        self.results_frame.rowconfigure(0, weight=1)

        # Report table styling
        style = ttk.Style(self)

        style.configure(
            "ReportPreview.Treeview",
            background=themes.THEME_CARD_BG,
            foreground=themes.THEME_TEXT,
            fieldbackground=themes.THEME_CARD_BG,
            rowheight=38,
            borderwidth=0,
            font=(themes.THEME_FONT_FAMILY, 12)
        )

        style.configure(
            "ReportPreview.Treeview.Heading",
            background=themes.THEME_PRIMARY,
            foreground="#ffffff",
            relief="flat",
            padding=10,
            font=(themes.THEME_FONT_FAMILY, 12, "bold")
        )

        style.map(
            "ReportPreview.Treeview",
            background=[
                ("selected", themes.THEME_PRIMARY_HOVER)
            ],
            foreground=[("selected", "#ffffff")]
        )

        style.map(
            "ReportPreview.Treeview.Heading",
            background=[
                ("active", themes.THEME_PRIMARY_HOVER)
            ]
        )

        # Results table
        self.results = ttk.Treeview(
            self.results_frame,
            columns=("item", "value"),
            show="headings",
            style="ReportPreview.Treeview"
        )

        self.results.heading(
            "item", text="Sample Item"
        )

        self.results.heading(
            "value", text="Value"
        )

        self.results.column(
            "item", width=350, anchor="w"
        )

        self.results.column(
            "value", width=180, anchor="center"
        )

        # Alternating row colors
        self.results.tag_configure(
            "even", background="#2b2b2b"
        )

        self.results.tag_configure(
            "odd", background="#333333"
        )

        self.results.tag_configure(
            "total",
            background="#3d5940",
            foreground="#ffffff",
            font=(themes.THEME_FONT_FAMILY, 12, "bold")
        )

        # Vertical scrollbar
        self.scrollbar = ttk.Scrollbar(
            self.results_frame,
            orient="vertical",
            command=self.results.yview
        )

        # Horizontal scrollbar
        self.horizontal_scrollbar = ttk.Scrollbar(
            self.results_frame,
            orient="horizontal",
            command=self.results.xview
        )

        self.results.configure(
            yscrollcommand=self.scrollbar.set,
            xscrollcommand=self.horizontal_scrollbar.set
        )

        self.results.grid(
            row=0, column=0, sticky="nsew"
        )

        self.scrollbar.grid(
            row=0, column=1, sticky="ns"
        )

        self.horizontal_scrollbar.grid(
            row=1, column=0, sticky="ew"
        )

        # Footer
        self.footer = ctk.CTkLabel(
            self,
            text="Showing 0 sample results",
            text_color=themes.THEME_MUTED
        )

        self.footer.grid(
            row=5, column=0,
            sticky="w", padx=25, pady=(0, 15)
        )

    def generate_preview(self):

        self.clear_preview()

        # Fictional sample data only
        sample_data = [
            ("Sample A", 10),
            ("Sample B", 20),
            ("Sample C", 30),
            ("Total", 60)
        ]

        for index, row in enumerate(sample_data):

            if row[0] == "Total":
                tag = "total"
            else:
                tag = "even" if index % 2 == 0 else "odd"

            self.results.insert(
                "",
                "end",
                values=row,
                tags=(tag,)
            )

        self.status.configure(
            text="Fictional preview displayed successfully.",
            text_color=themes.THEME_SUCCESS
        )

        self.footer.configure(
            text="Showing 3 sample results and 1 total row"
        )

    def clear_preview(self):

        for item in self.results.get_children():
            self.results.delete(item)

        self.status.configure(
            text="No preview generated yet.",
            text_color=themes.THEME_MUTED
        )

        self.footer.configure(
            text="Showing 0 sample results"
        )


if __name__ == "__main__":

    ctk.set_appearance_mode("dark")

    root = ctk.CTk()
    root.title("Report Preview")
    root.geometry("900x600")
    root.configure(fg_color=themes.THEME_BG)

    ttk.Style(root).theme_use("clam")

    report = ReportFrame(root)

    report.pack(
        fill="both",
        expand=True,
        padx=20,
        pady=20
    )

    root.mainloop()