# ui/login_view.py
import os
import customtkinter as ctk
from PIL import Image, ImageDraw
from db.auth_repository import login_student
from ui.theme import COLORS, FONTS


class LoginView(ctk.CTkFrame):
    def __init__(self, master, on_login_submit, **kwargs):
        super().__init__(master, fg_color=COLORS["main_bg"], corner_radius=0, **kwargs)
        self.on_login_submit = on_login_submit
        self._logo_image = None

        self.grid_columnconfigure(0, weight=1, minsize=340)
        self.grid_columnconfigure(1, weight=2)
        self.grid_rowconfigure(0, weight=1)

        self._build_left_panel()
        self._build_right_panel()

    def _load_marmara_logo(self):
        logo_path = os.path.join("assets", "marmara_logo.png")
        if os.path.exists(logo_path):
            pil_img = Image.open(logo_path).convert("RGBA")
            return ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(135, 135))

        size = 135
        img = Image.new("RGBA", (size, size), (22, 36, 62, 0))
        draw = ImageDraw.Draw(img)
        draw.ellipse((6, 6, size - 6, size - 6), fill="#FFFFFF", outline="#991B1B", width=4)
        draw.ellipse((14, 14, size - 14, size - 14), outline="#16243E", width=2)
        return ctk.CTkImage(light_image=img, dark_image=img, size=(size, size))

    def _build_left_panel(self):
        left_panel = ctk.CTkFrame(
            self,
            fg_color=COLORS["sidebar_bg"],
            corner_radius=0,
        )
        left_panel.grid(row=0, column=0, sticky="nsew")
        left_panel.grid_columnconfigure(0, weight=1)
        left_panel.grid_rowconfigure(0, weight=1)
        left_panel.grid_rowconfigure(2, weight=1)

        center_box = ctk.CTkFrame(left_panel, fg_color="transparent")
        center_box.grid(row=1, column=0, padx=24)

        self._logo_image = self._load_marmara_logo()
        logo_label = ctk.CTkLabel(center_box, image=self._logo_image, text="")
        logo_label.pack(pady=(0, 16))

        if not os.path.exists(os.path.join("assets", "marmara_logo.png")):
            badge_text = ctk.CTkLabel(
                logo_label,
                text="MU\n1883",
                font=("Helvetica", 20, "bold"),
                text_color="#991B1B",
                fg_color="#FFFFFF",
            )
            badge_text.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(
            center_box,
            text="MARMARA ÜNİVERSİTESİ",
            font=FONTS["brand_title"],
            text_color=COLORS["text_light"],
        ).pack()

        ctk.CTkLabel(
            center_box,
            text="ÖĞRENCİ KULÜP SİSTEMİ",
            font=FONTS["brand_sub"],
            text_color="#CBD5E1",
        ).pack(pady=(4, 12))

        ctk.CTkFrame(center_box, width=64, height=2, fg_color="#475569").pack()

    def _build_right_panel(self):
        right_panel = ctk.CTkFrame(self, fg_color=COLORS["main_bg"], corner_radius=0)
        right_panel.grid(row=0, column=1, sticky="nsew")
        right_panel.grid_columnconfigure(0, weight=1)
        right_panel.grid_rowconfigure(0, weight=1)
        right_panel.grid_rowconfigure(4, weight=1)

        header_box = ctk.CTkFrame(right_panel, fg_color="transparent")
        header_box.grid(row=1, column=0, pady=(0, 20))

        ctk.CTkLabel(
            header_box,
            text="KULÜP YÖNETİM SİSTEMİ",
            font=FONTS["page_title"],
            text_color=COLORS["text_dark"],
        ).pack()

        ctk.CTkLabel(
            header_box,
            text="Öğrenci E-Postası ve BYS Şifresi ile Giriş Yapın",
            font=FONTS["page_sub"],
            text_color=COLORS["text_muted"],
        ).pack(pady=(4, 8))

        ctk.CTkFrame(header_box, width=180, height=2, fg_color="#CBD5E1").pack()

        card = ctk.CTkFrame(
            right_panel,
            fg_color=COLORS["card_bg"],
            border_color=COLORS["card_border"],
            border_width=1,
            corner_radius=14,
            width=500,
            height=330,
        )
        card.grid(row=2, column=0, padx=40, pady=8)
        card.grid_propagate(False)
        card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            card,
            text="Öğrenci E-Postası",
            font=FONTS["label"],
            text_color=COLORS["text_dark"],
            anchor="w",
        ).grid(row=0, column=0, padx=36, pady=(28, 6), sticky="ew")

        self.email_entry = ctk.CTkEntry(
            card,
            placeholder_text="ornek@marun.edu.tr",
            font=FONTS["input"],
            height=44,
            fg_color=COLORS["input_bg"],
            border_color=COLORS["input_border"],
            text_color=COLORS["text_dark"],
        )
        self.email_entry.grid(row=1, column=0, padx=36, pady=(0, 16), sticky="ew")

        ctk.CTkLabel(
            card,
            text="BYS Şifresi",
            font=FONTS["label"],
            text_color=COLORS["text_dark"],
            anchor="w",
        ).grid(row=2, column=0, padx=36, pady=(0, 6), sticky="ew")

        self.password_entry = ctk.CTkEntry(
            card,
            placeholder_text="••••••••",
            show="•",
            font=FONTS["input"],
            height=44,
            fg_color=COLORS["input_bg"],
            border_color=COLORS["input_border"],
            text_color=COLORS["text_dark"],
        )
        self.password_entry.grid(row=3, column=0, padx=36, pady=(0, 8), sticky="ew")
        self.password_entry.bind("<Return>", lambda _event: self._handle_submit())

        self.error_label = ctk.CTkLabel(
            card,
            text="",
            font=FONTS["error"],
            text_color=COLORS["error"],
            anchor="w",
        )
        self.error_label.grid(row=4, column=0, padx=36, pady=(0, 6), sticky="ew")

        self.login_btn = ctk.CTkButton(
            card,
            text="Giriş Yap",
            font=FONTS["button"],
            height=44,
            corner_radius=8,
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            text_color=COLORS["text_light"],
            command=self._handle_submit,
        )
        self.login_btn.grid(row=5, column=0, padx=36, pady=(4, 24), sticky="ew")

        ctk.CTkLabel(
            right_panel,
            text="Marmara Üniversitesi  •  Kulüp ve Etkinlik Portalı",
            font=FONTS["small"],
            text_color="#94A3B8",
        ).grid(row=3, column=0, pady=(16, 0))

    
    def _handle_submit(self):
        email = self.email_entry.get().strip()
        password = self.password_entry.get()

        if not email or not password:
            self.set_error("Lütfen öğrenci e-postası ve BYS şifrenizi girin.")
            return

        try:
            student = login_student(email, password)

            if student:
                self.clear_error()
                self.on_login_submit(student)
            else:
                self.set_error("Bu e-posta adresiyle kayıtlı öğrenci bulunamadı.")

        except Exception as error:
            print("Giriş hatası:", error)

            if self.winfo_exists():
                self.set_error("Giriş sırasında bir hata oluştu!")


    def set_error(self, message: str):
        self.error_label.configure(text=message)

    def clear_error(self):
        self.error_label.configure(text="")