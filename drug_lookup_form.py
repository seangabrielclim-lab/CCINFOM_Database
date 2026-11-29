import customtkinter as ctk
from frontend import THEMES as theme
import mysql.connector


class InventoryForm(ctk.CTkFrame):

    def __init__(self, master, db, on_change=None):
        super().__init__(
            master,
            fg_color=theme.THEME_CARD_BG
        )

        self.db = db
        self.on_change = on_change
        self.lookup_job = None
        self.last_id = ""

        ctk.CTkLabel(
            self,
            text="Manage Drug Records",
            font=(theme.THEME_FONT_FAMILY, 24, "bold")
        ).pack(anchor="w", padx=25, pady=(25, 5))

        ctk.CTkLabel(
            self,
            text="Enter a Drug ID to retrieve its classification.",
            text_color=theme.THEME_MUTED
        ).pack(anchor="w", padx=25)

        form = ctk.CTkFrame(self)
        form.pack(fill="x", padx=25, pady=20)

        self.entries = {}

        fields = [
            "Drug ID",
            "Drug Name",
            "Classification",
            "Regulatory Status"
        ]

        for field in fields:

            ctk.CTkLabel(
                form,
                text=field
            ).pack(
                anchor="w",
                padx=25,
                pady=(15, 5)
            )

            entry = ctk.CTkEntry(
                form,
                height=40,
                placeholder_text=f"Enter {field.lower()}"
            )

            entry.pack(
                fill="x",
                padx=25,
                pady=(0, 10)
            )

            self.entries[field] = entry

            if field != "Drug ID":
                entry.configure(state="disabled")

        buttons = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        buttons.pack(
            fill="x",
            padx=25,
            pady=10
        )

        actions = [
            ("Add", "#66a369"),
            ("Update", "#3d85a1"),
            ("Delete", "#a84f4f"),
            ("Clear", "#555555")
        ]

        for text, color in actions:

            ctk.CTkButton(
                buttons,
                text=text,
                fg_color=color,
                height=40,
                width=100,
                state="normal" if text == "Clear" else "disabled",
                command=self.clear_form if text == "Clear" else None
            ).pack(side="left", padx=5)

        self.status = ctk.CTkLabel(
            self,
            text="Enter an existing Drug ID.",
            text_color=theme.THEME_MUTED,
            wraplength=500
        )

        self.status.pack(
            anchor="w",
            padx=25,
            pady=15
        )

        self.entries["Drug ID"].bind(
            "<KeyRelease>",
            self.schedule_lookup
        )

    def cancel_lookup(self):

        if self.lookup_job is not None:
            self.after_cancel(self.lookup_job)
            self.lookup_job = None

    def set_field(self, field, value):

        entry = self.entries[field]

        entry.configure(state="normal")
        entry.delete(0, "end")
        entry.insert(0, str(value))
        entry.configure(state="disabled")

    def clear_details(self):

        for field in [
            "Drug Name",
            "Classification",
            "Regulatory Status"
        ]:
            self.set_field(field, "")

    def schedule_lookup(self, event=None):

        drug_id = self.entries["Drug ID"].get().strip()

        if drug_id == self.last_id:
            return

        self.last_id = drug_id

        self.cancel_lookup()
        self.clear_details()

        if not drug_id:

            self.status.configure(
                text="Enter an existing Drug ID.",
                text_color=theme.THEME_MUTED
            )

            return

        try:

            if int(drug_id) <= 0:
                raise ValueError

        except ValueError:

            self.status.configure(
                text="Enter a valid Drug ID.",
                text_color=theme.THEME_ERROR
            )

            return

        self.status.configure(
            text="Looking up drug record...",
            text_color=theme.THEME_MUTED
        )

        self.lookup_job = self.after(
            350,
            self.lookup_product
        )

    def lookup_product(self):

        self.cancel_lookup()
        self.clear_details()

        cursor = None

        try:

            drug_id = int(
                self.entries["Drug ID"].get().strip()
            )

            if drug_id <= 0:
                raise ValueError

            cursor = self.db.cursor()

            cursor.execute("""
                SELECT drug_name,
                       classification,
                       regulatory_status
                FROM drug_reference_demo.drug_reference
                WHERE drug_id = %s
            """, (drug_id,))

            record = cursor.fetchone()

            if record:

                name, classification, status = record

                self.set_field(
                    "Drug Name",
                    name
                )

                self.set_field(
                    "Classification",
                    classification
                )

                self.set_field(
                    "Regulatory Status",
                    status
                )

                self.status.configure(
                    text="Existing drug record found.",
                    text_color=theme.THEME_SUCCESS
                )

            else:

                self.status.configure(
                    text="Drug ID not found.",
                    text_color=theme.THEME_ERROR
                )

        except ValueError:

            self.status.configure(
                text="Enter a valid Drug ID.",
                text_color=theme.THEME_ERROR
            )

        except mysql.connector.Error as error:

            self.status.configure(
                text=f"Database error: {error}",
                text_color=theme.THEME_ERROR
            )

        finally:

            if cursor is not None:
                cursor.close()

    def clear_form(self):

        self.cancel_lookup()

        self.entries["Drug ID"].delete(0, "end")

        self.clear_details()

        self.last_id = ""

        self.status.configure(
            text="Enter an existing Drug ID.",
            text_color=theme.THEME_MUTED
        )

    def destroy(self):

        self.cancel_lookup()
        super().destroy()