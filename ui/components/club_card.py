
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

        self.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            self,
            text=club.get("name", "Kulüp"),
            font=("Helvetica", 17, "bold"),
            text_color=COLORS["text_dark"],
            anchor="w"
        ).grid(row=0, column=0, sticky="ew", padx=18, pady=(18, 8))

        role = club.get("role", "Henüz üye değilsiniz")

        ctk.CTkLabel(
            self,
            text=f"Pozisyon: {role}" if club.get("role") else role,
            font=FONTS["label"],
            text_color=COLORS["primary"],
            anchor="w"
        ).grid(row=1, column=0, sticky="ew", padx=18, pady=4)

        ctk.CTkLabel(
            self,
            text=f'📍 {club.get("location") or "Konum bilgisi bulunmuyor"}',
            font=FONTS["small"],
            text_color=COLORS["text_muted"],
            anchor="w"
        ).grid(row=2, column=0, sticky="ew", padx=18, pady=4)

        ctk.CTkLabel(
            self,
            text=club.get("description", ""),
            font=FONTS["small"],
            text_color=COLORS["text_muted"],
            anchor="w",
            wraplength=600,
            justify="left"
        ).grid(row=3, column=0, sticky="ew", padx=18, pady=(8, 10))

        if on_join is not None:
            self.join_button = ctk.CTkButton(
                self,
                text="Kulübe Katıl",
                width=125,
                height=34,
                fg_color=COLORS["primary"],
                hover_color=COLORS["primary_hover"],
                command=self._show_confirmation
            )

            self.join_button.grid(
                row=4,
                column=0,
                sticky="e",
                padx=18,
                pady=(0, 16)
            )

    def _show_confirmation(self):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Kulüp Katılımı")
        dialog.geometry("400x210")
        dialog.resizable(False, False)
        dialog.transient(self.winfo_toplevel())
        dialog.grab_set()

        ctk.CTkLabel(
            dialog,
            text="Kulübe katılmak istiyor musunuz?",
            font=("Helvetica", 16, "bold"),
            text_color=COLORS["text_dark"]
        ).pack(pady=(25, 15))

        ctk.CTkLabel(
            dialog,
            text=f'"{self.club["name"]}" kulübüne katılım başvurusu oluşturulacak.',
            font=FONTS["input"],
            text_color=COLORS["text_dark"],
            wraplength=340,
            justify="center"
        ).pack(padx=20, pady=10)

        buttons = ctk.CTkFrame(dialog, fg_color="transparent")
        buttons.pack(pady=18)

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
            text="Evet, Katıl",
            width=120,
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            command=lambda: self._confirm_join(dialog)
        ).pack(side="left", padx=8)

    def _confirm_join(self, dialog):
        dialog.destroy()

        if self.on_join:
            self.on_join(self.club)
