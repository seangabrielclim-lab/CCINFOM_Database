import customtkinter as ctk
from tkinter import ttk
from frontend import THEMES as themes


class ReportFrame(ctk.CTkFrame):

    def __init__(
        self,
        master,
        report_title="Report Preview",
        **kwargs
    ):
        super().__init__(master, **kwargs)

        self.report_title = report_title

        self.columnconfigure(0, weight=1)
        self.rowconfigure(3, weight=1)

        # Report title
        self.title = ctk.CTkLabel(
            self,
            text=self.report_title,
            font=(themes.THEME_FONT_FAMILY, 22, "bold")
        )
        self.title.grid(
            row=0, column=0,
            sticky="w", padx=20, pady=20
        )

        # Controls
        self.controls = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        self.controls.grid(
            row=1, column=0,
            sticky="ew", padx=20, pady=10
        )

        self.generate_button = ctk.CTkButton(
            self.controls,
            text="Preview Report",
            command=self.generate_preview
        )
        self.generate_button.pack(
            side="left", padx=10, pady=10
        )

        self.clear_button = ctk.CTkButton(
            self.controls,
            text="Clear",
            fg_color="#585858",
            command=self.clear_preview
        )
        self.clear_button.pack(
            side="left", padx=10
        )

        # Status message
        self.status = ctk.CTkLabel(
            self,
            text="Fictional report demonstration."
        )
        self.status.grid(
            row=2, column=0,
            sticky="w", padx=20
        )

        # Results container
        self.results_frame = ctk.CTkFrame(self)
        self.results_frame.grid(
            row=3, column=0,
            sticky="nsew", padx=20, pady=20
        )

        self.results = ttk.Treeview(
            self.results_frame,
            columns=("item", "value"),
            show="headings"
        )

        self.results.heading("item", text="Sample Item")
        self.results.heading("value", text="Value")

        self.results.column("item", width=300)
        self.results.column("value", width=150)

        self.scrollbar = ttk.Scrollbar(
            self.results_frame,
            orient="vertical",
            command=self.results.yview
        )

        self.results.configure(
            yscrollcommand=self.scrollbar.set
        )

        self.results.pack(
            side="left", fill="both", expand=True
        )

        self.scrollbar.pack(
            side="right", fill="y"
        )

    def generate_preview(self):
        self.clear_preview()

        sample_data = [
            ("Sample A", 10),
            ("Sample B", 20),
            ("Sample C", 30),
            ("Total", 60)
        ]

        for row in sample_data:
            self.results.insert(
                "", "end", values=row
            )

        self.status.configure(
            text="Fictional preview displayed.",
            text_color="#66a369"
        )

    def clear_preview(self):
        for item in self.results.get_children():
            self.results.delete(item)

        self.status.configure(
            text="Fictional report demonstration.",
            text_color=themes.THEME_ACCENT_FG
        )


if __name__ == "__main__":
    ctk.set_appearance_mode("dark")

    root = ctk.CTk()
    root.title("Report Preview")
    root.geometry("900x600")

    report = ReportFrame(root)
    report.pack(
        fill="both", expand=True,
        padx=20, pady=20
    )

    root.mainloop()