
# ui/components/event_card.py

import customtkinter as ctk
from ui.theme import COLORS, FONTS


class EventCard(ctk.CTkFrame):
    def __init__(self, master, event, **kwargs):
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
            text=event["name"],
            font=("Helvetica", 16, "bold"),
            text_color=COLORS["text_dark"],
            anchor="w",
        ).grid(row=0, column=0, padx=18, pady=(16, 5), sticky="ew")

        ctk.CTkLabel(
            self,
            text=event["club"],
            font=FONTS["small"],
            text_color=COLORS["primary"],
            anchor="w",
        ).grid(row=1, column=0, padx=18, sticky="ew")

        details = (
            f"📅 {event['date']}   •   {event['time']}\n"
            f"📍 {event['location']}"
        )

        ctk.CTkLabel(
            self,
            text=details,
            font=FONTS["small"],
            text_color=COLORS["text_muted"],
            anchor="w",
            justify="left",
        ).grid(row=2, column=0, padx=18, pady=12, sticky="ew")

        ctk.CTkLabel(
            self,
            text=event["status"],
            font=FONTS["small"],
            text_color=COLORS["success"],
        ).grid(row=3, column=0, padx=18, pady=(0, 15), sticky="w")
