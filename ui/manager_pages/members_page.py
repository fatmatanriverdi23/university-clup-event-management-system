from datetime import date
import customtkinter as ctk
from ui.theme import COLORS, FONTS


SAMPLE_MEMBERS = [
    {
        "member_id": 1,
        "student_no": "220501014",
        "full_name": "Mehmet Kaya",
        "department": "Bilgisayar Mühendisliği",
        "joined_date": "2024-10-12",
        "attended_events": 9,
        "status": "Aktif",
        "role": "Başkan",
    },
    {
        "member_id": 2,
        "student_no": "220501048",
        "full_name": "Zeynep Demir",
        "department": "Yazılım Mühendisliği",
        "joined_date": "2024-11-03",
        "attended_events": 12,
        "status": "Aktif",
        "role": "Sekreter",
    },
    {
        "member_id": 3,
        "student_no": "230502019",
        "full_name": "Can Karaca",
        "department": "Elektrik-Elektronik Müh.",
        "joined_date": "2025-02-18",
        "attended_events": 5,
        "status": "Aktif",
        "role": "Yönetim Kurulu Üyesi",
    },
    {
        "member_id": 4,
        "student_no": "210501087",
        "full_name": "Ayşe Yılmaz",
        "department": "Endüstri Mühendisliği",
        "joined_date": "2023-10-25",
        "attended_events": 15,
        "status": "Aktif",
        "role": None,
    },
    {
        "member_id": 5,
        "student_no": "230503005",
        "full_name": "Emre Kurt",
        "department": "Bilgisayar Mühendisliği",
        "joined_date": "2025-03-10",
        "attended_events": 3,
        "status": "Pasif",
        "role": None,
    },
    {
        "member_id": 6,
        "student_no": "220504031",
        "full_name": "Elif Arslan",
        "department": "Yazılım Mühendisliği",
        "joined_date": "2024-12-01",
        "attended_events": 7,
        "status": "Aktif",
        "role": "Yönetim Kurulu Üyesi",
    },
]


SORT_OPTIONS = {
    "Katılım Tarihine Göre": "joined_date",
    "En Çok Etkinliğe Katılan": "attended_events",
    "Bölüme Göre": "department",
}


def fetch_members(
    club_id: int = 1,
    search_query: str = "",
    only_active: bool = False,
    sort_by: str = "joined_date",
    members_source: list[dict] | None = None,
) -> list[dict]:
    """
    İleride DB filtre/sıralama sorgularıyla değiştirilecek veri katmanı.
    Şimdilik örnek listede arama, aktiflik ve sıralama uygular.
    """
    rows = list(members_source if members_source is not None else SAMPLE_MEMBERS)

    if only_active:
        rows = [m for m in rows if m.get("status") == "Aktif"]

    q = (search_query or "").strip().lower()
    if q:
        rows = [
            m
            for m in rows
            if q in str(m.get("full_name", "")).lower()
            or q in str(m.get("student_no", "")).lower()
            or q in str(m.get("department", "")).lower()
        ]

    if sort_by == "attended_events":
        rows.sort(key=lambda m: m.get("attended_events", 0), reverse=True)
    elif sort_by == "department":
        rows.sort(key=lambda m: (m.get("department", "").lower(), m.get("full_name", "").lower()))
    else:  # joined_date (varsayılan: en yeni katılandan eskiye)
        rows.sort(key=lambda m: m.get("joined_date", ""), reverse=True)

    return rows


class MembersPage(ctk.CTkFrame):
    def __init__(
        self,
        master,
        club_id: int = 1,
        only_active: bool = False,
        members_data: list[dict] | None = None,
        **kwargs,
    ):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.club_id = club_id
        self.only_active = only_active
        self.all_members = list(members_data if members_data is not None else SAMPLE_MEMBERS)

        self.search_var = ctk.StringVar(value="")
        self.sort_label_var = ctk.StringVar(value="Katılım Tarihine Göre")
        self.filter_menu_visible = False

        self.grid_columnconfigure(0, weight=1)
        self._build_header_and_controls()
        self._build_filter_bar()
        self._build_cards_grid()
        self.refresh_members()

    def _build_header_and_controls(self):
        header_row = ctk.CTkFrame(self, fg_color="transparent")
        header_row.grid(row=0, column=0, sticky="ew", pady=(0, 14))
        header_row.grid_columnconfigure(0, weight=1)

        # Sol: Başlık ve alt açıklama
        title_box = ctk.CTkFrame(header_row, fg_color="transparent")
        title_box.grid(row=0, column=0, sticky="w")

        title_text = "Aktif Üyeler" if self.only_active else "Üyeler"
        sub_text = (
            "Kulüpte aktif üyeliği devam eden öğrencileri görüntüleyin ve sıralayın."
            if self.only_active
            else "Kulüp üyelerini arayın, filtreleyin ve katılım bilgilerini inceleyin."
        )

        ctk.CTkLabel(
            title_box,
            text=title_text,
            font=FONTS["page_title"],
            text_color=COLORS["text_dark"],
            anchor="w",
        ).pack(anchor="w")

        ctk.CTkLabel(
            title_box,
            text=sub_text,
            font=FONTS["page_sub"],
            text_color=COLORS["text_muted"],
            anchor="w",
        ).pack(anchor="w", pady=(3, 0))

        # Sağ: Üye arama alanı + Arama butonu + Filtrele butonu
        controls_box = ctk.CTkFrame(header_row, fg_color="transparent")
        controls_box.grid(row=0, column=1, sticky="e")

        self.search_entry = ctk.CTkEntry(
            controls_box,
            textvariable=self.search_var,
            placeholder_text="Üye veya okul no ara...",
            width=195,
            height=36,
            corner_radius=8,
            fg_color=COLORS["card_bg"],
            border_color=COLORS["card_border"],
            border_width=1,
            text_color=COLORS["text_dark"],
            font=("Helvetica", 12),
        )
        self.search_entry.pack(side="left", padx=(0, 6))
        self.search_entry.bind("<Return>", lambda _e: self.refresh_members())

        ctk.CTkButton(
            controls_box,
            text="Ara",
            width=56,
            height=36,
            corner_radius=8,
            fg_color=COLORS["card_bg"],
            hover_color="#E2E8F0",
            border_color=COLORS["card_border"],
            border_width=1,
            text_color=COLORS["text_dark"],
            font=("Helvetica", 12, "bold"),
            command=self.refresh_members,
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            controls_box,
            text="▾  Filtrele",
            width=105,
            height=36,
            corner_radius=8,
            fg_color=COLORS["primary"],
            hover_color="#1D4ED8",
            text_color=COLORS["text_light"],
            font=("Helvetica", 12, "bold"),
            command=self._toggle_filter_bar,
        ).pack(side="left")

    def _build_filter_bar(self):
        self.filter_bar = ctk.CTkFrame(
            self,
            fg_color=COLORS["card_bg"],
            border_color=COLORS["card_border"],
            border_width=1,
            corner_radius=10,
        )
        self.filter_bar.grid(row=1, column=0, sticky="ew", pady=(0, 14))
        self.filter_bar.grid_columnconfigure(1, weight=1)
        self.filter_bar.grid_remove()

        ctk.CTkLabel(
            self.filter_bar,
            text="Sıralama Ölçütü:",
            font=("Helvetica", 12, "bold"),
            text_color=COLORS["text_dark"],
        ).grid(row=0, column=0, padx=(16, 10), pady=10, sticky="w")

        sort_menu = ctk.CTkOptionMenu(
            self.filter_bar,
            values=list(SORT_OPTIONS.keys()),
            variable=self.sort_label_var,
            width=220,
            height=32,
            corner_radius=8,
            fg_color="#F8FAFC",
            button_color=COLORS["primary"],
            button_hover_color="#1D4ED8",
            dropdown_fg_color=COLORS["card_bg"],
            text_color=COLORS["text_dark"],
            font=("Helvetica", 12),
            command=lambda _choice: self.refresh_members(),
        )
        sort_menu.grid(row=0, column=1, pady=10, sticky="w")

        ctk.CTkButton(
            self.filter_bar,
            text="Sıfırla",
            width=76,
            height=30,
            corner_radius=8,
            fg_color="transparent",
            hover_color="#F1F5F9",
            border_color=COLORS["card_border"],
            border_width=1,
            text_color=COLORS["text_muted"],
            font=("Helvetica", 11, "bold"),
            command=self._reset_filters,
        ).grid(row=0, column=2, padx=(8, 16), pady=10)

    def _toggle_filter_bar(self):
        self.filter_menu_visible = not self.filter_menu_visible
        if self.filter_menu_visible:
            self.filter_bar.grid()
        else:
            self.filter_bar.grid_remove()

    def _reset_filters(self):
        self.search_var.set("")
        self.sort_label_var.set("Katılım Tarihine Göre")
        self.refresh_members()

    def _build_cards_grid(self):
        self.cards_container = ctk.CTkFrame(self, fg_color="transparent")
        self.cards_container.grid(row=2, column=0, sticky="nsew")
        self.cards_container.grid_columnconfigure((0, 1, 2), weight=1, uniform="member_cards")

    def _toggle_member_status(self, member_id: int):
        """Üyenin aktif/pasif durumunu değiştirir; pasife alınırsa rolü sıfırlar."""
        for m in self.all_members:
            if m["member_id"] == member_id:
                if m.get("status") == "Aktif":
                    m["status"] = "Pasif"
                    m["role"] = None
                else:
                    m["status"] = "Aktif"
                break
        self.refresh_members()

    def refresh_members(self):
        for widget in self.cards_container.winfo_children():
            widget.destroy()

        sort_key = SORT_OPTIONS.get(self.sort_label_var.get(), "joined_date")
        filtered = fetch_members(
            club_id=self.club_id,
            search_query=self.search_var.get(),
            only_active=self.only_active,
            sort_by=sort_key,
            members_source=self.all_members,
        )

        if not filtered:
            empty_card = ctk.CTkFrame(
                self.cards_container,
                fg_color=COLORS["card_bg"],
                border_color=COLORS["card_border"],
                border_width=1,
                corner_radius=12,
            )
            empty_card.grid(row=0, column=0, columnspan=3, sticky="ew", pady=8)
            ctk.CTkLabel(
                empty_card,
                text="Arama veya filtre kriterlerine uygun üye bulunamadı.",
                font=FONTS["page_sub"],
                text_color=COLORS["text_muted"],
            ).pack(padx=20, pady=24)
            return

        cols = 3
        for idx, member in enumerate(filtered):
            row = idx // cols
            col = idx % cols
            padx_val = (0, 8) if col == 0 else ((8, 8) if col == 1 else (8, 0))

            card = self._create_member_card(self.cards_container, member)
            card.grid(row=row, column=col, sticky="nsew", padx=padx_val, pady=8)

    def _create_member_card(self, parent, member: dict) -> ctk.CTkFrame:
        # Dikeyde biraz daha geniş, hafif dikdörtgenimsi kart
        card = ctk.CTkFrame(
            parent,
            fg_color=COLORS["card_bg"],
            border_color=COLORS["card_border"],
            border_width=1,
            corner_radius=12,
        )
        card.grid_columnconfigure(0, weight=1)

        # Üst kısım: Avatar/Baş harfler + Ad Soyad + Okul No + Bölüm
        top_box = ctk.CTkFrame(card, fg_color="transparent")
        top_box.grid(row=0, column=0, sticky="ew", padx=16, pady=(16, 10))
        top_box.grid_columnconfigure(1, weight=1)

        initials = "".join(p[0].upper() for p in member["full_name"].split()[:2])
        badge = ctk.CTkLabel(
            top_box,
            text=initials,
            width=40,
            height=40,
            corner_radius=20,
            fg_color="#EFF6FF",
            text_color=COLORS["primary"],
            font=("Helvetica", 13, "bold"),
        )
        badge.grid(row=0, column=0, rowspan=3, sticky="nw", padx=(0, 12))

        ctk.CTkLabel(
            top_box,
            text=member["full_name"],
            font=("Helvetica", 14, "bold"),
            text_color=COLORS["text_dark"],
            anchor="w",
        ).grid(row=0, column=1, sticky="ew")

        ctk.CTkLabel(
            top_box,
            text=f"No: {member['student_no']}",
            font=("Helvetica", 11, "bold"),
            text_color=COLORS["text_muted"],
            anchor="w",
        ).grid(row=1, column=1, sticky="ew", pady=(1, 0))

        ctk.CTkLabel(
            top_box,
            text=member["department"],
            font=("Helvetica", 11),
            text_color=COLORS["text_muted"],
            anchor="w",
            wraplength=175,
        ).grid(row=2, column=1, sticky="ew", pady=(1, 0))

        # İnce ayırıcı çizgi
        ctk.CTkFrame(card, height=1, fg_color=COLORS["card_border"]).grid(
            row=1, column=0, sticky="ew", padx=16, pady=(2, 10)
        )

        # Alt kısım: Kulübe katılım tarihi + Katıldığı etkinlik sayısı
        meta_box = ctk.CTkFrame(card, fg_color="transparent")
        meta_box.grid(row=2, column=0, sticky="ew", padx=16, pady=(0, 14))
        meta_box.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            meta_box,
            text=f"Katılım Tarihi: {member['joined_date']}",
            font=("Helvetica", 12),
            text_color=COLORS["text_dark"],
            anchor="w",
        ).grid(row=0, column=0, sticky="ew")

        ctk.CTkLabel(
            meta_box,
            text=f"Katıldığı Etkinlik: {member['attended_events']}",
            font=("Helvetica", 12, "bold"),
            text_color=COLORS["primary"],
            anchor="w",
        ).grid(row=1, column=0, sticky="ew", pady=(4, 0))

        # Durum bilgisi ve Aktif/Pasif geçiş butonu
        status_row = ctk.CTkFrame(card, fg_color="transparent")
        status_row.grid(row=3, column=0, sticky="ew", padx=16, pady=(0, 14))
        status_row.grid_columnconfigure(0, weight=1)

        is_active = member.get("status") == "Aktif"
        status_color = "#15803D" if is_active else "#B91C1C"
        status_text = f"● {member.get('status', 'Aktif')}"
        if member.get("role"):
            status_text += f" · {member['role']}"

        ctk.CTkLabel(
            status_row,
            text=status_text,
            font=("Helvetica", 11, "bold"),
            text_color=status_color,
            anchor="w",
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkButton(
            status_row,
            text="Pasife Al" if is_active else "Aktif Yap",
            width=74,
            height=26,
            corner_radius=6,
            fg_color="transparent",
            hover_color="#F1F5F9",
            border_color=COLORS["card_border"],
            border_width=1,
            text_color=COLORS["text_dark"],
            font=("Helvetica", 11),
            command=lambda mid=member["member_id"]: self._toggle_member_status(mid),
        ).grid(row=0, column=1, sticky="e")

        return card