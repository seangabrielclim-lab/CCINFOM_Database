import customtkinter as ctk
import tkinter as tk
from tkcalendar import DateEntry
from frontend import THEMES as theme
from backend.customers import add_customer, del_customer, update_customer, get_customer

class RecordForm(ctk.CTkFrame):
    def __init__(self, master, db, form_title="Sample Record Form", **kwargs):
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

        ctk.CTkLabel(self, text="Customer Name").grid(row=1, column=0, sticky="w", padx=20, pady=10)
        self.customer_name = ctk.CTkEntry(self, height=35)
        self.customer_name.grid(row=1, column=1, sticky="ew", padx=20, pady=10)

        ctk.CTkLabel(self, text="Contact Information").grid(row=2, column=0, sticky="w", padx=20, pady=10)
        self.customer_contact = ctk.CTkEntry(self, height=35)
        self.customer_contact.grid(row=2, column=1, sticky="ew", padx=20, pady=10)

        ctk.CTkLabel(self, text="Address").grid(row=3, column=0, sticky="w", padx=20, pady=10)
        self.customer_address = ctk.CTkEntry(self, height=35)
        self.customer_address.grid(row=3, column=1, sticky="ew", padx=20, pady=10)

        ctk.CTkLabel(self, text="Customer Type").grid(row=4, column=0, sticky="w", padx=20, pady=10)
        self.customer_type_var = ctk.StringVar(value="legal")
        self.customer_type = ctk.CTkOptionMenu(
            self,
            values=["legal", "illegal"],
            variable=self.customer_type_var,
            fg_color=theme.THEME_ACCENT,
            text_color=theme.THEME_ACCENT_FG,
            height=28
        )
        self.customer_type.grid(row=4, column=1, sticky="ew", padx=20, pady=10)
        
        ctk.CTkLabel(self, text="Age").grid(row=5, column=0, sticky="w", padx=20, pady=10)
        self.age_entry = tk.Spinbox(
            self,
            width=50,
            from_=0, to=999999,
            bg=theme.THEME_ACCENT_FG,
            font=ctk.CTkFont(family="Helvetica", size=theme.THEME_FONT_SIZE, weight="bold")
        )
        self.age_entry.grid(row=5, column=1, padx=4, pady=4)

        ctk.CTkLabel(self, text="Registration Date").grid(row=6, column=0, sticky="w", padx=20, pady=10)
        self.date_entry = DateEntry(self, date_pattern="yyyy-mm-dd")
        self.date_entry.grid(row=6, column=1, sticky="w", padx=4, pady=4)
        self.date_entry.bind("<Unmap>", lambda
            _e: self.date_entry.drop_down() if self.date_entry._top_cal.winfo_ismapped() else None)

        self.entries.update({
            "name": self.customer_name,
            "contact": self.customer_contact,
            "address": self.customer_address,
        })

        self.button_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.button_frame.grid(row=7, column=0, columnspan=2, pady=20)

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
        self.status.grid(row=8, column=0, columnspan=2, pady=10)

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
        customer_name = self.customer_name.get().strip()
        contact_info = self.customer_contact.get().strip()
        address = self.customer_address.get().strip()
        type = self.customer_type.get().strip()
        try:
            age = int(self.age_entry.get())
        except ValueError:
            self.status.configure(
                text="Age must be an integer.",
                text_color="#e77474"
            )
            return
        

        if add_customer(self.db, customer_name, contact_info, address, type, age):
            self.status.configure(
                text=f"Customer '{customer_name}' added successfully.",
                text_color="#66a369"
            )
        else:
            self.status.configure(
                text="Failed to add customer record.",
                text_color="#e77474"
            )

    def clear(self):
        for entry in self.entries.values():
            entry.delete(0, "end")
        self.customer_type_var.set("legal")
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
            text="Enter Customer ID"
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
                text="Please enter a Customer ID.",
                text_color="#e77474"
            )
            return
        confirmation(self, record_id, on_confirm=self.delete_record)

    def delete_record(self, record_id):
        if self.db is None:
            self.status.configure(
                text="Database connection is not configured.",
                text_color="#e77474"
            )
            return

        if del_customer(self.db, record_id):
            self.id.delete(0, "end")
            self.status.configure(
                text=f"Customer '{record_id}' deleted successfully.",
                text_color="#66a369"
            )
        else:
            self.status.configure(
                text=f"Failed to delete customer '{record_id}' (check if ID exists).",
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
        title.grid(
            row=0, column=0, columnspan=2,
            sticky="w", padx=20, pady=20
        )

        ctk.CTkLabel(self, text="Customer ID").grid(row=1, column=0, sticky="w", padx=20, pady=10)
        self.customer_id = ctk.CTkEntry(self, height=35)
        self.customer_id.grid(row=1, column=1, sticky="ew", padx=20, pady=10)

        ctk.CTkLabel(self, text="Customer Name").grid(row=2, column=0, sticky="w", padx=20, pady=10)
        self.customer_name = ctk.CTkEntry(self, height=35)
        self.customer_name.grid(row=2, column=1, sticky="ew", padx=20, pady=10)

        ctk.CTkLabel(self, text="Contact Information").grid(row=3, column=0, sticky="w", padx=20, pady=10)
        self.customer_contact = ctk.CTkEntry(self, height=35)
        self.customer_contact.grid(row=3, column=1, sticky="ew", padx=20, pady=10)

        ctk.CTkLabel(self, text="Address").grid(row=4, column=0, sticky="w", padx=20, pady=10)
        self.customer_address = ctk.CTkEntry(self, height=35)
        self.customer_address.grid(row=4, column=1, sticky="ew", padx=20, pady=10)

        ctk.CTkLabel(self, text="Customer Type").grid(row=5, column=0, sticky="w", padx=20, pady=10)
        self.customer_type_var = ctk.StringVar(value="legal")
        self.customer_type = ctk.CTkOptionMenu(
            self,
            values=["legal", "illegal"],
            variable=self.customer_type_var,
            fg_color=theme.THEME_ACCENT,
            text_color=theme.THEME_ACCENT_FG,
            height=28
        )
        self.customer_type.grid(row=5, column=1, sticky="ew", padx=20, pady=10)
        
        ctk.CTkLabel(self, text="Age").grid(row=6, column=0, sticky="w", padx=20, pady=10)
        self.age_entry = tk.Spinbox(
            self,
            width=50,
            from_=0, to=999999,
            bg=theme.THEME_ACCENT_FG,
            font=ctk.CTkFont(family="Helvetica", size=theme.THEME_FONT_SIZE, weight="bold")
        )
        self.age_entry.grid(row=6, column=1, padx=4, pady=4)
        
        # autofill
        self.customer_id.bind("<Return>", self.auto_fill)
        self.customer_id.bind("<FocusOut>", self.auto_fill)

        self.entries.update({
            "id": self.customer_id,
            "name": self.customer_name,
            "contact": self.customer_contact,
            "address": self.customer_address,
        })

        self.button_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.button_frame.grid(row=7, column=0, columnspan=2, pady=20)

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
        self.status.grid(row=8, column=0, columnspan=2, pady=10)
        
    def auto_fill(self, event=None):
        record, status = get_customer(self.db, self.customer_id.get().strip())
        if not record:
            self.status.configure(text="Record not found")
            return
        else:
            _, name, contact, type, _, country, age = record
            
        self.customer_name.delete(0, "end")
        self.customer_name.insert(0, str(name))
        
        self.customer_contact.delete(0, "end")
        self.customer_contact.insert(0, str(contact))
        
        self.customer_address.delete(0, "end")
        self.customer_address.insert(0, str(country))
        
        self.customer_type_var.set(str(type))
        
        self.age_entry.delete(0, "end")
        self.age_entry.insert(0, str(age))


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

        customer_id = self.customer_id.get().strip()
        customer_name = self.customer_name.get().strip()
        contact_info = self.customer_contact.get().strip()
        address = self.customer_address.get().strip()
        
        try:
            age = int(self.age_entry.get())
        except ValueError:
            self.status.configure(
                text="Age must be an integer.",
                text_color="#e77474"
            )
            return
        
        type = self.customer_type.get().strip()

        if update_customer(self.db, customer_id, customer_name, contact_info, address, age, type):
            self.status.configure(
                text=f"Customer '{customer_id}' updated successfully.",
                text_color="#66a369"
            )
        else:
            self.status.configure(
                text=f"Failed to update customer '{customer_id}' (check if ID exists).",
                text_color="#e77474"
            )
            
    

    def clear(self):
        for entry in self.entries.values():
            entry.delete(0, "end")
        self.customer_type_var.set("legal")
        self.status.configure(text="")