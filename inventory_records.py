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

        ctk.CTkLabel(
            self,
            text="Product Catalog",
            font=(theme.THEME_FONT_FAMILY, 24, "bold"),
            text_color=theme.THEME_TEXT
        ).pack(anchor="w", padx=20, pady=(20, 5))

        ctk.CTkLabel(
            self,
            text="Product records retrieved from MySQL",
            text_color=theme.THEME_MUTED
        ).pack(anchor="w", padx=20)

        # Search toolbar
        toolbar = ctk.CTkFrame(
            self, fg_color="transparent"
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

        # Filter toolbar
        filter_bar = ctk.CTkFrame(
            self, fg_color="transparent"
        )
        filter_bar.pack(fill="x", padx=20, pady=5)

        ctk.CTkLabel(
            filter_bar,
            text="Filter By:"
        ).pack(side="left", padx=5)

        self.filter_var = ctk.StringVar(
            value="All Products"
        )

        self.filter_menu = ctk.CTkOptionMenu(
            filter_bar,
            variable=self.filter_var,
            values=[
                "All Products",
                "Product Code",
                "Product Category",
                "Low Stock",
                "Out of Stock",
                "Available Products",
                "Not Available"
            ],
            command=self.apply_filter,
            width=180,
            fg_color=theme.THEME_ACCENT
        )
        self.filter_menu.pack(side="left", padx=5)

        # Table container
        container = ctk.CTkFrame(self)

        container.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=10
        )

        container.rowconfigure(0, weight=1)
        container.columnconfigure(0, weight=1)

        # Table styling
        style = ttk.Style()
        style.theme_use("clam")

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

        style.map(
            "Inventory.Treeview",
            background=[
                ("selected", theme.THEME_PRIMARY_HOVER)
            ]
        )

        columns = (
            "row_number",
            "product_code",
            "product_name",
            "product_category",
            "product_price",
            "quantity_in_stock",
            "minimum_stock_level",
            "availability_status"
        )

        self.table = ttk.Treeview(
            container,
            columns=columns,
            show="headings",
            style="Inventory.Treeview"
        )

        headings = (
            "No.",
            "Product Code",
            "Product Name",
            "Category",
            "Price",
            "Quantity",
            "Minimum Stock",
            "Availability"
        )

        widths = (
            60, 130, 250, 220,
            110, 110, 140, 150
        )

        for column, heading, width in zip(
            columns, headings, widths
        ):
            self.table.heading(column, text=heading)

            self.table.column(
                column,
                width=width,
                minwidth=width,
                anchor="w" if column == "product_name"
                else "center"
            )

        self.table.tag_configure(
            "even", background="#282828"
        )

        self.table.tag_configure(
            "odd", background="#333333"
        )

        # Scrollbars
        scrollbar = ttk.Scrollbar(
            container,
            orient="vertical",
            command=self.table.yview
        )

        horizontal_scrollbar = ttk.Scrollbar(
            container,
            orient="horizontal",
            command=self.table.xview
        )

        self.table.configure(
            yscrollcommand=scrollbar.set,
            xscrollcommand=horizontal_scrollbar.set
        )

        self.table.grid(
            row=0, column=0, sticky="nsew"
        )

        scrollbar.grid(
            row=0, column=1, sticky="ns"
        )

        horizontal_scrollbar.grid(
            row=1, column=0, sticky="ew"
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

    def load_records(
        self, keyword=None, filter_type=None
    ):
        cursor = None

        try:
            if self.db is None or not self.db.is_connected():
                self.clear_table()

                self.status.configure(
                    text="Database connection unavailable.",
                    text_color=theme.THEME_ERROR
                )
                return

            cursor = self.db.cursor()

            query = """
                SELECT
                    product_code,
                    product_name,
                    therapeutic_category,
                    product_price,
                    quantity_in_stock,
                    minimum_stock_level,
                    availability_status
                FROM pharmaflow.drugs_record
                WHERE product_category = 'legal'
                AND LOWER(TRIM(product_name)) IN (
                    SELECT LOWER(TRIM(product_name))
                    FROM approved_products
                    WHERE is_active = TRUE
                )
            """

            params = ()

            # Product Code filter
            if filter_type == "Product Code":
                if (
                    not keyword
                    or not keyword.isdecimal()
                    or not 0 < int(keyword) <= 2147483647
                ):
                    messagebox.showwarning(
                        "Invalid Product Code",
                        "Enter a valid Product Code."
                    )
                    return

                query += " AND product_code = %s"
                params = (int(keyword),)

            # Product Name search
            elif filter_type == "Product Category":
                if keyword:
                    query += " AND therapeutic_category = %s"
                    params = (keyword,)
            elif keyword:
                query += " AND product_name LIKE %s"
                params = ("%" + keyword + "%",)

            # Stock filters
            if filter_type == "Low Stock":
                query += """
                    AND quantity_in_stock < minimum_stock_level
                """

            elif filter_type == "Out of Stock":
                query += """
                    AND quantity_in_stock = 0
                """

            elif filter_type == "Available Products":
                query += """
                    AND availability_status = TRUE
                """

            elif filter_type == "Not Available":
                query += """
                    AND availability_status = FALSE
                """

            query += " ORDER BY product_code"

            cursor.execute(query, params)
            records = cursor.fetchall()

            self.clear_table()

            # Display database records
            for index, record in enumerate(records):

                tag = "even" if index % 2 == 0 else "odd"
                values = list(record)
                

                values[3] = (
                    f"{values[3]:,.2f}"
                    if values[3] is not None
                    else "N/A"
                )

                values[6] = (
                    "Unknown" if values[6] is None
                    else "Available" if values[6]
                    else "Not Available"
                )

                self.table.insert(
                    "",
                    "end",
                    values=[index + 1] + values,
                    tags=(tag,)
                )

            if records:
                self.status.configure(
                    text=f"Showing {len(records)} product records.",
                    text_color=theme.THEME_SUCCESS
                )
            else:
                self.status.configure(
                    text="No matching records found.",
                    text_color=theme.THEME_MUTED
                )

        except mysql.connector.Error as error:

            self.clear_table()

            self.status.configure(
                text="Failed to retrieve records.",
                text_color=theme.THEME_ERROR
            )

            messagebox.showerror(
                "Database Error",
                str(error)
            )

        finally:
            if cursor is not None:
                cursor.close()

    def clear_table(self):
        for item in self.table.get_children():
            self.table.delete(item)

    def refresh_records(self):
        self.search_entry.delete(0, "end")

        self.search_entry.configure(
            placeholder_text="Search product name..."
        )

        self.filter_var.set("All Products")
        self.load_records()

    def search_records(self):
        keyword = self.search_entry.get().strip()

        self.load_records(
            keyword,
            self.filter_var.get()
        )

    def apply_filter(self, choice):
        self.search_entry.delete(0, "end")

        if choice == "Product Category":
            self.search_entry.configure(
                placeholder_text="Enter Product Category..."
            )
            self.search_entry.focus_set()
            return

        if choice == "Product Code":
            self.search_entry.configure(
                placeholder_text="Enter Product Code..."
            )
            self.search_entry.focus_set()

            self.status.configure(
                text="Enter a Product Code and click Search.",
                text_color=theme.THEME_MUTED
            )
            return

        self.search_entry.configure(
            placeholder_text="Search product name..."
        )


        self.load_records(filter_type=choice)