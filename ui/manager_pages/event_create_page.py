from datetime import datetime, date
import customtkinter as ctk
from ui.theme import COLORS, FONTS
from repositories.manager_repository import ManagerRepository


EVENT_TYPES = [
    "Eğitim",
    "Atölye",
    "Seminer",
    "Konferans",
    "Panel",
    "Söyleşi",
    "Yarışma",
    "Turnuva",
    "Sergi",
    "Gezi",
    "Sosyal",
]


class EventCreatePage(ctk.CTkFrame):
    def __init__(
        self,
        master,
        club_id: int = 1,
        on_event_created=None,
        **kwargs,
    ):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.club_id = club_id
        self.on_event_created = on_event_created
        self.repo = ManagerRepository()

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
            text="Saat (SS:DD)",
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
            height=36,
            corner_radius=8,
            fg_color="#F8FAFC",
            border_color=COLORS["card_border"],
            border_width=1,
            text_color=COLORS["text_dark"],
            font=("Helvetica", 12),
        )
        self.time_entry.grid(row=3, column=1, sticky="ew", padx=(10, 22), pady=(0, 14))

        # Yer ve Etkinlik Türü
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
            height=36,
            corner_radius=8,
            fg_color="#F8FAFC",
            border_color=COLORS["card_border"],
            border_width=1,
            text_color=COLORS["text_dark"],
            font=("Helvetica", 12),
        )
        self.location_entry.grid(row=5, column=0, sticky="ew", padx=(22, 10), pady=(0, 14))

        self.type_var = ctk.StringVar(value=EVENT_TYPES[0])
        ctk.CTkComboBox(
            form_card,
            values=EVENT_TYPES,
            variable=self.type_var,
            border_color=COLORS["card_border"],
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

        # Kontenjan
        ctk.CTkLabel(
            form_card,
            text="Kontenjan (isteğe bağlı)",
            font=("Helvetica", 12, "bold"),
            text_color=COLORS["text_dark"],
            anchor="w",
        ).grid(row=6, column=0, sticky="ew", padx=(22, 10), pady=(0, 6))

        self.capacity_entry = ctk.CTkEntry(
            form_card,
            height=36,
            corner_radius=8,
            fg_color="#F8FAFC",
            border_color=COLORS["card_border"],
            border_width=1,
            text_color=COLORS["text_dark"],
            font=("Helvetica", 12),
        )
        self.capacity_entry.grid(row=7, column=0, sticky="ew", padx=(22, 10), pady=(0, 14))

        # Açıklama
        ctk.CTkLabel(
            form_card,
            text="Etkinlik Açıklaması",
            font=("Helvetica", 12, "bold"),
            text_color=COLORS["text_dark"],
            anchor="w",
        ).grid(row=8, column=0, columnspan=2, sticky="ew", padx=22, pady=(0, 6))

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
        self.desc_box.grid(row=9, column=0, columnspan=2, sticky="ew", padx=22, pady=(0, 14))

        # Geri bildirim mesajı
        self.feedback_label = ctk.CTkLabel(
            form_card,
            text="",
            font=("Helvetica", 12, "bold"),
            text_color=COLORS["success"],
            anchor="w",
        )
        self.feedback_label.grid(row=10, column=0, sticky="ew", padx=22, pady=(0, 18))

        # Kaydet butonu
        ctk.CTkButton(
            form_card,
            text="Etkinliği Kaydet",
            height=38,
            width=165,
            corner_radius=8,
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            text_color=COLORS["on_primary"],
            font=("Helvetica", 12, "bold"),
            command=self._submit,
        ).grid(row=10, column=1, sticky="e", padx=22, pady=(0, 18))

    def _show_error(self, message: str):
        self.feedback_label.configure(text=message, text_color="#DC2626")

    def _submit(self):
        name = self.name_entry.get().strip()
        date_str = self.date_entry.get().strip()
        time_str = self.time_entry.get().strip().replace(".", ":")
        capacity_str = self.capacity_entry.get().strip()
        location = self.location_entry.get().strip()
        event_type = self.type_var.get().strip()
        description = self.desc_box.get("1.0", "end").strip()

        if not name:
            self._show_error("Lütfen bir etkinlik adı girin.")
            return

        try:
            event_date = datetime.strptime(date_str, "%d.%m.%Y").date()
        except ValueError:
            self._show_error("Tarihi GG.AA.YYYY biçiminde girin (örn: 24.12.2026).")
            return

        try:
            event_time = datetime.strptime(time_str, "%H:%M").time()
        except ValueError:
            self._show_error("Saati SS:DD biçiminde girin (örn: 14:30).")
            return

        capacity = None
        if capacity_str:
            if not capacity_str.isdigit() or int(capacity_str) <= 0:
                self._show_error("Kontenjan pozitif bir tam sayı olmalıdır.")
                return
            capacity = int(capacity_str)

        if not location:
            self._show_error("Lütfen etkinlik yerini girin.")
            return

        try:
            event_id = self.repo.create_event(
                club_id=self.club_id,
                name=name,
                event_date=event_date,
                event_time=event_time,
                location=location,
                event_type=event_type,
                capacity=capacity,
                description=description,
            )
        except ValueError as exc:
            self._show_error(str(exc))
            return
        except Exception as exc:
            self._show_error(f"Etkinlik kaydedilemedi: {exc}")
            return

        self.feedback_label.configure(
            text="Etkinlik başarıyla oluşturuldu.",
            text_color=COLORS["success"],
        )

        for entry in (
            self.name_entry,
            self.date_entry,
            self.time_entry,
            self.capacity_entry,
            self.location_entry,
        ):
            entry.delete(0, "end")
        self.desc_box.delete("1.0", "end")

        if self.on_event_created:
            self.on_event_created({
                "id": event_id,
                "name": name,
                "category": "Geçmiş" if event_date < date.today() else "Yaklaşan",
                "time": event_time.strftime("%H:%M"),
            })
