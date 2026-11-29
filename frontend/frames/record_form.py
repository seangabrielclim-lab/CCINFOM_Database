import customtkinter as ctk
from frontend import THEMES as theme


class RecordForm(ctk.CTkFrame):

    def __init__(
        self,
        master,
        form_title="Sample Record Form",
        **kwargs
    ):
        super().__init__(master, **kwargs)

        self.configure(
            fg_color=theme.THEME_CARD_BG,
            corner_radius=theme.THEME_CORNER_RADIUS
        )

        self.columnconfigure(1, weight=1)
        self.entries = {}

        # Form title
        ctk.CTkLabel(
            self,
            text=form_title,
            font=(theme.THEME_FONT_FAMILY, 24, "bold"),
            text_color=theme.THEME_TEXT
        ).grid(
            row=0, column=0, columnspan=2,
            sticky="w", padx=25, pady=(25, 5)
        )

        ctk.CTkLabel(
            self,
            text="Complete the sample fields below.",
            text_color=theme.THEME_MUTED
        ).grid(
            row=1, column=0, columnspan=2,
            sticky="w", padx=25, pady=(0, 25)
        )

        self.fields = [
            "Record ID",
            "Name",
            "Description"
        ]
        
        if fields is not None:
            self.fields = fields.copy()

        for i, field in enumerate(self.fields, start=1):

            label = ctk.CTkLabel(
                self,
                text=field,
                font=(theme.THEME_FONT_FAMILY, 14),
                text_color=theme.THEME_TEXT
            )

            label.grid(
                row=i, column=0,
                sticky="w", padx=25, pady=12
            )

            entry = ctk.CTkEntry(
                self,
                height=42,
                fg_color="#333333",
                border_color="#555555",
                text_color=theme.THEME_TEXT,
                placeholder_text=f"Enter {field.lower()}",
                corner_radius=8
            )

            entry.grid(
                row=i, column=1,
                sticky="ew", padx=25, pady=12
            )

            self.entries[field] = entry

        # Button container
        self.button_frame = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        self.button_frame.grid(
            row=5, column=0, columnspan=2,
            pady=25
        )

        # Preview button
        self.preview_button = ctk.CTkButton(
            self.button_frame,
            text="Preview",
            width=150,
            height=40,
            fg_color=theme.THEME_PRIMARY,
            hover_color=theme.THEME_PRIMARY_HOVER,
            font=(theme.THEME_FONT_FAMILY, 14, "bold"),
            command=self.preview
        )

        self.preview_button.pack(
            side="left", padx=8
        )

        # Clear button
        self.clear_button = ctk.CTkButton(
            self.button_frame,
            text="Clear",
            width=150,
            height=40,
            fg_color="#585858",
            hover_color="#484848",
            command=self.clear
        )

        self.clear_button.pack(
            side="left", padx=8
        )

        # Status message
        self.status = ctk.CTkLabel(
            self,
            text="",
            wraplength=500
        )

        self.status.grid(
            row=6, column=0, columnspan=2,
            pady=10
        )

    def preview(self):

        if any(
            not entry.get().strip()
            for entry in self.entries.values()
        ):
            self.status.configure(
                text="Please complete all fields.",
                text_color=theme.THEME_ERROR
            )
            return

        self.status.configure(
            text="Preview successful. No data saved.",
            text_color=theme.THEME_SUCCESS
        )

    def clear(self):

        for entry in self.entries.values():
            entry.delete(0, "end")

        self.status.configure(text="")
        
    def set_fields(self, fields):
        self.fields = fields.copy()
     
# Delete confirmation preview   
# NOTE: this might need changing. The master.master.master is kinda diabolical T-T
class DeleteRecord(ctk.CTkFrame):

    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)

        self.configure(
            fg_color=theme.THEME_CARD_BG,
            corner_radius=theme.THEME_CORNER_RADIUS
        )

        ctk.CTkLabel(
            self,
            text="Delete Record Preview",
            font=(theme.THEME_FONT_FAMILY, 24, "bold"),
            text_color=theme.THEME_TEXT
        ).pack(pady=(30, 10))

        ctk.CTkLabel(
            self,
            text="Sample Record: 001",
            text_color=theme.THEME_MUTED
        ).pack(pady=10)

        ctk.CTkLabel(
            self,
            text="Are you sure you want to delete this record?",
            text_color=theme.THEME_TEXT,
            wraplength=400
        ).pack(pady=10)

        ctk.CTkLabel(
            self,
            text="This is a demonstration only.",
            text_color=theme.THEME_MUTED
        ).pack(pady=5)

        ctk.CTkButton(
            self,
            text="Confirm Delete",
            width=200,
            height=40,
            fg_color=theme.THEME_ERROR,
            state="disabled"
        ).pack(pady=(20, 10))

        ctk.CTkButton(
            self,
            text="Cancel",
            width=200,
            height=40,
            fg_color="#585858",
            hover_color="#484848",
            command=lambda: master.master.master.set(
                "View/Filter"
            )
        ).pack(pady=10)


if __name__ == "__main__":

    ctk.set_appearance_mode("dark")

    root = ctk.CTk()
    root.title("Record Form Preview")
    root.geometry("850x550")
    root.configure(fg_color=theme.THEME_BG)

    form = RecordForm(root)

    form.pack(
        fill="both",
        expand=True,
        padx=20,
        pady=20
    )

    root.mainloop()