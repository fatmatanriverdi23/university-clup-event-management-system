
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

    def _button(self, master, text, command, height=42):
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
            command=command
        )

    def _build(self):
        brand = ctk.CTkFrame(self, fg_color="transparent")
        brand.pack(fill="x", padx=20, pady=(28, 30))

        ctk.CTkLabel(
            brand,
            text="MARMARA ÜNİVERSİTESİ",
            font=("Helvetica", 16, "bold"),
            text_color=COLORS["text_light"]
        ).pack(anchor="w")

        ctk.CTkLabel(
            brand,
            text="ÖĞRENCİ KULÜP SİSTEMİ",
            font=FONTS["small"],
            text_color="#CBD5E1"
        ).pack(anchor="w", pady=(5, 0))

        menu = ctk.CTkFrame(self, fg_color="transparent")
        menu.pack(fill="x", padx=12)

        self._button(
            menu,
            "⌂   Ana Sayfa",
            lambda: self.on_navigate("home")
        ).pack(fill="x", pady=3)

        self.events_button = self._button(
            menu,
            "▣   Etkinlikler     +",
            self._toggle_events
        )
        self.events_button.pack(fill="x", pady=3)

        self.events_submenu = ctk.CTkFrame(
            menu,
            fg_color="transparent"
        )

        self._button(
            self.events_submenu,
            "Katıldığım Etkinlikler",
            lambda: self.on_navigate("attended_events"),
            height=36
        ).pack(fill="x", padx=(14, 0), pady=2)

        self._button(
            self.events_submenu,
            "Katılacağım Etkinlikler",
            lambda: self.on_navigate("upcoming_events"),
            height=36
        ).pack(fill="x", padx=(14, 0), pady=2)

        self.clubs_button = self._button(
            menu,
            "♧   Kulüpler     +",
            self._toggle_clubs
        )
        self.clubs_button.pack(fill="x", pady=3)

        self.clubs_submenu = ctk.CTkFrame(
            menu,
            fg_color="transparent"
        )

        self._button(
            self.clubs_submenu,
            "Bulunduğum Kulüpler",
            lambda: self.on_navigate("clubs"),
            height=36
        ).pack(fill="x", padx=(14, 0), pady=2)

        self._button(
            self.clubs_submenu,
            "Kulüpleri Keşfet",
            lambda: self.on_navigate("discover_clubs"),
            height=36
        ).pack(fill="x", padx=(14, 0), pady=2)

        self._button(
            menu,
            "▤   Duyurular",
            lambda: self.on_navigate("announcements")
        ).pack(fill="x", pady=3)

        spacer = ctk.CTkFrame(self, fg_color="transparent")
        spacer.pack(fill="both", expand=True)

        self._button(
            self,
            "↪   Çıkış Yap",
            self.on_logout
        ).pack(side="bottom", fill="x", padx=12, pady=22)

    def _toggle_events(self):
        if self.events_expanded:
            self.events_submenu.pack_forget()
            self.events_button.configure(text="▣   Etkinlikler     +")
        else:
            self.events_submenu.pack(
                fill="x",
                after=self.events_button
            )
            self.events_button.configure(text="▣   Etkinlikler     −")

        self.events_expanded = not self.events_expanded

    def _toggle_clubs(self):
        if self.clubs_expanded:
            self.clubs_submenu.pack_forget()
            self.clubs_button.configure(text="♧   Kulüpler     +")
        else:
            self.clubs_submenu.pack(
                fill="x",
                after=self.clubs_button
            )
            self.clubs_button.configure(text="♧   Kulüpler     −")

        self.clubs_expanded = not self.clubs_expanded
