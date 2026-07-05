"""
estilos.py — Modernizado con ttkbootstrap + Font Awesome TTF
"""
import json
from pathlib import Path

# ── Rutas base ────────────────────────────────────────────────────────────────
_THIS_DIR = Path(__file__).parent
_ROOT_DIR = _THIS_DIR.parent
_ASSETS_DIR = _ROOT_DIR / "assets"
_FONTS_DIR  = _ASSETS_DIR / "fonts"
_FA_TTF     = _FONTS_DIR / "fa-solid-900.ttf"

# ── ttkbootstrap ──────────────────────────────────────────────────────────────
try:
    import ttkbootstrap as ttkb
    from ttkbootstrap.constants import *
    TTKBOOTSTRAP_OK = True
except ImportError:
    TTKBOOTSTRAP_OK = False

# ── tkinter font ─────────────────────────────────────────────────────────────
_FA_FONT_LOADED = False
FA_FONT_NAME    = "FontAwesome"   # nombre interno que registramos en Tk

# ═══════════════════════════════════════════════════════════════════════════════
#  Font Awesome — tabla de iconos unicode
# ═══════════════════════════════════════════════════════════════════════════════

FA = {
    "home":        "\uf015",
    "search":      "\uf002",
    "plus":        "\uf067",
    "edit":        "\uf044",
    "trash":       "\uf2ed",
    "save":        "\uf0c7",
    "check":       "\uf00c",
    "times":       "\uf00d",
    "eye":         "\uf06e",
    "eye_slash":   "\uf070",
    "key":         "\uf084",
    "lock":        "\uf023",
    "unlock":      "\uf09c",
    "sign_in":     "\uf2f6",
    "sign_out":    "\uf2f5",
    "book":        "\uf02d",
    "books":       "\uf5db",
    "user":        "\uf007",
    "users":       "\uf0c0",
    "user_tie":    "\uf508",
    "exchange":    "\uf362",
    "dollar":      "\uf155",
    "warning":     "\uf071",
    "bell":        "\uf0f3",
    "bell_slash":  "\uf1f6",
    "chart_bar":   "\uf080",
    "chart_line":  "\uf201",
    "cog":         "\uf013",
    "cogs":        "\uf085",
    "database":    "\uf1c0",
    "history":     "\uf1da",
    "shield":      "\uf3ed",
    "roles":       "\uf509",
    "file_pdf":    "\uf1c1",
    "moon":        "\uf186",
    "sun":         "\uf185",
    "envelope":    "\uf0e0",
    "tag":         "\uf02b",
    "list":        "\uf03a",
    "filter":      "\uf0b0",
    "refresh":     "\uf021",
    "calendar":    "\uf133",
    "clock":       "\uf017",
    "id_card":     "\uf2c2",
    "print":       "\uf02f",
    "download":    "\uf019",
    "upload":      "\uf093",
    "info":        "\uf129",
    "question":    "\uf128",
    "crown":       "\uf521",
    "graduation":  "\uf19d",
    "flask":       "\uf0c3",
    "tools":       "\uf7d9",
    "clipboard":   "\uf328",
}

# Emoji fallback (cuando la TTF no carga)
_FA_EMOJI = {
    "home":"🏠","search":"🔍","plus":"➕","edit":"✏️","trash":"🗑️","save":"💾",
    "check":"✅","times":"❌","eye":"👁","key":"🔑","lock":"🔒","sign_out":"🚪",
    "book":"📚","books":"📚","user":"👤","users":"👥","user_tie":"👔",
    "exchange":"🔄","dollar":"💰","warning":"⚠️","bell":"🔔","bell_slash":"🔕",
    "chart_bar":"📊","chart_line":"📈","cog":"⚙️","cogs":"⚙️","database":"💾",
    "history":"📜","shield":"🛡️","roles":"🎭","file_pdf":"📄","moon":"🌙",
    "sun":"☀️","envelope":"✉️","tag":"🏷️","list":"📋","filter":"🔽",
    "refresh":"🔄","calendar":"📅","clock":"🕐","id_card":"🪪","print":"🖨️",
    "download":"⬇️","upload":"⬆️","info":"ℹ️","question":"❓","crown":"👑",
    "graduation":"🎓","flask":"🔬","tools":"🔧","clipboard":"📋","sign_in":"🔐",
}


def cargar_fa_font(root) -> bool:
    """Registra la TTF de Font Awesome en Tk. Llamar después de crear la ventana root."""
    global _FA_FONT_LOADED
    if _FA_FONT_LOADED:
        return True
    if not _FA_TTF.exists():
        return False
    try:
        # Registrar la fuente en Tk usando tkfont
        from tkinter import font as tkfont
        tkfont.families(root)  # fuerza la inicialización del sistema de fuentes
        # Cargar la TTF en el sistema de fuentes de Tk
        root.tk.call("font", "create", FA_FONT_NAME)
        # Usar el archivo TTF directamente vía Tk source
        import sys
        if sys.platform.startswith("linux"):
            import subprocess
            subprocess.run(["fc-cache", "-f"], capture_output=True)
        _FA_FONT_LOADED = True
        return True
    except Exception:
        return False


def fa_icon(nombre: str, size: int = 14) -> dict:
    """
    Retorna un dict con kwargs para tk.Label/Button con el icono FA.
    Uso: tk.Label(parent, **fa_icon('book', 16))
    """
    if _FA_FONT_LOADED:
        return {
            "text":  FA.get(nombre, "\uf128"),
            "font": (FA_FONT_NAME, size),
        }
    # Fallback emoji
    return {
        "text": _FA_EMOJI.get(nombre, "•"),
        "font": ("Segoe UI", size),
    }


def fa_text(nombre: str) -> str:
    """Solo el carácter unicode o emoji del icono."""
    if _FA_FONT_LOADED:
        return FA.get(nombre, "\uf128")
    return _FA_EMOJI.get(nombre, "•")


# ═══════════════════════════════════════════════════════════════════════════════
#  Temas Bootstrap + paleta custom
# ═══════════════════════════════════════════════════════════════════════════════

TEMAS_BOOTSTRAP = {
    "light": "litera",
    "dark":  "darkly",
}

TEMAS = {
    "light": {
        "bg_principal":     "#f0f2f5",
        "bg_secundario":    "#ffffff",
        "bg_sidebar":       "#003876",
        "bg_sidebar_hover": "#0057a8",
        "bg_card":          "#ffffff",
        "bg_header":        "#003876",
        "fg_principal":     "#2c3e50",
        "fg_secundario":    "#7f8c8d",
        "fg_sidebar":       "#ecf0f1",
        "fg_sidebar_activo":"#ffffff",
        "acento":           "#0d6efd",
        "acento_hover":     "#0b5ed7",
        "success":          "#198754",
        "warning":          "#ffc107",
        "danger":           "#dc3545",
        "info":             "#0dcaf0",
        "borde":            "#dee2e6",
        "entrada_bg":       "#ffffff",
        "entrada_fg":       "#212529",
        "tabla_header":     "#0d6efd",
        "tabla_header_fg":  "#ffffff",
        "tabla_fila_par":   "#f8f9fa",
        "tabla_fila_impar": "#ffffff",
        "tabla_seleccion":  "#cfe2ff",
        "btn_primario":     "#0d6efd",
        "btn_primario_fg":  "#ffffff",
        "btn_secundario":   "#6c757d",
        "btn_secundario_fg":"#ffffff",
        "btn_danger":       "#dc3545",
        "btn_success":      "#198754",
        "sombra":           "#00000020",
    },
    "dark": {
        "bg_principal":     "#1a1a2e",
        "bg_secundario":    "#16213e",
        "bg_sidebar":       "#0f3460",
        "bg_sidebar_hover": "#1a4a80",
        "bg_card":          "#212529",
        "bg_header":        "#0f3460",
        "fg_principal":     "#f8f9fa",
        "fg_secundario":    "#adb5bd",
        "fg_sidebar":       "#b0bec5",
        "fg_sidebar_activo":"#ffffff",
        "acento":           "#375a7f",
        "acento_hover":     "#2c4a6e",
        "success":          "#00bc8c",
        "warning":          "#f39c12",
        "danger":           "#e74c3c",
        "info":             "#3498db",
        "borde":            "#495057",
        "entrada_bg":       "#343a40",
        "entrada_fg":       "#f8f9fa",
        "tabla_header":     "#375a7f",
        "tabla_header_fg":  "#ffffff",
        "tabla_fila_par":   "#2c3034",
        "tabla_fila_impar": "#212529",
        "tabla_seleccion":  "#375a7f",
        "btn_primario":     "#375a7f",
        "btn_primario_fg":  "#ffffff",
        "btn_secundario":   "#444444",
        "btn_secundario_fg":"#ffffff",
        "btn_danger":       "#e74c3c",
        "btn_success":      "#00bc8c",
        "sombra":           "#00000050",
    },
}

_tema_actual      = "light"
_colores_actuales = TEMAS["light"].copy()
_ttkb_style       = None


def obtener_style():
    return _ttkb_style


def registrar_style(style):
    global _ttkb_style
    _ttkb_style = style


# ── config ────────────────────────────────────────────────────────────────────
try:
    from services.config import ASSETS_DIR as _CFG_ASSETS, obtener_valor
except Exception:
    _CFG_ASSETS = _ASSETS_DIR
    def obtener_valor(sec, key, default=None):
        return default


def cargar_tema(nombre: str = None):
    global _tema_actual, _colores_actuales, _ttkb_style
    if not nombre:
        nombre = obtener_valor("sistema", "tema", "light")
    if nombre not in TEMAS:
        nombre = "light"

    ruta_json = Path(_CFG_ASSETS) / "temas" / f"{nombre}_theme.json"
    base = TEMAS[nombre].copy()
    if ruta_json.exists():
        try:
            with open(ruta_json, "r", encoding="utf-8") as f:
                base.update(json.load(f))
        except Exception:
            pass

    _colores_actuales = base
    _tema_actual      = nombre

    if _ttkb_style is not None and TTKBOOTSTRAP_OK:
        try:
            _ttkb_style.theme_use(TEMAS_BOOTSTRAP[nombre])
        except Exception:
            pass


def obtener_color(clave: str) -> str:
    return _colores_actuales.get(clave, "#000000")


def obtener_tema_actual() -> str:
    return _tema_actual


def cambiar_tema() -> str:
    nuevo = "dark" if _tema_actual == "light" else "light"
    cargar_tema(nuevo)
    try:
        from services.config import cargar_configuracion, guardar_configuracion
        config = cargar_configuracion()
        config.setdefault("sistema", {})["tema"] = nuevo
        guardar_configuracion(config)
    except Exception:
        pass
    return nuevo


def c(clave: str) -> str:
    return obtener_color(clave)


# ═══════════════════════════════════════════════════════════════════════════════
#  Fuentes
# ═══════════════════════════════════════════════════════════════════════════════

FUENTES = {
    "normal":     ("Segoe UI", 10),
    "pequeña":    ("Segoe UI", 9),
    "grande":     ("Segoe UI", 12),
    "titulo":     ("Segoe UI", 16, "bold"),
    "subtitulo":  ("Segoe UI", 13, "bold"),
    "encabezado": ("Segoe UI", 11, "bold"),
    "monospace":  ("Consolas", 10),
    "boton":      ("Segoe UI", 10),
    "sidebar":    ("Segoe UI", 11),
}


def fuente(clave: str) -> tuple:
    return FUENTES.get(clave, FUENTES["normal"])


# ═══════════════════════════════════════════════════════════════════════════════
#  Estilos ttk extendidos
# ═══════════════════════════════════════════════════════════════════════════════

def aplicar_estilos_ttk(style):
    """Personaliza el tema ttkbootstrap con nuestra paleta."""
    tema = _colores_actuales
    try:
        style.configure("Treeview",
            background=tema["tabla_fila_impar"],
            foreground=tema["fg_principal"],
            fieldbackground=tema["tabla_fila_impar"],
            rowheight=28, font=fuente("pequeña"))
        style.configure("Treeview.Heading",
            background=tema["tabla_header"],
            foreground=tema["tabla_header_fg"],
            font=fuente("encabezado"), relief="flat")
        style.map("Treeview",
            background=[("selected", tema["tabla_seleccion"])],
            foreground=[("selected", tema["fg_principal"])])
        style.configure("Card.TFrame", background=tema["bg_card"], relief="flat")
        style.configure("Sidebar.TFrame", background=tema["bg_sidebar"])
        style.configure("Titulo.TLabel", font=fuente("titulo"), foreground=tema["fg_principal"])
        style.configure("Subtitulo.TLabel", font=fuente("subtitulo"), foreground=tema["fg_principal"])
        style.configure("Secundario.TLabel", foreground=tema["fg_secundario"])
    except Exception:
        pass


# Carga inicial
cargar_tema()
