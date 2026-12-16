
import customtkinter as ctk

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

        dialog = ctk.CTkToplevel(self)
        dialog.title("Etkinlik Kaydı")
        dialog.geometry("420x260")
        dialog.resizable(False, False)
        dialog.transient(self.winfo_toplevel())
        dialog.grab_set()

        ctk.CTkLabel(
            dialog,
            text="Etkinliğe kaydolmak istiyor musunuz?",
            font=("Helvetica", 16, "bold"),
            text_color=COLORS["text_dark"]
        ).pack(pady=(24, 16))

        details = (
            f'Etkinlik: {event["name"]}\n'
            f'Tarih: {event["date"]}\n'
            f'Saat: {event["time"]}'
        )

        ctk.CTkLabel(
            dialog,
            text=details,
            font=FONTS["input"],
            text_color=COLORS["text_dark"],
            justify="left"
        ).pack(pady=8)

        buttons = ctk.CTkFrame(dialog, fg_color="transparent")
        buttons.pack(pady=20)

        ctk.CTkButton(
            buttons,
            text="Vazgeç",
            width=110,
            fg_color="#94A3B8",
            hover_color="#64748B",
            command=dialog.destroy
        ).pack(side="left", padx=8)

        ctk.CTkButton(
            buttons,
            text="Evet, Kaydol",
            width=130,
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            text_color=COLORS["on_primary"],
            command=lambda: self._confirm_registration(dialog, event)
        ).pack(side="left", padx=8)

    def _confirm_registration(self, dialog, event):
        dialog.destroy()

        if self.on_register:
            self.on_register(event)
