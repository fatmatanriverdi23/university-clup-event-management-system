# ui/theme.py

COLORS = {
    "sidebar_bg": "#16243E",       # Sol koyu lacivert panel
    "sidebar_accent": "#23385E",
    "main_bg": "#F8FAFC",          # Sağ açık zemin
    "card_bg": "#FFFFFF",          # Beyaz giriş kartı
    "card_border": "#E2E8F0",
    "primary": "#4682B4",          # Ana buton rengi (çelik mavisi)
    "primary_hover": "#36648B",    # Üzerine gelince biraz daha koyu
    "on_primary": "#FFFFFF",       # Mavi buton üstündeki yazı (beyaz)
    "accent_text": "#36648B",      # Beyaz zeminde vurgulu yazı (koyu çelik mavisi)
    "accent_soft": "#E6EFF7",      # Açık çelik mavisi rozet zemini
    "text_dark": "#0F172A",        # Koyu başlık/metin rengi
    "text_muted": "#64748B",       # Alt başlık ve etiket rengi
    "text_light": "#FFFFFF",
    "input_bg": "#FFFFFF",
    "input_border": "#CBD5E1",
    "error": "#DC2626",
    "danger": "#DC2626",           # Silme / iptal gibi geri alınamaz işlemler
    "danger_hover": "#B91C1C",
    "success": "#15803D",
}

FONTS = {
    "brand_title": ("Helvetica", 21, "bold"),
    "brand_sub": ("Helvetica", 11, "normal"),
    "page_title": ("Helvetica", 25, "bold"),
    "page_sub": ("Helvetica", 12, "normal"),
    "label": ("Helvetica", 12, "bold"),
    "input": ("Helvetica", 13, "normal"),
    "button": ("Helvetica", 13, "bold"),
    "small": ("Helvetica", 11, "normal"),
    "error": ("Helvetica", 11, "normal"),
}

def apply_ctk_theme():
    """Renk verilmemiş customtkinter butonlarını da proje rengine çeker.
    Herhangi bir widget oluşturulmadan önce çağrılmalıdır."""
    import customtkinter as ctk

    button = ctk.ThemeManager.theme["CTkButton"]
    button["fg_color"] = [COLORS["primary"], COLORS["primary"]]
    button["hover_color"] = [COLORS["primary_hover"], COLORS["primary_hover"]]
    button["text_color"] = [COLORS["on_primary"], COLORS["on_primary"]]
