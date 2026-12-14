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

        self.DEFAULT_PAGE = "login"

        self.page_manager = PageManager(self)

        self.open_default_page()

    def open_default_page(self):
        if self.DEFAULT_PAGE == "login":
            self.show_login()
        else:
            self.page_manager.show_page(
                self.DEFAULT_PAGE,
                member_id=1,
                on_logout=self.show_login
            )

    def show_login(self):
        if self.page_manager.current_page is not None:
            self.page_manager.current_page.destroy()
            self.page_manager.current_page = None

        self.login_view = LoginView(
            self,
            on_login_submit=self._on_login
        )
        self.login_view.pack(fill="both", expand=True)

    def _on_login(self, student):
        self.login_view.destroy()

        if student.ManagerRole in ("Başkan", "Sekreter"):
            self.page_manager.show_page(
                "manager",
                club_id=student.KulupID,
                member_id=student.OgrenciNo,
                manager_name=student.AdSoyad,
                manager_role=student.ManagerRole,
                on_switch_to_member=self._switch_to_member,
                on_logout=self.show_login
            )

        else:
            self._switch_to_member(student.OgrenciNo)

    def _switch_to_member(self, member_id):
        self.page_manager.show_page(
            "member",
            member_id=member_id,
            on_logout=self.show_login
        )


if __name__ == "__main__":
    app = App()
    app.mainloop()