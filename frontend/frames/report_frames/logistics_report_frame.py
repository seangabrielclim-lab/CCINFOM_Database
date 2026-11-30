import customtkinter as ctk
from tkcalendar import DateEntry
from tkinter import ttk, messagebox
from frontend import THEMES as theme
import mysql.connector
from backend.reports import generate_logistics_report
from backend.query_status import STATUS_EMPTY, STATUS_ERROR, STATUS_NOT_EMPTY

class logistics_report_frame(ctk.CTkFrame):
    def __init__(self, master, db, **kwargs):
        super().__init__(master, fg_color=theme.THEME_BG, **kwargs)
        
        self.db = db
        
        # Heading
        ctk.CTkLabel(
            self,
            text="Logistics Summary Report",
            font=(theme.THEME_FONT_FAMILY, 24, "bold")
        ).pack(anchor="w", padx=25, pady=(25, 5))

        # Summary cards
        summary = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        summary.pack(fill="x", padx=20, pady=20)

        summary.columnconfigure(0, weight=1)
        summary.columnconfigure(1, weight=1)
        summary.columnconfigure(2, weight=1)

        self.air_label = self.create_card(
            summary,
            "Air",
            0
        )
        
        self.land_label = self.create_card(
            summary,
            "Land",
            1
        )

        self.sea_label = self.create_card(
            summary,
            "Sea",
            2
        )

        # Buttons
        buttons = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        buttons.pack(fill="x", padx=25, pady=5)

        ctk.CTkButton(
            buttons,
            text="Generate Report",
            height=40,
            fg_color=theme.THEME_PRIMARY,
            hover_color=theme.THEME_PRIMARY_HOVER,
            command=self.generate_report
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            buttons,
            text="Clear Report",
            height=40,
            fg_color="#555555",
            command=self.clear_report
        ).pack(side="left")
        
        # creates a category 
        self.category_option_var = ctk.StringVar()
        self.category_option_var.set("Fiscal")
        
        ctk.CTkLabel(
            buttons, text="Period:", 
            font = ctk.CTkFont(family="Helvetica", size=theme.THEME_FONT_SIZE, weight="bold"),
            text_color="#FFFFFF"
        ).pack(side="left", padx=(20, 6))
        
        self.category_option = ctk.CTkOptionMenu(
            buttons, 
            values=["Fiscal", "Quarterly"], variable=self.category_option_var,
            fg_color=theme.THEME_ACCENT, text_color=theme.THEME_ACCENT_FG, height=28
        )
        self.category_option.pack(side="left", padx=(20, 6))
        
        self.date_entry = DateEntry(buttons, date_pattern="yyyy-mm-dd")
        self.date_entry.pack(side="left", padx=(20, 6))

        self.execute_command = ctk.CTkButton(
            buttons, text="Execute", 
            command=self.generate_report, 
            fg_color="#79a267", 
            font=ctk.CTkFont(family="Helvetica", size=13, weight="bold"), 
            text_color=theme.THEME_ACCENT_FG, width=80, height=30
        )
        self.execute_command.pack(side="left", padx=(20, 6))
        

        # Table container
        container = ctk.CTkFrame(self)

        container.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=15
        )

        style = ttk.Style()

        style.configure(
            "InventoryReport.Treeview",
            background="#282828",
            foreground="white",
            fieldbackground="#282828",
            rowheight=38,
            font=(theme.THEME_FONT_FAMILY, 12)
        )

        style.configure(
            "InventoryReport.Treeview.Heading",
            background=theme.THEME_PRIMARY,
            foreground="white",
            font=(theme.THEME_FONT_FAMILY, 12, "bold")
        )

        self.table = ttk.Treeview(
            container,
            columns=("id", "name", "quantity"),
            show="headings",
            style="InventoryReport.Treeview"
        )

        self.table.heading("id", text="Product ID")
        self.table.heading("name", text="Product Name")
        self.table.heading("quantity", text="Quantity")

        self.table.column(
            "id",
            width=120,
            anchor="center"
        )

        self.table.column(
            "name",
            width=300
        )

        self.table.column(
            "quantity",
            width=150,
            anchor="center"
        )

        self.table.tag_configure(
            "even",
            background="#282828"
        )

        self.table.tag_configure(
            "odd",
            background="#333333"
        )

        scrollbar = ttk.Scrollbar(
            container,
            orient="vertical",
            command=self.table.yview
        )

        self.table.configure(
            yscrollcommand=scrollbar.set
        )

        scrollbar.pack(side="right", fill="y")

        self.table.pack(
            side="left",
            fill="both",
            expand=True
        )

        # Status message
        self.status = ctk.CTkLabel(
            self,
            text="Click Generate Report to begin.",
            text_color=theme.THEME_MUTED
        )

        self.status.pack(
            anchor="w",
            padx=25,
            pady=(0, 15)
        )

    def create_card(self, master, title, column):

        card = ctk.CTkFrame(
            master,
            fg_color=theme.THEME_BG,
            corner_radius=12
        )

        card.grid(
            row=0,
            column=column,
            sticky="ew",
            padx=5,
            pady=5
        )

        ctk.CTkLabel(
            card,
            text=title,
            text_color=theme.THEME_MUTED
        ).pack(pady=(15, 5))

        value = ctk.CTkLabel(
            card,
            text="0",
            font=(theme.THEME_FONT_FAMILY, 32, "bold"),
            text_color=theme.THEME_PRIMARY
        )

        value.pack(pady=(0, 15))

        return value


    #NOTE: place sql command here. Feel free to change the contents of this function
    def generate_report(self):

        try:
            selected_date = self.date_entry.get_date()
            records, status = generate_logistics_report(self.db, ((selected_date.month - 1) // 3) + 1, selected_date.year)

            # Match the table columns to the selected report's query results.
            columns = ('method', 'quarter', 'year')
            self.table.configure(columns=columns)
            self.table.heading("method", text="Transportation Method")
            self.table.column("method", width=200, anchor="center")
            self.table.heading("quarter", text="Quarter")
            self.table.column("quarter", width=200, anchor="center")
            self.table.heading("year", text="Year")
            self.table.column("year", width=200, anchor="center")

            for item in self.table.get_children():
                self.table.delete(item)

            if status == STATUS_ERROR:
                self.status.configure(
                    text="Failed to generate report. Check the database connection.",
                    text_color=theme.THEME_ERROR
                )
                messagebox.showerror(
                    "Report Error",
                    "The report could not be generated. Check the application console for details."
                )
                return

            for index, record in enumerate(records):
                tag = "even" if index % 2 == 0 else "odd"
                self.table.insert("", "end", values=record, tags=(tag,))

            # Update this report's summary cards.
            self.air_label.configure(text=str(sum(1 for record in records if str(record[0]).lower() == "air")))
            self.land_label.configure(text=str(sum(1 for record in records if str(record[0]).lower() == "land")))
            self.sea_label.configure(text=str(sum(1 for record in records if str(record[0]).lower() == "sea")))

            if status == STATUS_EMPTY or not records:
                self.status.configure(
                    text="No records found for the selected period.",
                    text_color=theme.THEME_MUTED
                )
            else:
                self.status.configure(
                    text=f"Report generated successfully. {len(records)} transportation methods found.",
                    text_color=theme.THEME_SUCCESS
                )

        except (ValueError, TypeError) as error:
            self.status.configure(
                text="Invalid report period.",
                text_color=theme.THEME_ERROR
            )
            messagebox.showerror("Invalid Date", str(error))

        except mysql.connector.Error as error:
            self.status.configure(
                text="Failed to generate report.",
                text_color=theme.THEME_ERROR
            )
            messagebox.showerror("Database Error", str(error))

    def clear_report(self):

        for item in self.table.get_children():
            self.table.delete(item)

        self.air_label.configure(text="0")
        self.land_label.configure(text="0")
        self.sea_label.configure(text="0")

        self.status.configure(
            text="Report cleared.",
            text_color=theme.THEME_MUTED
        )
