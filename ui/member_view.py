
import customtkinter as ctk

from ui.theme import COLORS, FONTS
from ui.components.sidebar import Sidebar
from ui.components.topbar import Topbar
from ui.components.event_card import EventCard
from ui.components.club_card import ClubCard
from ui.components.announcement_card import AnnouncementCard
from services.member_service import MemberService


class MemberView(ctk.CTkFrame):
    def __init__(
        self,
        master,
        member_id=1,
        on_logout=None,
        on_switch_to_manager=None,
        **kwargs
    ):
        super().__init__(
            master,
            fg_color=COLORS["main_bg"],
            corner_radius=0,
            **kwargs
        )

        self.member_id = member_id
        self.on_logout = on_logout
        self.on_switch_to_manager = on_switch_to_manager
        self.service = MemberService()

        self.data = self.service.get_dashboard_data(member_id)
        self.member = self.data["member"]

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.sidebar = Sidebar(
            self,
            on_navigate=self.show_page,
            on_logout=self._logout,
            on_switch_to_manager=self.on_switch_to_manager,
            member_name=self.member["name"],
            member_role="Üye"
        )
        self.sidebar.grid(row=0, column=0, sticky="ns")

        self.content_area = ctk.CTkFrame(
            self,
            fg_color=COLORS["main_bg"],
            corner_radius=0
        )
        self.content_area.grid(row=0, column=1, sticky="nsew")
        self.content_area.grid_columnconfigure(0, weight=1)
        self.content_area.grid_rowconfigure(1, weight=1)

        self.topbar = Topbar(
            self.content_area,
            self.member["name"]
        )
        self.topbar.grid(row=0, column=0, sticky="ew")

        self.page_area = ctk.CTkScrollableFrame(
            self.content_area,
            fg_color=COLORS["main_bg"],
            corner_radius=0
        )
        self.page_area.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=28,
            pady=24
        )
        self.page_area.grid_columnconfigure(0, weight=1)

        self.show_page("home")

    def _clear_page(self):
        for widget in self.page_area.winfo_children():
            widget.destroy()

    def _page_heading(self, title, subtitle):
        ctk.CTkLabel(
            self.page_area,
            text=title,
            font=FONTS["page_title"],
            text_color=COLORS["text_dark"],
            anchor="w"
        ).grid(
            row=0,
            column=0,
            sticky="ew",
            pady=(0, 5)
        )

        ctk.CTkLabel(
            self.page_area,
            text=subtitle,
            font=FONTS["page_sub"],
            text_color=COLORS["text_muted"],
            anchor="w"
        ).grid(
            row=1,
            column=0,
            sticky="ew",
            pady=(0, 22)
        )

    def _section_title(self, text, row):
        ctk.CTkLabel(
            self.page_area,
            text=text,
            font=("Helvetica", 17, "bold"),
            text_color=COLORS["text_dark"],
            anchor="w"
        ).grid(
            row=row,
            column=0,
            sticky="ew",
            pady=(12, 12)
        )

    def _show_event_cards(self, events, start_row=0):
        if not events:
            ctk.CTkLabel(
                self.page_area,
                text="Bu kategoride henüz etkinlik bulunmuyor.",
                font=FONTS["page_sub"],
                text_color=COLORS["text_muted"]
            ).grid(
                row=start_row,
                column=0,
                sticky="w",
                pady=12
            )
            return

        # Üç sütunu barındıran ana alan
        columns_container = ctk.CTkFrame(
            self.page_area,
            fg_color="transparent"
        )
        columns_container.grid(
            row=start_row,
            column=0,
            sticky="ew",
            pady=5
        )

        for column in range(3):
            columns_container.grid_columnconfigure(
                column,
                weight=1,
                uniform="event_columns"
            )

        # Her sütun kendi Frame'i içinde tutulur.
        # Böylece bir sütundaki kart açıldığında diğer sütunlar etkilenmez.
        column_frames = []

        for column in range(3):
            column_frame = ctk.CTkFrame(
                columns_container,
                fg_color="transparent"
            )
            column_frame.grid(
                row=0,
                column=column,
                sticky="new",
                padx=6
            )
            column_frame.grid_columnconfigure(0, weight=1)

            column_frames.append(column_frame)

        # Etkinlikleri sütunlara sırayla dağıt
        for index, event in enumerate(events):
            column_index = index % 3
            column_frame = column_frames[column_index]

            card = EventCard(
                column_frame,
                event,
                on_register=self._confirm_event_registration
            )
            card.pack(
                fill="x",
                pady=6
            )

    
    def _show_club_cards(self, clubs, start_row=0, on_join=None):
        if not clubs:
            ctk.CTkLabel(
                self.page_area,
                text="Gösterilecek kulüp bulunmuyor.",
                font=FONTS["page_sub"],
                text_color=COLORS["text_muted"]
            ).grid(
                row=start_row,
                column=0,
                sticky="w",
                pady=12
            )
            return

        # Üç bağımsız sütun
        columns_container = ctk.CTkFrame(
            self.page_area,
            fg_color="transparent"
        )
        columns_container.grid(
            row=start_row,
            column=0,
            sticky="ew",
            pady=5
        )

        for column in range(3):
            columns_container.grid_columnconfigure(
                column,
                weight=1,
                uniform="club_columns"
            )

        column_frames = []

        for column in range(3):
            column_frame = ctk.CTkFrame(
                columns_container,
                fg_color="transparent"
            )
            column_frame.grid(
                row=0,
                column=column,
                sticky="new",
                padx=6
            )
            column_frame.grid_columnconfigure(0, weight=1)
            column_frames.append(column_frame)

        for index, club in enumerate(clubs):
            column_index = index % 3

            card = ClubCard(
                column_frames[column_index],
                club,
                on_join=on_join
            )
            card.pack(
                fill="x",
                pady=6
            )


    def _show_announcement_cards(self, announcements, start_row=0):
        if not announcements:
            ctk.CTkLabel(
                self.page_area,
                text="Henüz duyuru bulunmuyor.",
                font=FONTS["page_sub"],
                text_color=COLORS["text_muted"]
            ).grid(
                row=start_row,
                column=0,
                sticky="w"
            )
            return

        for index, announcement in enumerate(announcements):
            card = AnnouncementCard(
                self.page_area,
                announcement,
                on_register=self._register_event
            )

            card.grid(
                row=start_row + index,
                column=0,
                sticky="ew",
                pady=8
            )

    def show_page(self, page):
        self._clear_page()

        if page == "home":
            self._show_home()

        elif page == "attended_events":
            self._show_attended_events()

        elif page == "upcoming_events":
            self._show_upcoming_events()

        elif page == "clubs":
            self._show_clubs()

        elif page == "discover_clubs":
            self._show_discover_clubs()

        elif page == "announcements":
            self._show_announcements()

    def _show_home(self):
        self._page_heading(
            "Ana Sayfa",
            "Kulüp ve etkinlik faaliyetlerinize genel bakış."
        )

        events = self.data["events"]
        clubs = self.data["clubs"]
        announcements = self.data["announcements"]

        summary = ctk.CTkFrame(
            self.page_area,
            fg_color="transparent"
        )
        summary.grid(
            row=2,
            column=0,
            sticky="ew",
            pady=(0, 18)
        )
        summary.grid_columnconfigure((0, 1, 2), weight=1)

        summary_items = [
            ("Bulunduğum Kulüpler", len(clubs)),
            (
                "Katıldığım Etkinlikler",
                len([e for e in events if e["status"] == "Katıldım"])
            ),
            (
                "Katılacağım Etkinlikler",
                len([e for e in events if e["status"] == "Katılacağım"])
            ),
        ]

        for column, (label, value) in enumerate(summary_items):
            card = ctk.CTkFrame(
                summary,
                fg_color=COLORS["card_bg"],
                border_color=COLORS["card_border"],
                border_width=1,
                corner_radius=12
            )
            card.grid(
                row=0,
                column=column,
                sticky="ew",
                padx=8
            )

            ctk.CTkLabel(
                card,
                text=str(value),
                font=("Helvetica", 27, "bold"),
                text_color=COLORS["accent_text"]
            ).pack(pady=(16, 3))

            ctk.CTkLabel(
                card,
                text=label,
                font=FONTS["small"],
                text_color=COLORS["text_muted"]
            ).pack(pady=(0, 16))

        self._section_title("Yaklaşan Etkinlikler", 3)

        upcoming = [
            event for event in events
            if event["status"] == "Katılacağım"
        ]

        self._show_event_cards(upcoming[:3], 4)

        self._section_title("Son Duyurular", 5)
        self._show_announcement_cards(announcements[:2], 6)

    def _show_attended_events(self):
        self._page_heading(
            "Katıldığım Etkinlikler",
            "Daha önce katılım sağladığınız etkinlikler."
        )

        events = [
            event for event in self.data["events"]
            if event["status"] == "Katıldım"
        ]

        self._show_event_cards(events, 2)

    def _show_upcoming_events(self):
        self._page_heading(
            "Katılacağım Etkinlikler",
            "Kayıt olduğunuz ve katılmayı planladığınız etkinlikler."
        )

        events = [
            event for event in self.data["events"]
            if event["status"] == "Katılacağım"
        ]

        self._show_event_cards(events, 2)

    def _show_clubs(self):
        self._page_heading(
            "Bulunduğum Kulüpler",
            "Üyesi olduğunuz kulüpler ve görevleriniz."
        )

        self._show_club_cards(self.data["clubs"], 2)

    
    def _show_discover_clubs(self):
        self._page_heading(
            "Kulüpleri Keşfet",
            "İlginizi çeken kulübü seçerek detaylarını inceleyebilir ve katılım başvurusu oluşturabilirsiniz."
        )

        joined_ids = {
            club["id"] for club in self.data["clubs"]
        }

        available = [
            club for club in self.data["available_clubs"]
            if club["id"] not in joined_ids
        ]

        self._show_club_cards(
            available,
            start_row=2,
            on_join=self._confirm_club_membership
        )


    def _confirm_event_registration(self, event):
        if event["status"] in ("Katılacağım", "Katıldım"):
            return

        dialog = ctk.CTkToplevel(self)
        dialog.title("Etkinlik Kaydı")
        dialog.geometry("430x240")
        dialog.resizable(False, False)
        dialog.transient(self.winfo_toplevel())
        dialog.grab_set()

        message = (
            f'{event["date"]}'
            f'{"" if event.get("time", "-") == "-" else " saat " + event["time"]}'
            ' tarihinde gerçekleşecek\n'
            f'"{event["name"]}" etkinliğine kaydolmak istiyor musunuz?'
        )

        ctk.CTkLabel(
            dialog,
            text=message,
            font=FONTS["input"],
            text_color=COLORS["text_dark"],
            wraplength=380,
            justify="center"
        ).pack(padx=20, pady=(35, 25))

        buttons = ctk.CTkFrame(dialog, fg_color="transparent")
        buttons.pack(pady=10)

        ctk.CTkButton(
            buttons,
            text="Vazgeç",
            command=dialog.destroy
        ).pack(side="left", padx=8)

        ctk.CTkButton(
            buttons,
            text="Evet, Kaydol",
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            text_color=COLORS["on_primary"],
            command=lambda: self._register_event(event, dialog)
        ).pack(side="left", padx=8)

    def _register_event(self, event, dialog=None):
        if dialog is not None:
            dialog.destroy()

        try:
            self.service.register_event(
                self.member_id,
                event["id"]
            )

            self.data = self.service.get_dashboard_data(self.member_id)
            self.show_page("upcoming_events")

        except Exception as error:
            print("Etkinlik kayıt hatası:", error)

            from tkinter import messagebox
            messagebox.showerror(
                "Kayıt Hatası",
                str(error)
            )

    def _confirm_club_membership(self, club):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Kulüp Katılımı")
        dialog.geometry("420x220")
        dialog.resizable(False, False)
        dialog.transient(self.winfo_toplevel())
        dialog.grab_set()

        ctk.CTkLabel(
            dialog,
            text=f'"{club["name"]}" kulübüne katılmak istiyor musunuz?',
            font=FONTS["input"],
            text_color=COLORS["text_dark"],
            wraplength=360,
            justify="center"
        ).pack(padx=20, pady=(35, 25))

        buttons = ctk.CTkFrame(dialog, fg_color="transparent")
        buttons.pack(pady=10)

        ctk.CTkButton(
            buttons,
            text="Vazgeç",
            command=dialog.destroy
        ).pack(side="left", padx=8)

        ctk.CTkButton(
            buttons,
            text="Evet, Katıl",
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            text_color=COLORS["on_primary"],
            command=lambda: self._join_club(dialog, club)
        ).pack(side="left", padx=8)

    def _join_club(self, dialog, club):
        dialog.destroy()

        try:
            self.service.join_club(
                self.member_id,
                club["id"]
            )

            self.data = self.service.get_dashboard_data(self.member_id)
            self.show_page("clubs")

        except Exception as error:
            print("Kulüp katılım hatası:", error)
            from tkinter import messagebox
            messagebox.showerror(
                "Katılım Hatası",
                str(error)
            )

    def _show_announcements(self):
        self._page_heading(
            "Duyurular",
            "Üniversitedeki kulüplerden ve koordinatörlükten güncel duyurular."
        )

        self._show_announcement_cards(
            self.data["announcements"],
            2
        )

    def _logout(self):
        if self.on_logout:
            self.on_logout()
