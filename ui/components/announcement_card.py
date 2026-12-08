
# ui/components/announcement_card.py

import customtkinter as ctk
from ui.theme import COLORS, FONTS


class AnnouncementCard(ctk.CTkFrame):
    def __init__(self, master, announcement, **kwargs):
        super().__init__(
            master,
            fg_color=COLORS["card_bg"],
            border_color=COLORS["card_border"],
            border_width=1,
            corner_radius=12,
            **kwargs
        )

        ctk.CTkLabel(
            self,
            text=announcement["title"],
            font=("Helvetica", 16, "bold"),
            text_color=COLORS["text_dark"],
            anchor="w",
        ).pack(fill="x", padx=18, pady=(16, 6))

        ctk.CTkLabel(
            self,
            text=(
                f"{announcement['club']}   •   "
                f"{announcement['date']}"
            ),
            font=FONTS["small"],
            text_color=COLORS["primary"],
            anchor="w",
        ).pack(fill="x", padx=18, pady=3)

        ctk.CTkLabel(
            self,
            text=announcement["description"],
            font=FONTS["small"],
            text_color=COLORS["text_muted"],
            anchor="w",
            justify="left",
            wraplength=650,
        ).pack(fill="x", padx=18, pady=(8, 18))
