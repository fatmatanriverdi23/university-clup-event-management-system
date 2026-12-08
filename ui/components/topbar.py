
# ui/components/topbar.py

import customtkinter as ctk
from ui.theme import COLORS, FONTS


class Topbar(ctk.CTkFrame):
    def __init__(self, master, member_name, **kwargs):
        super().__init__(
            master,
            fg_color=COLORS["card_bg"],
            corner_radius=0,
            height=76,
            **kwargs
        )

        self.pack_propagate(False)

        ctk.CTkLabel(
            self,
            text="Öğrenci Kulüp Portalı",
            font=("Helvetica", 17, "bold"),
            text_color=COLORS["text_dark"],
        ).pack(side="left", padx=28)

        ctk.CTkLabel(
            self,
            text=f"Merhaba, {member_name}",
            font=FONTS["label"],
            text_color=COLORS["text_muted"],
        ).pack(side="right", padx=28)
