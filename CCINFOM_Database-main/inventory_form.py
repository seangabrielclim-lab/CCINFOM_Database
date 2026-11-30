import customtkinter as ctk
from tkinter import messagebox
from frontend import THEMES as theme
import mysql.connector


class InventoryForm(ctk.CTkFrame):

    def __init__(self, master, db, on_change=None):
        super().__init__(
            master,
            fg_color=theme.THEME_CARD_BG
        )

        self.db = db
        self.on_change = on_change
        self.lookup_job = None
        self.last_id = ""

        ctk.CTkLabel(
            self,
            text="Manage Inventory",
            font=(theme.THEME_FONT_FAMILY, 24, "bold")
        ).pack(anchor="w", padx=25, pady=(25, 5))

        ctk.CTkLabel(
            self,
            text="Add, update, or delete product records.",
            text_color=theme.THEME_MUTED
        ).pack(anchor="w", padx=25)

        form = ctk.CTkFrame(self)
        form.pack(fill="x", padx=25, pady=20)

        self.entries = {}

        for field in ["Product ID", "Product Name", "Quantity"]:

            ctk.CTkLabel(
                form,
                text=field
            ).pack(anchor="w", padx=25, pady=(15, 5))

            entry = ctk.CTkEntry(
                form,
                height=40,
                placeholder_text=f"Enter {field.lower()}"
            )

            entry.pack(fill="x", padx=25, pady=(0, 10))
            self.entries[field] = entry

        buttons = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        buttons.pack(fill="x", padx=25, pady=10)

        actions = [
            ("Add", self.add_record, theme.THEME_PRIMARY),
            ("Update", self.update_record, "#3d85a1"),
            ("Delete", self.delete_record, "#a84f4f"),
            ("Clear", self.clear_form, "#555555")
        ]

        for text, command, color in actions:

            ctk.CTkButton(
                buttons,
                text=text,
                command=command,
                fg_color=color,
                height=40,
                width=100
            ).pack(side="left", padx=5)

        self.status = ctk.CTkLabel(
            self,
            text="Enter product information.",
            text_color=theme.THEME_MUTED,
            wraplength=500
        )

        self.status.pack(anchor="w", padx=25, pady=15)

        # Automatic product lookup
        self.entries["Product ID"].bind(
            "<KeyRelease>",
            self.schedule_lookup
        )

    def cancel_lookup(self):

        if self.lookup_job is not None:
            self.after_cancel(self.lookup_job)
            self.lookup_job = None

    def schedule_lookup(self, event=None):

        product_id = self.entries["Product ID"].get().strip()

        if product_id == self.last_id:
            return

        self.last_id = product_id

        self.cancel_lookup()

        self.entries["Product Name"].delete(0, "end")
        self.entries["Quantity"].delete(0, "end")

        if not product_id:

            self.status.configure(
                text="Enter product information.",
                text_color=theme.THEME_MUTED
            )

            return

        try:

            if int(product_id) <= 0:
                raise ValueError

        except ValueError:

            self.status.configure(
                text="Enter a valid Product ID.",
                text_color=theme.THEME_ERROR
            )

            return

        self.status.configure(
            text="Looking up product...",
            text_color=theme.THEME_MUTED
        )

        self.lookup_job = self.after(
            350,
            self.lookup_product
        )

    def lookup_product(self):

        self.lookup_job = None

        product_id = self.entries["Product ID"].get().strip()

        cursor = None

        try:

            product_id = int(product_id)

            if product_id <= 0:
                return

            cursor = self.db.cursor()

            cursor.execute("""
                SELECT product_name, quantity
                FROM sample_products
                WHERE product_id = %s
            """, (product_id,))

            record = cursor.fetchone()

            self.entries["Product Name"].delete(0, "end")
            self.entries["Quantity"].delete(0, "end")

            if record:

                name, quantity = record

                self.entries["Product Name"].insert(
                    0, name
                )

                self.entries["Quantity"].insert(
                    0, str(quantity)
                )

                self.status.configure(
                    text="Existing product found. You may update or delete it.",
                    text_color=theme.THEME_SUCCESS
                )

            else:

                self.status.configure(
                    text="New product ID. Enter product details to add.",
                    text_color=theme.THEME_MUTED
                )

        except ValueError:
            return

        except mysql.connector.Error as error:

            self.status.configure(
                text="Product lookup failed.",
                text_color=theme.THEME_ERROR
            )

            print("Lookup error:", error)

        finally:

            if cursor is not None:
                cursor.close()

    def get_values(self):

        if self.lookup_job is not None:

            messagebox.showinfo(
                "Please Wait",
                "Product lookup is still in progress."
            )

            return None

        try:

            product_id = int(
                self.entries["Product ID"].get()
            )

            name = self.entries["Product Name"].get().strip()

            quantity = int(
                self.entries["Quantity"].get()
            )

            if product_id <= 0 or not name or quantity < 0:
                raise ValueError

            return product_id, name, quantity

        except ValueError:

            messagebox.showerror(
                "Invalid Input",
                "Enter a valid product ID, name, and quantity."
            )

            return None

    def execute_query(self, query, values, message):

        self.cancel_lookup()

        cursor = None

        try:

            cursor = self.db.cursor()
            cursor.execute(query, values)

            affected = cursor.rowcount

            self.db.commit()

        except mysql.connector.Error as error:

            self.db.rollback()

            messagebox.showerror(
                "Database Error",
                str(error)
            )

            return

        finally:

            if cursor is not None:
                cursor.close()

        if affected == 0:

            self.status.configure(
                text="No records changed.",
                text_color=theme.THEME_MUTED
            )

            return

        self.clear_form()

        self.status.configure(
            text=message,
            text_color=theme.THEME_SUCCESS
        )

        if self.on_change:
            self.on_change()

    def add_record(self):

        values = self.get_values()

        if values is None:
            return

        self.execute_query(
            """
            INSERT INTO sample_products
                (product_id, product_name, quantity)
            VALUES (%s, %s, %s)
            """,
            values,
            "Product added successfully!"
        )

    def update_record(self):

        values = self.get_values()

        if values is None:
            return

        product_id, name, quantity = values

        self.execute_query(
            """
            UPDATE sample_products
            SET product_name = %s, quantity = %s
            WHERE product_id = %s
            """,
            (name, quantity, product_id),
            "Product updated successfully!"
        )

    def delete_record(self):

        if self.lookup_job is not None:

            messagebox.showinfo(
                "Please Wait",
                "Product lookup is still in progress."
            )

            return

        try:

            product_id = int(
                self.entries["Product ID"].get()
            )

            if product_id <= 0:
                raise ValueError

        except ValueError:

            messagebox.showerror(
                "Invalid Input",
                "Enter a valid Product ID."
            )

            return

        confirmed = messagebox.askyesno(
            "Confirm Delete",
            f"Delete product ID {product_id}?"
        )

        if confirmed:

            self.execute_query(
                """
                DELETE FROM sample_products
                WHERE product_id = %s
                """,
                (product_id,),
                "Product deleted successfully!"
            )

    def clear_form(self):

        self.cancel_lookup()

        for entry in self.entries.values():
            entry.delete(0, "end")

        self.last_id = ""

        self.status.configure(
            text="Enter product information.",
            text_color=theme.THEME_MUTED
        )

    def destroy(self):

        self.cancel_lookup()
        super().destroy()