import customtkinter as ctk
import tkinter as tk

from backend.sales_record import get_all_transactions
from frontend import THEMES as themes
from tkcalendar import DateEntry
from frontend.frames.record_table import RecordTable
from frontend.frames.record_forms.logistics_record_form import RecordForm, DeleteRecord, UpdateForm
from backend.transportation import (filtered_by_method, filtered_by_origin, filtered_by_delayed,
                                    filtered_by_completed, filtered_by_destination, filtered_by_in_transit,
                                    filtered_by_delivery_type, filtered_by_dispatch_month, get_all_transportations, get_transportation)

THEME_BG = themes.THEME_BG
THEME_FG = themes.THEME_FG
THEME_ACCENT = themes.THEME_ACCENT
THEME_ACCENT_FG = themes.THEME_ACCENT_FG
THEME_FIELD_BG = themes.THEME_FIELD_BG
THEME_FONT_FAMILY = themes.THEME_FONT_FAMILY
THEME_FONT_SIZE = themes.THEME_FONT_SIZE

# main frame
class logistics_record_frame(ctk.CTkFrame):
    def __init__(self, master, db=None, **kwargs):
        super().__init__(master, fg_color=THEME_BG, **kwargs)
        self.db = db
        
        # view filter tab
        tab_view_filter = master.tab("View/Filter")
        tab_view_filter.columnconfigure(0, weight=1)
        tab_view_filter.rowconfigure(0, weight=1)
        filter_tab(tab_view_filter, db=self.db, fg_color=THEME_BG).grid(row=0, column=0, sticky="nsew")
        
        # add tab
        tab_add = master.tab("Add")
        tab_add.columnconfigure(0, weight=1)
        tab_add.rowconfigure(0, weight=1)
        add_tab(tab_add, self.db, fg_color=THEME_BG).grid(row=0, column=0, sticky="nsew")
        
        # update tab
        tab_update = master.tab("Update")
        tab_update.columnconfigure(0, weight=1)
        tab_update.rowconfigure(0, weight=1)
        update_tab(tab_update, self.db, fg_color=THEME_BG).grid(row=0, column=0, sticky="nsew")
        
        # delete tab
        tab_delete = master.tab("Delete")
        tab_delete.columnconfigure(0, weight=1)
        tab_delete.rowconfigure(0, weight=1)
        delete_tab(tab_delete, self.db, fg_color=THEME_BG).grid(row=0, column=0, sticky="nsew")
        
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=0)
        
# view filter tab     
class filter_tab(ctk.CTkFrame):
    def __init__(self, master, db=None, **kwargs):
        super().__init__(master, **kwargs)
        self.db = db

        self.options_var = ctk.StringVar()
        self.options_var.set("Transportation Type")

        self.fields = ctk.CTkFrame(self, border_width=0, fg_color=THEME_BG, width=350, height=60)
        self.fields.grid(row=0, column=0, sticky="nsew", padx=4, pady=4)

        self.options = ctk.CTkOptionMenu(
            self.fields,
            values=["Transportation Type", "Shipment Type", "Source Country", "Destination Country", "Delivery Status",
                    "Period", "Shipping Code", "View All"],
            variable=self.options_var, command=self.on_change,
            fg_color=THEME_ACCENT, text_color=THEME_ACCENT_FG, width=100, height=30
        )

        self.options.grid(row=1, column=0, columnspan=2, sticky="ew", padx=4, pady=4)

        self.input_frame = ctk.CTkFrame(self.fields, fg_color=THEME_FG, width=210, height=60)
        self.input_frame.grid(row=0, column=2, rowspan=3, sticky="nsew", padx=4, pady=4)

        ctk.CTkLabel(
            self.fields, text="Filter by:",
            text_color="#FFFFFF",
            font=ctk.CTkFont(family="Helvetica", size=THEME_FONT_SIZE, weight="bold"),
            width=90, height=26
        ).grid(row=0, column=0, sticky="", padx=4, pady=4)
        
        # table
        self.table = RecordTable(self, "Logistics Record")
        self.table.grid(row=2, column=0, sticky="nsew", padx=4, pady=4)

        # creates subframes. Will be shown depending on choice
        self.filter_frames = {
            "Transportation Type": self.transportation_frame(),
            "Shipment Type": self.shipment_frame(),
            "Source Country": self.srcCountry_frame(),
            "Destination Country": self.destCountry_frame(),
            "Delivery Status": self.delivery_frame(),
            "Period": self.period_frame(),
            "Shipping Code": self.shipping_frame(),
            "View All": self.viewAll_frame()
        }

        # Shows the default subframe
        for frame in self.filter_frames.values():
            frame.grid(row=0, column=0, sticky="nsew", padx=6, pady=6)
            frame.grid_remove()
        self.on_change(self.options_var.get())

        self.columnconfigure(0, minsize=358, weight=1)
        self.rowconfigure(0, minsize=68, weight=0)
        self.rowconfigure(1, weight=0)
        self.rowconfigure(2, weight=1)

        self.fields.columnconfigure(0, minsize=98, weight=0)
        self.fields.columnconfigure(1, weight=0)
        self.fields.columnconfigure(2, weight=1)
        self.fields.rowconfigure(0, minsize=34, weight=0)
        self.fields.rowconfigure(1, weight=1)

    # Changes subframe when option is changed
    def on_change(self, selected_frame):
        for frame in self.filter_frames.values():
            frame.grid_remove()
        self.filter_frames[selected_frame].grid()
        
        self.table.clear_table()
        
        if selected_frame == "View All" or selected_frame == "Shipping Code":
            self.table.update_columns(
                ["Shipping ID", 
                "Delivery Company",
                "Delivery Method",
                "Transported Quantity",
                "Destination Country",
                "Destination City",
                "Origin Country",
                "Origin City",
                "Dispatch Date",
                "Expected Delivery Date",
                "Actual Delivery Date",
                "Dellivery Status",
                "Shipping Cost",
                "Delivery Type",
                "Transaction ID"
                ]
            )
        elif selected_frame == "Transportation Type":
            self.table.update_columns(
                ["Shipping ID", 
                 "Delivery Company",
                 "Transportation Method" 
                ]
            )
        elif selected_frame == "Destination Country":
            self.table.update_columns(
                ["Shipping ID", 
                 "Delivery Company",
                 "Destination Country" 
                ]
            )
        elif selected_frame == "Source Country":
            self.table.update_columns(
                ["Shipping ID", 
                 "Delivery Company",
                 "Origin Country" 
                ]
            )
        elif selected_frame == "Period":
            self.table.update_columns(
                ["Shipping ID", 
                 "Delivery Company",
                 "Destination Country",
                 "Dispatch Date" 
                ]
            )
        elif selected_frame == "Shipment Type":
            self.table.update_columns(
                ["Shipping ID", 
                 "Delivery Company",
                 "Destination Country",
                 "Delivery Type" 
                ]
            )
        elif selected_frame == "Delivery Status":
            self.table.update_columns(
                ["Shipping ID", 
                 "Delivery Company",
                 "Origin Country",
                 "Destination Country",
                 "Delivery Type" 
                ]
            )
            

    # creates a frame to display all values
    def viewAll_frame(self):
        frame = ctk.CTkFrame(self.input_frame, fg_color="transparent")

        ctk.CTkLabel(
            frame, text="Display all records: ",
            font=ctk.CTkFont(family="Helvetica", size=THEME_FONT_SIZE, weight="bold"),
            text_color="#FFFFFF"
        ).grid(row=1, column=1, padx=6, pady=6, sticky="w")

        self.execute_command = ctk.CTkButton(
            frame, text="Execute",
            command=self.on_execute_viewAll_command,
            fg_color="#79a267",
            font=ctk.CTkFont(family="Helvetica", size=13, weight="bold"),
            text_color=THEME_ACCENT_FG, width=80, height=30
        )
        self.execute_command.grid(row=1, column=2, sticky="ew", padx=4, pady=4)

        frame.rowconfigure(0, minsize=18, weight=1)
        frame.rowconfigure(1, weight=0)
        frame.columnconfigure(0, minsize=80, weight=1)
        frame.columnconfigure(1, weight=0)
        frame.columnconfigure(2, weight=0)
        frame.columnconfigure(3, weight=1)
        return frame
    
    def on_execute_viewAll_command(self):
        if self.db is None:
            return
        records, status = get_all_transportations(self.db)
        self.table.propagate_values(records)
    
    # creates a frame to display for a shipment
    def shipping_frame(self):
        frame = ctk.CTkFrame(self.input_frame, fg_color="transparent")

        ctk.CTkLabel(
            frame, text="Enter Shipping ID ",
            font=ctk.CTkFont(family="Helvetica", size=THEME_FONT_SIZE, weight="bold"),
            text_color="#FFFFFF"
        ).grid(row=1, column=1, padx=6, pady=6, sticky="w")
        
        self.shipping_code = ctk.CTkEntry(frame, placeholder_text="Enter shipping ID", fg_color=THEME_FG,
                                              text_color=THEME_FIELD_BG,
                                              font=ctk.CTkFont(family=THEME_FONT_FAMILY, size=12), width=200, height=30)
        self.shipping_code.grid(row=1, column=2, sticky="w", padx=4, pady=4)

        self.execute_command = ctk.CTkButton(
            frame, text="Execute",
            command=self.on_execute_shipping_command,
            fg_color="#79a267",
            font=ctk.CTkFont(family="Helvetica", size=13, weight="bold"),
            text_color=THEME_ACCENT_FG, width=80, height=30
        )
        self.execute_command.grid(row=1, column=3, sticky="ew", padx=4, pady=4)

        frame.rowconfigure(0, minsize=18, weight=1)
        frame.rowconfigure(1, weight=0)
        frame.columnconfigure(0, minsize=80, weight=1)
        frame.columnconfigure(1, weight=0)
        frame.columnconfigure(2, weight=0)
        frame.columnconfigure(3, weight=1)
        return frame

    def on_execute_shipping_command(self):
        if self.db is None:
            return
        shipping_code = self.shipping_code.get().strip()
        records, status = get_transportation(self.db, shipping_code)
        self.table.propagate_values(records)

    # creates a transportation frame
    def transportation_frame(self):
        frame = ctk.CTkFrame(self.input_frame, fg_color="transparent")

        self.transportation_option_var = ctk.StringVar()
        self.transportation_option_var.set("air")

        ctk.CTkLabel(
            frame, text="Transportation Type:",
            font=ctk.CTkFont(family="Helvetica", size=THEME_FONT_SIZE, weight="bold"),
            text_color="#FFFFFF"
        ).grid(row=1, column=1, padx=6, pady=6, sticky="w")

        self.transportation_option = ctk.CTkOptionMenu(
            frame,
            values=["air", "sea", "land"], variable=self.transportation_option_var,
            fg_color=THEME_ACCENT, text_color=THEME_ACCENT_FG, height=28
        )
        self.transportation_option.grid(row=1, column=2, sticky="ew", padx=4, pady=4)

        self.execute_command = ctk.CTkButton(
            frame, text="Execute",
            command=self.on_execute_transportation_command,
            fg_color="#79a267",
            font=ctk.CTkFont(family="Helvetica", size=13, weight="bold"),
            text_color=THEME_ACCENT_FG, width=80, height=30
        )
        self.execute_command.grid(row=1, column=3, sticky="ew", padx=4, pady=4)

        frame.rowconfigure(0, minsize=18, weight=1)
        frame.rowconfigure(1, weight=0)
        frame.columnconfigure(0, minsize=80, weight=1)
        frame.columnconfigure(1, weight=0)
        frame.columnconfigure(2, weight=0)
        frame.columnconfigure(3, weight=0)
        frame.columnconfigure(4, weight=1)
        return frame

    def on_execute_transportation_command(self):
        if self.db is None:
            return
        t_type = self.transportation_option_var.get().strip()
        records, status = filtered_by_method(self.db, t_type)
        self.table.propagate_values(records)

    # creates a shipment frame
    def shipment_frame(self):
        frame = ctk.CTkFrame(self.input_frame, fg_color="transparent")

        self.shipment_option_var = ctk.StringVar()
        self.shipment_option_var.set("resupply")

        ctk.CTkLabel(
            frame, text="Shipment Type:",
            font=ctk.CTkFont(family="Helvetica", size=THEME_FONT_SIZE, weight="bold"),
            text_color="#FFFFFF"
        ).grid(row=1, column=1, padx=6, pady=6, sticky="w")

        self.shipment_option = ctk.CTkOptionMenu(
            frame,
            values=["resupply", "order"], variable=self.shipment_option_var,
            fg_color=THEME_ACCENT, text_color=THEME_ACCENT_FG, height=28
        )
        self.shipment_option.grid(row=1, column=2, sticky="ew", padx=4, pady=4)

        self.execute_command = ctk.CTkButton(
            frame, text="Execute",
            command=self.on_execute_shipment_command,
            fg_color="#79a267",
            font=ctk.CTkFont(family="Helvetica", size=13, weight="bold"),
            text_color=THEME_ACCENT_FG, width=80, height=30
        )
        self.execute_command.grid(row=1, column=3, sticky="ew", padx=4, pady=4)

        frame.rowconfigure(0, minsize=18, weight=1)
        frame.rowconfigure(1, weight=0)
        frame.columnconfigure(0, minsize=80, weight=1)
        frame.columnconfigure(1, weight=0)
        frame.columnconfigure(2, weight=0)
        frame.columnconfigure(3, weight=0)
        frame.columnconfigure(4, weight=1)
        return frame

    def on_execute_shipment_command(self):
        if self.db is None:
            return
        s_type = self.shipment_option_var.get().strip()
        records, status = filtered_by_delivery_type(self.db, s_type)
        self.table.propagate_values(records)

    # creates the source country fields frame
    def srcCountry_frame(self):
        frame = ctk.CTkFrame(self.input_frame, fg_color="transparent")

        ctk.CTkLabel(
            frame, text="Source Country:",
            text_color="#FFFFFF",
            font=ctk.CTkFont(family="Helvetica", size=THEME_FONT_SIZE, weight="bold"),
            width=90, height=26
        ).grid(row=1, column=1, sticky="", padx=4, pady=4)

        self.src_country_entry = ctk.CTkEntry(frame, placeholder_text="Enter source country", fg_color=THEME_FG,
                                              text_color=THEME_FIELD_BG,
                                              font=ctk.CTkFont(family=THEME_FONT_FAMILY, size=12), width=200, height=30)
        self.src_country_entry.grid(row=1, column=2, sticky="w", padx=4, pady=4)

        self.execute_command = ctk.CTkButton(
            frame, text="Execute",
            command=self.on_execute_srcCountry_command,
            fg_color="#79a267",
            font=ctk.CTkFont(family="Helvetica", size=13, weight="bold"),
            text_color=THEME_ACCENT_FG, width=80, height=30
        )
        self.execute_command.grid(row=1, column=3, sticky="ew", padx=4, pady=4)

        frame.rowconfigure(0, minsize=18, weight=1)
        frame.rowconfigure(1, weight=0)
        frame.columnconfigure(0, minsize=80, weight=1)
        frame.columnconfigure(1, weight=0)
        frame.columnconfigure(2, weight=0)
        frame.columnconfigure(3, weight=0)
        frame.columnconfigure(4, weight=1)
        return frame

    def on_execute_srcCountry_command(self):
        if self.db is None:
            return
        country = self.src_country_entry.get().strip()
        if not country:
            return
        records, status = filtered_by_origin(self.db, country)
        self.table.propagate_values(records)

    # creates the destination country fields frame
    def destCountry_frame(self):
        frame = ctk.CTkFrame(self.input_frame, fg_color="transparent")

        ctk.CTkLabel(
            frame, text="Destination Country:",
            text_color="#FFFFFF",
            font=ctk.CTkFont(family="Helvetica", size=THEME_FONT_SIZE, weight="bold"),
            width=90, height=26
        ).grid(row=1, column=1, sticky="", padx=4, pady=4)

        self.dest_country_entry = ctk.CTkEntry(frame, placeholder_text="Enter destination country", fg_color=THEME_FG,
                                               text_color=THEME_FIELD_BG,
                                               font=ctk.CTkFont(family=THEME_FONT_FAMILY, size=12), width=200,
                                               height=30)
        self.dest_country_entry.grid(row=1, column=2, sticky="w", padx=4, pady=4)

        self.execute_command = ctk.CTkButton(
            frame, text="Execute",
            command=self.on_execute_destCountry_command,
            fg_color="#79a267",
            font=ctk.CTkFont(family="Helvetica", size=13, weight="bold"),
            text_color=THEME_ACCENT_FG, width=80, height=30
        )
        self.execute_command.grid(row=1, column=3, sticky="ew", padx=4, pady=4)

        frame.rowconfigure(0, minsize=18, weight=1)
        frame.rowconfigure(1, weight=0)
        frame.columnconfigure(0, minsize=80, weight=1)
        frame.columnconfigure(1, weight=0)
        frame.columnconfigure(2, weight=0)
        frame.columnconfigure(3, weight=0)
        frame.columnconfigure(4, weight=1)
        return frame

    def on_execute_destCountry_command(self):
        if self.db is None:
            return
        country = self.dest_country_entry.get().strip()
        if not country:
            return
        records, status = filtered_by_destination(self.db, country)
        self.table.propagate_values(records)

    # creates a delivery frame
    def delivery_frame(self):
        frame = ctk.CTkFrame(self.input_frame, fg_color="transparent")

        self.delivery_option_var = ctk.StringVar()
        self.delivery_option_var.set("completed")

        ctk.CTkLabel(
            frame, text="Delivery Status:",
            font=ctk.CTkFont(family="Helvetica", size=THEME_FONT_SIZE, weight="bold"),
            text_color="#FFFFFF"
        ).grid(row=1, column=1, padx=6, pady=6, sticky="w")

        self.delivery_option = ctk.CTkOptionMenu(
            frame,
            values=["completed", "en route", "delayed"], variable=self.delivery_option_var,
            fg_color=THEME_ACCENT, text_color=THEME_ACCENT_FG, height=28
        )
        self.delivery_option.grid(row=1, column=2, sticky="ew", padx=4, pady=4)

        self.execute_command = ctk.CTkButton(
            frame, text="Execute",
            command=self.on_execute_delivery_command,
            fg_color="#79a267",
            font=ctk.CTkFont(family="Helvetica", size=13, weight="bold"),
            text_color=THEME_ACCENT_FG, width=80, height=30
        )
        self.execute_command.grid(row=1, column=3, sticky="ew", padx=4, pady=4)

        frame.rowconfigure(0, minsize=18, weight=1)
        frame.rowconfigure(1, weight=0)
        frame.columnconfigure(0, minsize=80, weight=1)
        frame.columnconfigure(1, weight=0)
        frame.columnconfigure(2, weight=0)
        frame.columnconfigure(3, weight=0)
        frame.columnconfigure(4, weight=1)
        return frame

    def on_execute_delivery_command(self):
        if self.db is None:
            return
        status_val = self.delivery_option_var.get().strip()
        if status_val == "completed":
            records, status = filtered_by_completed(self.db)
        elif status_val == "en route":
            records, status = filtered_by_in_transit(self.db)
        elif status_val == "delayed":
            records, status = filtered_by_delayed(self.db)
        else:
            records, status = [], 0

        self.table.propagate_values(records)

    # creates the period fields frame
    def period_frame(self):
        frame = ctk.CTkFrame(self.input_frame, fg_color="transparent")

        ctk.CTkLabel(
            frame, text="Dispatch Month/Year:",
            text_color="#FFFFFF",
            font=ctk.CTkFont(family="Helvetica", size=THEME_FONT_SIZE, weight="bold"),
            width=90, height=26
        ).grid(row=1, column=1, sticky="", padx=4, pady=4)

        self.date_entry = DateEntry(frame, date_pattern="yyyy-mm-dd")
        self.date_entry.grid(row=1, column=2, sticky="w", padx=4, pady=4)

        self.execute_command = ctk.CTkButton(
            frame, text="Execute",
            command=self.on_execute_period_command,
            fg_color="#79a267",
            font=ctk.CTkFont(family="Helvetica", size=13, weight="bold"),
            text_color=THEME_ACCENT_FG, width=80, height=30
        )
        self.execute_command.grid(row=1, column=3, sticky="ew", padx=4, pady=4)
        self.date_entry.bind("<Unmap>", lambda
            _e: self.date_entry.drop_down() if self.date_entry._top_cal.winfo_ismapped() else None)

        frame.rowconfigure(0, minsize=18, weight=1)
        frame.rowconfigure(1, weight=0)
        frame.columnconfigure(0, minsize=80, weight=1)
        frame.columnconfigure(1, weight=0)
        frame.columnconfigure(2, weight=0)
        frame.columnconfigure(3, weight=0)
        frame.columnconfigure(4, weight=1)

        return frame

    def on_execute_period_command(self):
        if self.db is None:
            return
        selected_date = self.date_entry.get_date()
        records, status = filtered_by_dispatch_month(self.db, selected_date.month, selected_date.year)
        self.table.propagate_values(records)

# add record tab
class add_tab(ctk.CTkFrame):
    def __init__(self, master, db = None, **kwargs):
        super().__init__(master, **kwargs)
        self.db = db
        self.add_form = RecordForm(self, db = self.db,
            form_title="Add Record"
        )
        self.add_form.pack(
            fill="both", expand=True,
            padx=10, pady=10
        )
                 
# delete record tab
class delete_tab(ctk.CTkFrame):
    def __init__(self, master, db =None, **kwargs):
        super().__init__(master, **kwargs)
        self.db = db
        DeleteRecord(self, self.db).pack(
            fill="both", expand=True,
            padx=10, pady=10
        )
        
# update record tab
class update_tab(ctk.CTkFrame):
    def __init__(self, master, db =None, **kwargs):
        super().__init__(master, **kwargs)
        self.db = db
        UpdateForm(self, self.db).pack(
            fill="both", expand=True,
            padx=10, pady=10
        )

