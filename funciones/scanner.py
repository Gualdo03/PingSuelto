"""
<<<<<<< HEAD
Módulo SCANNER — Escaneo de red de alta velocidad, fingerprinting multicriterio,
escucha pasiva (DHCP/mDNS/SSDP), soporte multisubred y resolución de hostnames en cascada.
Optimizado para Windows, adaptadores cableados Ethernet y redes Wi-Fi.
=======
Módulo SCANNER - Escaneo de red, fingerprinting y resolución de hostnames
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
"""

import threading
import socket
<<<<<<< HEAD
import concurrent.futures
import ipaddress
import time
import re

from modulos.network_core import _scan_rango, _detectar_red_local, _ULTIMAS_ALERTAS_RED
from modulos.discovery import (
    _fabricante_mac, _normalizar_mac, _es_mac_aleatoria,
    _consultar_mdns_servicios, _resolver_hostname_cascada,
    _deducir_sistema_operativo, _resolver_hostname_de_ip,
    _extraer_records_dns, _es_hostname_valido
)
from modulos.device_db import guardar_dispositivo, obtener_o_restaurar_historial
import modulos.config as _cfg


_scapy_sr1_lock = threading.Lock()


# ══════════════════════════════════════════════════════════════════════
# CAPTURA PASIVA EN SEGUNDO PLANO DURANTE EL ESCANEO
# ══════════════════════════════════════════════════════════════════════

class _CapturaPasiva:
    """Escucha pasiva en segundo plano durante el proceso de escaneo.
    
    Captura tráfico broadcast y multicast sin generar ruido:
      • DHCP (UDP 67/68): Opción 12 (Hostname), Opción 55 (Huella PRL), Opción 60 (Vendor Class).
      • mDNS (UDP 5353, 224.0.0.251): Anuncios de nombres .local, campos 'model' de Apple, servicios.
      • SSDP (UDP 1900, 239.255.255.250): Cabeceras Server y anuncios UPnP.
    """

    def __init__(self):
        self.lock = threading.Lock()
        self.datos_mac = {}  # mac -> dict con info
        self.datos_ip = {}   # ip -> dict con info
        self._sniffer = None
        self._activo = False

    def iniciar(self, iface=None):
        """Inicia el sniffer pasivo en un hilo en segundo plano con Scapy."""
        try:
            from scapy.all import AsyncSniffer, conf
            self._activo = True
            kwargs = {
                "filter": "udp and (port 67 or port 68 or port 5353 or port 1900)",
                "prn": self._procesar_paquete,
                "store": False
            }
            if iface:
                kwargs["iface"] = iface
            elif conf.iface:
                kwargs["iface"] = conf.iface

            self._sniffer = AsyncSniffer(**kwargs)
            self._sniffer.start()
        except Exception:
            self._activo = False

    def detener(self):
        """Detiene el sniffer pasivo de forma segura."""
        self._activo = False
        if self._sniffer:
            try:
                self._sniffer.stop()
            except Exception:
                pass
            self._sniffer = None

    def _procesar_paquete(self, pkt):
        if not self._activo:
            return
        try:
            from scapy.all import IP, Ether, DHCP, BOOTP, DNS, UDP
            if not pkt.haslayer(IP):
                return
            ip_src = pkt[IP].src
            mac_src = pkt[Ether].src.lower() if pkt.haslayer(Ether) else None

            # 1. Tráfico DHCP (UDP 67 / 68)
            if pkt.haslayer(DHCP) and pkt.haslayer(BOOTP):
                chaddr_raw = pkt[BOOTP].chaddr
                dhcp_mac = None
                if chaddr_raw and len(chaddr_raw) >= 6:
                    dhcp_mac = ":".join(f"{b:02x}" for b in chaddr_raw[:6])
                target_mac = (dhcp_mac or mac_src or "").lower()

                h_val = None
                prl_val = None
                vc_val = None
                for opt in pkt[DHCP].options:
                    if isinstance(opt, tuple):
                        opt_name = opt[0]
                        if opt_name == "hostname":
                            h_val = opt[1].decode("utf-8", errors="ignore") if isinstance(opt[1], bytes) else str(opt[1])
                        elif opt_name == "param_req_list":
                            prl_val = tuple(opt[1]) if isinstance(opt[1], (list, tuple)) else None
                        elif opt_name == "vendor_class_id":
                            vc_val = opt[1].decode("utf-8", errors="ignore") if isinstance(opt[1], bytes) else str(opt[1])

                if target_mac:
                    with self.lock:
                        rec = self.datos_mac.setdefault(target_mac, {
                            "mac": target_mac, "ip": ip_src if ip_src != "0.0.0.0" else None,
                            "hostname": None, "param_req_list": None, "vendor_class_id": None,
                            "model": None, "fuentes": set()
                        })
                        if h_val:
                            rec["hostname"] = h_val
                            rec["fuentes"].add("DHCP (opción 12)")
                        if prl_val:
                            rec["param_req_list"] = prl_val
                            rec["fuentes"].add("DHCP (opción 55)")
                        if vc_val:
                            rec["vendor_class_id"] = vc_val
                            rec["fuentes"].add("DHCP (opción 60)")
                        if rec.get("ip"):
                            self.datos_ip[rec["ip"]] = rec

            # 2. Tráfico mDNS (UDP 5353)
            elif pkt.haslayer(DNS):
                dns = pkt[DNS]
                records = _extraer_records_dns(dns)

                mdns_h = None
                mdns_mod = None
                for r in records:
                    rtype = getattr(r, "type", 0)

                    # TXT: modelo y nombre
                    if rtype == 16:
                        rdata = getattr(r, "rdata", [])
                        if isinstance(rdata, bytes):
                            rdata = [rdata]
                        for item in (rdata or []):
                            s_item = item.decode("utf-8", errors="ignore") if isinstance(item, bytes) else str(item)
                            if "=" in s_item:
                                k, v = s_item.split("=", 1)
                                k_l = k.strip().lower()
                                v_s = v.strip()
                                if k_l == "model" and not mdns_mod:
                                    mdns_mod = v_s
                                elif k_l in ("name", "n") and not mdns_h:
                                    mdns_h = v_s

                    # PTR: nombre de instancia
                    elif rtype == 12:
                        rrn = getattr(r, "rdata", b"")
                        rrn_str = rrn.decode("utf-8", errors="ignore").rstrip(".") if isinstance(rrn, bytes) else str(rrn).rstrip(".")
                        if "._" in rrn_str:
                            cand = rrn_str.split("._")[0].strip()
                        elif ".local" in rrn_str:
                            cand = rrn_str.split(".local")[0].strip()
                        else:
                            cand = rrn_str
                        cand = cand.rstrip(".")
                        if cand and not cand.startswith("_") and not cand.endswith(".arpa") and not cand.replace(".", "").isdigit():
                            if not mdns_h:
                                mdns_h = cand

                    # SRV: hostname de host
                    elif rtype == 33:
                        target = getattr(r, "target", b"")
                        t_str = target.decode("utf-8", errors="ignore").strip().rstrip(".") if isinstance(target, bytes) else str(target).strip().rstrip(".")
                        if t_str and t_str.endswith(".local"):
                            clean_srv = t_str[:-6].strip()
                            if clean_srv and not mdns_h:
                                mdns_h = clean_srv

                if (mdns_h or mdns_mod) and mac_src:
                    with self.lock:
                        rec = self.datos_mac.setdefault(mac_src, {
                            "mac": mac_src, "ip": ip_src,
                            "hostname": None, "param_req_list": None, "vendor_class_id": None,
                            "model": None, "fuentes": set()
                        })
                        if mdns_h and not rec["hostname"]:
                            rec["hostname"] = mdns_h
                            rec["fuentes"].add("mDNS pasivo")
                        if mdns_mod:
                            rec["model"] = mdns_mod
                            rec["fuentes"].add(f"mDNS ({mdns_mod})")
                        if ip_src:
                            self.datos_ip[ip_src] = rec

            # 3. Tráfico SSDP (UDP 1900)
            elif pkt.haslayer(UDP) and (pkt[UDP].dport == 1900 or pkt[UDP].sport == 1900):
                raw_payload = bytes(pkt[UDP].payload).decode("utf-8", errors="ignore")
                server_hdr = None
                for line in raw_payload.splitlines():
                    if line.upper().startswith("SERVER:"):
                        server_hdr = line.split(":", 1)[1].strip()
                        break
                if server_hdr and mac_src:
                    with self.lock:
                        rec = self.datos_mac.setdefault(mac_src, {
                            "mac": mac_src, "ip": ip_src,
                            "hostname": None, "param_req_list": None, "vendor_class_id": None,
                            "model": None, "ssdp": None, "fuentes": set()
                        })
                        rec["ssdp"] = server_hdr
                        rec["fuentes"].add("SSDP")
                        if ip_src:
                            self.datos_ip[ip_src] = rec
        except Exception:
            pass

    def obtener_para(self, mac=None, ip=None):
        """Recupera los datos pasivos capturados para una MAC o IP."""
        with self.lock:
            if mac:
                m_norm = str(mac).strip().lower()
                if m_norm in self.datos_mac:
                    return self.datos_mac[m_norm]
            if ip and ip in self.datos_ip:
                return self.datos_ip[ip]
        return None
=======
from modulos.network_core import _scan_rango
from modulos.discovery import (
    _fabricante_mac, _resolver_hostname, _normalizar_mac,
)
from modulos.config import _estado, GATEWAY
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe


class ScannerModule:
    """Módulo para escaneo de red y descubrimiento de dispositivos."""

    def __init__(self, logger_engine):
        self.logger = logger_engine

    def scan_network(self, rango, timeout, write_callback, stop_callback, result_callback=None):
<<<<<<< HEAD
        """Inicia el escaneo de red en un hilo separado.
        
        Args:
            rango: Rango CIDR a escanear (ej. '192.168.1.0/24') o None para auto-detectar.
            timeout: Timeout por host (segundos).
            write_callback: Función de texto (mantenida por compatibilidad).
            stop_callback: Se ejecuta al terminar para restaurar estado de UI.
            result_callback: Recibe la lista de dicts con la información de los dispositivos.
=======
        """Inicia el escaneo de red.
        
        Args:
            rango: Rango CIDR a escanear.
            timeout: Timeout por host (segundos).
            write_callback: Función para escribir texto en la salida (no usado, mantenido por compat).
            stop_callback: Se llama al terminar (restaura botón, etc.).
            result_callback: Opcional. Recibe lista de dicts con toda la info
                             para que la UI construya filas interactivas.
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
        """
        if not hasattr(self, '_scapy_available'):
            try:
                import scapy.all
                self._scapy_available = True
            except ImportError:
                self._scapy_available = False
                return False

        if not self._scapy_available:
            return False

        threading.Thread(
            target=self._scan_loop,
            args=(rango, timeout, write_callback, stop_callback, result_callback),
            daemon=True
        ).start()
        return True

    def _scan_loop(self, rango, timeout, write_callback, stop_callback, result_callback):
<<<<<<< HEAD
        """Pipeline principal de escaneo híbrido con escucha pasiva y análisis multicriterio."""
        if not rango or str(rango).strip() in ("", "—"):
            rango = self.get_default_range(force_refresh=True)

        self.logger.log(f"[SCAN] Iniciando escaneo en {rango} (Timeout: {timeout}s)...", "info")
        results = []

        # 1. Iniciar escucha pasiva en segundo plano (DHCP 67/68, mDNS 5353, SSDP 1900)
        captura = _CapturaPasiva()
        try:
            info_red = _detectar_red_local()
            iface_activa = info_red.get("iface")
        except Exception:
            iface_activa = None
        captura.iniciar(iface_activa)

        try:
            # 2. Descubrimiento híbrido de hosts (ARP triple pasada + L3 rutado + Wake-up Wi-Fi + Tablas OS)
            hosts = _scan_rango(rango, timeout=timeout)
            total = len(hosts)

            # Notificar si hubo subredes con advertencias de aislamiento de clientes
            if _ULTIMAS_ALERTAS_RED:
                for alerta in _ULTIMAS_ALERTAS_RED:
                    self.logger.log(f"[SCAN] ⚠️ {alerta}", "warn")

            if total == 0:
                self.logger.log(f"[SCAN] No se detectaron dispositivos en {rango}.", "warn")
                return

            self.logger.log(
                f"[SCAN] {total} dispositivos detectados. Analizando SO, mDNS y hostnames en paralelo...",
                "info"
            )

            gw_actual = _cfg.GATEWAY or "—"
            ip_propia = _cfg.IP_LOCAL or "127.0.0.1"

            # 3. Análisis concurrente con ThreadPoolExecutor para máxima velocidad sin congelar la UI
            def _analizar_dispositivo(item):
                ip, mac = item
                mac_norm = _normalizar_mac(mac) or mac

                # 1. Determinación de Rol
                if ip == ip_propia:
                    rol = "★ Tú"
                elif ip == gw_actual:
                    rol = "★ Gateway"
                else:
                    rol = "Dispositivo"

                # 2. Fabricante inicial y detección de MAC aleatoria
                fab = _fabricante_mac(mac_norm)

                # 3. Datos capturados pasivamente durante el escaneo
                passive_info = captura.obtener_para(mac=mac_norm, ip=ip)

                # 4. Consulta activa de servicios mDNS/Bonjour (Apple _device-info, _airplay, etc.)
                mdns_info = _consultar_mdns_servicios(ip, timeout=0.45)

                # 5. Sondeo de puertos clave de diagnóstico
                puertos_abiertos = []
                puertos_sonda = (445, 135, 3389, 22, 80, 443, 55443, 40317, 8008, 8009, 8001, 3000, 9100, 9295, 5555)
                for p in puertos_sonda:
                    try:
                        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                        s.settimeout(0.12)
                        if s.connect_ex((ip, p)) == 0:
                            puertos_abiertos.append(p)
                        s.close()
                    except Exception:
                        pass

                # 6. Sondeo TTL vía ICMP
                ttl = None
                try:
                    with _scapy_sr1_lock:
                        from scapy.all import IP, ICMP, sr1
                        resp = sr1(IP(dst=ip)/ICMP(), timeout=0.25, verbose=0)
                        if resp and IP in resp:
                            ttl = resp[IP].ttl
                except Exception:
                    pass

                # 7. Consultar historial previo de etiquetas/alias para contextualizar
                hist = obtener_o_restaurar_historial(mac_norm)
                alias = hist.get("alias", "") if hist else ""
                notas = hist.get("notas", "") if hist else ""

                # 8. Resolución de hostname en cascada (con validación estricta)
                hostname, hostname_source = _resolver_hostname_cascada(
                    ip=ip, mac=mac_norm, passive_info=passive_info, mdns_info=mdns_info
                )
                if not _es_hostname_valido(hostname, ip):
                    hostname = ""
                    hostname_source = ""

                # 9. Deducción de sistema operativo multicriterio (incorporando alias si existe)
                os_guess, os_conf, os_source = _deducir_sistema_operativo(
                    ip=ip, mac=mac_norm, fab=fab, ttl=ttl,
                    puertos=puertos_abiertos, passive_info=passive_info,
                    mdns_info=mdns_info, hostname=hostname, rol=rol, alias=alias
                )

                # 10. Guardar en base de datos de dispositivos
                guardar_dispositivo(
                    mac=mac_norm, ip=ip, os_name=os_guess,
                    hostname=hostname, fabricante=fab, rol=rol,
                    alias=alias, notas=notas, os_conf=os_conf,
                    os_source=os_source, hostname_source=hostname_source
                )

                h_final = hostname if _es_hostname_valido(hostname, ip) else "—"

                return {
                    "ip": ip,
                    "mac": mac_norm,
                    "os": os_guess,
                    "os_conf": os_conf,
                    "os_source": os_source,
                    "hostname": h_final,
                    "hostname_source": hostname_source,
                    "fabricante": fab,
                    "rol": rol,
                    "alias": alias,
                    "notas": notas,
                    "known": bool(hist),
                }

            with concurrent.futures.ThreadPoolExecutor(max_workers=25) as executor:
                for idx, dev in enumerate(executor.map(_analizar_dispositivo, hosts), 1):
                    results.append(dev)
                    h_show = dev["hostname"] if dev["hostname"] and dev["hostname"] != "—" else "—"
                    # Truncar hostnames largos en el log para evitar que desborden visualmente
                    if len(h_show) > 26:
                        h_show = h_show[:24] + "…"
                    self.logger.log(
                        f"[SCAN] {idx}/{total}  {dev['ip']}  {dev['mac']}  {dev['os']}  {h_show}",
                        "ok"
                    )

            self.logger.log(f"[SCAN] Fin: {len(results)} hosts encontrados.", "ok")
        except Exception as e:
            self.logger.log(f"[SCAN] Error en el escaneo: {e}", "err")
        finally:
            captura.detener()
            if result_callback and results:
                result_callback(results)
            if stop_callback:
                stop_callback()

    def get_default_range(self, force_refresh=False):
        """Obtiene el rango de red por defecto basado en la interfaz activa."""
        try:
            info = _detectar_red_local()
            # Usar 'rango' (string CIDR completo) en lugar de 'cidr' (entero de prefijo)
            rango = info.get("rango")
            if rango:
                return rango
        except Exception:
            pass

=======
        """Loop principal de escaneo con detección de SO y resolución de hostname."""
        self.logger.log(f"[SCAN] Iniciando en {rango}...", "info")
        results = []
        try:
            hosts = _scan_rango(rango, timeout)

            from scapy.all import IP, ICMP, sr1

            total = len(hosts)
            for idx, (ip, mac) in enumerate(hosts, 1):
                from modulos.config import GATEWAY as GW_CURRENT
                rol = "★ Gateway" if ip == GW_CURRENT else "Dispositivo"
                fab = _fabricante_mac(mac)
                os_guess = "Desconocido"
                hostname = ""

                # 1. Detección de SO por TTL vía ICMP
                try:
                    resp = sr1(IP(dst=ip)/ICMP(), timeout=0.3, verbose=0)
                    if resp and IP in resp:
                        ttl = resp[IP].ttl
                        if ttl <= 64:
                            os_guess = "Mac" if fab == "Apple" else "Linux"
                        elif ttl <= 128:
                            os_guess = "Windows"
                        else:
                            os_guess = "Router"
                except Exception:
                    pass

                # 2. Detección de respaldo si ICMP está bloqueado
                if os_guess == "Desconocido":
                    if fab == "Apple":
                        os_guess = "Mac"
                    elif fab == "Microsoft":
                        os_guess = "Windows"
                    elif fab in ("Samsung", "Xiaomi"):
                        os_guess = "Linux"
                    elif ip == GW_CURRENT or fab in ("Router", "TP-Link"):
                        os_guess = "Router"
                    else:
                        try:
                            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                            s.settimeout(0.12)
                            code = s.connect_ex((ip, 445))
                            s.close()
                            if code in (0, 10061, 111):
                                os_guess = "Windows"
                        except Exception:
                            pass

                # 3. Resolución de hostname (mDNS / NetBIOS / LLMNR en paralelo)
                try:
                    # Reverse DNS primero (rápido)
                    try:
                        hostname = socket.gethostbyaddr(ip)[0]
                    except (socket.herror, socket.gaierror, OSError):
                        pass

                    # Si no se obtuvo hostname o es genérico, intentar mDNS/NetBIOS/LLMNR
                    if not hostname or hostname == ip:
                        # Resolución rápida con timeout corto para no ralentizar mucho
                        from modulos.discovery import (
                            _netbios_resolver, _mdns_resolver, _llmnr_resolver
                        )
                        # Intentar NetBIOS primero (más rápido en Windows)
                        hostname = _netbios_resolver(ip, timeout=1) or ""
                        if not hostname:
                            # Intentar reverse mDNS — buscar en la caché ARP local
                            pass  # Se podría expandir en el futuro
                except Exception:
                    pass

                # Limpiar hostname
                if hostname and hostname == ip:
                    hostname = ""

                self.logger.log(
                    f"[SCAN] {idx}/{total}  {ip}  {mac}  {os_guess}  {hostname or '—'}",
                    "ok"
                )
                results.append({
                    "ip": ip,
                    "mac": mac,
                    "os": os_guess,
                    "os_icon": os_guess,
                    "hostname": hostname if hostname else "Desconocido",
                    "fabricante": fab,
                    "rol": rol,
                })

            self.logger.log(f"[SCAN] Fin: {len(hosts)} hosts.", "ok")
        except Exception as e:
            self.logger.log(f"[SCAN] Error: {e}", "err")
        finally:
            if result_callback and results:
                result_callback(results)
            stop_callback()

    def get_default_range(self):
        """Obtiene el rango de red por defecto basado en el gateway."""
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
        from modulos.config import GATEWAY
        if GATEWAY and GATEWAY != "—":
            partes = GATEWAY.split(".")
            return f"{'.'.join(partes[:3])}.0/24"
        return "192.168.1.0/24"
