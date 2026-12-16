# ui/manager_pages/events_page.py
import customtkinter as ctk
from ui.theme import COLORS, FONTS
from ui.components.manager_event_card import ManagerEventCard
from ui.manager_pages.event_create_page import EventCreatePage
from ui.manager_pages.attendance_popup import AttendancePopup
from ui.manager_pages.event_edit_popup import EventEditPopup
from repositories.manager_repository import ManagerRepository
from ui.components.dialogs import friendly_error


class EventsPage(ctk.CTkFrame):
    def __init__(
        self,
        master,
        club_id: int = 1,
        mode: str = "overview",
        events_data: list[dict] | None = None,
        on_navigate=None,
        on_events_changed=None,
        **kwargs,
    ):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.club_id = club_id
        self.mode = mode
        self.on_navigate = on_navigate
        self.on_events_changed = on_events_changed
        self.repo = ManagerRepository()
        self.load_error = None

        if events_data is not None:
            self.events = events_data
        else:
            self.events = self._load_events_from_db()

        self.grid_columnconfigure(0, weight=1)
        self._build_ui()

    def _load_events_from_db(self) -> list[dict]:
        try:
            self.load_error = None
            if self.on_events_changed:
                # ManagerView önbelleğini de güncelle; sayfa değişince eski liste görünmesin.
                return self.on_events_changed()
            return self.repo.get_club_events(self.club_id)
        except Exception as exc:
            self.load_error = f"Etkinlik verileri yüklenemedi: {friendly_error(exc)}"
            return []

    def _clear(self):
        for w in self.winfo_children():
            w.destroy()

    def _add_heading(self, row: int, title: str, subtitle: str) -> int:
        ctk.CTkLabel(
            self,
            text=title,
            font=FONTS["page_title"],
            text_color=COLORS["text_dark"],
            anchor="w",
        ).grid(row=row, column=0, sticky="ew", pady=(0, 4))

        ctk.CTkLabel(
            self,
            text=subtitle,
            font=FONTS["page_sub"],
            text_color=COLORS["text_muted"],
            anchor="w",
        ).grid(row=row + 1, column=0, sticky="ew", pady=(0, 20))
        return row + 2

    def _add_section_title(self, row: int, text: str) -> int:
        ctk.CTkLabel(
            self,
            text=text,
            font=("Helvetica", 17, "bold"),
            text_color=COLORS["text_dark"],
            anchor="w",
        ).grid(row=row, column=0, sticky="ew", pady=(10, 10))
        return row + 1

    def _open_attendance_popup(self, event: dict):
        AttendancePopup(
            self,
            event=event,
            on_saved=lambda _updated_event: self._refresh_and_rebuild(),
        )

    def _open_edit_popup(self, event: dict):
        EventEditPopup(
            self,
            club_id=self.club_id,
            event=event,
            on_saved=self._refresh_and_rebuild,
        )

    def _refresh_and_rebuild(self):
        self.events = self._load_events_from_db()
        self._build_ui()

    def _show_event_grid(self, event_list: list[dict], row: int) -> int:
        if self.load_error:
            ctk.CTkLabel(
                self,
                text=self.load_error,
                font=FONTS["error"],
                text_color=COLORS["error"],
                anchor="w",
                wraplength=680,
            ).grid(row=row, column=0, sticky="w", pady=10)
            return row + 1

        if not event_list:
            ctk.CTkLabel(
                self,
                text="Bu kategoride henüz etkinlik bulunmuyor.",
                font=FONTS["page_sub"],
                text_color=COLORS["text_muted"],
                anchor="w",
            ).grid(row=row, column=0, sticky="w", pady=10)
            return row + 1

        columns_container = ctk.CTkFrame(self, fg_color="transparent")
        columns_container.grid(row=row, column=0, sticky="ew", pady=4)

        for col in range(3):
            columns_container.grid_columnconfigure(col, weight=1, uniform="mgr_event_cols")

        column_frames = []
        for col in range(3):
            col_frame = ctk.CTkFrame(columns_container, fg_color="transparent")
            col_frame.grid(row=0, column=col, sticky="new", padx=6)
            col_frame.grid_columnconfigure(0, weight=1)
            column_frames.append(col_frame)

        for idx, ev in enumerate(event_list):
            col_frame = column_frames[idx % 3]
            card = ManagerEventCard(
                col_frame,
                event=ev,
                on_open_attendance=self._open_attendance_popup,
                on_edit=self._open_edit_popup,
            )
            card.pack(fill="x", pady=6)

        return row + 1

    def _build_ui(self):
        self._clear()

        if self.mode == "create":
            create_page = EventCreatePage(
                self,
                club_id=self.club_id,
                on_event_created=self._on_event_created,
            )
            create_page.grid(row=0, column=0, sticky="nsew")
            return

        upcoming = [e for e in self.events if e.get("category") != "Geçmiş"]
        past = [e for e in self.events if e.get("category") == "Geçmiş"]

        if self.mode == "upcoming":
            r = self._add_heading(
                0,
                "Yaklaşan Etkinlikler",
                "Planlanan etkinlikleri inceleyin, katılımcı ekleyin ve yoklama alın.",
            )
            self._show_event_grid(upcoming, r)

        elif self.mode == "past":
            r = self._add_heading(
                0,
                "Geçmiş Etkinlikler",
                "Tamamlanan etkinliklerin kayıtlarını ve katılım yoklamalarını görüntüleyin.",
            )
            self._show_event_grid(past, r)

        else:
            r = self._add_heading(
                0,
                "Etkinlikler",
                "Yaklaşan ve geçmiş etkinlikleri yönetin, katılımcı ekleyin ve yoklama alın.",
            )
            r = self._add_section_title(r, "Yaklaşan Etkinlikler")
            r = self._show_event_grid(upcoming, r)
            r = self._add_section_title(r, "Geçmiş Etkinlikler")
            self._show_event_grid(past, r)

    def _on_event_created(self, new_event: dict):
        self.events = self._load_events_from_db()
        if self.on_navigate:
            self.on_navigate(
                "events_upcoming" if new_event.get("category") != "Geçmiş" else "events_past"
            )