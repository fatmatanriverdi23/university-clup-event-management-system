# ui/components/dialogs.py
"""
Portalın ortak pop-up pencereleri.
Tüm onay, uyarı ve hata mesajları bu pencerelerle gösterilir; böylece hiçbir
uyarı sistem penceresi ya da ham veritabanı mesajı olarak görünmez.
"""
import customtkinter as ctk
import pyodbc
from ui.theme import COLORS, FONTS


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
        # Kulüp düzenleme gibi "her zaman üstte" pencerelerin arkasında kalmasın
        self.attributes("-topmost", True)
        self.lift()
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

        # Uzun mesajlarda pencere içeriğe göre uzasın
        self.update_idletasks()
        scaling = ctk.ScalingTracker.get_window_scaling(self)
        needed = int((container.winfo_reqheight() + 40) / scaling)
        if needed > 175:
            self.geometry(f"380x{needed}")

    def _handle_confirm(self):
        self.destroy()
        if self.on_confirm:
            self.on_confirm()


def show_message(master, title: str, message: str, on_close=None):
    """Tek butonlu ('Tamam') bilgi / uyarı / hata pop-up'ı."""
    parent = master.winfo_toplevel() if master is not None else None
    return ConfirmDialog(
        parent,
        title=title,
        message=message,
        confirm_text="Tamam",
        show_cancel=False,
        on_confirm=on_close,
    )


def friendly_error(exc: Exception) -> str:
    """Hatayı kullanıcıya gösterilecek anlaşılır Türkçe mesaja çevirir."""
    # Uygulamanın kendi doğrulama mesajları zaten Türkçe ve anlaşılır
    if isinstance(exc, ValueError):
        return str(exc)

    text = str(exc)
    lowered = text.lower()

    # Ayrıntıyı geliştirici için terminale yaz, kullanıcıya gösterme
    print("Hata ayrıntısı:", repr(exc))

    if isinstance(exc, RuntimeError) and "bağlantı" in lowered:
        return "Veritabanına bağlanılamadı. Lütfen bağlantınızı kontrol edip tekrar deneyin."

    if isinstance(exc, pyodbc.Error):
        if "birden fazla kulubun yonetiminde" in lowered or "uq_kulupbaskan" in lowered or "uq_kulupsekreter" in lowered:
            return "Bir öğrenci birden fazla kulübün yönetiminde yer alamaz."
        if "uq_kulupdanisman" in lowered:
            return "Bir danışman yalnızca bir kulübe danışmanlık yapabilir."
        if "ck_kulupbaskansekreter" in lowered:
            return "Başkan ve sekreter aynı kişi olamaz."
        if "ck_uyelikdurumu_rol" in lowered:
            return "Üyelik durumu ile rol bilgisi uyumsuz."
        if "primary key" in lowered or "duplicate key" in lowered:
            return "Bu kayıt zaten mevcut."
        if "foreign key" in lowered and "delete" in lowered:
            return "Bu kayda bağlı başka kayıtlar olduğu için işlem yapılamaz."
        if "foreign key" in lowered:
            return "İlgili kayıt bulunamadı."
        if isinstance(exc, (pyodbc.OperationalError, pyodbc.InterfaceError)) or "08001" in text or "timeout" in lowered:
            return "Veritabanına bağlanılamadı. Lütfen bağlantınızı kontrol edip tekrar deneyin."
        return "Veritabanı işlemi sırasında beklenmeyen bir hata oluştu."

    return "Beklenmeyen bir hata oluştu. Lütfen tekrar deneyin."


def show_error(master, title: str, exc: Exception, on_close=None):
    """Hatayı anlaşılır mesaja çevirip portal pop-up'ında gösterir."""
    return show_message(master, title, friendly_error(exc), on_close=on_close)
