
import customtkinter as ctk

from ui.theme import COLORS, FONTS


class ClubCard(ctk.CTkFrame):
    def __init__(self, master, club, on_join=None, **kwargs):
        super().__init__(
            master,
            fg_color=COLORS["card_bg"],
            border_color=COLORS["card_border"],
            border_width=1,
            corner_radius=12,
            **kwargs
        )

        self.club = club
        self.on_join = on_join
        self.details_visible = False

        self.grid_columnconfigure(0, weight=1)

        # Başlık ve açma-kapama oku
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=14,
            pady=12
        )
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text=club.get("name", "Kulüp"),
            font=("Helvetica", 15, "bold"),
            text_color=COLORS["text_dark"],
            anchor="w",
            justify="left",
            wraplength=220
        ).grid(
            row=0,
            column=0,
            sticky="ew",
            padx=(0, 5)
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

        # Açılır detay alanı
        self.details_frame = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        self.details_frame.grid_columnconfigure(0, weight=1)

        if club.get("role"):
            ctk.CTkLabel(
                self.details_frame,
                text=f'Pozisyon: {club["role"]}',
                font=FONTS["label"],
                text_color=COLORS["accent_text"],
                anchor="w"
            ).grid(
                row=0,
                column=0,
                sticky="ew",
                padx=14,
                pady=(5, 8)
            )

        # Açıklamanın üstünde kulübün kısa bilgileri
        info_text = (
            f'🗓 Kuruluş Tarihi: {club.get("founded_date", "Belirtilmedi")}\n'
            f'✔ Geçmiş Etkinlik: {club.get("past_events", 0)}\n'
            f'📅 Yaklaşan Etkinlik: {club.get("upcoming_events", 0)}'
        )

        ctk.CTkLabel(
            self.details_frame,
            text=info_text,
            font=FONTS["small"],
            text_color=COLORS["text_muted"],
            anchor="w",
            justify="left",
            wraplength=250
        ).grid(
            row=1,
            column=0,
            sticky="ew",
            padx=14,
            pady=5
        )

        description = club.get("description") or "Açıklama bulunmuyor."

        ctk.CTkLabel(
            self.details_frame,
            text=description,
            font=FONTS["small"],
            text_color=COLORS["text_muted"],
            anchor="w",
            justify="left",
            wraplength=250
        ).grid(
            row=2,
            column=0,
            sticky="ew",
            padx=14,
            pady=(5, 12)
        )

        # Yalnızca keşfedilen kulüplerde katıl butonu gösterilir.
        if self.on_join is not None:
            ctk.CTkButton(
                self.details_frame,
                text="Kulübe Katıl",
                height=34,
                fg_color=COLORS["primary"],
                hover_color=COLORS["primary_hover"],
                text_color=COLORS["on_primary"],
                command=lambda: self.on_join(self.club)
            ).grid(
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
                row=1,
                column=0,
                sticky="ew",
                pady=(0, 2)
            )
            self.toggle_button.configure(text="⌃")
            self.details_visible = True
