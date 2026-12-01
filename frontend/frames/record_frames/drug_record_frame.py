import customtkinter as ctk

from frontend import THEMES as themes
from tkcalendar import DateEntry
from frontend.frames.record_table import RecordTable
from frontend.frames.record_forms.drug_record_form import RecordForm, DeleteRecord, UpdateForm
from backend.drugs import filtered_by_country, filtered_by_period, filtered_by_low_stock, filtered_by_out_of_stock, filtered_by_product_category, get_drug, get_all_drugs
from inventory_records import InventoryRecords
from frontend.frames.record_forms.drug_record_form import (
    RecordForm,
    DeleteRecord,
    UpdateForm
)

THEME_BG = themes.THEME_BG


class drug_record_frame(ctk.CTkFrame):
    def __init__(self, master, db=None, **kwargs):
        super().__init__(
            master,
            fg_color=THEME_BG,
            **kwargs
        )

        self.db = db

        tab_view = master.tab("View/Filter")
        tab_add = master.tab("Add")
        tab_update = master.tab("Update")
        tab_delete = master.tab("Delete")

        for tab in (
            tab_view,
            tab_add,
            tab_update,
            tab_delete
        ):
            tab.columnconfigure(0, weight=1)
            tab.rowconfigure(0, weight=1)

        self.inventory_records = InventoryRecords(
            tab_view, self.db
        )

        self.inventory_records.grid(
            row=0, column=0, sticky="nsew"
        )

        RecordForm(
            tab_add,
            form_title="Add Drug",
            db=self.db
        ).grid(
            row=0, column=0,
            sticky="nsew", padx=10, pady=10
        )

        UpdateForm(
            tab_update,
            db=self.db
        ).grid(
            row=0, column=0,
            sticky="nsew", padx=10, pady=10
        )

        DeleteRecord(
            tab_delete,
            db=self.db
        ).grid(
            row=0, column=0,
            sticky="nsew", padx=10, pady=10
        )

        tab_view.bind(
            "<Map>",
            self.refresh_inventory,
            add="+"
        )

    def refresh_inventory(self, event=None):
        self.inventory_records.refresh_records()