
# ui/components/sidebar.py

import customtkinter as ctk
from ui.theme import COLORS, FONTS


class Sidebar(ctk.CTkFrame):
    def __init__(self, master, on_navigate, on_logout, **kwargs):
        super().__init__(
            master,
            width=245,
            fg_color=COLORS["sidebar_bg"],
            corner_radius=0,
            **kwargs
        )

        self.on_navigate = on_navigate
        self.on_logout = on_logout
        self.events_expanded = False
        self.clubs_expanded = False

        self.pack_propagate(False)
        self._build()

    def _button(self, text, command, color=None, padx=18):
        return ctk.CTkButton(
            self,
            text=text,
            anchor="w",
            height=42,
            corner_radius=8,
            fg_color=color or "transparent",
            hover_color=COLORS["sidebar_accent"],
            text_color=COLORS["text_light"],
            font=FONTS["button"],
            command=command,
        )

    def _build(self):
        brand = ctk.CTkFrame(self, fg_color="transparent")
        brand.pack(fill="x", padx=20, pady=(28, 30))

        ctk.CTkLabel(
            brand,
            text="MARMARA ÜNİVERSİTESİ",
            font=("Helvetica", 16, "bold"),
            text_color=COLORS["text_light"],
        ).pack(anchor="w")

        ctk.CTkLabel(
            brand,
            text="ÖĞRENCİ KULÜP SİSTEMİ",
            font=FONTS["small"],
            text_color="#CBD5E1",
        ).pack(anchor="w", pady=(5, 0))

        self._button(
            "⌂   Ana Sayfa",
            lambda: self.on_navigate("home")
        ).pack(fill="x", padx=12, pady=3)

        self.events_button = self._button(
            "▣   Etkinlikler     +",
            self._toggle_events
        )
        self.events_button.pack(fill="x", padx=12, pady=3)

        self.events_submenu = ctk.CTkFrame(
            self, fg_color="transparent"
        )

        self._button(
            "   Katıldığım Etkinlikler",
            lambda: self.on_navigate("attended_events")
        ).pack(in_=self.events_submenu, fill="x", padx=8, pady=2)

        self._button(
            "   Katılacağım Etkinlikler",
            lambda: self.on_navigate("upcoming_events")
        ).pack(in_=self.events_submenu, fill="x", padx=8, pady=2)

        self._button(
            "♧   Bulunduğum Kulüpler",
            lambda: self._toggle_clubs()
        ).pack(fill="x", padx=12, pady=3)

        self.clubs_submenu = ctk.CTkFrame(
            self, fg_color="transparent"
        )

        self._button(
            "   Kulüplerimi Görüntüle",
            lambda: self.on_navigate("clubs")
        ).pack(in_=self.clubs_submenu, fill="x", padx=8, pady=2)

        self._button(
            "▤   Duyurular",
            lambda: self.on_navigate("announcements")
        ).pack(fill="x", padx=12, pady=3)

        spacer = ctk.CTkFrame(self, fg_color="transparent")
        spacer.pack(fill="both", expand=True)

        self._button(
            "↪   Çıkış Yap",
            self.on_logout
        ).pack(fill="x", padx=12, pady=22)

    def _toggle_events(self):
        if self.events_expanded:
            self.events_submenu.pack_forget()
            self.events_button.configure(text="▣   Etkinlikler     +")
        else:
            self.events_submenu.pack(fill="x", padx=12)
            self.events_button.configure(text="▣   Etkinlikler     −")

        self.events_expanded = not self.events_expanded

    def _toggle_clubs(self):
        if self.clubs_expanded:
            self.clubs_submenu.pack_forget()
        else:
            self.clubs_submenu.pack(fill="x", padx=12)

        self.clubs_expanded = not self.clubs_expanded
