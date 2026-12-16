# ui/manager_pages/event_edit_popup.py
from datetime import date
import customtkinter as ctk
from ui.theme import COLORS, FONTS
from ui.components.event_form import EventForm
from ui.components.dialogs import ConfirmDialog, friendly_error
from repositories.manager_repository import (
    ManagerRepository,
    EventHasRegistrationsError,
)


class EventEditPopup(ctk.CTkToplevel):
    """Yaklaşan bir etkinliği düzenlemek için, yeni etkinlik formuyla aynı tasarımdaki pop-up."""

    def __init__(self, master, club_id: int, event: dict, on_saved=None):
        super().__init__(master)
        self.club_id = club_id
        self.event = event
        self.on_saved = on_saved
        self.repo = ManagerRepository()

        self.title("Etkinliği Düzenle")
        self.geometry("780x720")
        self.minsize(780, 520)
        self.configure(fg_color=COLORS["main_bg"])

        self.transient(master.winfo_toplevel())
        self.grab_set()
        self.focus_force()

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._build_ui()
        self.form.set_values(event)

    def _build_ui(self):
        # Küçük ekranlarda form taşmasın diye kaydırılabilir alan
        body = ctk.CTkScrollableFrame(self, fg_color="transparent", corner_radius=0)
        body.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        body.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            body,
            text="Etkinliği Düzenle",
            font=FONTS["page_title"],
            text_color=COLORS["text_dark"],
            anchor="w",
        ).grid(row=0, column=0, sticky="ew", padx=12, pady=(8, 4))

        ctk.CTkLabel(
            body,
            text="Yaklaşan etkinliğin bilgilerini güncelleyin. "
                 "Kayıtlı katılımcılar yeni bilgileri görecektir.",
            font=FONTS["page_sub"],
            text_color=COLORS["text_muted"],
            anchor="w",
        ).grid(row=1, column=0, sticky="ew", padx=12, pady=(0, 18))

        self.form = EventForm(body)
        self.form.grid(row=2, column=0, sticky="ew", padx=12, pady=(0, 8))

        # Etkinliği iptal etme — geri alınamaz, kırmızı (İptal butonunun solunda)
        ctk.CTkButton(
            self.form.action_frame,
            text="Etkinliği İptal Et",
            width=150,
            height=38,
            corner_radius=8,
            fg_color=COLORS["danger"],
            hover_color=COLORS["danger_hover"],
            text_color=COLORS["text_light"],
            font=FONTS["button"],
            command=self._on_delete_clicked,
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            self.form.action_frame,
            text="İptal",
            width=105,
            height=38,
            corner_radius=8,
            fg_color="#E2E8F0",
            hover_color="#CBD5E1",
            text_color=COLORS["text_dark"],
            font=FONTS["button"],
            command=self._on_cancel_clicked,
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            self.form.action_frame,
            text="Güncelle",
            width=120,
            height=38,
            corner_radius=8,
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            text_color=COLORS["on_primary"],
            font=FONTS["button"],
            command=self._on_update_clicked,
        ).pack(side="left")

    def _on_update_clicked(self):
        # Hatalı alan varsa onay sormadan önce göster
        try:
            values = self.form.get_values()
        except ValueError as exc:
            self.form.show_error(str(exc))
            return

        if values["event_date"] < date.today():
            self.form.show_error("Yaklaşan bir etkinlik geçmiş bir tarihe alınamaz.")
            return

        self.form.show_success("")
        ConfirmDialog(
            self,
            title="Etkinliği Güncelle",
            message="Etkinlik bilgileri güncellenecektir. Onaylıyor musunuz?",
            confirm_text="Güncelle",
            on_confirm=self._do_update,
        )

    def _do_update(self):
        try:
            values = self.form.get_values()
            self.repo.update_event(
                club_id=self.club_id,
                event_id=self.event["id"],
                **values,
            )
        except ValueError as exc:
            self.form.show_error(str(exc))
            return
        except Exception as exc:
            self.form.show_error(f"Etkinlik güncellenemedi: {friendly_error(exc)}")
            return

        if self.on_saved:
            self.on_saved()
        self.destroy()

    def _ask_cancel_with_registrations(self, registered: int):
        ConfirmDialog(
            self,
            title="Etkinliği İptal Et",
            # Kayıt olduğu için etkinlik silinmez; durumu 'İptal' olarak işaretlenir.
            message="Etkinliğe kayıtlı öğrenciler var. "
                    "Yine de iptal etmek istiyor musunuz?",
            confirm_text="Evet, İptal Et",
            danger=True,
            on_confirm=self._do_cancel,
        )

    def _on_delete_clicked(self):
        try:
            registered = self.repo.count_event_registrations(
                self.club_id, self.event["id"]
            )
        except Exception as exc:
            self.form.show_error(f"Kayıtlar kontrol edilemedi: {friendly_error(exc)}")
            return

        # Kayıt varsa silinmez, yalnızca durumu 'İptal' yapılır
        if registered > 0:
            self._ask_cancel_with_registrations(registered)
            return

        ConfirmDialog(
            self,
            title="Etkinliği İptal Et",
            message="Etkinlik iptal edilecek ve tamamen silinecektir. "
                    "Bu işlem geri alınamaz. Emin misiniz?",
            confirm_text="Evet, İptal Et",
            danger=True,
            on_confirm=self._do_delete,
        )

    def _finish(self):
        if self.on_saved:
            self.on_saved()
        self.destroy()

    def _do_delete(self):
        try:
            self.repo.delete_event(self.club_id, self.event["id"])
        except EventHasRegistrationsError as exc:
            # Onay penceresi açıkken biri kayıt olduysa: silmek yerine iptal sor
            self._ask_cancel_with_registrations(exc.count)
            return
        except ValueError as exc:
            self.form.show_error(str(exc))
            return
        except Exception as exc:
            self.form.show_error(f"Etkinlik iptal edilemedi: {friendly_error(exc)}")
            return

        self._finish()

    def _do_cancel(self):
        try:
            self.repo.cancel_event(self.club_id, self.event["id"])
        except ValueError as exc:
            self.form.show_error(str(exc))
            return
        except Exception as exc:
            self.form.show_error(f"Etkinlik iptal edilemedi: {friendly_error(exc)}")
            return

        self._finish()

    def _on_cancel_clicked(self):
        ConfirmDialog(
            self,
            title="Değişiklikleri İptal Et",
            message="Yapılan değişiklikler kaydedilmeden kapatılsın mı?",
            confirm_text="İptal Et",
            on_confirm=self.destroy,
        )
