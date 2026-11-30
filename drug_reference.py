import customtkinter as ctk
from tkinter import ttk
from frontend import THEMES as theme
import mysql.connector


class DrugReference(ctk.CTkFrame):

    def __init__(self, master, db):
        super().__init__(
            master,
            fg_color=theme.THEME_CARD_BG
        )

        self.db = db

        ctk.CTkLabel(
            self,
            text="Drug Classification Reference",
            font=(theme.THEME_FONT_FAMILY, 24, "bold")
        ).pack(anchor="w", padx=25, pady=(25, 5))

        ctk.CTkLabel(
            self,
            text="Academic reference for drug classifications.",
            text_color=theme.THEME_MUTED
        ).pack(anchor="w", padx=25, pady=(0, 15))

        ctk.CTkButton(
            self,
            text="Refresh Records",
            fg_color=theme.THEME_PRIMARY,
            hover_color=theme.THEME_PRIMARY_HOVER,
            command=self.load_records
        ).pack(anchor="w", padx=25, pady=10)

        container = ctk.CTkFrame(self)

        container.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=15
        )

        style = ttk.Style()

        style.configure(
            "DrugReference.Treeview",
            background="#282828",
            foreground="white",
            fieldbackground="#282828",
            rowheight=38
        )

        style.configure(
            "DrugReference.Treeview.Heading",
            background=theme.THEME_PRIMARY,
            foreground="white",
            font=(theme.THEME_FONT_FAMILY, 12, "bold")
        )

        self.table = ttk.Treeview(
            container,
            columns=("id", "name", "class", "status"),
            show="headings",
            style="DrugReference.Treeview"
        )

        self.table.heading("id", text="Drug ID")
        self.table.heading("name", text="Drug Name")
        self.table.heading("class", text="Classification")
        self.table.heading("status", text="Regulatory Status")

        self.table.column("id", width=80, anchor="center")
        self.table.column("name", width=200)
        self.table.column("class", width=180)
        self.table.column("status", width=160)

        self.table.tag_configure(
            "even",
            background="#282828"
        )

        self.table.tag_configure(
            "odd",
            background="#333333"
        )

        scrollbar = ttk.Scrollbar(
            container,
            orient="vertical",
            command=self.table.yview
        )

        self.table.configure(
            yscrollcommand=scrollbar.set
        )

        scrollbar.pack(side="right", fill="y")

        self.table.pack(
            side="left",
            fill="both",
            expand=True
        )

        self.status = ctk.CTkLabel(
            self,
            text="Loading reference records...",
            text_color=theme.THEME_MUTED
        )

        self.status.pack(
            anchor="w",
            padx=25,
            pady=(0, 15)
        )

        self.load_records()

    def load_records(self):

        cursor = None

        try:
            cursor = self.db.cursor()

            cursor.execute("""
                SELECT drug_id,
                       drug_name,
                       classification,
                       regulatory_status
                FROM drug_reference_demo.drug_reference
                ORDER BY drug_id
            """)

            records = cursor.fetchall()

            for item in self.table.get_children():
                self.table.delete(item)

            for index, record in enumerate(records):

                tag = "even" if index % 2 == 0 else "odd"

                self.table.insert(
                    "",
                    "end",
                    values=record,
                    tags=(tag,)
                )

            self.status.configure(
                text=f"{len(records)} reference records found.",
                text_color=theme.THEME_SUCCESS
            )

        except mysql.connector.Error as error:

            self.status.configure(
                text=f"Database error: {error}",
                text_color=theme.THEME_ERROR
            )

        finally:
            if cursor is not None:
                cursor.close()