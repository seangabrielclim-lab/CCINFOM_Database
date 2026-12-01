import customtkinter as ctk
import tkinter as tk
from tkcalendar import DateEntry
from frontend import THEMES as theme
from backend.transportation import add_transpo_record, update_transpo, del_transpo, get_transportation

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

        ctk.CTkLabel(self, text="Shipping ID").grid(row=1, column=0, sticky="w", padx=20, pady=10)
        self.shipping_code = ctk.CTkEntry(self, height=35)
        self.shipping_code.grid(row=1, column=1, sticky="ew", padx=20, pady=10)

        ctk.CTkLabel(self, text="Delivery Company").grid(row=2, column=0, sticky="w", padx=20, pady=10)
        self.company = ctk.CTkEntry(self, height=35)
        self.company.grid(row=2, column=1, sticky="ew", padx=20, pady=10)

        src_frame = ctk.CTkFrame(self, fg_color="transparent")
        src_frame.grid(row=3, column=0, columnspan=2, sticky="ew", padx=20, pady=10)
        src_frame.columnconfigure((0, 1), weight=1)

        ctk.CTkLabel(src_frame, text="Source Country").grid(row=0, column=0, sticky="w", padx=(0, 10), pady=(0, 4))
        self.srcCountry = ctk.CTkEntry(src_frame, height=35)
        self.srcCountry.grid(row=1, column=0, sticky="ew", padx=(0, 10))

        ctk.CTkLabel(src_frame, text="Source City").grid(row=0, column=1, sticky="w", padx=(10, 0), pady=(0, 4))
        self.srcCity = ctk.CTkEntry(src_frame, height=35)
        self.srcCity.grid(row=1, column=1, sticky="ew", padx=(10, 0))

        dest_frame = ctk.CTkFrame(self, fg_color="transparent")
        dest_frame.grid(row=4, column=0, columnspan=2, sticky="ew", padx=20, pady=10)
        dest_frame.columnconfigure((0, 1), weight=1)

        ctk.CTkLabel(dest_frame, text="Destination Country").grid(row=0, column=0, sticky="w", padx=(0, 10), pady=(0, 4))
        self.destCountry = ctk.CTkEntry(dest_frame, height=35)
        self.destCountry.grid(row=1, column=0, sticky="ew", padx=(0, 10))

        ctk.CTkLabel(dest_frame, text="Destination City").grid(row=0, column=1, sticky="w", padx=(10, 0), pady=(0, 4))
        self.destCity = ctk.CTkEntry(dest_frame, height=35)
        self.destCity.grid(row=1, column=1, sticky="ew", padx=(10, 0))

        ctk.CTkLabel(self, text="Transaction ID").grid(row=5, column=0, sticky="w", padx=20, pady=10)
        self.transaction_code = ctk.CTkEntry(self, height=35)
        self.transaction_code.grid(row=5, column=1, sticky="ew", padx=20, pady=10)

        qty_cost_frame = ctk.CTkFrame(self, fg_color="transparent")
        qty_cost_frame.grid(row=6, column=0, columnspan=2, sticky="ew", padx=20, pady=10)
        qty_cost_frame.columnconfigure((0, 1), weight=1)

        ctk.CTkLabel(qty_cost_frame, text="Transported Quantity").grid(row=0, column=0, sticky="w", padx=(0, 10), pady=(0, 4))
        self.transported_quantity = tk.Spinbox(
            qty_cost_frame,
            width=20,
            from_=0, to=999999,
            bg=theme.THEME_ACCENT_FG,
            font=ctk.CTkFont(family="Helvetica", size=theme.THEME_FONT_SIZE, weight="bold")
        )
        self.transported_quantity.grid(row=1, column=0, sticky="w", padx=(0, 10))

        ctk.CTkLabel(qty_cost_frame, text="Shipping Cost").grid(row=0, column=1, sticky="w", padx=(10, 0), pady=(0, 4))
        self.shipping_cost_entry = ctk.CTkEntry(qty_cost_frame, height=35)
        self.shipping_cost_entry.grid(row=1, column=1, sticky="ew", padx=(10, 0))

        dropdown_frame = ctk.CTkFrame(self, fg_color="transparent")
        dropdown_frame.grid(row=7, column=0, columnspan=2, sticky="ew", padx=20, pady=10)
        dropdown_frame.columnconfigure((0, 1, 2), weight=1)

        ctk.CTkLabel(dropdown_frame, text="Transportation Method").grid(row=0, column=0, sticky="w", padx=(0, 10), pady=(0, 4))
        self.method_var = ctk.StringVar(value="air")
        self.method = ctk.CTkOptionMenu(
            dropdown_frame,
            values=["air", "land", "sea"],
            variable=self.method_var,
            fg_color=theme.THEME_ACCENT,
            text_color=theme.THEME_ACCENT_FG,
            height=28
        )
        self.method.grid(row=1, column=0, sticky="ew", padx=(0, 10))

        ctk.CTkLabel(dropdown_frame, text="Delivery Type").grid(row=0, column=1, sticky="w", padx=10, pady=(0, 4))
        self.delivery_type_var = ctk.StringVar(value="resupply")
        self.delivery_type = ctk.CTkOptionMenu(
            dropdown_frame,
            values=["resupply", "regular order"],
            variable=self.delivery_type_var,
            fg_color=theme.THEME_ACCENT,
            text_color=theme.THEME_ACCENT_FG,
            height=28
        )
        self.delivery_type.grid(row=1, column=1, sticky="ew", padx=10)

        ctk.CTkLabel(dropdown_frame, text="Delivery Status").grid(row=0, column=2, sticky="w", padx=(10, 0), pady=(0, 4))
        self.delivery_status_var = ctk.StringVar(value="preparing")
        self.delivery_status = ctk.CTkOptionMenu(
            dropdown_frame,
            values=["preparing", "packaged", "en route", "partial", "completed"],
            variable=self.delivery_status_var,
            fg_color=theme.THEME_ACCENT,
            text_color=theme.THEME_ACCENT_FG,
            height=28
        )
        self.delivery_status.grid(row=1, column=2, sticky="ew", padx=(10, 0))

        date_frame = ctk.CTkFrame(self, fg_color="transparent")
        date_frame.grid(row=8, column=0, columnspan=2, sticky="ew", padx=20, pady=10)
        date_frame.columnconfigure((0, 1, 2), weight=1)

        ctk.CTkLabel(date_frame, text="Dispatch Date").grid(row=0, column=0, sticky="w", padx=(0, 10), pady=(0, 4))
        self.dispatch_date = DateEntry(date_frame, date_pattern="yyyy-mm-dd")
        self.dispatch_date.grid(row=1, column=0, sticky="ew", padx=(0, 10))
        self.dispatch_date.bind("<Unmap>", lambda _e: self.dispatch_date.drop_down() if self.dispatch_date._top_cal.winfo_ismapped() else None)

        ctk.CTkLabel(date_frame, text="Expected Delivery Date").grid(row=0, column=1, sticky="w", padx=10, pady=(0, 4))
        self.expected_date = DateEntry(date_frame, date_pattern="yyyy-mm-dd")
        self.expected_date.grid(row=1, column=1, sticky="ew", padx=10)
        self.expected_date.bind("<Unmap>", lambda _e: self.expected_date.drop_down() if self.expected_date._top_cal.winfo_ismapped() else None)

        ctk.CTkLabel(date_frame, text="Actual Delivery Date").grid(row=0, column=2, sticky="w", padx=(10, 0), pady=(0, 4))
        self.actual_date = DateEntry(date_frame, date_pattern="yyyy-mm-dd")
        self.actual_date.grid(row=1, column=2, sticky="ew", padx=(10, 0))
        self.actual_date.bind("<Unmap>", lambda _e: self.actual_date.drop_down() if self.actual_date._top_cal.winfo_ismapped() else None)

        self.entries.update({
            "shipping code": self.shipping_code,
            "company": self.company,
            "source country": self.srcCountry,
            "source city": self.srcCity,
            "destination country": self.destCountry,
            "destination city": self.destCity,
            "quantity transported": self.transported_quantity,
            "shipping cost": self.shipping_cost_entry,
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

        self.status = ctk.CTkLabel(self, text="")
        self.status.grid(row=10, column=0, columnspan=2, pady=10)

    def add_record(self):
        if any(not entry.get().strip() for entry in self.entries.values()):
            self.status.configure(
                text="Please complete all required fields.",
                text_color="#e77474"
            )
            return

        if self.db is None:
            self.status.configure(
                text="Database connection is not configured.",
                text_color="#e77474"
            )
            return

        shipping_code = self.shipping_code.get().strip()
        transportation_method = self.method_var.get().strip()
        delivery_company = self.company.get().strip()
        origin_country = self.srcCountry.get().strip()
        origin_city = self.srcCity.get().strip()
        destination_country = self.destCountry.get().strip()
        destination_city = self.destCity.get().strip()
        dispatch_date = self.dispatch_date.get_date().strftime("%Y-%m-%d")
        expected_delivery_date = self.expected_date.get_date().strftime("%Y-%m-%d")
        actual_delivery_date = self.actual_date.get_date().strftime("%Y-%m-%d")
        delivery_status = self.delivery_status_var.get().strip()
        delivery_type = self.delivery_type_var.get().strip()
        transaction_code = self.transaction_code.get().strip() or None

        try:
            transported_quantity = int(self.transported_quantity.get().strip())
            shipping_cost = float(self.shipping_cost_entry.get().strip())
        except ValueError:
            self.status.configure(
                text="Transported quantity must be an integer and shipping cost must be a number.",
                text_color="#e77474"
            )
            return

        if transported_quantity < 0 or shipping_cost < 0:
            self.status.configure(
                text="Transported quantity and shipping cost cannot be negative.",
                text_color="#e77474"
            )
            return

        if add_transpo_record(
            self.db,
            shipping_code,
            transportation_method,
            delivery_company,
            transported_quantity,
            origin_country,
            origin_city,
            destination_country,
            destination_city,
            dispatch_date,
            expected_delivery_date,
            actual_delivery_date,
            delivery_status,
            shipping_cost,
            delivery_type,
            transaction_code,
        ):
            self.status.configure(
                text=f"Shipment '{shipping_code}' added successfully.",
                text_color="#66a369"
            )
        else:
            self.status.configure(
                text="Failed to add logistics record.",
                text_color="#e77474"
            )

    def clear(self):
        for entry in self.entries.values():
            entry.delete(0, "end")
        self.transaction_code.delete(0, "end")
        self.method_var.set("air")
        self.delivery_type_var.set("resupply")
        self.delivery_status_var.set("preparing")
        self.status.configure(text="")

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

        self.status = ctk.CTkLabel(self, text="")
        self.status.grid(row=3, column=0, columnspan=2, pady=10)

    def on_confirmation(self):
        record_id = self.id.get().strip()
        if not record_id:
            self.status.configure(
                text="Please enter a Shipping ID.",
                text_color="#e77474"
            )
            return
        confirmation(self, record_id, on_confirm=self.delete_record)

    def delete_record(self, record_id):
        self.status.configure(
            text="Delete operation is not yet implemented in backend.",
            text_color="#e77474"
        )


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

        ctk.CTkLabel(self, text="Shipping ID").grid(row=1, column=0, sticky="w", padx=20, pady=10)
        self.shipping_id = ctk.CTkEntry(self, height=35)
        self.shipping_id.grid(row=1, column=1, sticky="ew", padx=20, pady=10)

        ctk.CTkLabel(self, text="Delivery status").grid(row=2, column=0, sticky="w", padx=20, pady=10)
        self.delivery_status_var = ctk.StringVar(value="preparing")
        self.delivery_status = ctk.CTkOptionMenu(
            self,
            values=["preparing", "packaged", "en route", "partial", "completed"],
            variable=self.delivery_status_var,
            fg_color=theme.THEME_ACCENT,
            text_color=theme.THEME_ACCENT_FG,
            height=28
        )
        self.delivery_status.grid(row=2, column=1, sticky="ew", padx=20, pady=10)

        ctk.CTkLabel(self, text="Transported Quantity").grid(row=3, column=0, sticky="w", padx=20, pady=10)
        self.transported_quantity = tk.Spinbox(
            self,
            width=50,
            from_=0, to=999999,
            bg=theme.THEME_ACCENT_FG,
            font=ctk.CTkFont(family="Helvetica", size=theme.THEME_FONT_SIZE, weight="bold")
        )
        self.transported_quantity.grid(row=3, column=1, padx=4, pady=4)

        ctk.CTkLabel(self, text="Actual Delivery Date").grid(row=4, column=0, sticky="w", padx=20, pady=10)
        self.actual_date = DateEntry(self, date_pattern="yyyy-mm-dd")
        self.actual_date.grid(row=4, column=1, sticky="w", padx=4, pady=4)
        self.actual_date.bind("<Unmap>", lambda _e: self.actual_date.drop_down() if self.actual_date._top_cal.winfo_ismapped() else None)

        self.entries.update({
            "shipping code": self.shipping_id,
            "transported quantity": self.transported_quantity
        })
        
        # autofill
        self.shipping_id.bind("<Return>", self.auto_fill)
        self.shipping_id.bind("<FocusOut>", self.auto_fill)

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
        
    def auto_fill(self, event=None):
        record, status = get_transportation(self.db, self.shipping_id.get().strip())
        if not record:
            self.status.configure(text="Record not found")
            return
        else:
            _, _, _, quantity, _, _, _,_,_,_, date, delstatus,_,_,_ = record
            
        self.transported_quantity.delete(0, "end")
        self.transported_quantity.insert(0, str(quantity))
        
        if date:
            self.actual_date.set_date(date)
        else:
            self.actual_date.delete(0, "end")
        
        self.delivery_status_var.set(str(delstatus))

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

        shipping_code = self.shipping_id.get().strip()
        delivery_status = self.delivery_status_var.get().strip()
        actual_delivery_date = self.actual_date.get_date().strftime("%Y-%m-%d")

        try:
            transported_quantity = int(self.transported_quantity.get().strip())
        except ValueError:
            self.status.configure(
                text="Transported quantity must be an integer.",
                text_color="#e77474"
            )
            return

        if transported_quantity < 0:
            self.status.configure(
                text="Transported quantity cannot be negative.",
                text_color="#e77474"
            )
            return

        if update_transpo(self.db, shipping_code, actual_delivery_date, transported_quantity, delivery_status):
            self.status.configure(
                text=f"Shipment '{shipping_code}' updated successfully.",
                text_color="#66a369"
            )
        else:
            self.status.configure(
                text=f"Failed to update shipment '{shipping_code}' (check if ID exists).",
                text_color="#e77474"
            )

    def clear(self):
        for entry in self.entries.values():
            entry.delete(0, "end")
        self.delivery_status_var.set("preparing")
        self.status.configure(text="")