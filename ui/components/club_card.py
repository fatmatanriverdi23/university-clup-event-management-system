
# ui/components/club_card.py

import customtkinter as ctk
from ui.theme import COLORS, FONTS


class ClubCard(ctk.CTkFrame):
    def __init__(self, master, club, **kwargs):
        super().__init__(
            master,
            fg_color=COLORS["card_bg"],
            border_color=COLORS["card_border"],
            border_width=1,
            corner_radius=12,
            **kwargs
        )

        self.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            self,
            text=club["name"],
            font=("Helvetica", 17, "bold"),
            text_color=COLORS["text_dark"],
            anchor="w",
        ).pack(fill="x", padx=18, pady=(18, 8))

        ctk.CTkLabel(
            self,
            text=f"Pozisyon: {club['role']}",
            font=FONTS["label"],
            text_color=COLORS["primary"],
            anchor="w",
        ).pack(fill="x", padx=18, pady=4)

        ctk.CTkLabel(
            self,
            text=f"📍 {club['location']}",
            font=FONTS["small"],
            text_color=COLORS["text_muted"],
            anchor="w",
        ).pack(fill="x", padx=18, pady=4)

        ctk.CTkLabel(
            self,
            text=club["description"],
            font=FONTS["small"],
            text_color=COLORS["text_muted"],
            anchor="w",
            wraplength=330,
            justify="left",
        ).pack(fill="x", padx=18, pady=(8, 18))
