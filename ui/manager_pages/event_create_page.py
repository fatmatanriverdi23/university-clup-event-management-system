from datetime import date
import customtkinter as ctk
from ui.theme import COLORS, FONTS
from ui.components.event_form import EventForm
from ui.components.dialogs import ConfirmDialog, friendly_error
from repositories.manager_repository import ManagerRepository


class EventCreatePage(ctk.CTkFrame):
    def __init__(
        self,
        master,
        club_id: int = 1,
        on_event_created=None,
        **kwargs,
    ):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.club_id = club_id
        self.on_event_created = on_event_created
        self.repo = ManagerRepository()

        self.grid_columnconfigure(0, weight=1)
        self._build_ui()

    def _build_ui(self):
        # Sayfa başlığı
        ctk.CTkLabel(
            self,
            text="Yeni Etkinlik Oluştur",
            font=FONTS["page_title"],
            text_color=COLORS["text_dark"],
            anchor="w",
        ).grid(row=0, column=0, sticky="ew", pady=(0, 4))

        ctk.CTkLabel(
            self,
            text="Kulübünüz için yaklaşan veya geçmiş bir etkinlik kaydı oluşturun.",
            font=FONTS["page_sub"],
            text_color=COLORS["text_muted"],
            anchor="w",
        ).grid(row=1, column=0, sticky="ew", pady=(0, 20))

        # Form kartı (düzenleme pop-up'ı ile ortak)
        self.form = EventForm(self)
        self.form.grid(row=2, column=0, sticky="ew")

        ctk.CTkButton(
            self.form.action_frame,
            text="Etkinliği Kaydet",
            height=38,
            width=165,
            corner_radius=8,
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            text_color=COLORS["on_primary"],
            font=("Helvetica", 12, "bold"),
            command=self._submit,
        ).pack(side="right")

    def _submit(self):
        # Hatalı alan varsa onay sormadan önce göster
        try:
            values = self.form.get_values()
        except ValueError as exc:
            self.form.show_error(str(exc))
            return

        self.form.show_success("")
        ConfirmDialog(
            self.winfo_toplevel(),
            title="Etkinliği Kaydet",
            message=f'"{values["name"]}" etkinliği oluşturulsun mu?',
            confirm_text="Kaydet",
            on_confirm=self._do_create,
        )

    def _do_create(self):
        try:
            values = self.form.get_values()
            event_id = self.repo.create_event(club_id=self.club_id, **values)
        except ValueError as exc:
            self.form.show_error(str(exc))
            return
        except Exception as exc:
            self.form.show_error(f"Etkinlik kaydedilemedi: {friendly_error(exc)}")
            return

        self.form.show_success("Etkinlik başarıyla oluşturuldu.")
        self.form.clear()

        if self.on_event_created:
            self.on_event_created({
                "id": event_id,
                "name": values["name"],
                "category": "Geçmiş" if values["event_date"] < date.today() else "Yaklaşan",
                "time": values["event_time"].strftime("%H:%M"),
            })
