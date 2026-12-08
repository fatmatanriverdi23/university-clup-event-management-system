
from ui.member_view import MemberView


class PageManager:
    def __init__(self, master):
        self.master = master
        self.current_page = None

    def show_page(self, page_name, **kwargs):
        # Önce açık olan sayfayı kapat
        if self.current_page is not None:
            self.current_page.destroy()
            self.current_page = None

        # İstenen sayfayı oluştur
        if page_name == "member":
            self.current_page = MemberView(self.master, **kwargs)

        elif page_name == "manager":
            from ui.manager_view import ManagerView
            self.current_page = ManagerView(self.master, **kwargs)

        else:
            raise ValueError(f"Bilinmeyen sayfa: {page_name}")

        self.current_page.pack(fill="both", expand=True)
