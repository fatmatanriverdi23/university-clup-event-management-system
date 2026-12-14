import customtkinter as ctk
from ui.theme import COLORS, FONTS


def create_event_in_db(club_id: int, event_payload: dict) -> dict:
    """
    İleride SQL Server ETKINLIK INSERT sorgusuyla değiştirilecek fonksiyon.
    Şimdilik yeni etkinlik kaydını oluşturup geri döndürür.
    """
    _ = club_id
    created = dict(event_payload)
    created.setdefault("id", 900)
    created.setdefault("participants", [])
    return created


class EventCreatePage(ctk.CTkFrame):
    def __init__(
        self,
        master,
        club_id: int = 1,
        club_name: str = "Bilgisayar ve Yapay Zeka Kulübü",
        on_event_created=None,
        **kwargs,
    ):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.club_id = club_id
        self.club_name = club_name
        self.on_event_created = on_event_created

        self.grid_columnconfigure(0, weight=1)
        self._build_ui()

    def _build_ui(self):
        # Sayfa başlığı
        ctk.CTkLabel(
            self,
            text="Yeni Etkinlik Oluştur",
            font=FONTS["page_title"],
            text_color=COLORS["text_dark"],
            anchor="w",
        ).grid(row=0, column=0, sticky="ew", pady=(0, 4))

        ctk.CTkLabel(
            self,
            text="Kulübünüz için yaklaşan veya geçmiş bir etkinlik kaydı oluşturun.",
            font=FONTS["page_sub"],
            text_color=COLORS["text_muted"],
            anchor="w",
        ).grid(row=1, column=0, sticky="ew", pady=(0, 20))

        # Form kartı (MemberView kart diliyle uyumlu)
        form_card = ctk.CTkFrame(
            self,
            fg_color=COLORS["card_bg"],
            border_color=COLORS["card_border"],
            border_width=1,
            corner_radius=12,
        )
        form_card.grid(row=2, column=0, sticky="ew")
        form_card.grid_columnconfigure(0, weight=1)
        form_card.grid_columnconfigure(1, weight=1)

        # Etkinlik Adı
        ctk.CTkLabel(
            form_card,
            text="Etkinlik Adı",
            font=("Helvetica", 12, "bold"),
            text_color=COLORS["text_dark"],
            anchor="w",
        ).grid(row=0, column=0, columnspan=2, sticky="ew", padx=22, pady=(20, 6))

        self.name_entry = ctk.CTkEntry(
            form_card,
            placeholder_text="Örn: Python ve Veri Yapıları Atölyesi",
            height=36,
            corner_radius=8,
            fg_color="#F8FAFC",
            border_color=COLORS["card_border"],
            border_width=1,
            text_color=COLORS["text_dark"],
            font=("Helvetica", 12),
        )
        self.name_entry.grid(row=1, column=0, columnspan=2, sticky="ew", padx=22, pady=(0, 14))

        # Tarih ve Saat
        ctk.CTkLabel(
            form_card,
            text="Tarih (GG.AA.YYYY)",
            font=("Helvetica", 12, "bold"),
            text_color=COLORS["text_dark"],
            anchor="w",
        ).grid(row=2, column=0, sticky="ew", padx=(22, 10), pady=(0, 6))

        ctk.CTkLabel(
            form_card,
            text="Saat",
            font=("Helvetica", 12, "bold"),
            text_color=COLORS["text_dark"],
            anchor="w",
        ).grid(row=2, column=1, sticky="ew", padx=(10, 22), pady=(0, 6))

        self.date_entry = ctk.CTkEntry(
            form_card,
            placeholder_text="Örn: 24.12.2026",
            height=36,
            corner_radius=8,
            fg_color="#F8FAFC",
            border_color=COLORS["card_border"],
            border_width=1,
            text_color=COLORS["text_dark"],
            font=("Helvetica", 12),
        )
        self.date_entry.grid(row=3, column=0, sticky="ew", padx=(22, 10), pady=(0, 14))

        self.time_entry = ctk.CTkEntry(
            form_card,
            placeholder_text="Örn: 14:00",
            height=36,
            corner_radius=8,
            fg_color="#F8FAFC",
            border_color=COLORS["card_border"],
            border_width=1,
            text_color=COLORS["text_dark"],
            font=("Helvetica", 12),
        )
        self.time_entry.grid(row=3, column=1, sticky="ew", padx=(10, 22), pady=(0, 14))

        # Yer ve Kategori (Yaklaşan / Geçmiş)
        ctk.CTkLabel(
            form_card,
            text="Etkinlik Yeri",
            font=("Helvetica", 12, "bold"),
            text_color=COLORS["text_dark"],
            anchor="w",
        ).grid(row=4, column=0, sticky="ew", padx=(22, 10), pady=(0, 6))

        ctk.CTkLabel(
            form_card,
            text="Etkinlik Türü",
            font=("Helvetica", 12, "bold"),
            text_color=COLORS["text_dark"],
            anchor="w",
        ).grid(row=4, column=1, sticky="ew", padx=(10, 22), pady=(0, 6))

        self.location_entry = ctk.CTkEntry(
            form_card,
            placeholder_text="Örn: Teknoloji Fakültesi Konferans Salonu",
            height=36,
            corner_radius=8,
            fg_color="#F8FAFC",
            border_color=COLORS["card_border"],
            border_width=1,
            text_color=COLORS["text_dark"],
            font=("Helvetica", 12),
        )
        self.location_entry.grid(row=5, column=0, sticky="ew", padx=(22, 10), pady=(0, 14))

        self.category_var = ctk.StringVar(value="Yaklaşan")
        ctk.CTkOptionMenu(
            form_card,
            values=["Yaklaşan", "Geçmiş"],
            variable=self.category_var,
            height=36,
            corner_radius=8,
            fg_color="#F8FAFC",
            button_color="#CBD5E1",
            button_hover_color="#94A3B8",
            dropdown_fg_color="#FFFFFF",
            dropdown_text_color=COLORS["text_dark"],
            text_color=COLORS["text_dark"],
            font=("Helvetica", 12),
        ).grid(row=5, column=1, sticky="ew", padx=(10, 22), pady=(0, 14))

        # Açıklama
        ctk.CTkLabel(
            form_card,
            text="Etkinlik Açıklaması",
            font=("Helvetica", 12, "bold"),
            text_color=COLORS["text_dark"],
            anchor="w",
        ).grid(row=6, column=0, columnspan=2, sticky="ew", padx=22, pady=(0, 6))

        self.desc_box = ctk.CTkTextbox(
            form_card,
            height=105,
            corner_radius=8,
            fg_color="#F8FAFC",
            border_color=COLORS["card_border"],
            border_width=1,
            text_color=COLORS["text_dark"],
            font=("Helvetica", 12),
            wrap="word",
        )
        self.desc_box.grid(row=7, column=0, columnspan=2, sticky="ew", padx=22, pady=(0, 14))

        # Geri bildirim mesajı
        self.feedback_label = ctk.CTkLabel(
            form_card,
            text="",
            font=("Helvetica", 12, "bold"),
            text_color=COLORS["success"],
            anchor="w",
        )
        self.feedback_label.grid(row=8, column=0, sticky="ew", padx=22, pady=(0, 18))

        # Kaydet butonu
        ctk.CTkButton(
            form_card,
            text="Etkinliği Kaydet",
            height=38,
            width=165,
            corner_radius=8,
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            text_color=COLORS["text_light"],
            font=("Helvetica", 12, "bold"),
            command=self._submit,
        ).grid(row=8, column=1, sticky="e", padx=22, pady=(0, 18))

    def _submit(self):
        name = self.name_entry.get().strip()
        date_str = self.date_entry.get().strip() or "30.12.2026"
        time_str = self.time_entry.get().strip() or "15:00"
        location = self.location_entry.get().strip() or "Marmara Üniversitesi"
        category = self.category_var.get()
        description = self.desc_box.get("1.0", "end").strip()

        if not name:
            self.feedback_label.configure(
                text="Lütfen bir etkinlik adı girin.",
                text_color="#DC2626",
            )
            return

        payload = {
            "name": name,
            "club": self.club_name,
            "date": date_str,
            "time": time_str,
            "location": location,
            "category": category,
            "status": "Tamamlandı" if category == "Geçmiş" else "Aktif",
            "description": description,
            "participants": [],
        }

        saved_event = create_event_in_db(self.club_id, payload)
        self.feedback_label.configure(
            text="Etkinlik başarıyla oluşturuldu.",
            text_color=COLORS["success"],
        )

        self.name_entry.delete(0, "end")
        self.desc_box.delete("1.0", "end")

        if self.on_event_created:
            self.on_event_created(saved_event)