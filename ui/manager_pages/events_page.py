import customtkinter as ctk
from ui.theme import COLORS, FONTS
from ui.components.event_card import EventCard
from ui.manager_pages.event_create_page import EventCreatePage


STUDENT_DIRECTORY = [
    {"ogrenci_no": "220401001", "name": "Zeynep Kaya", "department": "Bilgisayar Mühendisliği"},
    {"ogrenci_no": "220401014", "name": "Mert Demir", "department": "Bilgisayar Mühendisliği"},
    {"ogrenci_no": "220401028", "name": "Elif Yılmaz", "department": "Yazılım Mühendisliği"},
    {"ogrenci_no": "220401039", "name": "Kerem Arslan", "department": "Elektrik-Elektronik Mühendisliği"},
    {"ogrenci_no": "220401052", "name": "Selin Çelik", "department": "Endüstri Mühendisliği"},
]


def resolve_student_to_ogrenci_no(query: str) -> dict | None:
    """
    İsim veya okul numarasına göre öğrenci kaydını çözümler.
    İleride OGRENCI tablosu sorgusuyla değiştirilebilir.
    """
    cleaned = query.strip().lower()
    if not cleaned:
        return None
    for student in STUDENT_DIRECTORY:
        if cleaned == student["ogrenci_no"].lower() or cleaned in student["name"].lower():
            return dict(student)
    return None


def update_attendance_in_db(event_id: int, ogrenci_no: str, attendance_status: str) -> bool:
    """İleride KATILIM / YOKLAMA tablosu UPDATE sorgusuyla değiştirilecek stub."""
    _ = (event_id, ogrenci_no, attendance_status)
    return True


def add_participant_in_db(event_id: int, ogrenci_no: str) -> bool:
    """İleride KATILIM tablosu INSERT sorgusuyla değiştirilecek stub."""
    _ = (event_id, ogrenci_no)
    return True


def get_sample_events(club_id: int = 1) -> list[dict]:
    _ = club_id
    return [
        {
            "id": 101,
            "name": "Yapay Zeka ve LLM Uygulamaları Semineri",
            "club": "Bilgisayar ve Yapay Zeka Kulübü",
            "date": "22.12.2026",
            "time": "14:30",
            "location": "M2 Konferans Salonu",
            "category": "Yaklaşan",
            "status": "Katılacağım",
            "participants": [
                {"ogrenci_no": "220401001", "name": "Zeynep Kaya", "attendance": "Kayıtlı"},
                {"ogrenci_no": "220401014", "name": "Mert Demir", "attendance": "Kayıtlı"},
            ],
        },
        {
            "id": 102,
            "name": "Git, Docker ve Modern İş Akışları Atölyesi",
            "club": "Bilgisayar ve Yapay Zeka Kulübü",
            "date": "28.12.2026",
            "time": "16:00",
            "location": "Bilgisayar Lab - 2",
            "category": "Yaklaşan",
            "status": "Katılacağım",
            "participants": [
                {"ogrenci_no": "220401028", "name": "Elif Yılmaz", "attendance": "Kayıtlı"},
            ],
        },
        {
            "id": 201,
            "name": "Mikrodenetleyicilerle Gömülü Sistemler Buluşması",
            "club": "Bilgisayar ve Yapay Zeka Kulübü",
            "date": "05.12.2026",
            "time": "13:00",
            "location": "Elektronik Lab - 1",
            "category": "Geçmiş",
            "status": "Katıldım",
            "participants": [
                {"ogrenci_no": "220401001", "name": "Zeynep Kaya", "attendance": "Katıldı"},
                {"ogrenci_no": "220401014", "name": "Mert Demir", "attendance": "Katıldı"},
                {"ogrenci_no": "220401039", "name": "Kerem Arslan", "attendance": "Katılmadı"},
            ],
        },
    ]


class ManagerEventCard(EventCard):
    """
    EventCard tasarımını koruyup yönetici için açılır detay içinde
    katılımcı ekleme (isim/okul no -> OgrenciNo) ve yoklama yönetimi sunar.
    """

    def __init__(self, master, event, on_data_change=None, **kwargs):
        kwargs.pop("on_register", None)
        super().__init__(master, event=event, **kwargs)
        self.event = event
        self.on_data_change = on_data_change
        self._mgr_panel_visible = False

        self._tune_card_layout()
        self._build_manager_controls()

    def _tune_card_layout(self):
        for child in self.winfo_children():
            if isinstance(child, ctk.CTkFrame):
                for sub in child.winfo_children():
                    if isinstance(sub, ctk.CTkLabel):
                        if sub.cget("text") == self.event.get("name"):
                            sub.configure(
                                wraplength=180,
                                justify="left",
                                anchor="w",
                            )
                            sub.grid_configure(pady=(4, 6))
                    elif isinstance(sub, ctk.CTkButton):
                        sub.configure(width=28, height=28)
            elif isinstance(child, ctk.CTkLabel):
                child.grid_configure(pady=(2, 8))

        bottom_spacer = ctk.CTkFrame(self, fg_color="transparent", height=18)
        bottom_spacer.grid(row=20, column=0, sticky="ew")

    def _build_manager_controls(self):
        parent_container = getattr(self, "details_frame", None)
        self._uses_fallback_panel = parent_container is None

        if parent_container is None:
            self.mgr_toggle_btn = ctk.CTkButton(
                self,
                text="Katılımcılar ve Yoklama",
                height=30,
                corner_radius=8,
                fg_color="#F1F5F9",
                hover_color="#E2E8F0",
                text_color=COLORS["text_dark"],
                font=("Helvetica", 11, "bold"),
                command=self._toggle_fallback_panel,
            )
            self.mgr_toggle_btn.grid(row=9, column=0, sticky="ew", padx=12, pady=(0, 8))

            parent_container = ctk.CTkFrame(self, fg_color="transparent")
            parent_container.grid_columnconfigure(0, weight=1)
            self._fallback_container = parent_container
            grid_row = 0
        else:
            grid_row = 2

        self.mgmt_box = ctk.CTkFrame(
            parent_container,
            fg_color="#F8FAFC",
            border_color=COLORS["card_border"],
            border_width=1,
            corner_radius=8,
        )
        self.mgmt_box.grid(row=grid_row, column=0, sticky="ew", padx=12, pady=(0, 12))
        self.mgmt_box.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            self.mgmt_box,
            text="Katılımcılar & Yoklama",
            font=("Helvetica", 12, "bold"),
            text_color=COLORS["text_dark"],
            anchor="w",
        ).grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 6))

        add_row = ctk.CTkFrame(self.mgmt_box, fg_color="transparent")
        add_row.grid(row=1, column=0, sticky="ew", padx=10, pady=(0, 6))
        add_row.grid_columnconfigure(0, weight=1)

        self.student_entry = ctk.CTkEntry(
            add_row,
            placeholder_text="İsim veya Okul No gir...",
            height=28,
            corner_radius=6,
            fg_color="#FFFFFF",
            border_color="#CBD5E1",
            border_width=1,
            text_color=COLORS["text_dark"],
            font=("Helvetica", 11),
        )
        self.student_entry.grid(row=0, column=0, sticky="ew", padx=(0, 6))

        ctk.CTkButton(
            add_row,
            text="+ Ekle",
            width=64,
            height=28,
            corner_radius=6,
            fg_color=COLORS["primary"],
            hover_color=COLORS.get("primary_hover", "#1D4ED8"),
            text_color=COLORS["text_light"],
            font=("Helvetica", 11, "bold"),
            command=self._add_participant,
        ).grid(row=0, column=1)

        self.info_msg = ctk.CTkLabel(
            self.mgmt_box,
            text="",
            font=("Helvetica", 10),
            text_color=COLORS["text_muted"],
            anchor="w",
            wraplength=230,
        )
        self.info_msg.grid(row=2, column=0, sticky="ew", padx=10, pady=(0, 4))

        self.list_container = ctk.CTkFrame(self.mgmt_box, fg_color="transparent")
        self.list_container.grid(row=3, column=0, sticky="ew", padx=10, pady=(0, 10))
        self.list_container.grid_columnconfigure(0, weight=1)

        self._render_participants()

    def _toggle_fallback_panel(self):
        if self._mgr_panel_visible:
            self._fallback_container.grid_remove()
            self._mgr_panel_visible = False
        else:
            self._fallback_container.grid(row=10, column=0, sticky="ew", pady=(0, 6))
            self._mgr_panel_visible = True

    def _render_participants(self):
        for w in self.list_container.winfo_children():
            w.destroy()

        participants = self.event.get("participants", [])
        if not participants:
            ctk.CTkLabel(
                self.list_container,
                text="Henüz kayıtlı katılımcı yok.",
                font=("Helvetica", 11),
                text_color=COLORS["text_muted"],
                anchor="w",
            ).grid(row=0, column=0, sticky="ew", pady=4)
            return

        for idx, person in enumerate(participants):
            row_frame = ctk.CTkFrame(
                self.list_container,
                fg_color="#FFFFFF",
                border_color="#E2E8F0",
                border_width=1,
                corner_radius=6,
            )
            row_frame.grid(row=idx, column=0, sticky="ew", pady=2)
            row_frame.grid_columnconfigure(0, weight=1)

            ctk.CTkLabel(
                row_frame,
                text=f"{person['name']} ({person['ogrenci_no']})",
                font=("Helvetica", 11, "bold"),
                text_color=COLORS["text_dark"],
                anchor="w",
            ).grid(row=0, column=0, sticky="w", padx=8, pady=5)

            att_var = ctk.StringVar(value=person.get("attendance", "Kayıtlı"))
            ctk.CTkOptionMenu(
                row_frame,
                values=["Kayıtlı", "Katıldı", "Katılmadı"],
                variable=att_var,
                width=86,
                height=24,
                corner_radius=6,
                fg_color="#F1F5F9",
                button_color="#CBD5E1",
                button_hover_color="#94A3B8",
                dropdown_fg_color="#FFFFFF",
                dropdown_text_color=COLORS["text_dark"],
                text_color=COLORS["text_dark"],
                font=("Helvetica", 10),
                command=lambda val, p=person: self._change_attendance(p, val),
            ).grid(row=0, column=1, sticky="e", padx=6, pady=4)

    def _add_participant(self):
        query = self.student_entry.get().strip()
        resolved = resolve_student_to_ogrenci_no(query)
        if not resolved:
            self.info_msg.configure(
                text="Öğrenci bulunamadı (isim veya okul no kontrol edin).",
                text_color="#DC2626",
            )
            return

        participants = self.event.setdefault("participants", [])
        if any(p["ogrenci_no"] == resolved["ogrenci_no"] for p in participants):
            self.info_msg.configure(
                text=f"{resolved['name']} zaten listede.",
                text_color=COLORS["text_muted"],
            )
            return

        add_participant_in_db(self.event.get("id", 0), resolved["ogrenci_no"])
        participants.append(
            {
                "ogrenci_no": resolved["ogrenci_no"],
                "name": resolved["name"],
                "attendance": "Kayıtlı",
            }
        )
        self.student_entry.delete(0, "end")
        self.info_msg.configure(
            text=f"Eklendi: {resolved['name']} (OgrenciNo: {resolved['ogrenci_no']})",
            text_color=COLORS["success"],
        )
        self._render_participants()
        if self.on_data_change:
            self.on_data_change()

    def _change_attendance(self, person: dict, new_status: str):
        person["attendance"] = new_status
        update_attendance_in_db(self.event.get("id", 0), person["ogrenci_no"], new_status)
        self.info_msg.configure(
            text=f"{person['name']} -> {new_status}",
            text_color=COLORS["primary"],
        )
        if self.on_data_change:
            self.on_data_change()


class EventsPage(ctk.CTkFrame):
    def __init__(
        self,
        master,
        club_id: int = 1,
        mode: str = "overview",
        events_data: list[dict] | None = None,
        on_navigate=None,
        **kwargs,
    ):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.club_id = club_id
        self.mode = mode
        self.events = events_data if events_data is not None else get_sample_events(club_id)
        self.on_navigate = on_navigate

        self.grid_columnconfigure(0, weight=1)
        self._build_ui()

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

    def _show_event_grid(self, event_list: list[dict], row: int) -> int:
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
            card = ManagerEventCard(col_frame, event=ev)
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
        self.events.insert(0, new_event)
        if self.on_navigate:
            self.on_navigate(
                "events_upcoming" if new_event.get("category") != "Geçmiş" else "events_past"
            )