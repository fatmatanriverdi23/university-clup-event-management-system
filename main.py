
import customtkinter as ctk

from ui.login_view import LoginView
from ui.page_manager import PageManager
from ui.theme import COLORS


class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Marmara Üniversitesi — Kulüp Yönetim Sistemi")
        self.geometry("1120x680")
        self.minsize(920, 580)

        ctk.set_appearance_mode("light")
        self.configure(fg_color=COLORS["main_bg"])

        # Açılacak sayfayı buradan seçebilirsin:
        # "login", "member", "manager"

        self.DEFAULT_PAGE = "manager"

        self.page_manager = PageManager(self)

        self.open_default_page()

    def open_default_page(self):
        if self.DEFAULT_PAGE == "login":
            self.show_login()

        else:
            self.page_manager.show_page(self.DEFAULT_PAGE, member_id=1)

    def show_login(self):
        self.login_view = LoginView(
            self,
            on_login_submit=self._on_login
        )
        self.login_view.pack(fill="both", expand=True)

    def _on_login(self, email: str, password: str):
        # Şimdilik giriş kontrolü yapılmadan üye sayfasına geçilir.
        # Veritabanı bağlantısı eklendiğinde kullanıcı bilgileri
        # burada doğrulanacak.

        self.login_view.destroy()

        self.page_manager.show_page(
            "member",
            member_id=1
        )


if __name__ == "__main__":
    app = App()
    app.mainloop()
