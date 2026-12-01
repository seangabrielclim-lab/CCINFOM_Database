import customtkinter as ctk
import tkinter as tk
from tkcalendar import DateEntry
from frontend import THEMES as theme
from backend.sales_record import add_transaction, delete_transaction, update_transaction, get_transaction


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

        ctk.CTkLabel(self, text="Transaction ID").grid(row=1, column=0, sticky="w", padx=20, pady=10)
        self.transaction_code = ctk.CTkEntry(self, height=35)
        self.transaction_code.grid(row=1, column=1, sticky="ew", padx=20, pady=10)

        ctk.CTkLabel(self, text="Product Code").grid(row=2, column=0, sticky="w", padx=20, pady=10)
        self.product_code = ctk.CTkEntry(self, height=35)
        self.product_code.grid(row=2, column=1, sticky="ew", padx=20, pady=10)

        ctk.CTkLabel(self, text="Shipping Code").grid(row=3, column=0, sticky="w", padx=20, pady=10)
        self.shipping_code = ctk.CTkEntry(self, height=35)
        self.shipping_code.grid(row=3, column=1, sticky="ew", padx=20, pady=10)

        ctk.CTkLabel(self, text="Customer Code").grid(row=4, column=0, sticky="w", padx=20, pady=10)
        self.customer_code = ctk.CTkEntry(self, height=35)
        self.customer_code.grid(row=4, column=1, sticky="ew", padx=20, pady=10)

        ctk.CTkLabel(self, text="Destination Country").grid(row=5, column=0, sticky="w", padx=20, pady=10)
        self.destination = ctk.CTkEntry(self, height=35)
        self.destination.grid(row=5, column=1, sticky="ew", padx=20, pady=10)

        ctk.CTkLabel(self, text="Quantity").grid(row=6, column=0, sticky="w", padx=20, pady=10)
        self.quantity_entry = tk.Spinbox(
            self,
            width=50,
            from_=0, to=999999,
            bg=theme.THEME_ACCENT_FG,
            font=ctk.CTkFont(family="Helvetica", size=theme.THEME_FONT_SIZE, weight="bold")
        )
        self.quantity_entry.grid(row=6, column=1, padx=4, pady=4)

        ctk.CTkLabel(self, text="Order Status").grid(row=7, column=0, sticky="w", padx=20, pady=10)
        self.status_var = ctk.StringVar(value="completed")
        self.status_menu = ctk.CTkOptionMenu(
            self,
            values=["completed", "pending"],
            variable=self.status_var,
            fg_color=theme.THEME_ACCENT,
            text_color=theme.THEME_ACCENT_FG,
            height=28
        )
        self.status_menu.grid(row=7, column=1, sticky="ew", padx=20, pady=10)

        ctk.CTkLabel(self, text="Date Sold").grid(row=8, column=0, sticky="w", padx=20, pady=10)
        self.date_entry = DateEntry(self, date_pattern="yyyy-mm-dd")
        self.date_entry.grid(row=8, column=1, sticky="w", padx=4, pady=4)
        self.date_entry.bind("<Unmap>", lambda
            _e: self.date_entry.drop_down() if self.date_entry._top_cal.winfo_ismapped() else None)

        self.entries.update({
            "transaction code": self.transaction_code,
            "product code": self.product_code,
            "shipping code": self.shipping_code,
            "customer code": self.customer_code,
            "destination": self.destination,
            "quantity": self.quantity_entry,
        })

        self.button_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.button_frame.grid(row=9, column=0, columnspan=2, pady=20)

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

        self.status_label = ctk.CTkLabel(self, text="")
        self.status_label.grid(row=10, column=0, columnspan=2, pady=10)

    def add_record(self):
        if any(not entry.get().strip() for entry in self.entries.values()):
            self.status_label.configure(text="Please complete all fields.", text_color="#e77474")
            return

        if self.db is None:
            self.status_label.configure(text="Database connection is not configured.", text_color="#e77474")
            return

        try:
            t_code = int(self.transaction_code.get().strip())
            p_code = int(self.product_code.get().strip())
            c_code = int(self.customer_code.get().strip())
            s_code = int(self.shipping_code.get().strip())
            qty = int(self.quantity_entry.get().strip())
        except ValueError:
            self.status_label.configure(text="Codes and quantity must be valid numbers.", text_color="#e77474")
            return

        date_sold = self.date_entry.get_date().strftime("%Y-%m-%d")

        if add_transaction(self.db, t_code, p_code, c_code, qty, date_sold, s_code):
            self.status_label.configure(text="Sales transaction added successfully.", text_color="#66a369")
        else:
            self.status_label.configure(text="Failed to add sales transaction (check if ID exists).",
                                        text_color="#e77474")

    def clear(self):
        for entry in self.entries.values():
            entry.delete(0, "end")
        self.status_var.set("completed")
        self.status_label.configure(text="")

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
        ).grid(row=0, column=0, columnspan=2, sticky="w", padx=20, pady=20)

        ctk.CTkLabel(
            self,
            text="Enter record ID"
        ).grid(row=1, column=0, columnspan=2, sticky="w", padx=20, pady=20)

        self.id = ctk.CTkEntry(self, height=35)
        self.id.grid(row=1, column=1, sticky="ew", padx=20, pady=10)

        ctk.CTkButton(
            self,
            text="Delete",
            fg_color="#c0392b",
            width=100,
            command=self.on_confirmation
        ).grid(row=2, column=1, padx=20, pady=10)

        self.status_label = ctk.CTkLabel(self, text="")
        self.status_label.grid(row=3, column=0, columnspan=2, pady=10)

    def on_confirmation(self):
        record_id = self.id.get().strip()
        if not record_id:
            self.status_label.configure(text="Please enter a Transaction ID.", text_color="#e77474")
            return
        confirmation(self, record_id, on_confirm=self.delete_record)

    def delete_record(self, record_id):
        if self.db is None:
            self.status_label.configure(text="Database connection is not configured.", text_color="#e77474")
            return

        try:
            t_id = int(record_id)
        except ValueError:
            self.status_label.configure(text="Transaction ID must be a number.", text_color="#e77474")
            return

        if delete_transaction(self.db, t_id):
            self.id.delete(0, "end")
            self.status_label.configure(text=f"Transaction '{t_id}' deleted successfully.", text_color="#66a369")
        else:
            self.status_label.configure(text=f"Failed to delete transaction '{t_id}' (check if ID exists).",
                                        text_color="#e77474")


class confirmation:
    def __init__(self, master, id="", on_confirm=None):
        root = ctk.CTkToplevel(master)
        self.root = root
        self.id = id
        self.confirm = on_confirm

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
        self.msg.grid(row=1, column=0, sticky="ew", padx=20, pady=10)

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


# Update record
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

        ctk.CTkLabel(self, text="Transaction ID").grid(row=1, column=0, sticky="w", padx=20, pady=10)
        self.transaction_id = ctk.CTkEntry(self, height=35)
        self.transaction_id.grid(row=1, column=1, sticky="ew", padx=20, pady=10)

        ctk.CTkLabel(self, text="Product Code").grid(row=2, column=0, sticky="w", padx=20, pady=10)
        self.product_code = ctk.CTkEntry(self, height=35)
        self.product_code.grid(row=2, column=1, sticky="ew", padx=20, pady=10)

        ctk.CTkLabel(self, text="Shipping Code").grid(row=3, column=0, sticky="w", padx=20, pady=10)
        self.shipping_code = ctk.CTkEntry(self, height=35)
        self.shipping_code.grid(row=3, column=1, sticky="ew", padx=20, pady=10)

        ctk.CTkLabel(self, text="Customer Code").grid(row=4, column=0, sticky="w", padx=20, pady=10)
        self.customer_code = ctk.CTkEntry(self, height=35)
        self.customer_code.grid(row=4, column=1, sticky="ew", padx=20, pady=10)

        ctk.CTkLabel(self, text="Destination Country").grid(row=5, column=0, sticky="w", padx=20, pady=10)
        self.destination = ctk.CTkEntry(self, height=35)
        self.destination.grid(row=5, column=1, sticky="ew", padx=20, pady=10)

        ctk.CTkLabel(self, text="Quantity").grid(row=6, column=0, sticky="w", padx=20, pady=10)
        self.quantity_entry = tk.Spinbox(
            self,
            width=50,
            from_=0, to=999999,
            bg=theme.THEME_ACCENT_FG,
            font=ctk.CTkFont(family="Helvetica", size=theme.THEME_FONT_SIZE, weight="bold")
        )
        self.quantity_entry.grid(row=6, column=1, padx=4, pady=4)

        ctk.CTkLabel(self, text="Order Status").grid(row=7, column=0, sticky="w", padx=20, pady=10)
        self.status_var = ctk.StringVar(value="completed")
        self.status_menu = ctk.CTkOptionMenu(
            self,
            values=["completed", "pending"],
            variable=self.status_var,
            fg_color=theme.THEME_ACCENT,
            text_color=theme.THEME_ACCENT_FG,
            height=28
        )
        self.status_menu.grid(row=7, column=1, sticky="ew", padx=20, pady=10)

        ctk.CTkLabel(self, text="Date Sold").grid(row=8, column=0, sticky="w", padx=20, pady=10)
        self.date_entry = DateEntry(self, date_pattern="yyyy-mm-dd")
        self.date_entry.grid(row=8, column=1, sticky="w", padx=4, pady=4)
        self.date_entry.bind("<Unmap>", lambda
            _e: self.date_entry.drop_down() if self.date_entry._top_cal.winfo_ismapped() else None)
        
        # autofill
        self.transaction_id.bind("<Return>", self.auto_fill)
        self.transaction_id.bind("<FocusOut>", self.auto_fill)

        self.entries.update({
            "transaction code": self.transaction_id,
            "product code": self.product_code,
            "shipping code": self.shipping_code,
            "customer code": self.customer_code,
            "destination": self.destination,
            "quantity": self.quantity_entry,
        })

        self.button_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.button_frame.grid(row=9, column=0, columnspan=2, pady=20)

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

        self.status_label = ctk.CTkLabel(self, text="")
        self.status_label.grid(row=10, column=0, columnspan=2, pady=10)
        
    def auto_fill(self, event=None):
        record, status = get_transaction(self.db, self.transaction_id.get().strip())
        if not record:
            self.status_label.configure(text="Record not found")
            return
        else:
            _, product, customer, quantity, date, shipping, orderStatus, destination = record
            
        self.product_code.delete(0, "end")
        self.product_code.insert(0, str(product))
                                        
        self.shipping_code.delete(0, "end")
        self.shipping_code.insert(0, str(shipping))

        self.customer_code.delete(0, "end")
        self.customer_code.insert(0, str(customer))
        
        self.destination.delete(0, "end")
        self.destination.insert(0, str(destination))
        
        self.quantity_entry.delete(0, "end")
        self.quantity_entry.insert(0, str(quantity))
        
        
        self.product_code.delete(0, "end")
        self.product_code.insert(0, str(product))
        
        if date:
            self.date_entry.set_date(date)
        else:
            self.date_entry.delete(0, "end")
        
        self.status_var.set(str(orderStatus))

    def update_record(self):
        if any(not entry.get().strip() for entry in self.entries.values()):
            self.status_label.configure(text="Please complete all fields.", text_color="#e77474")
            return

        if self.db is None:
            self.status_label.configure(text="Database connection is not configured.", text_color="#e77474")
            return

        try:
            t_id = int(self.transaction_id.get().strip())
            p_code = int(self.product_code.get().strip())
            c_code = int(self.customer_code.get().strip())
            s_code = int(self.shipping_code.get().strip())
            qty = int(self.quantity_entry.get().strip())
        except ValueError:
            self.status_label.configure(text="Codes and quantity must be valid numbers.", text_color="#e77474")
            return

        date_sold = self.date_entry.get_date().strftime("%Y-%m-%d")

        if update_transaction(self.db, t_id, p_code, c_code, qty, date_sold, s_code):
            self.status_label.configure(text=f"Transaction '{t_id}' updated successfully.", text_color="#66a369")
        else:
            self.status_label.configure(text=f"Failed to update transaction '{t_id}' (check if ID exists).",
                                        text_color="#e77474")

    def clear(self):
        for entry in self.entries.values():
            entry.delete(0, "end")
        self.status_var.set("completed")
        self.status_label.configure(text="")