
import customtkinter as ctk

from ui.theme import COLORS, FONTS


class Sidebar(ctk.CTkFrame):
    def __init__(
        self,
        master,
        on_navigate,
        on_logout,
        member_name="Öğrenci",
        member_role="Üye",
        **kwargs
    ):
        super().__init__(
            master,
            width=245,
            fg_color=COLORS["sidebar_bg"],
            corner_radius=0,
            **kwargs
        )

        self.on_navigate = on_navigate
        self.on_logout = on_logout
        self.member_name = member_name
        self.member_role = member_role

        self.pack_propagate(False)
        self._build()

    def _button(self, master, text, command, height=38, indent=0):
        return ctk.CTkButton(
            master,
            text=text,
            anchor="w",
            height=height,
            corner_radius=8,
            fg_color="transparent",
            hover_color=COLORS["sidebar_accent"],
            text_color=COLORS["text_light"],
            font=FONTS["button"],
            command=command,
            border_spacing=8
        )

    def _section_title(self, master, text):
        ctk.CTkLabel(
            master,
            text=text,
            font=("Helvetica", 13, "bold"),
            text_color=COLORS["text_light"],
            anchor="w"
        ).pack(
            fill="x",
            padx=12,
            pady=(13, 4)
        )

    def _submenu_button(self, master, text, command):
        self._button(
            master,
            text,
            command,
            height=34
        ).pack(
            fill="x",
            padx=(30, 8),
            pady=1
        )

    def _build(self):
        # Profil alanı
        profile_box = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        profile_box.pack(
            fill="x",
            padx=18,
            pady=(22, 14)
        )

        ctk.CTkLabel(
            profile_box,
            text="👤",
            width=36,
            height=36,
            corner_radius=8,
            fg_color="#1E293B",
            text_color=COLORS["text_light"],
            font=("Helvetica", 18)
        ).pack(
            side="left",
            padx=(0, 10)
        )

        info_text = ctk.CTkFrame(
            profile_box,
            fg_color="transparent"
        )
        info_text.pack(
            side="left",
            fill="x",
            expand=True
        )

        ctk.CTkLabel(
            info_text,
            text=self.member_name,
            font=("Helvetica", 14, "bold"),
            text_color=COLORS["text_light"],
            anchor="w"
        ).pack(fill="x")

        ctk.CTkLabel(
            info_text,
            text=self.member_role,
            font=("Helvetica", 11),
            text_color="#94A3B8",
            anchor="w"
        ).pack(fill="x", pady=(1, 0))

        # Ayırıcı çizgi
        ctk.CTkFrame(
            self,
            height=1,
            fg_color="#293B5A"
        ).pack(
            fill="x",
            padx=16,
            pady=(0, 12)
        )

        # Menü
        menu = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        menu.pack(
            fill="x",
            padx=12
        )

        # Ana sayfa
        self._button(
            menu,
            "🏠   Ana Sayfa",
            lambda: self.on_navigate("home")
        ).pack(fill="x", pady=3)

        # Etkinlikler - sürekli açık
        self._section_title(
            menu,
            "📅   Etkinlikler"
        )

        self._submenu_button(
            menu,
            "◦   Katıldığım Etkinlikler",
            lambda: self.on_navigate("attended_events")
        )

        self._submenu_button(
            menu,
            "◦   Katılacağım Etkinlikler",
            lambda: self.on_navigate("upcoming_events")
        )

        # Kulüpler - sürekli açık
        self._section_title(
            menu,
            "🏛️   Kulüpler"
        )

        self._submenu_button(
            menu,
            "◦   Bulunduğum Kulüpler",
            lambda: self.on_navigate("clubs")
        )

        self._submenu_button(
            menu,
            "◦   Kulüpleri Keşfet",
            lambda: self.on_navigate("discover_clubs")
        )

        # Duyurular
        ctk.CTkFrame(
            menu,
            height=5,
            fg_color="transparent"
        ).pack()

        self._button(
            menu,
            "📢   Duyurular",
            lambda: self.on_navigate("announcements")
        ).pack(fill="x", pady=3)

        # Alt kısım
        spacer = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        spacer.pack(fill="both", expand=True)

        self._button(
            self,
            "↪   Çıkış Yap",
            self.on_logout
        ).pack(
            side="bottom",
            fill="x",
            padx=12,
            pady=22
        )
