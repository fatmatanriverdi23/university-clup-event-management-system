import customtkinter as ctk
from ui.theme import COLORS


DEFAULT_DEPARTMENTS = [
    "Bilgisayar Mühendisliği",
    "Yazılım Mühendisliği",
    "Elektrik-Elektronik Mühendisliği",
    "Endüstri Mühendisliği",
    "Makine Mühendisliği",
]


class ConfirmSavePopup(ctk.CTkToplevel):
    """Kaydetmeden önce kalıcı güncelleme onayı alan pop-up."""

    def __init__(self, master, on_confirm, **kwargs):
        super().__init__(master, **kwargs)
        self.title("Onay")
        self.geometry("430x190")
        self.resizable(False, False)
        self.configure(fg_color=COLORS["card_bg"])

        self.on_confirm = on_confirm
        self.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            self,
            text="Değişiklik Onayı",
            font=("Helvetica", 15, "bold"),
            text_color=COLORS["text_dark"],
            anchor="w",
        ).grid(row=0, column=0, sticky="ew", padx=22, pady=(20, 6))

        ctk.CTkLabel(
            self,
            text="Değişiklikleriniz kalıcı olarak güncellenecektir, onaylıyor musunuz?",
            font=("Helvetica", 12),
            text_color=COLORS["text_muted"],
            justify="left",
            wraplength=380,
            anchor="w",
        ).grid(row=1, column=0, sticky="ew", padx=22, pady=(0, 20))

        btn_row = ctk.CTkFrame(self, fg_color="transparent")
        btn_row.grid(row=2, column=0, sticky="ew", padx=22, pady=(0, 18))

        ctk.CTkButton(
            btn_row,
            text="Vazgeç",
            width=95,
            height=34,
            corner_radius=8,
            fg_color="#F1F5F9",
            hover_color="#E2E8F0",
            border_color="#CBD5E1",
            border_width=1,
            text_color=COLORS["text_dark"],
            font=("Helvetica", 12, "bold"),
            command=self.destroy,
        ).pack(side="right", padx=(8, 0))

        ctk.CTkButton(
            btn_row,
            text="Onaylıyorum",
            width=115,
            height=34,
            corner_radius=8,
            fg_color=COLORS["sidebar_bg"],
            hover_color="#1E293B",
            text_color=COLORS["text_light"],
            font=("Helvetica", 12, "bold"),
            command=self._confirm,
        ).pack(side="right")

        self.transient(master)
        self.attributes("-topmost", True)
        self.after(60, self._focus_modal)

    def _focus_modal(self):
        if not self.winfo_exists():
            return
        try:
            self.lift()
            self.focus_force()
            self.grab_set()
        except Exception:
            pass

    def _confirm(self):
        callback = self.on_confirm
        self.destroy()
        if callback:
            callback()

class ClubEditPopup(ctk.CTkToplevel):
    def __init__(
        self,
        master,
        club_data: dict,
        available_members: list[str] | None = None,
        available_advisors: list[str] | None = None,
        available_departments: list[str] | None = None,
        on_save=None,
        **kwargs,
    ):
        super().__init__(master, **kwargs)
        self.title("Kulüp Bilgilerini Düzenle")
        self.geometry("820x600")
        self.minsize(740, 540)
        self.configure(fg_color=COLORS["main_bg"])
        self.transient(master.winfo_toplevel())
        self.grab_set()

        self.club_data = dict(club_data)
        self.on_save = on_save

        self.advisor_options = list(
            available_advisors
            or [
                self.club_data.get("advisor_name", "Dr. Öğr. Üyesi Hakan Öztürk"),
                "Prof. Dr. Ayşe Karahan",
                "Doç. Dr. Emre Aydın",
            ]
        )
        current_advisor = self.club_data.get("advisor_name", "")
        if current_advisor and current_advisor not in self.advisor_options:
            self.advisor_options.insert(0, current_advisor)

        self.department_options = list(available_departments or DEFAULT_DEPARTMENTS)
        current_dept = self.club_data.get("advisor_department", "")
        if current_dept and current_dept not in self.department_options:
            self.department_options.insert(0, current_dept)

        self.candidate_members = list(
            dict.fromkeys(
                available_members
                or [
                    self.club_data.get("president", ""),
                    self.club_data.get("secretary", ""),
                    *self.club_data.get("board_members", []),
                    "Mehmet Kaya",
                    "Zeynep Demir",
                    "Can Karaca",
                    "Ayşe Yılmaz",
                ]
            )
        )
        self.candidate_members = [m for m in self.candidate_members if m]

        self.advisor_var = ctk.StringVar(
            value=current_advisor or (self.advisor_options[0] if self.advisor_options else "")
        )
        self.department_var = ctk.StringVar(value=current_dept or self.department_options[0])
        self.president_var = ctk.StringVar(value=self.club_data.get("president", ""))
        self.secretary_var = ctk.StringVar(value=self.club_data.get("secretary", ""))
        self.board_vars: dict[str, ctk.BooleanVar] = {}

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._build_layout()
        self._build_footer()

    def _build_layout(self):
        split = ctk.CTkFrame(self, fg_color="transparent")
        split.grid(row=0, column=0, sticky="nsew", padx=18, pady=(18, 12))
        split.grid_columnconfigure(0, weight=1, uniform="edit_cols")
        split.grid_columnconfigure(1, weight=1, uniform="edit_cols")
        split.grid_rowconfigure(0, weight=1)

        self._build_left_navy_panel(split, column=0)
        self._build_right_panel(split, column=1)

    def _build_left_navy_panel(self, parent, column: int):
        """
        Lacivert sol panel:
        1. En üstte mevcut danışman adı + danışman seçimi / '+' ile yeni danışman ekleme
        2. Altında bölüm tablosundan gelen hazır listeden danışman bölümü seçimi
        3. En altta beyaz kutu içinde tıklayınca düzenlenen kulüp açıklaması
        """
        navy = ctk.CTkFrame(
            parent,
            fg_color=COLORS["sidebar_bg"],
            corner_radius=12,
        )
        navy.grid(row=0, column=column, sticky="nsew", padx=(0, 8))
        navy.grid_columnconfigure(0, weight=1)
        navy.grid_rowconfigure(5, weight=1)

        ctk.CTkLabel(
            navy,
            text="KULÜP DANIŞMANI",
            font=("Helvetica", 15, "bold"),
            text_color=COLORS["text_light"],
            anchor="w",
        ).grid(row=0, column=0, sticky="ew", padx=18, pady=(18, 2))

        self.current_advisor_label = ctk.CTkLabel(
            navy,
            text=f"Mevcut: {self.advisor_var.get() or 'Belirlenmedi'}",
            font=("Helvetica", 12),
            text_color="#CBD5E1",
            anchor="w",
        )
        self.current_advisor_label.grid(row=1, column=0, sticky="ew", padx=18, pady=(0, 10))

        advisor_row = ctk.CTkFrame(navy, fg_color="transparent")
        advisor_row.grid(row=2, column=0, sticky="ew", padx=18, pady=(0, 8))
        advisor_row.grid_columnconfigure(0, weight=1)
        advisor_row.grid_columnconfigure(1, weight=1)

        self.advisor_menu = ctk.CTkOptionMenu(
            advisor_row,
            values=self.advisor_options or ["Danışman Seç"],
            variable=self.advisor_var,
            height=30,
            corner_radius=6,
            fg_color="#FFFFFF",
            button_color="#CBD5E1",
            button_hover_color="#94A3B8",
            dropdown_fg_color="#FFFFFF",
            dropdown_text_color=COLORS["text_dark"],
            text_color=COLORS["text_dark"],
            font=("Helvetica", 11),
            command=self._on_advisor_selected,
        )
        self.advisor_menu.grid(row=0, column=0, sticky="ew", padx=(0, 6))

        add_advisor_box = ctk.CTkFrame(advisor_row, fg_color="transparent")
        add_advisor_box.grid(row=0, column=1, sticky="ew")
        add_advisor_box.grid_columnconfigure(0, weight=1)

        self.new_advisor_entry = ctk.CTkEntry(
            add_advisor_box,
            placeholder_text="Yeni danışman ekle...",
            height=30,
            corner_radius=6,
            fg_color="#FFFFFF",
            border_color="#CBD5E1",
            border_width=1,
            text_color=COLORS["text_dark"],
            font=("Helvetica", 11),
        )
        self.new_advisor_entry.grid(row=0, column=0, sticky="ew", padx=(0, 4))

        ctk.CTkButton(
            add_advisor_box,
            text="+",
            width=30,
            height=30,
            corner_radius=6,
            fg_color="#CBD5E1",
            hover_color="#94A3B8",
            text_color=COLORS["text_dark"],
            font=("Helvetica", 14, "bold"),
            command=self._add_new_advisor,
        ).grid(row=0, column=1)

        dept_box = ctk.CTkFrame(navy, fg_color="transparent")
        dept_box.grid(row=3, column=0, sticky="ew", padx=18, pady=(0, 12))
        dept_box.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            dept_box,
            text="Danışman Bölümü",
            font=("Helvetica", 12, "bold"),
            text_color=COLORS["text_light"],
            anchor="w",
        ).grid(row=0, column=0, sticky="ew", pady=(0, 4))

        ctk.CTkOptionMenu(
            dept_box,
            values=self.department_options,
            variable=self.department_var,
            height=30,
            corner_radius=6,
            fg_color="#FFFFFF",
            button_color="#CBD5E1",
            button_hover_color="#94A3B8",
            dropdown_fg_color="#FFFFFF",
            dropdown_text_color=COLORS["text_dark"],
            text_color=COLORS["text_dark"],
            font=("Helvetica", 11),
        ).grid(row=1, column=0, sticky="ew")

        ctk.CTkLabel(
            navy,
            text="Kulüp Açıklaması",
            font=("Helvetica", 14, "bold"),
            text_color=COLORS["text_light"],
            anchor="w",
        ).grid(row=4, column=0, sticky="ew", padx=18, pady=(6, 6))

        self.desc_box = ctk.CTkTextbox(
            navy,
            corner_radius=8,
            fg_color="#FFFFFF",
            border_color="#CBD5E1",
            border_width=1,
            text_color=COLORS["text_dark"],
            font=("Helvetica", 13),
            wrap="word",
        )
        self.desc_box.grid(row=5, column=0, sticky="nsew", padx=18, pady=(0, 18))
        self.desc_box.insert("1.0", self.club_data.get("description", ""))
        self.desc_box.bind("<Button-1>", lambda _e: self.desc_box.focus_set())

    def _on_advisor_selected(self, selected_name: str):
        self.current_advisor_label.configure(text=f"Mevcut: {selected_name or 'Belirlenmedi'}")

    def _add_new_advisor(self):
        new_name = self.new_advisor_entry.get().strip()
        if not new_name:
            return

        if new_name not in self.advisor_options:
            self.advisor_options.append(new_name)
            self.advisor_menu.configure(values=self.advisor_options)

        self.advisor_var.set(new_name)
        self.current_advisor_label.configure(text=f"Mevcut: {new_name}")
        self.new_advisor_entry.delete(0, "end")

    def _build_right_panel(self, parent, column: int):
        right = ctk.CTkFrame(
            parent,
            fg_color=COLORS["card_bg"],
            border_color="#CBD5E1",
            border_width=1,
            corner_radius=12,
        )
        right.grid(row=0, column=column, sticky="nsew", padx=(8, 0))
        right.grid_columnconfigure(0, weight=1)
        right.grid_rowconfigure(4, weight=1)

        ctk.CTkLabel(
            right,
            text="Yönetim Kadrosu",
            font=("Helvetica", 15, "bold"),
            text_color=COLORS["text_dark"],
            anchor="w",
        ).grid(row=0, column=0, sticky="ew", padx=18, pady=(18, 2))

        ctk.CTkLabel(
            right,
            text="Başkan, sekreter ve yönetim kurulu üyelerini seçin.",
            font=("Helvetica", 11),
            text_color=COLORS["text_muted"],
            anchor="w",
        ).grid(row=1, column=0, sticky="ew", padx=18, pady=(0, 14))

        roles_frame = ctk.CTkFrame(right, fg_color="transparent")
        roles_frame.grid(row=2, column=0, sticky="ew", padx=18, pady=(0, 12))
        roles_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            roles_frame,
            text="Başkan:",
            font=("Helvetica", 12, "bold"),
            text_color=COLORS["text_dark"],
            anchor="w",
        ).grid(row=0, column=0, sticky="w", padx=(0, 10), pady=(0, 8))

        ctk.CTkOptionMenu(
            roles_frame,
            values=self.candidate_members or ["Belirlenmedi"],
            variable=self.president_var,
            height=32,
            corner_radius=6,
            fg_color="#F1F5F9",
            button_color="#CBD5E1",
            button_hover_color="#94A3B8",
            dropdown_fg_color="#FFFFFF",
            dropdown_text_color=COLORS["text_dark"],
            text_color=COLORS["text_dark"],
            font=("Helvetica", 12),
        ).grid(row=0, column=1, sticky="ew", pady=(0, 8))

        ctk.CTkLabel(
            roles_frame,
            text="Sekreter:",
            font=("Helvetica", 12, "bold"),
            text_color=COLORS["text_dark"],
            anchor="w",
        ).grid(row=1, column=0, sticky="w", padx=(0, 10))

        ctk.CTkOptionMenu(
            roles_frame,
            values=self.candidate_members or ["Belirlenmedi"],
            variable=self.secretary_var,
            height=32,
            corner_radius=6,
            fg_color="#F1F5F9",
            button_color="#CBD5E1",
            button_hover_color="#94A3B8",
            dropdown_fg_color="#FFFFFF",
            dropdown_text_color=COLORS["text_dark"],
            text_color=COLORS["text_dark"],
            font=("Helvetica", 12),
        ).grid(row=1, column=1, sticky="ew")

        ctk.CTkLabel(
            right,
            text="Yönetim Kurulu Üyeleri",
            font=("Helvetica", 13),
            text_color=COLORS["text_dark"],
            anchor="w",
        ).grid(row=3, column=0, sticky="sw", padx=18, pady=(6, 4))

        board_box = ctk.CTkScrollableFrame(
            right,
            fg_color="#F8FAFC",
            border_color="#CBD5E1",
            border_width=1,
            corner_radius=8,
        )
        board_box.grid(row=4, column=0, sticky="nsew", padx=18, pady=(0, 18))
        board_box.grid_columnconfigure(0, weight=1)

        current_board = set(self.club_data.get("board_members", []))
        for idx, member_name in enumerate(self.candidate_members):
            var = ctk.BooleanVar(value=member_name in current_board)
            self.board_vars[member_name] = var
            ctk.CTkCheckBox(
                board_box,
                text=member_name,
                variable=var,
                font=("Helvetica", 12),
                text_color=COLORS["text_dark"],
                fg_color="#64748B",
                hover_color="#475569",
                border_color="#94A3B8",
            ).grid(row=idx, column=0, sticky="w", padx=10, pady=5)

    def _build_footer(self):
        footer = ctk.CTkFrame(self, fg_color="transparent")
        footer.grid(row=1, column=0, sticky="ew", padx=18, pady=(0, 16))

        ctk.CTkButton(
            footer,
            text="İptal",
            width=95,
            height=36,
            corner_radius=8,
            fg_color="#F1F5F9",
            hover_color="#E2E8F0",
            border_color="#CBD5E1",
            border_width=1,
            text_color=COLORS["text_dark"],
            font=("Helvetica", 12, "bold"),
            command=self.destroy,
        ).pack(side="right", padx=(8, 0))

        ctk.CTkButton(
            footer,
            text="Kaydet",
            width=110,
            height=36,
            corner_radius=8,
            fg_color=COLORS["sidebar_bg"],
            hover_color="#1E293B",
            text_color=COLORS["text_light"],
            font=("Helvetica", 12, "bold"),
            command=self._open_confirm_popup,
        ).pack(side="right")

    def _open_confirm_popup(self):
        ConfirmSavePopup(self, on_confirm=self._handle_save)

    def _handle_save(self):
        pending_advisor = self.new_advisor_entry.get().strip()

        if pending_advisor:
            self._add_new_advisor()

        advisor_name = self.advisor_var.get().strip()
        advisor_department = self.department_var.get().strip()
        description_text = self.desc_box.get("1.0", "end").strip()

        selected_board = [
            name
            for name, var in self.board_vars.items()
            if var.get()
        ]

        # Yönetim kurulu 2, 3 veya 4 kişiden oluşmalı
        if len(selected_board) not in (2, 3, 4):
            from tkinter import messagebox
            messagebox.showwarning(
                "Eksik Seçim",
                "Yönetim kurulu için 2, 3 veya 4 kişi seçmelisiniz.",
                parent=self
            )
            return

        president = self.president_var.get().strip()
        secretary = self.secretary_var.get().strip()

        if not president or not secretary:
            from tkinter import messagebox
            messagebox.showwarning(
                "Eksik Bilgi",
                "Başkan ve sekreter seçmelisiniz.",
                parent=self
            )
            return

        if president == secretary:
            from tkinter import messagebox
            messagebox.showwarning(
                "Hatalı Seçim",
                "Başkan ve sekreter aynı kişi olamaz.",
                parent=self
            )
            return

        updated = dict(self.club_data)
        updated["advisor_name"] = advisor_name
        updated["advisor_department"] = advisor_department
        updated["description"] = description_text
        updated["president"] = president
        updated["secretary"] = secretary
        updated["board_members"] = selected_board

        if self.on_save:
            result = self.on_save(updated)

            if result:
                self.destroy()