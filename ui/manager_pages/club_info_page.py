import customtkinter as ctk
from ui.theme import COLORS, FONTS
from ui.manager_pages.club_edit_popup import ClubEditPopup
from repositories.manager_repository import ManagerRepository
from ui.components.dialogs import show_message, show_error


class ClubInfoPage(ctk.CTkFrame):
    def __init__(self, master, club_id: int = 1, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)

        self.club_id = club_id
        self.repository = ManagerRepository()
        self.popup = None

        self.data = self.repository.get_club_info(club_id)

        self.grid_columnconfigure(0, weight=1)
        self._build_ui()

    def _clear_ui(self):
        for widget in self.winfo_children():
            widget.destroy()

    def _open_edit_popup(self):
        if self.popup is not None and self.popup.winfo_exists():
            self.popup.focus()
            return

        try:
            options = self.repository.get_club_edit_options(self.club_id)

            self.popup = ClubEditPopup(
                self,
                club_data=self.data,
                available_members=options["members"],
                available_advisors=options["advisors"],
                available_departments=options["departments"],
                on_save=self._on_club_saved,
            )

        except Exception as e:
            show_error(self, "Düzenleme Seçenekleri Yüklenemedi", e)

    def _on_club_saved(self, updated_data: dict):
        try:
            self.repository.update_club_info(self.club_id, updated_data)

            self.data = self.repository.get_club_info(self.club_id)

            self._clear_ui()
            self._build_ui()

            show_message(self, "Başarılı", "Kulüp bilgileri başarıyla güncellendi.")

            return True

        except Exception as e:
            # Hata, açık olan düzenleme penceresinin üstünde gösterilsin
            parent = self.popup if self.popup is not None and self.popup.winfo_exists() else self
            show_error(parent, "Güncelleme Yapılamadı", e)
            return False

    def _build_ui(self):
        # 1. Üst satır: Kulüp adı + sağda "DÜZENLE" butonu + altında çizgi
        header_row = ctk.CTkFrame(self, fg_color="transparent")
        header_row.grid(row=0, column=0, sticky="ew", pady=(4, 14))
        header_row.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header_row,
            text=self.data["club_name"],
            font=FONTS["page_title"],
            text_color=COLORS["text_dark"],
            anchor="w",
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkButton(
            header_row,
            text="D Ü Z E N L E",
            width=112,
            height=36,
            corner_radius=8,
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            text_color=COLORS["on_primary"],
            font=("Helvetica", 11, "bold"),
            command=self._open_edit_popup,
        ).grid(row=0, column=1, sticky="e")

        divider = ctk.CTkFrame(
            self,
            height=1,
            fg_color=COLORS["card_border"],
        )
        divider.grid(row=1, column=0, sticky="ew", pady=(4, 28))

        # 2. Açıklama kutusu
        desc_card = ctk.CTkFrame(
            self,
            fg_color=COLORS["card_bg"],
            border_color=COLORS["card_border"],
            border_width=1,
            corner_radius=12,
        )
        desc_card.grid(row=2, column=0, sticky="ew", pady=(0, 26))
        desc_card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            desc_card,
            text="KULÜP AÇIKLAMASI",
            font=("Helvetica", 11, "bold"),
            text_color=COLORS["text_muted"],
            anchor="w",
        ).grid(row=0, column=0, sticky="ew", padx=24, pady=(22, 8))

        ctk.CTkLabel(
            desc_card,
            text=self.data["description"],
            font=("Helvetica", 13),
            text_color=COLORS["text_dark"],
            justify="left",
            anchor="w",
            wraplength=760,
        ).grid(row=1, column=0, sticky="ew", padx=24, pady=(0, 26))

        # 3. Alt kısımda 3 adet bilgi kutusu
        cards_row = ctk.CTkFrame(self, fg_color="transparent")
        cards_row.grid(row=3, column=0, sticky="ew", pady=(4, 12))
        cards_row.grid_columnconfigure((0, 1, 2), weight=1, uniform="info_cards")

        self._build_management_card(cards_row, column=0)
        self._build_advisor_card(cards_row, column=1)
        self._build_stats_card(cards_row, column=2)

    def _create_info_box(self, parent, column: int) -> ctk.CTkFrame:
        padx_values = (0, 8) if column == 0 else ((8, 8) if column == 1 else (8, 0))
        box = ctk.CTkFrame(
            parent,
            fg_color=COLORS["card_bg"],
            border_color=COLORS["card_border"],
            border_width=1,
            corner_radius=12,
        )
        box.grid(row=0, column=column, sticky="nsew", padx=padx_values)
        box.grid_columnconfigure(0, weight=1)
        return box

    def _add_stacked_field(self, parent, row: int, label_text: str, value_text: str, is_last: bool = False):
        block = ctk.CTkFrame(parent, fg_color="transparent")
        block.grid(
            row=row,
            column=0,
            sticky="ew",
            padx=20,
            pady=(18 if row == 0 else 8, 18 if is_last else 8),
        )
        block.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            block,
            text=label_text.upper(),
            font=("Helvetica", 11, "bold"),
            text_color=COLORS["text_muted"],
            anchor="w",
        ).grid(row=0, column=0, sticky="ew")

        ctk.CTkLabel(
            block,
            text=value_text,
            font=("Helvetica", 14, "bold"),
            text_color=COLORS["text_dark"],
            justify="left",
            anchor="w",
            wraplength=220,
        ).grid(row=1, column=0, sticky="ew", pady=(3, 0))

    def _build_management_card(self, parent, column: int):
        box = self._create_info_box(parent, column)
        board_list = self.data.get("board_members") or []
        board_str = "\n".join(f"• {member}" for member in board_list) if board_list else "—"

        self._add_stacked_field(box, 0, "KULÜP BAŞKANI:", self.data.get("president") or "—")
        self._add_stacked_field(box, 1, "KULÜP SEKRETERİ:", self.data.get("secretary") or "—")
        self._add_stacked_field(box, 2, "YÖNETİM KURULU ÜYELERİ:", board_str, is_last=True)

    def _build_advisor_card(self, parent, column: int):
        box = self._create_info_box(parent, column)

        self._add_stacked_field(box, 0, "KULÜP DANIŞMANI:", self.data.get("advisor_name") or "—")
        self._add_stacked_field(box, 1, "BÖLÜMÜ:", self.data.get("advisor_department") or "—", is_last=True)

    def _build_stats_card(self, parent, column: int):
        box = self._create_info_box(parent, column)

        self._add_stacked_field(box, 0, "KURULUŞ TARİHİ:", self.data.get("founded_date") or "—")
        self._add_stacked_field(box, 1, "TOPLAM ÜYE SAYISI:", str(self.data.get("total_members", 0)))
        self._add_stacked_field(box, 2, "TOPLAM ETKİNLİK SAYISI:", str(self.data.get("total_events", 0)), is_last=True)