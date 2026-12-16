# ui/manager_pages/attendance_popup.py
from datetime import datetime, date
import customtkinter as ctk
from ui.theme import COLORS, FONTS
from repositories.manager_repository import ManagerRepository


def _is_event_past(event: dict) -> bool:
    if event.get("category") == "Geçmiş":
        return True
    raw_date = str(event.get("date") or "").strip()
    for fmt in ("%d.%m.%Y", "%Y-%m-%d"):
        try:
            parsed = datetime.strptime(raw_date, fmt).date()
            return parsed < date.today()
        except ValueError:
            continue
    return False


class ConfirmDialog(ctk.CTkToplevel):
    def __init__(
        self,
        master,
        title: str,
        message: str,
        on_confirm,
        confirm_text="Evet",
        danger=False,
        show_cancel=True,
    ):
        """
        danger=True: onay butonu kırmızı olur (geri alınamaz işlemler için).
        show_cancel=False: yalnızca tek butonlu bilgi/uyarı penceresi gösterir.
        """
        super().__init__(master)
        self.title(title)
        self.geometry("380x175")
        self.resizable(False, False)
        self.configure(fg_color=COLORS["card_bg"])
        self.on_confirm = on_confirm

        self.transient(master)
        self.grab_set()
        self.focus_force()

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        container = ctk.CTkFrame(self, fg_color="transparent")
        container.grid(row=0, column=0, sticky="nsew", padx=20, pady=18)
        container.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            container,
            text=title,
            font=("Helvetica", 15, "bold"),
            text_color=COLORS["text_dark"],
            anchor="w",
        ).grid(row=0, column=0, sticky="ew", pady=(0, 6))

        ctk.CTkLabel(
            container,
            text=message,
            font=FONTS["page_sub"],
            text_color=COLORS["text_muted"],
            anchor="w",
            justify="left",
            wraplength=335,
        ).grid(row=1, column=0, sticky="ew", pady=(0, 16))

        btn_row = ctk.CTkFrame(container, fg_color="transparent")
        btn_row.grid(row=2, column=0, sticky="e")

        if show_cancel:
            ctk.CTkButton(
                btn_row,
                text="Vazgeç",
                width=85,
                height=34,
                corner_radius=8,
                fg_color="#E2E8F0",
                hover_color="#CBD5E1",
                text_color=COLORS["text_dark"],
                font=FONTS["small"],
                command=self.destroy,
            ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            btn_row,
            text=confirm_text,
            width=95,
            height=34,
            corner_radius=8,
            fg_color=COLORS["danger"] if danger else COLORS["primary"],
            hover_color=COLORS["danger_hover"] if danger else COLORS["primary_hover"],
            text_color=COLORS["text_light"] if danger else COLORS["on_primary"],
            font=FONTS["button"],
            command=self._handle_confirm,
        ).pack(side="left")

    def _handle_confirm(self):
        self.destroy()
        if self.on_confirm:
            self.on_confirm()


class AttendancePopup(ctk.CTkToplevel):
    ATT_COL_WIDTH = 90

    def __init__(self, master, event: dict, on_saved=None):
        super().__init__(master)
        self.event = event
        self.on_saved = on_saved
        self.repo = ManagerRepository()
        self.read_only = not _is_event_past(event)

        self.title("Katılımcılar" if self.read_only else "Katılımcılar ve Yoklama")
        self.geometry("760x540" if self.read_only else "780x560")
        self.minsize(640, 440)
        self.configure(fg_color=COLORS["main_bg"])

        self.working_participants = [
            {
                "ogrenci_no": p.get("ogrenci_no", ""),
                "name": p.get("name", ""),
                "email": p.get("email", ""),
                "attended": bool(p.get("attended", False)),
            }
            for p in event.get("participants", [])
        ]
        self.check_vars: dict[str, ctk.BooleanVar] = {}

        self.transient(master.winfo_toplevel())
        self.grab_set()
        self.focus_force()

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)

        self._build_header()
        self._build_toolbar()
        self._build_status_row()
        self._build_participant_list()
        self._build_footer()
        self._render_rows()

    def _configure_table_columns(self, frame):
        if self.read_only:
            frame.grid_columnconfigure(0, weight=2, minsize=140)
            frame.grid_columnconfigure(1, weight=3, minsize=180)
            frame.grid_columnconfigure(2, weight=4, minsize=220)
        else:
            frame.grid_columnconfigure(0, weight=2, minsize=125)
            frame.grid_columnconfigure(1, weight=3, minsize=155)
            frame.grid_columnconfigure(2, weight=4, minsize=185)
            frame.grid_columnconfigure(3, weight=0, minsize=self.ATT_COL_WIDTH)

    def _build_header(self):
        header_box = ctk.CTkFrame(self, fg_color="transparent")
        header_box.grid(row=0, column=0, sticky="ew", padx=22, pady=(18, 10))
        header_box.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header_box,
            text=self.event.get("name", "Etkinlik"),
            font=("Helvetica", 18, "bold"),
            text_color=COLORS["text_dark"],
            anchor="w",
        ).grid(row=0, column=0, sticky="ew", pady=(0, 2))

        ctk.CTkLabel(
            header_box,
            text=self.event.get("club", ""),
            font=FONTS["label"],
            text_color=COLORS["accent_text"],
            anchor="w",
        ).grid(row=1, column=0, sticky="ew", pady=(0, 10))

        ctk.CTkFrame(
            header_box,
            height=1,
            fg_color="#CBD5E1",
        ).grid(row=2, column=0, sticky="ew")

    def _build_toolbar(self):
        toolbar = ctk.CTkFrame(self, fg_color="transparent")
        toolbar.grid(row=1, column=0, sticky="ew", padx=22, pady=(4, 4))
        toolbar.grid_columnconfigure(0, weight=1)

        self.search_entry = ctk.CTkEntry(
            toolbar,
            placeholder_text="Katılımcı Ara (Okul No, Ad Soyad veya E-posta)",
            height=36,
            corner_radius=8,
            fg_color=COLORS["input_bg"],
            border_color=COLORS["input_border"],
            border_width=1,
            text_color=COLORS["text_dark"],
            font=FONTS["input"],
        )
        self.search_entry.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=(0, 0 if self.read_only else 10),
        )
        self.search_entry.bind("<KeyRelease>", lambda _e: self._render_rows())

        if not self.read_only:
            self.add_query_entry = ctk.CTkEntry(
                toolbar,
                placeholder_text="Eklenecek Okul No / E-posta...",
                width=195,
                height=36,
                corner_radius=8,
                fg_color=COLORS["input_bg"],
                border_color=COLORS["input_border"],
                border_width=1,
                text_color=COLORS["text_dark"],
                font=FONTS["small"],
            )
            self.add_query_entry.grid(row=0, column=1, sticky="e", padx=(0, 8))

            ctk.CTkButton(
                toolbar,
                text="Katılımcı Ekle",
                height=36,
                corner_radius=8,
                fg_color=COLORS["primary"],
                hover_color=COLORS["primary_hover"],
                text_color=COLORS["on_primary"],
                font=FONTS["button"],
                command=self._add_unregistered_participant,
            ).grid(row=0, column=2, sticky="e")

    def _build_status_row(self):
        initial_msg = (
            f"Toplam kayıtlı katılımcı: {len(self.working_participants)}"
            if self.read_only
            else ""
        )
        self.status_label = ctk.CTkLabel(
            self,
            text=initial_msg,
            font=FONTS["small"],
            text_color=COLORS["text_muted"],
            anchor="w",
        )
        self.status_label.grid(row=2, column=0, sticky="ew", padx=24, pady=(0, 6))

    def _build_participant_list(self):
        list_wrapper = ctk.CTkFrame(
            self,
            fg_color=COLORS["card_bg"],
            border_color=COLORS["card_border"],
            border_width=1,
            corner_radius=12,
        )
        list_wrapper.grid(row=3, column=0, sticky="nsew", padx=22, pady=(0, 12))
        list_wrapper.grid_columnconfigure(0, weight=1)
        list_wrapper.grid_rowconfigure(1, weight=1)

        col_header = ctk.CTkFrame(
            list_wrapper,
            fg_color=COLORS["sidebar_bg"],
            corner_radius=8,
        )
        col_header.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 6))
        self._configure_table_columns(col_header)

        headers = [
            ("Okul Numarası", "w"),
            ("Ad Soyad", "w"),
            ("E-posta", "w"),
        ]
        if not self.read_only:
            headers.append(("Katıldı", "center"))

        for idx, (text, align) in enumerate(headers):
            ctk.CTkLabel(
                col_header,
                text=text,
                font=FONTS["label"],
                text_color=COLORS["text_light"],
                anchor=align,
            ).grid(row=0, column=idx, sticky="ew", padx=10, pady=8)

        self.scroll_list = ctk.CTkScrollableFrame(
            list_wrapper,
            fg_color="transparent",
            corner_radius=8,
            scrollbar_fg_color="#F1F5F9",
            scrollbar_button_color="#CBD5E1",
            scrollbar_button_hover_color="#94A3B8",
        )
        self.scroll_list.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        self.scroll_list.grid_columnconfigure(0, weight=1)

    def _build_footer(self):
        footer = ctk.CTkFrame(self, fg_color="transparent")
        footer.grid(row=4, column=0, sticky="ew", padx=22, pady=(0, 18))
        footer.grid_columnconfigure(0, weight=1)

        btn_box = ctk.CTkFrame(footer, fg_color="transparent")
        btn_box.grid(row=0, column=1, sticky="e")

        if self.read_only:
            ctk.CTkButton(
                btn_box,
                text="Kapat",
                width=110,
                height=36,
                corner_radius=8,
                fg_color=COLORS["primary"],
                hover_color=COLORS["primary_hover"],
                text_color=COLORS["on_primary"],
                font=FONTS["button"],
                command=self.destroy,
            ).pack(side="left")
        else:
            ctk.CTkButton(
                btn_box,
                text="İptal",
                width=105,
                height=36,
                corner_radius=8,
                fg_color="#E2E8F0",
                hover_color="#CBD5E1",
                text_color=COLORS["text_dark"],
                font=FONTS["button"],
                command=self._on_cancel_clicked,
            ).pack(side="left", padx=(0, 10))

            ctk.CTkButton(
                btn_box,
                text="Kaydet",
                width=115,
                height=36,
                corner_radius=8,
                fg_color=COLORS["primary"],
                hover_color=COLORS["primary_hover"],
                text_color=COLORS["on_primary"],
                font=FONTS["button"],
                command=self._on_save_clicked,
            ).pack(side="left")

    def _sync_checkbox_states(self):
        if self.read_only:
            return
        for p in self.working_participants:
            no = p["ogrenci_no"]
            if no in self.check_vars:
                p["attended"] = bool(self.check_vars[no].get())

    def _render_rows(self):
        self._sync_checkbox_states()
        for widget in self.scroll_list.winfo_children():
            widget.destroy()

        query = self.search_entry.get().strip().lower()
        filtered = [
            p
            for p in self.working_participants
            if not query
            or query in p.get("ogrenci_no", "").lower()
            or query in p.get("name", "").lower()
            or query in p.get("email", "").lower()
        ]

        if not filtered:
            ctk.CTkLabel(
                self.scroll_list,
                text="Bu etkinlik için kayıtlı katılımcı bulunamadı.",
                font=FONTS["page_sub"],
                text_color=COLORS["text_muted"],
                anchor="w",
            ).grid(row=0, column=0, sticky="w", padx=12, pady=14)
            return

        for idx, person in enumerate(filtered):
            no = person["ogrenci_no"]
            if not self.read_only and no not in self.check_vars:
                self.check_vars[no] = ctk.BooleanVar(value=bool(person.get("attended", False)))

            row = ctk.CTkFrame(
                self.scroll_list,
                fg_color=COLORS["main_bg"],
                border_color=COLORS["card_border"],
                border_width=1,
                corner_radius=8,
            )
            row.grid(row=idx, column=0, sticky="ew", pady=3)
            self._configure_table_columns(row)

            ctk.CTkLabel(
                row,
                text=no,
                font=FONTS["small"],
                text_color=COLORS["text_dark"],
                anchor="w",
            ).grid(row=0, column=0, sticky="ew", padx=10, pady=8)

            ctk.CTkLabel(
                row,
                text=person.get("name", ""),
                font=("Helvetica", 12, "bold"),
                text_color=COLORS["text_dark"],
                anchor="w",
            ).grid(row=0, column=1, sticky="ew", padx=10, pady=8)

            ctk.CTkLabel(
                row,
                text=person.get("email", ""),
                font=FONTS["small"],
                text_color=COLORS["text_muted"],
                anchor="w",
            ).grid(row=0, column=2, sticky="ew", padx=10, pady=8)

            if not self.read_only:
                cb = ctk.CTkCheckBox(
                    row,
                    text="",
                    variable=self.check_vars[no],
                    width=20,
                    height=20,
                    checkbox_width=20,
                    checkbox_height=20,
                    corner_radius=4,
                    fg_color=COLORS["sidebar_bg"],
                    hover_color=COLORS["primary"],
                    border_color="#94A3B8",
                    bg_color="transparent",
                )
                cb.grid(row=0, column=3, padx=10, pady=8)

    def _add_unregistered_participant(self):
        self._sync_checkbox_states()
        query = self.add_query_entry.get().strip()
        if not query:
            self.status_label.configure(
                text="Eklemek için okul numarası, e-posta veya ad soyad girin.",
                text_color=COLORS["error"],
            )
            return

        try:
            student = self.repo.find_student_for_attendance(query)
        except Exception as exc:
            self.status_label.configure(
                text=f"Bağlantı hatası: {exc}",
                text_color=COLORS["error"],
            )
            return

        if not student:
            self.status_label.configure(
                text="Öğrenci bulunamadı. Kayıtlı okul numarası veya e-posta girin.",
                text_color=COLORS["error"],
            )
            return

        if any(p["ogrenci_no"] == student["ogrenci_no"] for p in self.working_participants):
            self.status_label.configure(
                text=f"{student['name']} zaten etkinlik listesinde bulunuyor.",
                text_color=COLORS["text_muted"],
            )
            return

        self.working_participants.append(
            {
                "ogrenci_no": student["ogrenci_no"],
                "name": student["name"],
                "email": student["email"],
                "attended": True,
            }
        )
        self.check_vars[student["ogrenci_no"]] = ctk.BooleanVar(value=True)
        self.add_query_entry.delete(0, "end")
        self.status_label.configure(
            text=f"Listeye eklendi: {student['name']} ({student['ogrenci_no']})",
            text_color=COLORS["success"],
        )
        self._render_rows()

    def _on_save_clicked(self):
        ConfirmDialog(
            self,
            title="Yoklamayı Kaydet",
            message="Katılımcı listesi ve yoklama bilgileri veritabanına kaydedilsin mi?",
            confirm_text="Kaydet",
            on_confirm=self._do_save,
        )

    def _do_save(self):
        self._sync_checkbox_states()
        event_id = self.event.get("id")
        try:
            if event_id is not None:
                self.repo.save_event_attendance(event_id, self.working_participants)
            self.event["participants"] = [dict(p) for p in self.working_participants]
            if self.on_saved:
                self.on_saved(self.event)
            self.destroy()
        except Exception as exc:
            self.status_label.configure(
                text=f"Bağlantı / kaydetme hatası: {exc}",
                text_color=COLORS["error"],
            )

    def _on_cancel_clicked(self):
        ConfirmDialog(
            self,
            title="Değişiklikleri İptal Et",
            message="Yapılan yoklama ve katılımcı değişiklikleri kaydedilmeden kapatılsın mı?",
            confirm_text="İptal Et",
            on_confirm=self.destroy,
        )