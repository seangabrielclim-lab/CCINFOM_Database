import customtkinter as ctk
from frontend import THEMES as theme


class LoginPreview(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("PharmaFlow - Login Preview")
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
            text="Database Management System",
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
            command=self.preview_connection
        )

        self.login.pack(pady=15)

        # Status message
        self.status = ctk.CTkLabel(
            self.card,
            text="Database connection preview",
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
            text="Academic Preview",
            text_color=theme.THEME_MUTED
        ).pack()

    def preview_connection(self):
        self.status.configure(
            text="Preview only - no database connection.",
            text_color=theme.THEME_PRIMARY
        )

    def toggle_password(self):
        if self.show_password.get():
            self.password.configure(show="")
        else:
            self.password.configure(show="*")


if __name__ == "__main__":
    ctk.set_appearance_mode("dark")
    app = LoginPreview()
    app.mainloop()