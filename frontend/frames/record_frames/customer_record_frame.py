import customtkinter as ctk
import tkinter as tk
from frontend import THEMES as themes
from tkcalendar import DateEntry
from frontend.frames.record_table import RecordTable
from frontend.frames.record_forms.customer_record_form import RecordForm, DeleteRecord, UpdateForm
from backend.customers import filtered_by_customer_type, filtered_by_month, filtered_by_country, get_all_customers, get_customer

THEME_BG = themes.THEME_BG
THEME_FG = themes.THEME_FG
THEME_ACCENT = themes.THEME_ACCENT
THEME_ACCENT_FG = themes.THEME_ACCENT_FG
THEME_FIELD_BG = themes.THEME_FIELD_BG
THEME_FONT_FAMILY = themes.THEME_FONT_FAMILY
THEME_FONT_SIZE = themes.THEME_FONT_SIZE

# main frame
class customer_record_frame(ctk.CTkFrame):
    def __init__(self, master, db=None, **kwargs):
        super().__init__(master, fg_color=THEME_BG, **kwargs)
        self.db = db
        
        # view filter tab
        tab_view_filter = master.tab("View/Filter")
        tab_view_filter.columnconfigure(0, weight=1)
        tab_view_filter.rowconfigure(0, weight=1)
        filter_tab(tab_view_filter, db= self.db, fg_color=THEME_BG).grid(row=0, column=0, sticky="nsew")
        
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
        self.options_var.set("Customer type")

        self.fields = ctk.CTkFrame(self, border_width=0, fg_color=THEME_BG, width=350, height=60)
        self.fields.grid(row=0, column=0, sticky="nsew", padx=4, pady=4)

        self.options = ctk.CTkOptionMenu(
            self.fields,
            values=["Customer type", "Country", "Customer Code", "Period", "View All"],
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
        self.table = RecordTable(self, "Sales Record")
        self.table.grid(row=2, column=0, sticky="nsew", padx=4, pady=4)

        # creates subframes. Will be shown depending on choice
        self.filter_frames = {
            "Customer type": self.category_frame(),
            "Country": self.country_frame(),
            "Customer Code": self.customer_frame(),
            "Period": self.period_frame(),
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
        
        if selected_frame == "Customer Code" or selected_frame == "View All":
            self.table.update_columns(
                ["Customer ID", 
                "Customer name",
                "Contact Number",
                "Customer Type",
                "Registration Date",
                "Country",
                "Age"
                ]
            )
        elif selected_frame == "Country":
            self.table.update_columns(
                ["Customer ID", 
                "Customer name",
                "Age",
                "Contact Number",
                "Country",
                ]
            )
        elif selected_frame == "Customer Type":
            self.table.update_columns(
                ["Custmer ID", 
                "Customer name",
                "Age",
                "Contact Number",
                "Customer Type",
                ]
            )         
        elif selected_frame == "Period":
            self.table.update_columns(
                ["Custmer ID", 
                "Customer name",
                "Age",
                "Contact Number",
                "Registration Date",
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
        records, status = get_all_customers(self.db)
        self.table.propagate_values(records)

    # creates a category frame
    def category_frame(self):
        frame = ctk.CTkFrame(self.input_frame, fg_color="transparent")

        self.category_option_var = ctk.StringVar()
        self.category_option_var.set("legal")

        ctk.CTkLabel(
            frame, text="Category:",
            font=ctk.CTkFont(family="Helvetica", size=THEME_FONT_SIZE, weight="bold"),
            text_color="#FFFFFF"
        ).grid(row=1, column=1, padx=6, pady=6, sticky="w")

        self.category_option = ctk.CTkOptionMenu(
            frame,
            values=["legal", "illegal"], variable=self.category_option_var,
            fg_color=THEME_ACCENT, text_color=THEME_ACCENT_FG, height=28
        )
        self.category_option.grid(row=1, column=2, sticky="ew", padx=4, pady=4)

        self.execute_command = ctk.CTkButton(
            frame, text="Execute",
            command=self.on_execute_category_command,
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

    def on_execute_category_command(self):
        if self.db is None:
            return
        cat = self.category_option_var.get().strip()
        records, status = filtered_by_customer_type(self.db, cat)
        self.table.propagate_values(records)

    # creates the country fields frame
    def country_frame(self):
        frame = ctk.CTkFrame(self.input_frame, fg_color="transparent")

        ctk.CTkLabel(
            frame, text="Country:",
            text_color="#FFFFFF",
            font=ctk.CTkFont(family="Helvetica", size=THEME_FONT_SIZE, weight="bold"),
            width=90, height=26
        ).grid(row=1, column=1, sticky="", padx=4, pady=4)

        self.country_entry = ctk.CTkEntry(frame, placeholder_text="Enter country", fg_color=THEME_FG,
                                          text_color=THEME_FIELD_BG,
                                          font=ctk.CTkFont(family=THEME_FONT_FAMILY, size=12), width=200, height=30)
        self.country_entry.grid(row=1, column=2, sticky="w", padx=4, pady=4)

        self.execute_command = ctk.CTkButton(
            frame, text="Execute",
            command=self.on_execute_country_command,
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

    def on_execute_country_command(self):
        if self.db is None:
            return
        country = self.country_entry.get().strip()
        if not country:
            return
        records, status = filtered_by_country(self.db, country)
        self.table.propagate_values(records)

    # creates the customer fields frame
    def customer_frame(self):
        frame = ctk.CTkFrame(self.input_frame, fg_color="transparent")

        ctk.CTkLabel(
            frame, text="Customer:",
            text_color="#FFFFFF",
            font=ctk.CTkFont(family="Helvetica", size=THEME_FONT_SIZE, weight="bold"),
            width=90, height=26
        ).grid(row=1, column=1, sticky="", padx=4, pady=4)

        self.customer_code_entry = ctk.CTkEntry(frame, placeholder_text="Enter a customer ID", fg_color=THEME_FG,
                                                text_color=THEME_FIELD_BG,
                                                font=ctk.CTkFont(family=THEME_FONT_FAMILY, size=12), width=200,
                                                height=30)
        self.customer_code_entry.grid(row=1, column=2, sticky="w", padx=4, pady=4)

        self.execute_command = ctk.CTkButton(
            frame, text="Execute",
            command=self.on_execute_customer_command,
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
    
    def on_execute_customer_command(self):
        if self.db is None:
            return
        customer = self.customer_code_entry.get().strip()
        if not customer:
            return
        records, status = get_customer(self.db, customer)
        self.table.propagate_values(records)

    # creates the period fields frame
    def period_frame(self):
        frame = ctk.CTkFrame(self.input_frame, fg_color="transparent")

        ctk.CTkLabel(
            frame, text="Select order period:",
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
        records, status = filtered_by_month(self.db, selected_date.month, selected_date.year)
        self.table.propagate_values(records)

# add record tab
class add_tab(ctk.CTkFrame):
    def __init__(self, master, db=None, **kwargs):
        super().__init__(master, **kwargs)
        self.db = db
        self.add_form = RecordForm(self, db=self.db, form_title="Add Record")
        self.add_form.pack(fill="both", expand=True, padx=10, pady=10)
                 
# delete record tab
class delete_tab(ctk.CTkFrame):
    def __init__(self, master, db = None, **kwargs):
        super().__init__(master, **kwargs)
        self.db = db
        DeleteRecord(self, db=self.db).pack(
            fill="both", expand=True,
            padx=10, pady=10
        )
        
# update record tab
class update_tab(ctk.CTkFrame):
    def __init__(self, master, db=None, **kwargs):
        super().__init__(master, **kwargs)
        self.db = db
        UpdateForm(self, db=self.db).pack(fill="both", expand=True, padx=10, pady=10)



