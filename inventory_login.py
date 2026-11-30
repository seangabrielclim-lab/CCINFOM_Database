import customtkinter as ctk
from frontend import THEMES as theme
from inventory_database import connect_inventory
from inventory_dashboard import InventoryDashboard


class InventoryLogin(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.db = None
        self.dashboard = None

        self.title("PharmaFlow - Inventory Login")
        self.geometry("520x680")
        self.resizable(False, False)
        self.configure(fg_color=theme.THEME_BG)

        # Login card
        self.card = ctk.CTkFrame(
            self,
            fg_color=theme.THEME_CARD_BG,
            corner_radius=20,
            width=400,
            height=600
        )

        self.card.place(
            relx=0.5,
            rely=0.5,
            anchor="center"
        )

        self.card.pack_propagate(False)

        # Application title
        ctk.CTkLabel(
            self.card,
            text="PharmaFlow",
            font=(theme.THEME_FONT_FAMILY, 32, "bold"),
            text_color=theme.THEME_PRIMARY
        ).pack(pady=(30, 5))

        ctk.CTkLabel(
            self.card,
            text="Inventory Management System",
            text_color=theme.THEME_MUTED,
            font=(theme.THEME_FONT_FAMILY, 13)
        ).pack()

        # Login heading
        ctk.CTkLabel(
            self.card,
            text="Database Login",
            font=(theme.THEME_FONT_FAMILY, 22, "bold"),
            text_color=theme.THEME_TEXT
        ).pack(pady=(25, 5))

        ctk.CTkLabel(
            self.card,
            text="Enter your MySQL credentials.",
            text_color=theme.THEME_MUTED
        ).pack(pady=(0, 20))

        # Username
        ctk.CTkLabel(
            self.card,
            text="Username",
            font=(theme.THEME_FONT_FAMILY, 13),
            text_color=theme.THEME_TEXT
        ).pack(anchor="w", padx=50)

        self.username = ctk.CTkEntry(
            self.card,
            placeholder_text="Enter username",
            width=300,
            height=45
        )

        self.username.insert(0, "root")
        self.username.pack(pady=(5, 15))

        # Password
        ctk.CTkLabel(
            self.card,
            text="Password",
            font=(theme.THEME_FONT_FAMILY, 13),
            text_color=theme.THEME_TEXT
        ).pack(anchor="w", padx=50)

        self.password = ctk.CTkEntry(
            self.card,
            placeholder_text="Enter password",
            width=300,
            height=45,
            show="*"
        )

        self.password.pack(pady=5)

        # Show password
        self.show_password = ctk.CTkCheckBox(
            self.card,
            text="Show password",
            command=self.toggle_password,
            fg_color=theme.THEME_PRIMARY,
            hover_color=theme.THEME_PRIMARY_HOVER
        )

        self.show_password.pack(
            anchor="w",
            padx=50,
            pady=10
        )

        # Connect button
        self.login = ctk.CTkButton(
            self.card,
            text="Connect",
            width=300,
            height=45,
            fg_color=theme.THEME_PRIMARY,
            hover_color=theme.THEME_PRIMARY_HOVER,
            font=(theme.THEME_FONT_FAMILY, 15, "bold"),
            command=self.login_connection
        )

        self.login.pack(pady=15)

        # Status message
        self.status = ctk.CTkLabel(
            self.card,
            text="Waiting for database connection.",
            text_color=theme.THEME_MUTED,
            wraplength=300
        )

        self.status.pack()

        # Footer
        ctk.CTkLabel(
            self.card,
            text="CCINFOM | Group 9",
            text_color=theme.THEME_MUTED
        ).pack(pady=(15, 0))

        ctk.CTkLabel(
            self.card,
            text="Inventory Integration",
            text_color=theme.THEME_MUTED
        ).pack()

        # Window closing
        self.protocol(
            "WM_DELETE_WINDOW",
            self.close_app
        )

        # Enter key shortcut
        self.password.bind(
            "<Return>",
            lambda event: self.login_connection()
        )

    def login_connection(self):

        if self.db is not None:
            return

        username = self.username.get().strip()
        password = self.password.get()

        if not username or not password:

            self.status.configure(
                text="Please enter your username and password.",
                text_color=theme.THEME_ERROR
            )

            return

        self.status.configure(
            text="Connecting...",
            text_color=theme.THEME_MUTED
        )

        self.update_idletasks()

        db, message = connect_inventory(
            username,
            password
        )

        if db is None:

            self.status.configure(
                text="Connection failed. Check your credentials or MySQL service.",
                text_color=theme.THEME_ERROR
            )

            return

        self.db = db

        try:

            # Open dashboard after successful login
            self.dashboard = InventoryDashboard(
                self,
                self.db
            )

            self.status.configure(
                text="Database connected successfully!",
                text_color=theme.THEME_SUCCESS
            )

            # Clear password
            self.password.delete(0, "end")
            self.show_password.deselect()
            self.password.configure(show="*")

            # Disable login fields
            self.login.configure(state="disabled")
            self.username.configure(state="disabled")
            self.password.configure(state="disabled")

            # Hide login window
            self.withdraw()

            # Display dashboard
            self.dashboard.deiconify()
            self.dashboard.lift()
            self.dashboard.focus_force()

        except Exception as error:

            # Close failed connection
            if self.db is not None:
                self.db.close()

            self.db = None

            self.login.configure(state="normal")
            self.username.configure(state="normal")
            self.password.configure(state="normal")

            self.deiconify()

            self.status.configure(
                text="Dashboard failed to open.",
                text_color=theme.THEME_ERROR
            )

            print("Dashboard error:", error)

    def toggle_password(self):

        if self.show_password.get():
            self.password.configure(show="")
        else:
            self.password.configure(show="*")

    def close_app(self):

        if self.db is not None:

            if self.db.is_connected():
                self.db.close()

            self.db = None

        self.destroy()


if __name__ == "__main__":

    ctk.set_appearance_mode("dark")

    app = InventoryLogin()
    app.mainloop()