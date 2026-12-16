# ui/components/event_form.py
"""Yeni etkinlik oluşturma sayfası ve etkinlik düzenleme pop-up'ının ortak formu."""
from datetime import datetime
import customtkinter as ctk
from ui.theme import COLORS


EVENT_TYPES = [
    "Eğitim",
    "Atölye",
    "Seminer",
    "Konferans",
    "Panel",
    "Söyleşi",
    "Yarışma",
    "Turnuva",
    "Sergi",
    "Gezi",
    "Sosyal",
]

LABEL_FONT = ("Helvetica", 12, "bold")
INPUT_FONT = ("Helvetica", 12)
INPUT_BG = "#F8FAFC"


class EventForm(ctk.CTkFrame):
    """
    Etkinlik bilgileri form kartı.
    Alttaki butonlar çağıran ekran tarafından `self.action_frame` içine eklenir.
    """

    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            fg_color=COLORS["card_bg"],
            border_color=COLORS["card_border"],
            border_width=1,
            corner_radius=12,
            **kwargs,
        )
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self._build()

    # ---------- Arayüz ----------

    def _label(self, text, row, column, columnspan=1):
        if columnspan == 2:
            padx = 22
        else:
            padx = (22, 10) if column == 0 else (10, 22)

        ctk.CTkLabel(
            self,
            text=text,
            font=LABEL_FONT,
            text_color=COLORS["text_dark"],
            anchor="w",
        ).grid(
            row=row,
            column=column,
            columnspan=columnspan,
            sticky="ew",
            padx=padx,
            pady=(20, 6) if row == 0 else (0, 6),
        )

    def _entry(self, row, column, columnspan=1, placeholder=None):
        if columnspan == 2:
            padx = 22
        else:
            padx = (22, 10) if column == 0 else (10, 22)

        entry = ctk.CTkEntry(
            self,
            placeholder_text=placeholder,
            height=36,
            corner_radius=8,
            fg_color=INPUT_BG,
            border_color=COLORS["card_border"],
            border_width=1,
            text_color=COLORS["text_dark"],
            font=INPUT_FONT,
        )
        entry.grid(
            row=row,
            column=column,
            columnspan=columnspan,
            sticky="ew",
            padx=padx,
            pady=(0, 14),
        )
        return entry

    def _build(self):
        # Etkinlik Adı
        self._label("Etkinlik Adı", row=0, column=0, columnspan=2)
        self.name_entry = self._entry(row=1, column=0, columnspan=2)

        # Tarih ve Saat
        self._label("Tarih (GG.AA.YYYY)", row=2, column=0)
        self._label("Saat (SS:DD)", row=2, column=1)
        self.date_entry = self._entry(row=3, column=0, placeholder="Örn: 24.12.2026")
        self.time_entry = self._entry(row=3, column=1)

        # Yer ve Etkinlik Türü
        self._label("Etkinlik Yeri", row=4, column=0)
        self._label("Etkinlik Türü", row=4, column=1)
        self.location_entry = self._entry(row=5, column=0)

        self.type_var = ctk.StringVar(value=EVENT_TYPES[0])
        ctk.CTkComboBox(
            self,
            values=EVENT_TYPES,
            variable=self.type_var,
            border_color=COLORS["card_border"],
            height=36,
            corner_radius=8,
            fg_color=INPUT_BG,
            button_color="#CBD5E1",
            button_hover_color="#94A3B8",
            dropdown_fg_color="#FFFFFF",
            dropdown_text_color=COLORS["text_dark"],
            text_color=COLORS["text_dark"],
            font=INPUT_FONT,
        ).grid(row=5, column=1, sticky="ew", padx=(10, 22), pady=(0, 14))

        # Kontenjan
        self._label("Kontenjan (isteğe bağlı)", row=6, column=0)
        self.capacity_entry = self._entry(row=7, column=0)

        # Açıklama
        self._label("Etkinlik Açıklaması", row=8, column=0, columnspan=2)
        self.desc_box = ctk.CTkTextbox(
            self,
            height=105,
            corner_radius=8,
            fg_color=INPUT_BG,
            border_color=COLORS["card_border"],
            border_width=1,
            text_color=COLORS["text_dark"],
            font=INPUT_FONT,
            wrap="word",
        )
        self.desc_box.grid(row=9, column=0, columnspan=2, sticky="ew", padx=22, pady=(0, 14))

        # Geri bildirim mesajı + çağıran ekranın butonları
        self.feedback_label = ctk.CTkLabel(
            self,
            text="",
            font=LABEL_FONT,
            text_color=COLORS["success"],
            anchor="w",
            justify="left",
            wraplength=320,
        )
        self.feedback_label.grid(row=10, column=0, sticky="ew", padx=22, pady=(0, 18))

        self.action_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.action_frame.grid(row=10, column=1, sticky="e", padx=22, pady=(0, 18))

    # ---------- Veri ----------

    def get_values(self) -> dict:
        """Form değerlerini okur ve doğrular; hata varsa ValueError fırlatır."""
        name = self.name_entry.get().strip()
        date_str = self.date_entry.get().strip()
        time_str = self.time_entry.get().strip().replace(".", ":")
        location = self.location_entry.get().strip()
        capacity_str = self.capacity_entry.get().strip()

        if not name:
            raise ValueError("Lütfen bir etkinlik adı girin.")
        if not any(ch.isalnum() for ch in name):
            raise ValueError("Etkinlik adı en az bir harf veya rakam içermelidir.")

        try:
            event_date = datetime.strptime(date_str, "%d.%m.%Y").date()
        except ValueError:
            raise ValueError("Tarihi GG.AA.YYYY biçiminde girin (örn: 24.12.2026).") from None

        try:
            event_time = datetime.strptime(time_str, "%H:%M").time()
        except ValueError:
            raise ValueError("Saati SS:DD biçiminde girin (örn: 14:30).") from None

        capacity = None
        if capacity_str:
            if not capacity_str.isdigit() or int(capacity_str) <= 0:
                raise ValueError("Kontenjan pozitif bir tam sayı olmalıdır.")
            capacity = int(capacity_str)

        if not location:
            raise ValueError("Lütfen etkinlik yerini girin.")
        if not any(ch.isalnum() for ch in location):
            raise ValueError("Etkinlik yeri en az bir harf veya rakam içermelidir.")

        return {
            "name": name,
            "event_date": event_date,
            "event_time": event_time,
            "location": location,
            "event_type": self.type_var.get().strip(),
            "capacity": capacity,
            "description": self.desc_box.get("1.0", "end").strip(),
        }

    def set_values(self, event: dict):
        """Yönetici etkinlik listesindeki bir etkinliğin verileriyle formu doldurur."""
        self.clear()

        def fill(entry, value):
            value = "" if value in (None, "-") else str(value)
            if value:
                entry.insert(0, value)

        fill(self.name_entry, event.get("name"))
        fill(self.date_entry, event.get("date"))
        fill(self.time_entry, event.get("time"))
        fill(self.location_entry, event.get("location"))
        fill(self.capacity_entry, event.get("capacity"))

        if event.get("event_type"):
            self.type_var.set(event["event_type"])

        description = (event.get("description") or "").strip()
        if description:
            self.desc_box.insert("1.0", description)

    def clear(self):
        for entry in (
            self.name_entry,
            self.date_entry,
            self.time_entry,
            self.location_entry,
            self.capacity_entry,
        ):
            entry.delete(0, "end")
        self.desc_box.delete("1.0", "end")
        self.type_var.set(EVENT_TYPES[0])

    # ---------- Mesajlar ----------

    def show_error(self, message: str):
        self.feedback_label.configure(text=message, text_color=COLORS["error"])

    def show_success(self, message: str):
        self.feedback_label.configure(text=message, text_color=COLORS["success"])
