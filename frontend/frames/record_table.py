import customtkinter as ctk
from tkinter import ttk
import tkinter.font as tkfont 
from frontend import THEMES as theme


class RecordTable(ctk.CTkFrame):
    _style_initialized = False

    def __init__(self, master, record_name="Record Table", record_columns=[], **kwargs):
        super().__init__(master, **kwargs)

        self.configure(
            fg_color=theme.THEME_CARD_BG,
            corner_radius=theme.THEME_CORNER_RADIUS
        )
        
        self.header_font = tkfont.Font(family="Helvetica", size=12, weight="bold")
        
        if not record_columns:
            self.record_columns = ["id", "name", "description"]
        else:
            self.record_columns = record_columns.copy()

        # Table heading
        ctk.CTkLabel(
            self,
            text=record_name,
            font=(theme.THEME_FONT_FAMILY, 22, "bold"),
            text_color=theme.THEME_TEXT
        ).pack(anchor="w", padx=20, pady=(20, 5))

        # Table container
        self.container = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        self.container.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=10
        )

        self.container.rowconfigure(0, weight=1)
        self.container.columnconfigure(0, weight=1)
        self.container.grid_propagate(False)
        
        # Table styling (initialize once)
        if not RecordTable._style_initialized:
            style = ttk.Style()
            style.theme_use("clam")
            style.configure(
                "Preview.Treeview",
                background=theme.THEME_CARD_BG,
                foreground=theme.THEME_TEXT,
                fieldbackground=theme.THEME_CARD_BG,
                rowheight=38,
                borderwidth=0,
                font=(theme.THEME_FONT_FAMILY, 12)
            )
            style.configure(
                "Preview.Treeview.Heading",
                background=theme.THEME_PRIMARY,
                foreground="#ffffff",
                relief="flat",
                font=(theme.THEME_FONT_FAMILY, 12, "bold"),
                padding=10
            )
            style.map(
                "Preview.Treeview",
                background=[("selected", theme.THEME_PRIMARY_HOVER)],
                foreground=[("selected", "#ffffff")]
            )
            style.map(
                "Preview.Treeview.Heading",
                background=[("active", theme.THEME_PRIMARY_HOVER)]
            )
            RecordTable._style_initialized = True

        self.table = ttk.Treeview(
            self.container,
            columns=self.record_columns,
            show="headings",
            style="Preview.Treeview"
        )
        
        # Alternating row colors
        self.table.tag_configure(
            "even",
            background="#2b2b2b"
        )

        self.table.tag_configure(
            "odd",
            background="#333333"
        )

        # Vertical scrollbar
        self.scrollbar = ttk.Scrollbar(
            self.container,
            orient="vertical",
            command=self.table.yview
        )

        # Horizontal scrollbar
        self.horizontal_scrollbar = ttk.Scrollbar(
            self.container,
            orient="horizontal",
            command=self.table.xview
        )

        self.table.configure(
            yscrollcommand=self.scrollbar.set,
            xscrollcommand=self.horizontal_scrollbar.set
        )

        self.table.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        self.scrollbar.grid(
            row=0,
            column=1,
            sticky="ns"
        )

        self.horizontal_scrollbar.grid(
            row=1,
            column=0,
            sticky="ew"
        )
        
        # Resize columns whenever the table renders or changes size
        self.table.bind("<Configure>", self._on_table_resize)
        
        # Column values
        self.samples = []
        self.update_columns(self.record_columns)
        self.propagate_values(self.samples)

        # Footer
        self.status = ctk.CTkLabel(
            self,
            text=(
                f"Showing {len(self.samples)} sample records"
                if self.samples else "No records to display"
            ),
            text_color=theme.THEME_MUTED
        )

        self.status.pack(
            anchor="w", padx=20, pady=(5, 15)
        )
        
    def clear_table(self):
        self.samples = []
        self.table.delete(*self.table.get_children())
        if hasattr(self, "status"):
            self.status.configure(text="No records to display")
        
        
    def propagate_values(self, values):
        self.table.delete(*self.table.get_children())
            
        if not values:
            self.samples = []
            if hasattr(self, "status"):
                self.status.configure(text="No records to display")
            return
        
        self.samples = values.copy()
            
        for index, record in enumerate(self.samples):
            tag = "even" if index % 2 == 0 else "odd"
    
            self.table.insert(
                "",
                "end",
                values=record,
                tags=(tag,)
            )
            
        if hasattr(self, "status"):
            self.status.configure(text=f"Showing {len(self.samples)} records")
            
        
    def update_columns(self, columns):
        self.record_columns = columns
        
        self.table.delete(*self.table.get_children())
        self.table["columns"] = columns
        
        # Table columns
        for column in self.record_columns:
            self.table.heading(column, text=column)
      
        self._on_table_resize()

        
    def _on_table_resize(self, event=None):
        if not self.record_columns:
            return

        # Use the real event width if available, otherwise current widget width
        avail_w = event.width if event else self.table.winfo_width()
        min_widths = [self.header_font.measure(col) + 40 for col in self.record_columns]
        
        if avail_w <= 1:
            for col, min_w in zip(self.record_columns, min_widths):
                self.table.column(col, width=min_w, minwidth=min_w, stretch=False, anchor="w")
            return
        
        # Calculate minimum readable width per column (header + generous padding)
        min_widths = [self.header_font.measure(col) + 40 for col in self.record_columns]
        total_min = sum(min_widths)

        # If columns are narrower than the table, stretch them evenly to fill 100% width;
        # otherwise keep exact min_widths so the horizontal scrollbar scrolls the overflow.
        extra = (avail_w - total_min) // len(self.record_columns) if avail_w > total_min else 0

        for col, min_w in zip(self.record_columns, min_widths):
            self.table.column(col, width=min_w + extra, minwidth=min_w, stretch=False, anchor="w")