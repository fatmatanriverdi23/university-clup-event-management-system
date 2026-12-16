
import customtkinter as ctk

from ui.components.dialogs import ConfirmDialog
from ui.theme import COLORS, FONTS


class AnnouncementCard(ctk.CTkFrame):
    def __init__(self, master, announcement, on_register=None, **kwargs):
        super().__init__(
            master,
            fg_color=COLORS["card_bg"],
            border_color=COLORS["card_border"],
            border_width=1,
            corner_radius=12,
            **kwargs
        )

        self.announcement = announcement
        self.on_register = on_register

        self.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            self,
            text=announcement.get("title", "Duyuru"),
            font=("Helvetica", 16, "bold"),
            text_color=COLORS["text_dark"],
            anchor="w"
        ).grid(row=0, column=0, sticky="ew", padx=18, pady=(16, 6))

        ctk.CTkLabel(
            self,
            text=(
                f'{announcement.get("club", "")}   •   '
                f'{announcement.get("date", "")}'
            ),
            font=FONTS["small"],
            text_color=COLORS["accent_text"],
            anchor="w"
        ).grid(row=1, column=0, sticky="ew", padx=18, pady=3)

        ctk.CTkLabel(
            self,
            text=announcement.get("description", ""),
            font=FONTS["small"],
            text_color=COLORS["text_muted"],
            anchor="w",
            justify="left",
            wraplength=650
        ).grid(row=2, column=0, sticky="ew", padx=18, pady=(8, 10))

        event = announcement.get("event")

        if event is not None and on_register is not None:
            registered = event.get("status") in ("Katılacağım", "Katıldım")

            self.register_button = ctk.CTkButton(
                self,
                text="Kaydoldunuz" if registered else "Kaydol",
                width=125,
                height=34,
                fg_color=COLORS["success"] if registered else COLORS["primary"],
                hover_color=COLORS["success"] if registered else COLORS["primary_hover"],
                text_color=COLORS["text_light"] if registered else COLORS["on_primary"],
                state="disabled" if registered else "normal",
                command=lambda: self._show_confirmation(event)
            )

            self.register_button.grid(
                row=3,
                column=0,
                sticky="e",
                padx=18,
                pady=(0, 16)
            )

    def _show_confirmation(self, event):
        if event.get("status") in ("Katılacağım", "Katıldım"):
            return

        time_text = "" if event.get("time", "-") == "-" else f' saat {event["time"]}'
        ConfirmDialog(
            self.winfo_toplevel(),
            "Etkinlik Kaydı",
            f'{event["date"]}{time_text} tarihinde gerçekleşecek '
            f'"{event["name"]}" etkinliğine kaydolmak istiyor musunuz?',
            on_confirm=lambda: self._confirm_registration(event),
            confirm_text="Evet, Kaydol",
        )

    def _confirm_registration(self, event):
        if self.on_register:
            self.on_register(event)
