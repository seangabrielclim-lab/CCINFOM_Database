import customtkinter as ctk
from tkinter import ttk, messagebox
from frontend import THEMES as theme
import mysql.connector


class InventoryRecords(ctk.CTkFrame):

    def __init__(self, master, db):
        super().__init__(
            master,
            fg_color=theme.THEME_CARD_BG
        )

        self.db = db

        # Heading
        ctk.CTkLabel(
            self,
            text="Inventory Records",
            font=(theme.THEME_FONT_FAMILY, 24, "bold"),
            text_color=theme.THEME_TEXT
        ).pack(anchor="w", padx=20, pady=(20, 5))

        ctk.CTkLabel(
            self,
            text="Product records retrieved from MySQL",
            text_color=theme.THEME_MUTED
        ).pack(anchor="w", padx=20)

        # Toolbar
        toolbar = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        toolbar.pack(fill="x", padx=20, pady=15)

        self.search_entry = ctk.CTkEntry(
            toolbar,
            placeholder_text="Search product name...",
            width=250,
            height=40
        )

        self.search_entry.pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            toolbar,
            text="Search",
            command=self.search_records,
            fg_color=theme.THEME_PRIMARY,
            hover_color=theme.THEME_PRIMARY_HOVER
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            toolbar,
            text="View All",
            command=self.refresh_records,
            fg_color="#555555"
        ).pack(side="left", padx=5)

        # Table container
        container = ctk.CTkFrame(self)

        container.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=10
        )

        style = ttk.Style()

        style.configure(
            "Inventory.Treeview",
            background="#282828",
            foreground="white",
            fieldbackground="#282828",
            rowheight=38,
            font=(theme.THEME_FONT_FAMILY, 12)
        )

        style.configure(
            "Inventory.Treeview.Heading",
            background=theme.THEME_PRIMARY,
            foreground="white",
            font=(theme.THEME_FONT_FAMILY, 12, "bold")
        )

        self.table = ttk.Treeview(
            container,
            columns=("id", "name", "quantity"),
            show="headings",
            style="Inventory.Treeview"
        )

        self.table.heading("id", text="Product ID")
        self.table.heading("name", text="Product Name")
        self.table.heading("quantity", text="Quantity")

        self.table.column("id", width=120, anchor="center")
        self.table.column("name", width=300)
        self.table.column("quantity", width=150, anchor="center")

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

        # Status
        self.status = ctk.CTkLabel(
            self,
            text="Loading records...",
            text_color=theme.THEME_MUTED
        )

        self.status.pack(
            anchor="w",
            padx=20,
            pady=(5, 15)
        )

        self.search_entry.bind(
            "<Return>",
            lambda event: self.search_records()
        )

        self.refresh_records()

    def load_records(self, keyword=None):

        cursor = self.db.cursor()

        try:

            if keyword:

                cursor.execute("""
                    SELECT product_id, product_name, quantity
                    FROM sample_products
                    WHERE product_name LIKE %s
                    ORDER BY product_id
                """, ("%" + keyword + "%",))

            else:

                cursor.execute("""
                    SELECT product_id, product_name, quantity
                    FROM sample_products
                    ORDER BY product_id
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
                text=f"Showing {len(records)} inventory records.",
                text_color=theme.THEME_SUCCESS
            )

        except mysql.connector.Error as error:

            self.status.configure(
                text="Failed to retrieve records.",
                text_color=theme.THEME_ERROR
            )

            messagebox.showerror(
                "Database Error",
                str(error)
            )

        finally:
            cursor.close()

    def refresh_records(self):

        self.search_entry.delete(0, "end")
        self.load_records()

    def search_records(self):

        keyword = self.search_entry.get().strip()
        self.load_records(keyword)