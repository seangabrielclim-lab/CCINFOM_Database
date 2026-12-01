import customtkinter as ctk
import tkinter as tk
from tkcalendar import DateEntry
from frontend import THEMES as theme
from backend.resupply import delete_resupply, add_resupply, update_resupply, get_resupply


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

        ctk.CTkLabel(self, text="Supply Code").grid(row=1, column=0, sticky="w", padx=20, pady=10)
        self.supply_code = ctk.CTkEntry(self, height=35)
        self.supply_code.grid(row=1, column=1, sticky="ew", padx=20, pady=10)

        ctk.CTkLabel(self, text="Product Code").grid(row=2, column=0, sticky="w", padx=20, pady=10)
        self.product_code = ctk.CTkEntry(self, height=35)
        self.product_code.grid(row=2, column=1, sticky="ew", padx=20, pady=10)

        ctk.CTkLabel(self, text="Shipping Code").grid(row=3, column=0, sticky="w", padx=20, pady=10)
        self.shipping_code = ctk.CTkEntry(self, height=35)
        self.shipping_code.grid(row=3, column=1, sticky="ew", padx=20, pady=10)

        ctk.CTkLabel(self, text="Resupply ID").grid(row=4, column=0, sticky="w", padx=20, pady=10)
        self.resupply_id = ctk.CTkEntry(self, height=35)
        self.resupply_id.grid(row=4, column=1, sticky="ew", padx=20, pady=10)

        ctk.CTkLabel(self, text="Quantity").grid(row=5, column=0, sticky="w", padx=20, pady=10)
        self.quantity_entry = tk.Spinbox(
            self,
            width=50,
            from_=0, to=999999,
            bg=theme.THEME_ACCENT_FG,
            font=ctk.CTkFont(family="Helvetica", size=theme.THEME_FONT_SIZE, weight="bold")
        )
        self.quantity_entry.grid(row=5, column=1, padx=4, pady=4)

        ctk.CTkLabel(self, text="Quantity Received").grid(row=6, column=0, sticky="w", padx=20, pady=10)
        self.quantityReceived_entry = tk.Spinbox(
            self,
            width=50,
            from_=0, to=999999,
            bg=theme.THEME_ACCENT_FG,
            font=ctk.CTkFont(family="Helvetica", size=theme.THEME_FONT_SIZE, weight="bold")
        )
        self.quantityReceived_entry.grid(row=6, column=1, padx=4, pady=4)

        ctk.CTkLabel(self, text="Resupply Status").grid(row=7, column=0, sticky="w", padx=20, pady=10)
        self.status_var = ctk.StringVar(value="complete")
        self.status_menu = ctk.CTkOptionMenu(
            self,
            values=["complete", "incomplete", "locked"],
            variable=self.status_var,
            fg_color=theme.THEME_ACCENT,
            text_color=theme.THEME_ACCENT_FG,
            height=28
        )
        self.status_menu.grid(row=7, column=1, sticky="ew", padx=20, pady=10)

        ctk.CTkLabel(self, text="Date Received").grid(row=8, column=0, sticky="w", padx=20, pady=10)
        self.date_entry = DateEntry(self, date_pattern="yyyy-mm-dd")
        self.date_entry.grid(row=8, column=1, sticky="w", padx=4, pady=4)
        self.date_entry.bind("<Unmap>", lambda
            _e: self.date_entry.drop_down() if self.date_entry._top_cal.winfo_ismapped() else None)

        ctk.CTkLabel(self, text="Recent Date Received").grid(row=9, column=0, sticky="w", padx=20, pady=10)
        self.recentdate_entry = DateEntry(self, date_pattern="yyyy-mm-dd")
        self.recentdate_entry.grid(row=9, column=1, sticky="w", padx=4, pady=4)
        self.recentdate_entry.bind("<Unmap>", lambda
            _e: self.recentdate_entry.drop_down() if self.recentdate_entry._top_cal.winfo_ismapped() else None)           

        self.entries.update({
            "supply code": self.supply_code,
            "product code": self.product_code,
            "shipping code": self.shipping_code,
            "resupply id": self.resupply_id,
            "quantity": self.quantity_entry,
            "quantity received": self.quantityReceived_entry,
        })

        self.button_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.button_frame.grid(row=10, column=0, columnspan=2, pady=20)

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
        self.status_label.grid(row=11, column=0, columnspan=2, pady=10)

    def add_record(self):
        if any(not entry.get().strip() for entry in self.entries.values()):
            self.status_label.configure(text="Please complete all fields.", text_color="#e77474")
            return

        if self.db is None:
            self.status_label.configure(text="Database connection is not configured.", text_color="#e77474")
            return

        supply_code = self.supply_code.get().strip()
        p_code = self.product_code.get().strip()
        s_code = self.shipping_code.get().strip()
        r_id = self.resupply_id.get().strip()
        status_val = self.status_var.get().strip()
        d_received = self.date_entry.get_date().strftime("%Y-%m-%d")
        r_received = self.recentdate_entry.get_date().strftime("%Y-%m-%d")

        try:
            qty = int(self.quantity_entry.get().strip())
            qty_rec = int(self.quantityReceived_entry.get().strip())
        except ValueError:
            self.status_label.configure(text="Quantities must be integers.", text_color="#e77474")
            return

        if add_resupply(
            self.db,
            supply_code,
            p_code,
            qty,
            d_received,
            r_received,
            qty_rec,
            s_code,
            status_val,
            r_id,
        ):
            self.status_label.configure(text=f"Resupply '{supply_code}' added successfully.", text_color="#66a369")
        else:
            self.status_label.configure(text="Failed to add resupply record.", text_color="#e77474")

    def clear(self):
        for entry in self.entries.values():
            entry.delete(0, "end")
        self.status_var.set("complete")
        self.status_label.configure(text="")

    def set_fields(self, fields):
        self.fields = fields.copy()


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
            text="Enter supply code"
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
            self.status_label.configure(text="Please enter a Supply Code.", text_color="#e77474")
            return
        confirmation(self, record_id, on_confirm=self.delete_record)

    def delete_record(self, record_id):
        if self.db is None:
            self.status_label.configure(text="Database connection is not configured.", text_color="#e77474")
            return

        if delete_resupply(self.db, record_id):
            self.id.delete(0, "end")
            self.status_label.configure(text=f"Resupply '{record_id}' deleted successfully.", text_color="#66a369")
        else:
            self.status_label.configure(text=f"Failed to delete resupply '{record_id}'.", text_color="#e77474")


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

        ctk.CTkLabel(self, text="Supply Code").grid(row=1, column=0, sticky="w", padx=20, pady=10)
        self.supply_code = ctk.CTkEntry(self, height=35)
        self.supply_code.grid(row=1, column=1, sticky="ew", padx=20, pady=10)

        ctk.CTkLabel(self, text="Resupply Status").grid(row=2, column=0, sticky="w", padx=20, pady=10)
        self.status_var = ctk.StringVar(value="complete")
        self.status_menu = ctk.CTkOptionMenu(
            self,
            values=["complete", "incomplete", "locked"],
            variable=self.status_var,
            fg_color=theme.THEME_ACCENT,
            text_color=theme.THEME_ACCENT_FG,
            height=28
        )
        self.status_menu.grid(row=2, column=1, sticky="ew", padx=20, pady=10)

        ctk.CTkLabel(self, text="Quantity Received").grid(row=3, column=0, sticky="w", padx=20, pady=10)
        self.quantityReceived_entry = tk.Spinbox(
            self,
            width=50,
            from_=0, to=999999,
            bg=theme.THEME_ACCENT_FG,
            font=ctk.CTkFont(family="Helvetica", size=theme.THEME_FONT_SIZE, weight="bold")
        )
        self.quantityReceived_entry.grid(row=3, column=1, padx=4, pady=4)

        ctk.CTkLabel(self, text="Recent Date Received").grid(row=4, column=0, sticky="w", padx=20, pady=10)
        self.recentdate_entry = DateEntry(self, date_pattern="yyyy-mm-dd")
        self.recentdate_entry.grid(row=4, column=1, sticky="w", padx=4, pady=4)
        self.recentdate_entry.bind("<Unmap>", lambda
            _e: self.recentdate_entry.drop_down() if self.recentdate_entry._top_cal.winfo_ismapped() else None)
        
        # autofill
        self.supply_code.bind("<Return>", self.auto_fill)
        self.supply_code.bind("<FocusOut>", self.auto_fill) 
        
        self.entries.update({
            "supply code": self.supply_code,
            "quantity received": self.quantityReceived_entry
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

        self.status_label = ctk.CTkLabel(self, text="")
        self.status_label.grid(row=6, column=0, columnspan=2, pady=10)
        
    def auto_fill(self, event=None):
        record, status = get_resupply(self.db, self.supply_code.get().strip())
        if not record:
            self.status_label.configure(text="Record not found")
            return
        else:
            _, _, _, _, date, quantity, _, resupplyStatus,_ = record
            
        self.quantityReceived_entry.delete(0, "end")
        self.quantityReceived_entry.insert(0, str(quantity))
        
        if date:
            self.recentdate_entry.set_date(date)
        else:
            self.recentdate_entry.delete(0, "end")
        
        self.status_var.set(str(resupplyStatus))

    def update_record(self):
        if any(not entry.get().strip() for entry in self.entries.values()):
            self.status_label.configure(text="Please complete all fields.", text_color="#e77474")
            return

        if self.db is None:
            self.status_label.configure(text="Database connection is not configured.", text_color="#e77474")
            return

        s_code = self.supply_code.get().strip()
        status_val = self.status_var.get().strip()
        r_received = self.recentdate_entry.get_date().strftime("%Y-%m-%d")

        try:
            qty_rec = int(self.quantityReceived_entry.get().strip())
        except ValueError:
            self.status_label.configure(text="Quantity received must be an integer.", text_color="#e77474")
            return

        if update_resupply(self.db, s_code, qty_rec, status_val, r_received):
            self.status_label.configure(text=f"Resupply '{s_code}' updated successfully.", text_color="#66a369")
        else:
            self.status_label.configure(text=f"Failed to update resupply '{s_code}'.", text_color="#e77474")

    def clear(self):
        for entry in self.entries.values():
            entry.delete(0, "end")
        self.status_var.set("complete")
        self.status_label.configure(text="")