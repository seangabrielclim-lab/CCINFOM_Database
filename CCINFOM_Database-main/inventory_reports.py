import customtkinter as ctk
from tkinter import ttk, messagebox
from frontend import THEMES as theme
import mysql.connector


class InventoryReports(ctk.CTkFrame):

    def __init__(self, master, db):
        super().__init__(
            master,
            fg_color=theme.THEME_CARD_BG
        )

        self.db = db

        # Heading
        ctk.CTkLabel(
            self,
            text="Inventory Summary Report",
            font=(theme.THEME_FONT_FAMILY, 24, "bold")
        ).pack(anchor="w", padx=25, pady=(25, 5))

        ctk.CTkLabel(
            self,
            text="Generate reports using current inventory records.",
            text_color=theme.THEME_MUTED
        ).pack(anchor="w", padx=25)

        # Summary cards
        summary = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        summary.pack(fill="x", padx=20, pady=20)

        summary.columnconfigure(0, weight=1)
        summary.columnconfigure(1, weight=1)

        self.products_label = self.create_card(
            summary,
            "Total Products",
            0
        )

        self.quantity_label = self.create_card(
            summary,
            "Total Inventory Quantity",
            1
        )

        # Buttons
        buttons = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        buttons.pack(fill="x", padx=25, pady=5)

        ctk.CTkButton(
            buttons,
            text="Generate Report",
            height=40,
            fg_color=theme.THEME_PRIMARY,
            hover_color=theme.THEME_PRIMARY_HOVER,
            command=self.generate_report
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            buttons,
            text="Clear Report",
            height=40,
            fg_color="#555555",
            command=self.clear_report
        ).pack(side="left")

        # Table container
        container = ctk.CTkFrame(self)

        container.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=15
        )

        style = ttk.Style()

        style.configure(
            "InventoryReport.Treeview",
            background="#282828",
            foreground="white",
            fieldbackground="#282828",
            rowheight=38,
            font=(theme.THEME_FONT_FAMILY, 12)
        )

        style.configure(
            "InventoryReport.Treeview.Heading",
            background=theme.THEME_PRIMARY,
            foreground="white",
            font=(theme.THEME_FONT_FAMILY, 12, "bold")
        )

        self.table = ttk.Treeview(
            container,
            columns=("id", "name", "quantity"),
            show="headings",
            style="InventoryReport.Treeview"
        )

        self.table.heading("id", text="Product ID")
        self.table.heading("name", text="Product Name")
        self.table.heading("quantity", text="Quantity")

        self.table.column(
            "id",
            width=120,
            anchor="center"
        )

        self.table.column(
            "name",
            width=300
        )

        self.table.column(
            "quantity",
            width=150,
            anchor="center"
        )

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

        # Status message
        self.status = ctk.CTkLabel(
            self,
            text="Click Generate Report to begin.",
            text_color=theme.THEME_MUTED
        )

        self.status.pack(
            anchor="w",
            padx=25,
            pady=(0, 15)
        )

    def create_card(self, master, title, column):

        card = ctk.CTkFrame(
            master,
            fg_color=theme.THEME_BG,
            corner_radius=12
        )

        card.grid(
            row=0,
            column=column,
            sticky="ew",
            padx=5,
            pady=5
        )

        ctk.CTkLabel(
            card,
            text=title,
            text_color=theme.THEME_MUTED
        ).pack(pady=(15, 5))

        value = ctk.CTkLabel(
            card,
            text="0",
            font=(theme.THEME_FONT_FAMILY, 32, "bold"),
            text_color=theme.THEME_PRIMARY
        )

        value.pack(pady=(0, 15))

        return value

    def generate_report(self):

        cursor = None

        try:

            cursor = self.db.cursor()

            cursor.execute("""
                SELECT product_id,
                       product_name,
                       quantity
                FROM sample_products
                ORDER BY product_id
            """)

            records = cursor.fetchall()

            total_products = len(records)

            total_quantity = sum(
                record[2] for record in records
            )

            # Clear previous results
            for item in self.table.get_children():
                self.table.delete(item)

            # Display current results
            for index, record in enumerate(records):

                tag = "even" if index % 2 == 0 else "odd"

                self.table.insert(
                    "",
                    "end",
                    values=record,
                    tags=(tag,)
                )

            self.products_label.configure(
                text=str(total_products)
            )

            self.quantity_label.configure(
                text=str(total_quantity)
            )

            self.status.configure(
                text=f"Report generated successfully. {total_products} products found.",
                text_color=theme.THEME_SUCCESS
            )

        except mysql.connector.Error as error:

            self.status.configure(
                text="Failed to generate report.",
                text_color=theme.THEME_ERROR
            )

            messagebox.showerror(
                "Database Error",
                str(error)
            )

        finally:

            if cursor is not None:
                cursor.close()

    def clear_report(self):

        for item in self.table.get_children():
            self.table.delete(item)

        self.products_label.configure(text="0")
        self.quantity_label.configure(text="0")

        self.status.configure(
            text="Report cleared.",
            text_color=theme.THEME_MUTED
        )