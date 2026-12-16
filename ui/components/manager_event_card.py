# ui/components/manager_event_card.py
from datetime import datetime, date
import customtkinter as ctk
from ui.theme import COLORS, FONTS


def is_event_past(event: dict) -> bool:
    """Etkinlik geçmiş mi? (kategori ya da tarihe göre)"""
    if event.get("category") == "Geçmiş":
        return True
    raw_date = str(event.get("date") or "").strip()
    for fmt in ("%d.%m.%Y", "%Y-%m-%d"):
        try:
            parsed = datetime.strptime(raw_date, fmt).date()
            return parsed < date.today()
        except ValueError:
            continue
    return False


class ManagerEventCard(ctk.CTkFrame):
    """
    Yönetici görünümü için özel etkinlik kartı.
    Yaklaşan etkinliklerde 'Katılımcıları Görüntüle', geçmiş etkinliklerde
    'Katılanları Gir' butonu gösterir.
    """

    def __init__(self, master, event: dict, on_open_attendance=None, on_edit=None, **kwargs):
        super().__init__(
            master,
            fg_color=COLORS["card_bg"],
            border_color=COLORS["card_border"],
            border_width=1,
            corner_radius=12,
            **kwargs,
        )
        self.event = event
        self.on_open_attendance = on_open_attendance
        self.on_edit = on_edit
        self.desc_visible = False
        self.is_past = is_event_past(event)
        self.is_cancelled = event.get("status") == "İptal"

        self.grid_columnconfigure(0, weight=1)
        self._build_card()

    def _build_card(self):
        # 1. Üst Başlık: Etkinlik Adı
        ctk.CTkLabel(
            self,
            text=self.event.get("name", "Etkinlik"),
            font=("Helvetica", 15, "bold"),
            text_color=COLORS["text_dark"],
            anchor="w",
            justify="left",
            wraplength=250,
        ).grid(row=0, column=0, sticky="ew", padx=14, pady=(14, 2))

        # 2. Kulüp Adı
        ctk.CTkLabel(
            self,
            text=self.event.get("club", ""),
            font=FONTS["small"],
            text_color=COLORS["accent_text"],
            anchor="w",
            justify="left",
            wraplength=250,
        ).grid(row=1, column=0, sticky="ew", padx=14, pady=(0, 10))

        # 3. Etkinlik Türü (Tarih, Saat, Yer üstünde)
        event_type = (self.event.get("event_type") or "").strip()
        type_row = ctk.CTkFrame(self, fg_color="transparent")
        type_row.grid(row=2, column=0, sticky="ew", padx=14, pady=(0, 6))
        type_row.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            type_row,
            text="Etkinlik Türü:",
            font=("Helvetica", 11, "bold"),
            text_color=COLORS["text_dark"],
            anchor="w",
        ).grid(row=0, column=0, sticky="w", padx=(0, 6))

        ctk.CTkLabel(
            type_row,
            text=event_type,
            font=FONTS["small"],
            text_color=COLORS["text_muted"],
            anchor="w",
            wraplength=150,
        ).grid(row=0, column=1, sticky="w")

        # 4. Tarih, Saat, Yer
        meta_text = (
            f"📅 Tarih: {self.event.get('date', '-')}\n"
            f"🕒 Saat: {self.event.get('time', '-')}\n"
            f"📍 Yer: {self.event.get('location', '-')}"
        )
        ctk.CTkLabel(
            self,
            text=meta_text,
            font=FONTS["small"],
            text_color=COLORS["text_muted"],
            anchor="w",
            justify="left",
            wraplength=250,
        ).grid(row=3, column=0, sticky="ew", padx=14, pady=(0, 6))

        # 5. Kontenjan (Tarih, Saat, Yer altında)
        capacity = str(self.event.get("capacity") or "").strip()
        cap_row = ctk.CTkFrame(self, fg_color="transparent")
        cap_row.grid(row=4, column=0, sticky="ew", padx=14, pady=(0, 10))
        cap_row.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            cap_row,
            text="Kontenjan:",
            font=("Helvetica", 11, "bold"),
            text_color=COLORS["text_dark"],
            anchor="w",
        ).grid(row=0, column=0, sticky="w", padx=(0, 6))

        ctk.CTkLabel(
            cap_row,
            text=capacity,
            font=FONTS["small"],
            text_color=COLORS["text_muted"],
            anchor="w",
        ).grid(row=0, column=1, sticky="w")

        # Etkinlik durumu (Aktif / İptal Edildi). Geçmiş etkinliklerde gösterilmez;
        # yalnızca iptal edilmiş geçmiş etkinliklerde neden yoklama olmadığı anlaşılsın diye gösterilir.
        if not self.is_past or self.is_cancelled:
            ctk.CTkLabel(
                cap_row,
                text="Durum:",
                font=("Helvetica", 11, "bold"),
                text_color=COLORS["text_dark"],
                anchor="w",
            ).grid(row=1, column=0, sticky="w", padx=(0, 6), pady=(4, 0))

            ctk.CTkLabel(
                cap_row,
                text="Etkinlik İptal Edildi" if self.is_cancelled else "Aktif Etkinlik",
                font=("Helvetica", 11, "bold"),
                text_color=COLORS["error"] if self.is_cancelled else COLORS["success"],
                anchor="w",
            ).grid(row=1, column=1, sticky="w", pady=(4, 0))

        # Ayırıcı çizgi
        ctk.CTkFrame(self, height=1, fg_color=COLORS["card_border"]).grid(
            row=5, column=0, sticky="ew", padx=14, pady=(0, 8)
        )

        # 6. Oka tıklanınca açılan Açıklama kutusu
        desc_header = ctk.CTkFrame(self, fg_color="transparent")
        desc_header.grid(row=6, column=0, sticky="ew", padx=14, pady=(0, 4))
        desc_header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            desc_header,
            text="Açıklama",
            font=("Helvetica", 12, "bold"),
            text_color=COLORS["text_dark"],
            anchor="w",
        ).grid(row=0, column=0, sticky="w")

        self.arrow_btn = ctk.CTkButton(
            desc_header,
            text="⌄",
            width=28,
            height=26,
            corner_radius=6,
            fg_color="transparent",
            hover_color=COLORS["card_border"],
            text_color=COLORS["text_dark"],
            font=("Helvetica", 16, "bold"),
            command=self._toggle_description,
        )
        self.arrow_btn.grid(row=0, column=1, sticky="e")

        self.desc_box = ctk.CTkFrame(
            self,
            fg_color=COLORS["main_bg"],
            border_color=COLORS["card_border"],
            border_width=1,
            corner_radius=8,
        )
        self.desc_box.grid_columnconfigure(0, weight=1)

        desc_content = (self.event.get("description") or "").strip()
        if not desc_content:
            desc_content = "Bu etkinlik için açıklama girilmemiş."

        ctk.CTkLabel(
            self.desc_box,
            text=desc_content,
            font=FONTS["small"],
            text_color=COLORS["text_dark"],
            anchor="w",
            justify="left",
            wraplength=235,
        ).grid(row=0, column=0, sticky="ew", padx=10, pady=8)

        # 7. Sağ alt köşede duruma göre buton
        footer = ctk.CTkFrame(self, fg_color="transparent")
        footer.grid(row=8, column=0, sticky="ew", padx=14, pady=(10, 14))
        footer.grid_columnconfigure(0, weight=1)

        # İptal edilen etkinlik gerçekleşmediği için yoklama girilmez
        action_text = (
            "Katılanları Gir"
            if self.is_past and not self.is_cancelled
            else "Katılımcıları Görüntüle"
        )

        ctk.CTkButton(
            footer,
            text=action_text,
            height=34,
            corner_radius=8,
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            text_color=COLORS["on_primary"],
            font=FONTS["button"],
            command=lambda: self.on_open_attendance(self.event)
            if self.on_open_attendance
            else None,
        ).grid(row=0, column=1, sticky="ew")

        # Yalnızca yaklaşan etkinlikler düzenlenebilir
        if not self.is_past and not self.is_cancelled and self.on_edit:
            ctk.CTkButton(
                footer,
                text="Düzenle",
                height=34,
                corner_radius=8,
                fg_color=COLORS["primary"],
                hover_color=COLORS["primary_hover"],
                text_color=COLORS["on_primary"],
                font=FONTS["button"],
                command=lambda: self.on_edit(self.event),
            ).grid(row=1, column=1, sticky="ew", pady=(8, 0))

    def _toggle_description(self):
        if self.desc_visible:
            self.desc_box.grid_remove()
            self.arrow_btn.configure(text="⌄")
            self.desc_visible = False
        else:
            self.desc_box.grid(row=7, column=0, sticky="ew", padx=14, pady=(0, 6))
            self.arrow_btn.configure(text="⌃")
            self.desc_visible = True