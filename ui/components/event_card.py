
import customtkinter as ctk

from ui.theme import COLORS, FONTS


class EventCard(ctk.CTkFrame):
    def __init__(self, master, event, on_register=None, **kwargs):
        super().__init__(
            master,
            fg_color=COLORS["card_bg"],
            border_color=COLORS["card_border"],
            border_width=1,
            corner_radius=12,
            **kwargs
        )

        self.event = event
        self.on_register = on_register
        self.details_visible = False

        self.grid_columnconfigure(0, weight=1)

        # Kartın başlık alanı
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=14,
            pady=(13, 8)
        )
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text=event.get("name", "Etkinlik"),
            font=("Helvetica", 14, "bold"),
            text_color=COLORS["text_dark"],
            anchor="w",
            justify="left",
            wraplength=230
        ).grid(
            row=0,
            column=0,
            sticky="ew",
            padx=(0, 6)
        )

        self.toggle_button = ctk.CTkButton(
            header,
            text="⌄",
            width=30,
            height=30,
            corner_radius=8,
            fg_color="transparent",
            hover_color=COLORS["card_border"],
            text_color=COLORS["text_dark"],
            font=("Helvetica", 20, "bold"),
            command=self._toggle_details
        )
        self.toggle_button.grid(row=0, column=1, sticky="e")

        # Kulüp adı
        ctk.CTkLabel(
            self,
            text=event.get("club", ""),
            font=FONTS["small"],
            text_color=COLORS["accent_text"],
            anchor="w"
        ).grid(
            row=1,
            column=0,
            sticky="ew",
            padx=14,
            pady=(0, 12)
        )

        # Açılır detay alanı: Başlangıçta gizli
        self.details_frame = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        self.details_frame.grid_columnconfigure(0, weight=1)

        details = (
            f'📅 Tarih: {event.get("date", "-")}\n'
            f'🕒 Saat: {event.get("time", "-")}\n'
            f'📍 Yer: {event.get("location", "-")}'
        )

        ctk.CTkLabel(
            self.details_frame,
            text=details,
            font=FONTS["small"],
            text_color=COLORS["text_muted"],
            anchor="w",
            justify="left",
            wraplength=260
        ).grid(
            row=0,
            column=0,
            sticky="ew",
            padx=14,
            pady=(5, 4)
        )

        # Yerin altında: etkinliğin aktif mi iptal mi olduğu
        # (geçmiş etkinliklerde gösterilmez)
        event_status = event.get("event_status", "Aktif Etkinlik")
        is_cancelled = event_status == "Etkinlik İptal Edildi"

        if not event.get("is_past"):
            ctk.CTkLabel(
                self.details_frame,
                text=("✖ " if is_cancelled else "● ") + event_status,
                font=("Helvetica", 11, "bold"),
                text_color=COLORS["error"] if is_cancelled else COLORS["success"],
                anchor="w"
            ).grid(
                row=1,
                column=0,
                sticky="w",
                padx=14,
                pady=(0, 8)
            )

        self.status_label = ctk.CTkLabel(
            self.details_frame,
            text=f'Durum: {event.get("status", "-")}',
            font=FONTS["small"],
            text_color=COLORS["success"],
            anchor="w"
        )
        self.status_label.grid(
            row=2,
            column=0,
            sticky="w",
            padx=14,
            pady=(0, 10)
        )

        # Sadece henüz kayıt olmayan etkinliklerde Kaydol butonu
        if (
            event.get("status") not in ("Katılacağım", "Katıldım")
            and self.on_register is not None
        ):
            self.register_button = ctk.CTkButton(
                self.details_frame,
                text="Kaydol",
                height=34,
                fg_color=COLORS["primary"],
                hover_color=COLORS["primary_hover"],
                text_color=COLORS["on_primary"],
                command=lambda: self.on_register(self.event)
            )
            self.register_button.grid(
                row=3,
                column=0,
                sticky="ew",
                padx=14,
                pady=(0, 14)
            )

    def _toggle_details(self):
        if self.details_visible:
            self.details_frame.grid_remove()
            self.toggle_button.configure(text="⌄")
            self.details_visible = False
        else:
            self.details_frame.grid(
                row=2,
                column=0,
                sticky="ew",
                padx=0,
                pady=(0, 2)
            )
            self.toggle_button.configure(text="⌃")
            self.details_visible = True
