# main.py
import customtkinter as ctk
from ui.login_view import LoginView
from ui.theme import COLORS


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Marmara Üniversitesi — Kulüp Yönetim Sistemi")
        self.geometry("1120x680")
        self.minsize(920, 580)
        self.configure(fg_color=COLORS["main_bg"])
        ctk.set_appearance_mode("light")

        self.login_view = LoginView(self, on_login_submit=self._on_login)
        self.login_view.pack(fill="both", expand=True)

    def _on_login(self, email: str, password: str):
        # Geçici test mesajı; bir sonraki adımda veritabanı kontrolüyle bağlayacağız
        self.login_view.set_error(f"Giriş denemesi: {email}")


if __name__ == "__main__":
    App().mainloop()