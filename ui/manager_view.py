# ui/manager_view.py
import customtkinter as ctk
from ui.manager_pages.club_info_page import ClubInfoPage
from ui.manager_pages.members_page import MembersPage
from ui.manager_pages.events_page import EventsPage
from repositories.manager_repository import ManagerRepository
from ui.theme import COLORS, FONTS


class ManagerView(ctk.CTkFrame):
    def __init__(
        self,
        master,
        club_id=1,
        member_id=None,
        manager_name="Yönetici",
        manager_role="Başkan",
        on_switch_to_member=None,
        on_logout=None,
        **kwargs,
    ):
        super().__init__(
            master,
            fg_color=COLORS["main_bg"],
            corner_radius=0,
            **kwargs,
        )
        self.club_id = club_id
        self.member_id = member_id
        self.manager_name = manager_name
        self.manager_role = manager_role
        self.on_switch_to_member = on_switch_to_member
        self.on_logout = on_logout
        self.active_nav_key = None
        self.nav_buttons = {}
        self.repo = ManagerRepository()

        # Etkinlik listesini ManagerView seviyesinde tutuyoruz;
        # sayfa değişse bile yeni eklenen etkinlikler ve yoklamalar korunur.
        self.events_cache = self.repo.get_club_events(self.club_id)

        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._build_sidebar()
        self._build_content_area()
        self.show_page("club_info")

    def _build_sidebar(self):
        sidebar = ctk.CTkFrame(
            self,
            fg_color=COLORS["sidebar_bg"],
            corner_radius=0,
            width=240,
        )
        sidebar.grid(row=0, column=0, sticky="ns")
        sidebar.grid_propagate(False)
        sidebar.grid_columnconfigure(0, weight=1)
        sidebar.grid_rowconfigure(5, weight=1)

        # Üst yönetici bilgi alanı: Kişi ikonu + İsim + Alt satırda küçük Rol
        profile_box = ctk.CTkFrame(sidebar, fg_color="transparent")
        profile_box.grid(row=0, column=0, padx=18, pady=(22, 14), sticky="ew")

        person_icon = ctk.CTkLabel(
            profile_box,
            text="👤",
            width=36,
            height=36,
            corner_radius=8,
            fg_color="#1E293B",
            text_color=COLORS["text_light"],
            font=("Helvetica", 18),
        )
        person_icon.pack(side="left", padx=(0, 10))

        info_text = ctk.CTkFrame(profile_box, fg_color="transparent")
        info_text.pack(side="left", fill="x", expand=True)

        ctk.CTkLabel(
            info_text,
            text=self.manager_name,
            font=("Helvetica", 14, "bold"),
            text_color=COLORS["text_light"],
            anchor="w",
        ).pack(fill="x")

        ctk.CTkLabel(
            info_text,
            text=self.manager_role,
            font=("Helvetica", 11),
            text_color="#94A3B8",
            anchor="w",
        ).pack(fill="x", pady=(1, 0))

        ctk.CTkFrame(sidebar, height=1, fg_color="#293B5A").grid(
            row=1, column=0, sticky="ew", padx=16, pady=(0, 12)
        )

        # 1. Ana Tema: Kulüp Özellikleri
        self._add_nav_button(
            sidebar,
            row=2,
            key="club_info",
            icon="🏛",
            text="Kulüp Özellikleri",
            indent=0,
            bold=True,
        )

        # 2. Ana Tema: Üyeler + Alt Başlıklar
        members_group = ctk.CTkFrame(sidebar, fg_color="transparent")
        members_group.grid(row=3, column=0, sticky="ew", pady=(8, 4))
        members_group.grid_columnconfigure(0, weight=1)

        self._add_nav_button(
            members_group,
            row=0,
            key="members_all",
            icon="👥",
            text="Üyeler",
            indent=0,
            bold=True,
            pady=(2, 4),
        )
        self._add_nav_button(
            members_group,
            row=1,
            key="members_active",
            icon="◦",
            text="Aktif Üyeler",
            indent=20,
            bold=True,
            pady=2,
        )

        # 3. Ana Tema: Etkinlikler + Alt Başlıklar
        events_group = ctk.CTkFrame(sidebar, fg_color="transparent")
        events_group.grid(row=4, column=0, sticky="ew", pady=(8, 4))
        events_group.grid_columnconfigure(0, weight=1)

        self._add_nav_button(
            events_group,
            row=0,
            key="events_overview",
            icon="📅",
            text="Etkinlikler",
            indent=0,
            bold=True,
            pady=(2, 6),
        )
        self._add_nav_button(
            events_group,
            row=1,
            key="events_upcoming",
            icon="◦",
            text="Yaklaşan Etkinlikler",
            indent=20,
            bold=True,
            pady=2,
        )
        self._add_nav_button(
            events_group,
            row=2,
            key="events_past",
            icon="◦",
            text="Geçmiş Etkinlikler",
            indent=20,
            bold=True,
            pady=2,
        )
        self._add_nav_button(
            events_group,
            row=3,
            key="events_create",
            icon="+",
            text="Yeni Etkinlik Oluştur",
            indent=20,
            bold=True,
            pady=(2, 2),
        )

        # Alt aksiyon butonları
        footer = ctk.CTkFrame(sidebar, fg_color="transparent")
        footer.grid(row=6, column=0, sticky="ew", padx=14, pady=(8, 18))
        footer.grid_columnconfigure(0, weight=1)

        if self.on_switch_to_member:
            ctk.CTkButton(
                footer,
                text="Üyeliğim",
                height=36,
                corner_radius=8,
                fg_color=COLORS["primary"],
                hover_color=COLORS["primary_hover"],
                text_color=COLORS["on_primary"],
                font=FONTS["small"],
                command=lambda: self.on_switch_to_member(self.member_id),
            ).grid(row=0, column=0, sticky="ew", pady=(0, 8))

        if self.on_logout:
            ctk.CTkButton(
                footer,
                text="↪  Çıkış Yap",
                anchor="w",
                height=34,
                corner_radius=8,
                fg_color="transparent",
                hover_color="#1E293B",
                text_color="#CBD5E1",
                font=FONTS["small"],
                command=self.on_logout,
            ).grid(row=1, column=0, sticky="ew")

    def _add_nav_button(self, parent, row, key, icon, text, indent=0, bold=True, pady=2):
        label_text = f"{icon}   {text}" if icon else text

        btn = ctk.CTkButton(
            parent,
            text=label_text,
            anchor="w",
            height=36 if bold else 30,
            corner_radius=8,
            fg_color="transparent",
            hover_color=COLORS["sidebar_accent"],
            text_color=COLORS["text_light"] if bold else "#CBD5E1",
            font=("Helvetica", 13, "bold") if bold else ("Helvetica", 12),
            command=lambda k=key: self.show_page(k),
        )

        btn.grid(
            row=row,
            column=0,
            sticky="ew",
            padx=(14 + indent, 14),
            pady=pady,
        )

        self.nav_buttons[key] = (btn, bold)

    def _set_active_nav(self, active_key):
        self.active_nav_key = active_key

        for key, (btn, bold) in self.nav_buttons.items():
            btn.configure(
                fg_color="transparent",
                text_color=COLORS["text_light"] if bold else "#CBD5E1",
            )

    def _build_content_area(self):
        self.content_area = ctk.CTkFrame(
            self,
            fg_color=COLORS["main_bg"],
            corner_radius=0,
        )
        self.content_area.grid(row=0, column=1, sticky="nsew")
        self.content_area.grid_columnconfigure(0, weight=1)
        self.content_area.grid_rowconfigure(0, weight=1)

        self.page_area = ctk.CTkScrollableFrame(
            self.content_area,
            fg_color=COLORS["main_bg"],
            corner_radius=0,
        )
        self.page_area.grid(row=0, column=0, sticky="nsew", padx=28, pady=24)
        self.page_area.grid_columnconfigure(0, weight=1)

    def refresh_events_cache(self):
        """Etkinlik listesini veritabanından yeniden yükler."""
        self.events_cache = self.repo.get_club_events(self.club_id)
        return self.events_cache

    def _clear_page(self):
        for widget in self.page_area.winfo_children():
            widget.destroy()

    def show_page(self, page_key):
        self._set_active_nav(page_key)
        self._clear_page()

        if page_key == "club_info":
            page = ClubInfoPage(self.page_area, club_id=self.club_id)
            page.grid(row=0, column=0, sticky="nsew")

        elif page_key in ("members_all", "members_active"):
            only_active = page_key == "members_active"
            page = MembersPage(
                self.page_area,
                club_id=self.club_id,
                only_active=only_active,
            )
            page.grid(row=0, column=0, sticky="nsew")

        elif page_key in ("events_overview", "events_upcoming", "events_past", "events_create"):
            mode_map = {
                "events_overview": "overview",
                "events_upcoming": "upcoming",
                "events_past": "past",
                "events_create": "create",
            }
            page = EventsPage(
                self.page_area,
                club_id=self.club_id,
                mode=mode_map[page_key],
                events_data=self.events_cache,
                on_navigate=self.show_page,
                on_events_changed=self.refresh_events_cache,
            )
            page.grid(row=0, column=0, sticky="ew")