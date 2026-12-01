import customtkinter as ctk
import tkinter as tk
from frontend import THEMES as theme
from backend.drugs import get_drug, add_drug, del_drug, update_drug
class RecordForm(ctk.CTkFrame):
    def __init__(self, master, db=None, form_title="Sample Record Form", **kwargs):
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

        ctk.CTkLabel(self, text="Product Name").grid(row=1, column=0, sticky="w", padx=20, pady=10)
        self.product_name = ctk.CTkEntry(self, height=35)
        self.product_name.grid(row=1, column=1, sticky="ew", padx=20, pady=10)

        ctk.CTkLabel(self, text="Product Category").grid(row=2, column=0, sticky="w", padx=20, pady=10)
        self.category_var = ctk.StringVar(value="legal")
        self.product_category = ctk.CTkOptionMenu(
            self,
            values=["legal", "illegal"],
            variable=self.category_var,
            fg_color=theme.THEME_ACCENT,
            text_color=theme.THEME_ACCENT_FG,
            height=28
        )
        self.product_category.grid(row=2, column=1, sticky="ew", padx=20, pady=10)

        ctk.CTkLabel(self, text="Price").grid(row=3, column=0, sticky="w", padx=20, pady=10)
        self.price_entry = tk.Spinbox(
            self,
            width=50,
            from_=0, to=999999,
            bg=theme.THEME_ACCENT_FG,
            font=ctk.CTkFont(family="Helvetica", size=theme.THEME_FONT_SIZE, weight="bold")
        )
        self.price_entry.grid(row=3, column=1, padx=4, pady=4)

        ctk.CTkLabel(self, text="Quantity").grid(row=4, column=0, sticky="w", padx=20, pady=10)
        self.quantity_entry = tk.Spinbox(
            self,
            width=50,
            from_=0, to=999999,
            bg=theme.THEME_ACCENT_FG,
            font=ctk.CTkFont(family="Helvetica", size=theme.THEME_FONT_SIZE, weight="bold")
        )
        self.quantity_entry.grid(row=4, column=1, padx=4, pady=4)

        ctk.CTkLabel(self, text="Minimum Stock Level").grid(row=5, column=0, sticky="w", padx=20, pady=10)
        self.minstock_entry = tk.Spinbox(
            self,
            width=50,
            from_=0, to=999999,
            bg=theme.THEME_ACCENT_FG,
            font=ctk.CTkFont(family="Helvetica", size=theme.THEME_FONT_SIZE, weight="bold")
        )
        self.minstock_entry.grid(row=5, column=1, padx=4, pady=4)

        self.entries.update({
            "name": self.product_name,
            "price": self.price_entry,
            "quantity": self.quantity_entry,
            "min": self.minstock_entry
        })

        self.button_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.button_frame.grid(row=6, column=0, columnspan=2, pady=20)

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
        self.status.grid(row=7, column=0, columnspan=2, pady=10)

    #NOTE: add sql functions to add records here
    def add_record(self):
        if any(not entry.get().strip() for entry in self.entries.values()):
            self.status.configure(
                text="Please complete all fields.",
                text_color="#e77474"
            )
            return

        if self.db is None:
            self.status.configure(
                text="Database connection is not configured.",
                text_color="#e77474"
            )
            return

        name = self.product_name.get().strip()
        category = self.product_category.get().strip()

        try:
            price = float(self.price_entry.get().strip())
            quantity = int(self.quantity_entry.get().strip())
            min_stock = int(self.minstock_entry.get().strip())
        except ValueError:
            self.status.configure(
                text="Price must be a number; quantity and minimum stock must be integers.",
                text_color="#e77474"
            )
            return

        if price < 0 or quantity < 0 or min_stock < 0:
            self.status.configure(
                text="Price, quantity, and minimum stock level cannot be negative.",
                text_color="#e77474"
            )
            return

        if add_drug(self.db, name, category, price, quantity, min_stock):
            self.clear()
            self.status.configure(
                text="Drug record added successfully.",
                text_color="#66a369"
            )
        else:
            self.status.configure(
                text="Failed to add drug record. Check database logs.",
                text_color="#e77474"
            )

    def clear(self):
        for entry in self.entries.values():
            entry.delete(0, "end")
        self.category_var.set("legal")
        self.status.configure(text="")

    def set_fields(self, fields):
        self.fields = fields.copy()
     
# Delete record
class DeleteRecord(ctk.CTkFrame):
    def __init__(self, master, db, **kwargs):
        super().__init__(master, **kwargs)
        self.db = db

        self.columnconfigure(0, weight=0)
        self.columnconfigure(1, weight=1)

        ctk.CTkLabel(
            self,
            text="Delete Record",
            font=("Helvetica", 22, "bold")
        ).grid(row=0, column=0, columnspan=2, sticky="w", padx=20, pady=20)

        ctk.CTkLabel(
            self,
            text="Enter record ID"
        ).grid(row=1, column=0, sticky="w", padx=20, pady=20)

        self.id = ctk.CTkEntry(self, height=35)
        self.id.grid(row=1, column=1, sticky="ew", padx=20, pady=10)

        ctk.CTkButton(
            self,
            text="Delete",
            fg_color="#c0392b",
            width=100,
            command=self.on_confirmation
        ).grid(row=2, column=1, padx=20, pady=10)

        self.status = ctk.CTkLabel(self, text="")
        self.status.grid(row=3, column=0, columnspan=2, pady=10)

    def on_confirmation(self):
        record_id = self.id.get().strip()
        if not record_id:
            self.status.configure(
                text="Please enter a record ID.",
                text_color="#e77474"
            )
            return
        confirmation(self, record_id, on_confirm=self.delete_record)
        
    #NOTE: place delete sql function here
    def delete_record(self, record_id=None):
        target_id = (record_id if record_id is not None else self.id.get()).strip()

        if not target_id:
            self.status.configure(
                text="Please enter a record ID.",
                text_color="#e77474"
            )
            return

        if self.db is None:
            self.status.configure(
                text="Database connection is not configured.",
                text_color="#e77474"
            )
            return

        if del_drug(self.db, target_id):
            self.id.delete(0, "end")
            self.status.configure(
                text=f"Record '{target_id}' deleted successfully.",
                text_color="#66a369"
            )
        else:
            self.status.configure(
                text=f"No record found with ID '{target_id}' or deletion failed.",
                text_color="#e77474"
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
    def __init__(self, master, db, **kwargs):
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
        title.grid(row=0, column=0, columnspan=2, sticky="w", padx=20, pady=20)

        ctk.CTkLabel(self, text="Product ID").grid(row=1, column=0, sticky="w", padx=20, pady=10)
        self.product_id = ctk.CTkEntry(self, height=35)
        self.product_id.grid(row=1, column=1, sticky="ew", padx=20, pady=10)

        ctk.CTkLabel(self, text="Product Availability").grid(row=2, column=0, sticky="w", padx=20, pady=10)
        self.availability_var = ctk.StringVar(value="Available")
        self.product_status = ctk.CTkOptionMenu(
            self,
            values=["Available", "Not Available"],
            variable=self.availability_var,
            fg_color=theme.THEME_ACCENT,
            text_color=theme.THEME_ACCENT_FG,
            height=28
        )
        self.product_status.grid(row=2, column=1, sticky="ew", padx=20, pady=10)

        ctk.CTkLabel(self, text="Price").grid(row=3, column=0, sticky="w", padx=20, pady=10)
        self.price_entry = tk.Spinbox(
            self,
            width=50,
            from_=0, to=999999,
            bg=theme.THEME_ACCENT_FG,
            font=ctk.CTkFont(family="Helvetica", size=theme.THEME_FONT_SIZE, weight="bold")
        )
        self.price_entry.grid(row=3, column=1, padx=4, pady=4)

        ctk.CTkLabel(self, text="Quantity").grid(row=4, column=0, sticky="w", padx=20, pady=10)
        self.quantity_entry = tk.Spinbox(
            self,
            width=50,
            from_=0, to=999999,
            bg=theme.THEME_ACCENT_FG,
            font=ctk.CTkFont(family="Helvetica", size=theme.THEME_FONT_SIZE, weight="bold")
        )
        self.quantity_entry.grid(row=4, column=1, padx=4, pady=4)
        
        # autofill
        self.product_id.bind("<Return>", self.auto_fill)
        self.product_id.bind("<FocusOut>", self.auto_fill)

        self.entries.update({
            "id": self.product_id,
            "price": self.price_entry,
            "quantity": self.quantity_entry
        })

        self.button_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.button_frame.grid(row=5, column=0, columnspan=2, pady=20)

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
        self.status.grid(row=6, column=0, columnspan=2, pady=10)

    def update_record(self):
        if any(not entry.get().strip() for entry in self.entries.values()):
            self.status.configure(
                text="Please complete all fields.",
                text_color="#e77474"
            )
            return

        if self.db is None:
            self.status.configure(
                text="Database connection is not configured.",
                text_color="#e77474"
            )
            return

        product_code = self.product_id.get().strip()
        availability_status = self.product_status.get().strip()

        try:
            price = float(self.price_entry.get().strip())
            quantity = int(self.quantity_entry.get().strip())
        except ValueError:
            self.status.configure(
                text="Price must be a number and quantity must be an integer.",
                text_color="#e77474"
            )
            return

        if price < 0 or quantity < 0:
            self.status.configure(
                text="Price and quantity cannot be negative.",
                text_color="#e77474"
            )
            return

        if update_drug(self.db, product_code, availability_status, price, quantity):
            self.status.configure(
                text=f"Record '{product_code}' updated successfully.",
                text_color="#66a369"
            )
        else:
            self.status.configure(
                text=f"Failed to update record '{product_code}' (check if ID exists).",
                text_color="#e77474"
            )
            
    def auto_fill(self, event=None):
        record, status = get_drug(self.db, self.product_id.get().strip())
        if not record:
            self.status.configure(text="Record not found")
            return
        else:
            _, _, _, price, quantity, _, product_status = record
            
        self.price_entry.delete(0, "end")
        self.price_entry.insert(0, str(price))
        
        self.quantity_entry.delete(0, "end")
        self.quantity_entry.insert(0, str(quantity))
        
        if (product_status):
            self.availability_var.set("Available")
        else:
            self.availability_var.set("Not Available")

    def clear(self):
        for entry in self.entries.values():
            entry.delete(0, "end")
        self.availability_var.set("Available")
        self.status.configure(text="")