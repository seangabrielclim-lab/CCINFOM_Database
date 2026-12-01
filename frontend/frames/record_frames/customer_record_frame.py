import customtkinter as ctk
import tkinter as tk
import mysql.connector
from tkinter import messagebox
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


# Main frame
class customer_record_frame(ctk.CTkFrame):

    def __init__(self, master, db=None, **kwargs):
        super().__init__(
            master,
            fg_color=THEME_BG,
            **kwargs
        )

        self.db = db

        # View/Filter tab
        tab_view_filter = master.tab("View/Filter")
        tab_view_filter.columnconfigure(0, weight=1)
        tab_view_filter.rowconfigure(0, weight=1)

        filter_tab(
            tab_view_filter,
            db=self.db,
            fg_color=THEME_BG
        ).grid(row=0, column=0, sticky="nsew")

        # Add tab
        tab_add = master.tab("Add")
        tab_add.columnconfigure(0, weight=1)
        tab_add.rowconfigure(0, weight=1)

        add_tab(
            tab_add,
            fg_color=THEME_BG
        ).grid(row=0, column=0, sticky="nsew")

        # Update tab
        tab_update = master.tab("Update")
        tab_update.columnconfigure(0, weight=1)
        tab_update.rowconfigure(0, weight=1)

        update_tab(
            tab_update,
            self.db,
            fg_color=THEME_BG
        ).grid(row=0, column=0, sticky="nsew")

        # Delete tab
        tab_delete = master.tab("Delete")
        tab_delete.columnconfigure(0, weight=1)
        tab_delete.rowconfigure(0, weight=1)

        delete_tab(
            tab_delete,
            fg_color=THEME_BG
        ).grid(row=0, column=0, sticky="nsew")

        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=0)


# View/Filter tab
class filter_tab(ctk.CTkFrame):

    def __init__(self, master, db=None, **kwargs):
        super().__init__(master, **kwargs)

        self.db = db

        self.options_var = ctk.StringVar(
            value="Customer type"
        )

        self.fields = ctk.CTkFrame(
            self,
            border_width=0,
            fg_color=THEME_BG,
            width=350,
            height=60
        )

        self.fields.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=4,
            pady=4
        )

        self.options = ctk.CTkOptionMenu(
            self.fields,
            values=[
                "Customer type",
                "Country",
                "Customer Code",
                "Period",
                "View All"
            ],
            variable=self.options_var,
            command=self.on_change,
            fg_color=THEME_ACCENT,
            text_color=THEME_ACCENT_FG,
            width=100,
            height=30
        )

        self.options.grid(
            row=1,
            column=0,
            columnspan=2,
            sticky="ew",
            padx=4,
            pady=4
        )

        self.input_frame = ctk.CTkFrame(
            self.fields,
            fg_color=THEME_FG,
            width=210,
            height=60
        )

        self.input_frame.grid(
            row=0,
            column=2,
            rowspan=3,
            sticky="nsew",
            padx=4,
            pady=4
        )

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
            frame.grid(
                row=0,
                column=0,
                sticky="nsew",
                padx=6,
                pady=6
            )
            frame.grid_remove()

        self.on_change(self.options_var.get())

        self.columnconfigure(0, minsize=358, weight=1)
        self.rowconfigure(0, minsize=68, weight=0)
        self.rowconfigure(1, weight=0)
        self.rowconfigure(2, weight=1)

        self.fields.columnconfigure(
            0,
            minsize=98,
            weight=0
        )

        self.fields.columnconfigure(1, weight=0)
        self.fields.columnconfigure(2, weight=1)
        self.fields.rowconfigure(0, minsize=34)
        self.fields.rowconfigure(1, weight=1)

    # Change visible filter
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

        self.filter_frames[selected_frame].grid()

    # Shared filter label
    def create_label(self, master, text):
        return ctk.CTkLabel(
            master,
            text=text,
            text_color="#FFFFFF",
            font=ctk.CTkFont(
                family=THEME_FONT_FAMILY,
                size=THEME_FONT_SIZE,
                weight="bold"
            )
        )

    # Shared execute button
    def create_execute_button(self, master, command):
        return ctk.CTkButton(
            master,
            text="Execute",
            command=command,
            fg_color=themes.THEME_PRIMARY,
            hover_color=themes.THEME_PRIMARY_HOVER,
            font=ctk.CTkFont(
                family=THEME_FONT_FAMILY,
                size=13,
                weight="bold"
            ),
            text_color=THEME_ACCENT_FG,
            width=80,
            height=30
        )

    # View All filter
    def viewAll_frame(self):
        frame = ctk.CTkFrame(
            self.input_frame,
            fg_color="transparent"
        )

        self.create_label(
            frame,
            "Display lawful records:"
        ).grid(
            row=1,
            column=1,
            padx=6,
            pady=6
        )

        self.create_execute_button(
            frame,
            self.on_execute_viewAll_command
        ).grid(
            row=1,
            column=2,
            padx=4,
            pady=4
        )

        return frame

    def load_customers(self, predicate="", params=()):
        self.table.propagate_values([])
        if self.db is None or not self.db.is_connected():
            messagebox.showerror("Error", "Database connection unavailable.", parent=self.winfo_toplevel())
            return
        cursor = None
        try:
            cursor = self.db.cursor()
            cursor.execute("""
                SELECT customer_code, customer_name, customer_type,
                       registration_date, country, age
                FROM customers WHERE customer_type = 'legal'
            """ + predicate + " ORDER BY customer_code", params)
            self.table.propagate_values(cursor.fetchall())
        except mysql.connector.Error:
            messagebox.showerror("Error", "Unable to retrieve records.", parent=self.winfo_toplevel())
        finally:
            if cursor is not None:
                cursor.close()

    def on_execute_viewAll_command(self):
        if self.db is None:
            return
        records, status = get_all_customers(self.db)
        self.table.propagate_values(records)

    # creates a category frame
    def category_frame(self):
        frame = ctk.CTkFrame(
            self.input_frame,
            fg_color="transparent"
        )

        self.category_option_var = ctk.StringVar(
            value="legal"
        )

        self.create_label(
            frame,
            "Category:"
        ).grid(
            row=1,
            column=1,
            padx=6,
            pady=6
        )

        self.category_option = ctk.CTkOptionMenu(
            frame,
            values=["legal", "illegal"],
            variable=self.category_option_var,
            fg_color=THEME_ACCENT,
            text_color=THEME_ACCENT_FG,
            height=28
        )

        self.category_option.grid(
            row=1,
            column=2,
            padx=4,
            pady=4
        )

        self.create_execute_button(
            frame,
            self.on_execute_category_command
        ).grid(
            row=1,
            column=3,
            padx=4,
            pady=4
        )

        return frame

    def on_execute_category_command(self):
        if self.category_option_var.get() != "legal":
            self.table.propagate_values([])
            messagebox.showinfo("Restricted", "This category is preview only.", parent=self.winfo_toplevel())
            return
        self.load_customers()

    # Country filter
    def country_frame(self):
        frame = ctk.CTkFrame(
            self.input_frame,
            fg_color="transparent"
        )

        self.create_label(
            frame,
            "Country:"
        ).grid(
            row=1,
            column=1,
            padx=6,
            pady=6
        )

        self.country_entry = ctk.CTkEntry(
            frame,
            placeholder_text="Enter country",
            fg_color=THEME_FG,
            text_color=THEME_FIELD_BG,
            font=(THEME_FONT_FAMILY, 12),
            width=200,
            height=30
        )

        self.country_entry.grid(
            row=1,
            column=2,
            padx=4,
            pady=4
        )

        self.create_execute_button(
            frame,
            self.on_execute_country_command
        ).grid(
            row=1,
            column=3,
            padx=4,
            pady=4
        )

        return frame

    def on_execute_country_command(self):
        country = self.country_entry.get().strip()
        if not country:
            messagebox.showwarning("Input", "Enter a country.", parent=self.winfo_toplevel())
            return
        self.load_customers(" AND country = %s", (country,))
        if self.db is None:
            return
        country = self.country_entry.get().strip()
        if not country:
            return
        records, status = filtered_by_country(self.db, country)
        self.table.propagate_values(records)

    # Customer code filter
    def customer_frame(self):
        frame = ctk.CTkFrame(
            self.input_frame,
            fg_color="transparent"
        )

        self.create_label(
            frame,
            "Customer Code:"
        ).grid(
            row=1,
            column=1,
            padx=6,
            pady=6
        )

        self.customer_entry = ctk.CTkEntry(
            frame,
            placeholder_text="Enter customer code",
            fg_color=THEME_FG,
            text_color=THEME_FIELD_BG,
            font=(THEME_FONT_FAMILY, 12),
            width=200,
            height=30
        )

        self.customer_entry.grid(
            row=1,
            column=2,
            padx=4,
            pady=4
        )

        self.create_execute_button(
            frame,
            self.on_execute_customer_command
        ).grid(
            row=1,
            column=3,
            padx=4,
            pady=4
        )

        return frame

    def on_execute_customer_command(self):
        try:
            code = int(self.customer_entry.get().strip())
            if not 0 < code <= 2147483647:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Input", "Enter a valid customer code.", parent=self.winfo_toplevel())
            return
        self.load_customers(" AND customer_code = %s", (code,))

    # Period filter
    def period_frame(self):
        frame = ctk.CTkFrame(
            self.input_frame,
            fg_color="transparent"
        )

        self.create_label(
            frame,
            "Registration month:"
        ).grid(
            row=1,
            column=1,
            padx=6,
            pady=6
        )

        self.date_entry = DateEntry(
            frame,
            date_pattern="yyyy-mm-dd",
            width=14,
            font=(THEME_FONT_FAMILY, 12)
        )

        self.date_entry.grid(
            row=1,
            column=2,
            padx=4,
            pady=4
        )

        self.create_execute_button(
            frame,
            self.on_execute_period_command
        ).grid(
            row=1,
            column=3,
            padx=4,
            pady=4
        )

        return frame

    def on_execute_period_command(self):
        date = self.date_entry.get_date()
        self.load_customers(" AND MONTH(registration_date) = %s AND YEAR(registration_date) = %s", (date.month, date.year))


# Add record tab
class add_tab(ctk.CTkFrame):
    def __init__(self, master, db=None, **kwargs):
        super().__init__(master, **kwargs)

        self.add_form = RecordForm(
            self,
            form_title="Add Record"
        )

        self.add_form.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )


# Delete record tab
class delete_tab(ctk.CTkFrame):

    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)

        DeleteRecord(self).pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )


# Update record tab
class update_tab(ctk.CTkFrame):

    def __init__(self, master, db, **kwargs):
        super().__init__(master, **kwargs)
        self.db = db
        UpdateForm(self, db=self.db).pack(fill="both", expand=True, padx=10, pady=10)

        UpdateForm(self).pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )