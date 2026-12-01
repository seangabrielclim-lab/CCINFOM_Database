import customtkinter as ctk
import tkinter as tk
import mysql.connector
from tkinter import messagebox
from frontend import THEMES as theme
from decimal import Decimal, InvalidOperation
from backend.drugs import is_approved_product
from backend.drugs import update_drug, add_drug, del_drug

class RecordForm(ctk.CTkFrame):
    def __init__(self, master, form_title="Sample Record Form",
                 db=None, **kwargs):
        super().__init__(master, **kwargs)

        self.db = db
        self.entries = {}

        self.columnconfigure(0, weight=0)
        self.columnconfigure(1, weight=1)
        self.columnconfigure(2, weight=1)

        title = ctk.CTkLabel(
            self,
            text=form_title,
            font=("Helvetica", 22, "bold")
        )
        title.grid(
            row=0, column=0, columnspan=2,
            sticky="w", padx=20, pady=20
        )
        
        ctk.CTkLabel(self, text="Product Name").grid(row=1, column=0,sticky="w", padx=20, pady=10)
        self.product_name=ctk.CTkEntry(self, height=35)
        self.product_name.grid(row=1, column=1,sticky="ew", padx=20, pady=10)
        
        ctk.CTkLabel(
            self, text="Therapeutic Category"
        ).grid(
            row=2, column=0, sticky="w",
            padx=20, pady=10
        )

        self.category_frame = ctk.CTkFrame(
            self, fg_color="transparent"
        )
        self.category_frame.grid(
            row=2, column=1, sticky="ew",
            padx=20, pady=10
        )

        self.category_frame.columnconfigure(0, weight=1)
        self.category_frame.columnconfigure(1, weight=1)

        self.category_var = ctk.StringVar(
            value="Analgesic"
        )

        self.product_category = ctk.CTkOptionMenu(
            self.category_frame,
            values=[
                "Analgesic",
                "Anticoagulant",
                "Antihistamine",
                "NSAID",
                "Adrenergic Agonist",
                "Antiseptic",
                "Antispasmodic",
                "Digestive Enzyme",
                "Calcium Channel Blocker",
                "Vitamin",
                "Other"
            ],
            variable=self.category_var,
            command=self.on_category_change,
            fg_color=theme.THEME_ACCENT,
            text_color=theme.THEME_ACCENT_FG,
            height=35
        )

        self.product_category.grid(
            row=0, column=0, sticky="ew"
        )

        self.other_category = ctk.CTkEntry(
            self.category_frame,
            placeholder_text="Specify category",
            height=35
        )
        
        ctk.CTkLabel(self, text="Price").grid(row=3, column=0,sticky="w", padx=20, pady=10)
        self.price_entry= tk.Spinbox(
            self, 
            width = 50,
            from_=0, to=999999, 
            bg = theme.THEME_ACCENT_FG,
            font=ctk.CTkFont(family="Helvetica", size=theme.THEME_FONT_SIZE, weight="bold")
        )
        self.price_entry.grid(row=3, column=1, padx=4, pady=4)
        
        ctk.CTkLabel(self, text="Quantity").grid(row=4, column=0,sticky="w", padx=20, pady=10)
        self.quantity_entry= tk.Spinbox(
            self, 
            width = 50,
            from_=0, to=999999, 
            bg = theme.THEME_ACCENT_FG,
            font=ctk.CTkFont(family="Helvetica", size=theme.THEME_FONT_SIZE, weight="bold")
        )
        self.quantity_entry.grid(row=4, column=1, padx=4, pady=4)
        
        ctk.CTkLabel(self, text="Minimum Stock Level").grid(row=5, column=0,sticky="w", padx=20, pady=10)
        self.minstock_entry= tk.Spinbox(
            self, 
            width = 50,
            from_=0, to=999999, 
            bg = theme.THEME_ACCENT_FG,
            font=ctk.CTkFont(family="Helvetica", size=theme.THEME_FONT_SIZE, weight="bold")
        )
        self.minstock_entry.grid(row=5, column=1, padx=4, pady=4)

        self.entries.update({"name":self.product_name, "price":self.price_entry, "quantity":self.quantity_entry, "min":self.minstock_entry})

        self.button_frame = ctk.CTkFrame(
            self, fg_color="transparent"
        )
        self.button_frame.grid(
            row=6, column=0, columnspan=2,
            pady=20
        )

        self.preview_button = ctk.CTkButton(
            self.button_frame,
            text="Add Record",
            command=self.add_record
        )
        self.preview_button.pack(side="left", padx=5)

        self.clear_button = ctk.CTkButton(
            self.button_frame,
            text="Clear",
            fg_color="#585858",
            command=self.clear
        )
        self.clear_button.pack(side="left", padx=5)

        self.status = ctk.CTkLabel(self, text="")
        self.status.grid(
            row=7, column=0, columnspan=2,
            pady=10
        )

    def get_categories(self):
        categories = []
        cursor = None

        try:
            cursor = self.db.cursor()

            cursor.execute("""
                SELECT DISTINCT therapeutic_category
                FROM approved_products
                WHERE is_active = TRUE
                AND therapeutic_category <> 'Unclassified'
                ORDER BY therapeutic_category
            """)

            categories = [
                row[0] for row in cursor.fetchall()
            ]

        except mysql.connector.Error as e:
            print(f"Category error: {e}")

        finally:
            if cursor is not None:
                cursor.close()

        return categories + ["Other"]
    
    
    def on_category_change(self, selected):
        if selected == "Other":
            self.other_category.grid(
                row=0, column=1,
                sticky="ew", padx=(10, 0)
            )
            self.other_category.focus()
        else:
            self.other_category.grid_remove()
            self.other_category.delete(0, "end")
    
    #NOTE: add sql functions to add records here
    def add_record(self):
        if self.db is None or not self.db.is_connected():
            self.status.configure(text="Database connection unavailable.", text_color="#e77474")
            messagebox.showerror("Error", "Database connection unavailable.", parent=self.winfo_toplevel())
            return
        name = self.product_name.get().strip().lower()
        
        category = "legal"

        therapeutic_category = self.category_var.get()

        if therapeutic_category == "Other":
            therapeutic_category = self.other_category.get().strip()

        if not therapeutic_category or len(therapeutic_category) > 100:
            messagebox.showerror(
                "Invalid Category",
                "Please enter a valid therapeutic category.",
                parent=self.winfo_toplevel()
            )
            return
        
        if category != "legal" or not is_approved_product(self.db, name):
            self.status.configure(
                text="Product is not approved for live inventory.",
                text_color="#e77474"
            )
            messagebox.showerror(
                "Error",
                "Product is not approved for live inventory.",
                parent=self.winfo_toplevel()
            )
            return
        
        
        try:
            price = Decimal(self.price_entry.get().strip())
            quantity = int(self.quantity_entry.get().strip())
            minimum = int(self.minstock_entry.get().strip())
            if not price.is_finite() or not 0 <= price <= Decimal("99999999.99"):
                raise ValueError
            if not 0 <= quantity <= 2147483647 or not 0 <= minimum <= 2147483647:
                raise ValueError
        except (ValueError, InvalidOperation):
            self.status.configure(text="Please enter valid product details.", text_color="#e77474")
            messagebox.showerror("Error", "Please enter valid product details.", parent=self.winfo_toplevel())
            return

        cursor = None

        try:
            cursor = self.db.cursor()

            cursor.execute("""
                SELECT product_code
                FROM drugs_record
                WHERE LOWER(TRIM(product_name)) = %s
                AND product_category = 'legal'
                LIMIT 1
            """, (name,))

            if cursor.fetchone() is not None:
                msg = (
                    "This product already exists. "
                    "Please use Update Record instead."
                )

                self.status.configure(
                    text=msg,
                    text_color="#e77474"
                )

                messagebox.showwarning(
                    "Duplicate Product",
                    msg,
                    parent=self.winfo_toplevel()
                )
                return

        except mysql.connector.Error:
            messagebox.showerror(
                "Database Error",
                "Unable to check for duplicate products."
            )
            return

        finally:
            if cursor is not None:
                cursor.close()


        if add_drug(self.db,name,category,price,quantity,minimum,therapeutic_category=therapeutic_category):
            self.clear()
            self.status.configure(text="Record added successfully.", text_color="#66a369")
            messagebox.showinfo("Add Successful", "Record added successfully.", parent=self.winfo_toplevel())
        else:
            self.status.configure(text="Unable to add record.", text_color="#e77474")
            messagebox.showerror("Error", "Unable to add record.", parent=self.winfo_toplevel())

    def clear(self):
        for entry in self.entries.values():
            entry.delete(0, "end")

        self.category_var.set("Analgesic")
        self.other_category.delete(0, "end")
        self.other_category.grid_remove()
        self.status.configure(text="")
        
    def set_fields(self, fields):
        self.fields = fields.copy()
     
# Delete record
class DeleteRecord(ctk.CTkFrame):
    def __init__(self, master, db=None, **kwargs):
        super().__init__(master, **kwargs)
        self.db = db
               
        self.columnconfigure(0, weight=0)
        self.columnconfigure(1, weight=1)

        ctk.CTkLabel(
            self,
            text="Delete Record",
            font=("Helvetica", 22, "bold")
        ).grid(row=0, column=0, columnspan=2,sticky="w", padx=20, pady=20)

        ctk.CTkLabel(
            self,
            text="Enter record ID"
        ).grid(row=1, column=0, columnspan=2,sticky="w", padx=20, pady=20)
        
        self.id=ctk.CTkEntry(self, height=35)
        self.id.grid(row=1, column=1,sticky="ew", padx=20, pady=10)

        ctk.CTkButton(
            self,
            text="Delete",
            fg_color="#c0392b",
            width = 100,
            command=self.on_confirmation
        ).grid(row=2, column=1, padx=20, pady=10)
        
    def on_confirmation(self):
        id = self.id.get().strip()
        if not id.isdecimal() or int(id) <= 0:
            messagebox.showerror("Invalid Input", "Enter a valid record ID.", parent=self.winfo_toplevel())
            return
        if messagebox.askyesno("Delete Confirmation", "Are you sure you want to delete this record?", parent=self.winfo_toplevel()):
            self.delete_record(id)

    def delete_record(self, id):
        if del_drug(self.db, int(id)):
            self.id.delete(0, "end")
            messagebox.showinfo(
                "Success",
                "Record deleted successfully."
            )
        else:
            messagebox.showwarning(
                "Delete Failed",
                "Unable to delete this record."
            )

class confirmation:
    def __init__(self, master, id="", on_confirm=None):
        root = ctk.CTkToplevel(master)
        self.root = root
        self.id = id
        self.confirm= on_confirm
        
        root.title("Delete Confirmation")
        root.geometry("520x380")
        
        root.transient(master)
        root.grab_set()
        
        root.columnconfigure(0, weight=1)

        self.msg = ctk.CTkLabel(
            root, text="Are you sure you want to delete record?", 
            wraplength=340, text_color="#fffafa", 
            font=ctk.CTkFont(family="Helvetica", size=23, weight="bold"), 
            width=340, height=190
        )
        self.msg.grid(row=1, column=0,sticky="ew", padx=20, pady=10)
        
        btn_frame = ctk.CTkFrame(root, fg_color="transparent")
        btn_frame.grid(row=2, column=0, pady=10)
        
        ctk.CTkButton(
                btn_frame,
                text="Confirm Delete",
                fg_color="#c0392b",
                width=150,
                height=40,
                command=self.confirm_delete
            ).pack(side="left", padx=10)
        
        ctk.CTkButton(
            btn_frame,
            text="Cancel",
            fg_color="#585858",
            width=150,
            height=40,
            command=lambda: self.root.destroy()
        ).pack(side="left", padx=10)
        
    def confirm_delete(self):
        if self.confirm:
            self.confirm(self.id)
        self.root.destroy()
        
class UpdateForm(ctk.CTkFrame):
    def __init__(self, master, db=None, **kwargs):
        super().__init__(master, **kwargs)
        
        self.db = db
        self.entries = {}

        self.columnconfigure(0, weight=0)
        self.columnconfigure(1, weight=1)
        self.columnconfigure(2, weight=1)

        title = ctk.CTkLabel(
            self,
            text="Update Record",
            font=("Helvetica", 22, "bold")
        )
        title.grid(
            row=0, column=0, columnspan=2,
            sticky="w", padx=20, pady=20
        )
        
        ctk.CTkLabel(self, text="Product ID").grid(
            row=1, column=0, sticky="w", padx=20, pady=10
        )

        self.product_id = ctk.CTkEntry(self, height=35)
        self.product_id.grid(
            row=1, column=1, sticky="ew", padx=20, pady=10
        )

        self.product_id.bind("<Return>", self.load_product)
        self.product_id.bind("<FocusOut>", self.load_product)

        # Product Name
        ctk.CTkLabel(self, text="Product Name").grid(
            row=2, column=0, sticky="w", padx=20, pady=10
        )

        self.product_details = ctk.CTkLabel(
            self, text="—", anchor="w"
        )
        self.product_details.grid(
            row=2, column=1, sticky="ew", padx=20, pady=10
        )

        # Product Availability
        ctk.CTkLabel(self, text="Product Availability").grid(
            row=3, column=0, sticky="w", padx=20, pady=10
        )

        ctk.CTkLabel(
            self, text="Automatically calculated by database"
        ).grid(
            row=3, column=1, sticky="w", padx=20, pady=10
        )

        # Price
        ctk.CTkLabel(self, text="Price").grid(
            row=4, column=0, sticky="w", padx=20, pady=10
        )

        self.price_entry = tk.Spinbox(
            self, width=50, from_=0, to=999999,
            bg=theme.THEME_ACCENT_FG,
            font=ctk.CTkFont(
                family="Helvetica",
                size=theme.THEME_FONT_SIZE,
                weight="bold"
            )
        )
        self.price_entry.grid(
            row=4, column=1, padx=4, pady=4
        )

        # Quantity
        ctk.CTkLabel(self, text="Quantity").grid(
            row=5, column=0, sticky="w", padx=20, pady=10
        )

        self.quantity_entry = tk.Spinbox(
            self, width=50, from_=0, to=999999,
            bg=theme.THEME_ACCENT_FG,
            font=ctk.CTkFont(
                family="Helvetica",
                size=theme.THEME_FONT_SIZE,
                weight="bold"
            )
        )
        self.quantity_entry.grid(
            row=5, column=1, padx=4, pady=4
        )
        
        self.entries.update({"id":self.product_id, "price":self.price_entry, "quantity":self.quantity_entry})

        self.button_frame = ctk.CTkFrame(
            self, fg_color="transparent"
        )
        self.button_frame.grid(
            row=6, column=0, columnspan=2,
            pady=20
        )

        self.preview_button = ctk.CTkButton(
            self.button_frame,
            text="Update Record",
            command=self.update_record
        )
        self.preview_button.pack(side="left", padx=5)

        self.clear_button = ctk.CTkButton(
            self.button_frame,
            text="Clear",
            fg_color="#585858",
            command=self.clear
        )
        self.clear_button.pack(side="left", padx=5)

        self.status = ctk.CTkLabel(self, text="")
        self.status.grid(
            row=7, column=0, columnspan=2,
            pady=10
        )

    def load_product(self, event=None):
        self.price_entry.delete(0, "end")
        self.quantity_entry.delete(0, "end")
        self.product_details.configure(text="")

        code = self.product_id.get().strip()

        if not code.isdecimal():
            return

        if self.db is None or not self.db.is_connected():
            return

        cursor = None

        try:
            cursor = self.db.cursor()

            cursor.execute("""
                SELECT product_name, product_category,
                       product_price, quantity_in_stock
                FROM drugs_record
                WHERE product_code = %s
                AND product_category = 'legal'
                AND LOWER(TRIM(product_name)) IN (
                    SELECT LOWER(TRIM(product_name))
                    FROM approved_products
                    WHERE is_active = TRUE
            )
            """, (int(code),))

            record = cursor.fetchone()

            if record is None:
                self.product_details.configure(
                    text="No eligible product found."
                )
                return

            name, category, price, quantity = record

            self.product_details.configure(
                text=name.title()
            )

            self.price_entry.insert(0, str(price))
            self.quantity_entry.insert(0, str(quantity))

        except mysql.connector.Error as error:
            messagebox.showerror(
                "Database Error", str(error)
            )

        finally:
            if cursor is not None:
                cursor.close()

    #NOTE: add sql functions to add records here
    def update_record(self):
        if self.db is None or not self.db.is_connected():
            self.status.configure(text="Database connection unavailable.", text_color="#e77474")
            messagebox.showerror("Error", "Database connection unavailable.", parent=self.winfo_toplevel())
            return
        try:
            product_code = int(self.product_id.get().strip())
            price = Decimal(self.price_entry.get().strip())
            quantity = int(self.quantity_entry.get().strip())
            if not price.is_finite() or not 0 < product_code <= 2147483647 or not 0 <= price <= Decimal("99999999.99") or not 0 <= quantity <= 2147483647:
                raise ValueError
        except (ValueError, InvalidOperation):
            self.status.configure(text="Please enter valid product details.", text_color="#e77474")
            messagebox.showerror("Error", "Please enter valid product details.", parent=self.winfo_toplevel())
            return
        success = update_drug(self.db, product_code, None, price, quantity)
        self.status.configure(
            text="Record updated successfully." if success else "No eligible record changed or update failed.",
            text_color="#66a369" if success else "#e77474"
        )
        if success:
            messagebox.showinfo("Update Successful", "Record updated successfully.", parent=self.winfo_toplevel())
        else:
            messagebox.showwarning("Update Unsuccessful", "No eligible record changed or update failed.", parent=self.winfo_toplevel())

    def clear(self):
        for entry in self.entries.values():
            entry.delete(0, "end")

        self.status.configure(text="")