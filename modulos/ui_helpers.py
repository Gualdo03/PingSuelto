"""
Helpers de UI para CustomTkinter - 
<<<<<<< HEAD
Sistema de Diseño Unificado, Paleta de Colores Moderna y Componentes Reutilizables
=======
Componentes UI reutilizables para CustomTkinter
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
"""

import customtkinter as ctk

<<<<<<< HEAD
__all__ = [
    '_pad', '_sep', '_btn_row', '_campo', '_out', '_btn',
    '_patch_ctktextbox', '_make_card', '_make_header_box', '_make_tile',
    '_make_badge', 'get_font', 'THEME'
]

# ══════════════════════════════════════════════════════════════════════════════
#  PALETA DE COLORES UNIFICADA — TEMA OBSIDIAN CYBER (Oscuro Moderno, Colores Normales)
# ══════════════════════════════════════════════════════════════════════════════
THEME = {
    # Fondos principales (Estructura y Jerarquía original limpia)
    "bg_root":          "#080b11",   # Fondo ventana principal
    "bg_header":        "#0b0f17",   # Barra superior de aplicación
    "bg_tab_view":      "#0b0f17",   # Contenedor de pestañas
    "bg_tab_bar":       "#07090f",   # Barra segmented de pestañas
    "bg_card":          "#0d121c",   # Tarjetas principales de contenido
    "bg_card_inner":    "#090c13",   # Bloques internos / well
    "bg_well":          "#090c13",   # Well / contenedor secundario
    "bg_card_hover":    "#111824",   # Hover para tarjetas o filas
    "bg_input":         "#080b11",   # Entradas de texto y selects
    "bg_term":          "#06080d",   # Consolas y terminales
    "bg_badge":         "#06090e",   # Fondo de badges de estado

    # Bordes (1px nítido y sutil)
    "border":           "#18202e",   # Borde estándar de tarjetas y cajas
    "border_subtle":    "#131a26",   # Borde sutil interno
    "border_focus":     "#38bdf8",   # Borde al enfocar (Cyan)
    "border_header":    "#1c2637",   # Borde de cabeceras

    # Acentos y Botones (Colores normales, equilibrados y modernos sin sobresaturación)
    "cyan":             "#38bdf8",   # Acento principal (Sky Cyan)
    "cyan_hover":       "#0284c7",   # Cyan oscuro hover
    "blue":             "#2e6eb5",   # Botón de acción primaria / seleccionado
    "blue_hover":       "#245994",   # Azul hover
    "green":            "#239468",   # Activo / Éxito / Escanear
    "green_hover":      "#1c7854",   # Verde hover
    "amber":            "#c98324",   # Advertencia / Alerta
    "amber_hover":      "#ab6e1c",   # Ámbar hover
    "red":              "#c93b3b",   # Peligro / Ataque / Detener
    "red_hover":        "#a82e2e",   # Rojo hover
    "purple":           "#7452b8",   # MAC / Perfil / Especial
    "purple_hover":     "#5e4099",   # Púrpura hover
    "slate_btn":        "#1e2636",   # Botón secundario pizarra
    "slate_btn_hover":  "#2a354a",   # Botón secundario hover

    # Tipografía y Contraste (viva y nítida)
    "text_primary":     "#f8fafc",   # Texto principal brillante de alta legibilidad
    "text_secondary":   "#94a3b8",   # Texto secundario pizarra
    "text_muted":       "#64748b",   # Etiquetas y metadatos sutiles
    "text_disabled":    "#475569",   # Elementos inactivos
    "text_cyan":        "#38bdf8",   # Texto acento cyan
    "text_green":       "#34d399",   # Texto éxito verde esmeralda
    "text_amber":       "#fbbf24",   # Texto advertencia ámbar
    "text_red":         "#f87171",   # Texto peligro coral
    "text_purple":      "#c084fc",   # Texto violeta
    "btn_text":         "#ffffff",   # Texto blanco nítido en botones de color
    "btn_text_muted":   "#e2e8f0",   # Texto en botones secundarios
}

# ══════════════════════════════════════════════════════════════════════════════
#  SISTEMA DE FUENTES (Segoe UI para interfaz y Consolas para datos/código)
# ══════════════════════════════════════════════════════════════════════════════
_FONT_CACHE: dict = {}

def get_font(family="Segoe UI", size=11, weight="normal"):
    """Crea y almacena en caché fuentes nativas de alta nitidez en Windows."""
    key = (family, size, weight)
    if key not in _FONT_CACHE:
        try:
            _FONT_CACHE[key] = ctk.CTkFont(family=family, size=size, weight=weight)
        except Exception:
            # Fallback en caso de que CTk aún no tenga inicializado el root
            return (family, size, weight)
    return _FONT_CACHE[key]


# ══════════════════════════════════════════════════════════════════════════════
#  COMPONENTES Y HELPERS
# ══════════════════════════════════════════════════════════════════════════════
def _pad(p, h=6):
=======
__all__ = ['_pad', '_sep', '_btn_row', '_campo', '_out', '_btn']


def _pad(p, h=8):
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
    """Espaciador vertical."""
    ctk.CTkFrame(p, height=h, fg_color="transparent").pack()


<<<<<<< HEAD
def _sep(p, color=None):
    """Separador horizontal nítido de 1px."""
    ctk.CTkFrame(p, height=1, fg_color=color or THEME["border_subtle"]).pack(fill="x", pady=6)


def _btn_row(p, pady=4):
    """Fila para botones alineados."""
=======
def _sep(p):
    """Separador horizontal."""
    ctk.CTkFrame(p, height=1, fg_color="#252525").pack(fill="x", pady=8)


def _btn_row(p, pady=6):
    """Fila para botones."""
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
    f = ctk.CTkFrame(p, fg_color="transparent")
    f.pack(fill="x", pady=pady)
    return f


<<<<<<< HEAD
def _calc_darker(h, factor=28):
    """Calcula un color más oscuro automáticamente para el hover."""
    try:
        r, g, b = int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)
        return f"#{max(r-factor, 0):02x}{max(g-factor, 0):02x}{max(b-factor, 0):02x}"
    except Exception:
        return h


def _calc_lighter(h, factor=24):
    """Calcula un color más claro para hover en botones oscuros."""
    try:
        r, g, b = int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)
        return f"#{min(r+factor, 255):02x}{min(g+factor, 255):02x}{min(b+factor, 255):02x}"
    except Exception:
        return h


_BTN_PRESETS = {
    THEME["blue"]:      (THEME["blue_hover"],      THEME["btn_text"]),
    THEME["green"]:     (THEME["green_hover"],     THEME["btn_text"]),
    THEME["red"]:       (THEME["red_hover"],       THEME["btn_text"]),
    THEME["amber"]:     (THEME["amber_hover"],     THEME["btn_text"]),
    THEME["purple"]:    (THEME["purple_hover"],    THEME["btn_text"]),
    THEME["slate_btn"]: (THEME["slate_btn_hover"], THEME["btn_text_muted"]),
}


def _btn(parent, text, cmd, color=None, hover_color=None, **kw):
    """Botón estándar moderno con colores limpios y tipografía nítida."""
    bg_color = color or THEME["slate_btn"]
    preset = _BTN_PRESETS.get(bg_color)

    if hover_color:
        h_color = hover_color
    elif preset:
        h_color = preset[0]
    elif bg_color.startswith("#1") or bg_color.startswith("#0"):
        h_color = _calc_lighter(bg_color, 22)
    else:
        h_color = _calc_darker(bg_color, 22)

    font = kw.pop("font", None)
    if font is None:
        font = get_font("Segoe UI", 11, "bold")

    height = kw.pop("height", 32)
    corner_radius = kw.pop("corner_radius", 6)
    border_width = kw.pop("border_width", 0)
    border_color = kw.pop("border_color", None)
    text_color = kw.pop("text_color", preset[1] if preset else THEME["btn_text"])
    text_color_disabled = kw.pop("text_color_disabled", "#64748b")

    btn_kw = {
        "text": text,
        "fg_color": bg_color,
        "hover_color": h_color,
        "text_color": text_color,
        "text_color_disabled": text_color_disabled,
        "font": font,
        "height": height,
        "corner_radius": corner_radius,
        "command": cmd,
    }
    if border_width:
        btn_kw["border_width"] = border_width
        btn_kw["border_color"] = border_color or THEME["border"]

    btn_kw.update(kw)
    return ctk.CTkButton(parent, **btn_kw)


def _campo(parent, label, placeholder="", valor="", width=220):
    """Campo de entrada con etiqueta alineada y estilo nítido."""
    row = ctk.CTkFrame(parent, fg_color="transparent")
    row.pack(fill="x", pady=3)
    ctk.CTkLabel(
        row, text=label, width=170, anchor="w",
        font=get_font("Segoe UI", 11, "bold"),
        text_color=THEME["text_secondary"]
    ).pack(side="left")
    e = ctk.CTkEntry(
        row, width=width, height=32, placeholder_text=placeholder,
        fg_color=THEME["bg_input"], border_color=THEME["border"],
        border_width=1, corner_radius=6,
        text_color=THEME["text_primary"],
        font=get_font("Consolas", 11)
    )
=======
def _campo(parent, label, placeholder="", valor="", width=220):
    """Campo de entrada con etiqueta."""
    row = ctk.CTkFrame(parent, fg_color="transparent")
    row.pack(fill="x", pady=3)
    ctk.CTkLabel(row, text=label, width=170, anchor="w",
                 font=ctk.CTkFont(size=12)).pack(side="left")
    e = ctk.CTkEntry(row, width=width, placeholder_text=placeholder,
                     fg_color="#111111", border_color="#2a2a2a")
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
    if valor:
        e.insert(0, valor)
    e.pack(side="left")
    return e


def _out(parent, height=8, expand=True, **pack_kw):
<<<<<<< HEAD
    """Área de texto con scroll usando CTkTextbox nativo con diseño terminal cyber."""
    txt = ctk.CTkTextbox(
        parent,
        height=int(height * 22),
        fg_color=THEME["bg_term"],
        text_color="#cbd5e1",
        font=("Consolas", 11),
        corner_radius=6,
        border_width=1,
        border_color=THEME["border"],
        scrollbar_button_color="#18202f",
        scrollbar_button_hover_color="#243046",
=======
    """Área de texto con scroll usando CTkTextbox nativo de CustomTkinter."""
    txt = ctk.CTkTextbox(
        parent,
        height=int(height * 22),          # CTkTextbox usa píxeles, no líneas
        fg_color="#0a0a0a",
        text_color="#b0bec5",
        font=("Consolas", 11),
        corner_radius=5,
        border_width=1,
        border_color="#1e1e1e",
        scrollbar_button_color="#252525",
        scrollbar_button_hover_color="#333333",
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
        activate_scrollbars=True,
        wrap="word",
    )
    kw = {"fill": "both" if expand else "x", "expand": expand, "pady": (2, 4)}
    kw.update(pack_kw)
    txt.pack(**kw)
<<<<<<< HEAD
=======

    # Compatibilidad con el motor de logging que usa insert / delete / see / tag_config / index
    # CTkTextbox delega en un tk.Text interno: exponemos los métodos necesarios
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
    _patch_ctktextbox(txt)
    return txt


def _patch_ctktextbox(txt):
    """Añade alias de métodos de tk.Text al CTkTextbox para compatibilidad con el LoggerEngine."""
    inner = txt._textbox  # widget tk.Text interno de CTkTextbox
<<<<<<< HEAD
=======

    # Alias directos al widget interno
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
    txt.insert = inner.insert
    txt.delete = inner.delete
    txt.see    = inner.see
    txt.index  = inner.index
    txt.get    = inner.get
    txt.tag_config    = inner.tag_config
    txt.tag_configure = inner.tag_configure
    txt.tag_add       = inner.tag_add


<<<<<<< HEAD
def _make_header_box(parent, title, subtitle, icon="⚡"):
    """Crea una cabecera de sección/pestaña estilizada, uniforme y nítida."""
    head_box = ctk.CTkFrame(
        parent, fg_color=THEME["bg_header"], corner_radius=8,
        border_width=1, border_color=THEME["border"]
    )
    head_box.pack(fill="x", pady=(0, 6), padx=2, ipady=3)

    title_line = ctk.CTkFrame(head_box, fg_color="transparent")
    title_line.pack(fill="x", padx=12, pady=(6, 5))

    lbl_title = ctk.CTkLabel(
        title_line, text=f"{icon} {title}" if icon and not title.startswith(icon) else title,
        font=get_font("Segoe UI", 14, "bold"), text_color=THEME["text_cyan"]
    )
    lbl_title.pack(side="left")

    lbl_sub = ctk.CTkLabel(
        title_line, text=subtitle,
        font=get_font("Segoe UI", 11), text_color=THEME["text_secondary"]
    )
    lbl_sub.pack(side="right")
    return head_box


def _make_card(parent, **pack_kw):
    """Crea una tarjeta contenedor estilizada con bordes nítidos de 1px."""
    card = ctk.CTkFrame(
        parent, fg_color=THEME["bg_card"], corner_radius=8,
        border_width=1, border_color=THEME["border"]
    )
    kw = {"fill": "x", "pady": (0, 6), "padx": 2, "ipady": 3}
    kw.update(pack_kw)
    card.pack(**kw)
    return card


def _make_tile(parent, title, default_val, text_color=None):
    """Crea una tarjeta pequeña de métrica/telemetría con etiqueta y valor grande nítido."""
    tile = ctk.CTkFrame(
        parent, fg_color=THEME["bg_card_inner"], corner_radius=6,
        border_width=1, border_color=THEME["border_subtle"]
    )
    tile.pack(side="left", fill="both", expand=True, padx=3, pady=2, ipady=3)

    ctk.CTkLabel(
        tile, text=title,
        font=get_font("Segoe UI", 10, "bold"),
        text_color=THEME["text_muted"]
    ).pack(anchor="w", padx=10, pady=(5, 1))

    val_lbl = ctk.CTkLabel(
        tile, text=default_val,
        font=get_font("Consolas", 13, "bold"),
        text_color=text_color or THEME["text_cyan"]
    )
    val_lbl.pack(anchor="w", padx=10, pady=(0, 5))
    return val_lbl


def _make_badge(parent, text="● INACTIVO", active=False):
    """Crea un badge de estado tipo píldora moderna."""
    color = THEME["text_green"] if active else THEME["text_muted"]
    lbl = ctk.CTkLabel(
        parent, text=f"  {text}  ",
        font=get_font("Segoe UI", 10, "bold"),
        text_color=color,
        fg_color=THEME["bg_badge"],
        corner_radius=5
    )
    return lbl
=======
def _btn(parent, text, cmd, color="#1565c0", **kw):
    """Botón estándar con efecto hover."""
    def _dark(h):
        try:
            r, g, b = int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)
            return f"#{max(r-35,0):02x}{max(g-35,0):02x}{max(b-35,0):02x}"
        except Exception:
            return h

    height = kw.pop("height", 34)
    corner_radius = kw.pop("corner_radius", 7)

    return ctk.CTkButton(parent, text=text, fg_color=color,
                         hover_color=_dark(color),
                         font=ctk.CTkFont(size=12, weight="bold"),
                         height=height, corner_radius=corner_radius, command=cmd, **kw)
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
