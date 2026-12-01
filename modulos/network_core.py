"""
<<<<<<< HEAD
Funciones base de red - IP, Gateway, MAC, detección de subred y escaneo L2/L3
Optimizadas para entornos Wi-Fi y Ethernet.
=======
Funciones base de red - IP, Gateway, MAC, OUI lookup
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
"""

import uuid
import random
import socket
<<<<<<< HEAD
import struct
import time
import os
import re
import subprocess
import ipaddress

import modulos.config as _cfg

__all__ = [
    '_mac_propia', '_mac_aleatoria', '_gateway', '_ip_local', 
    '_obtener_mac', '_scan_rango', '_detectar_red_local',
    '_listar_interfaces_fisicas', '_consultar_tabla_arp_router_snmp',
    '_ULTIMAS_ALERTAS_RED', 'refresh_network_state'
]

_MAX_ARP_HOSTS = 4096

# Alertas del último escaneo (ej. subredes que parecen aisladas)
_ULTIMAS_ALERTAS_RED = []

# Palabras clave de adaptadores de red virtuales que deben ser ignorados
_VIRTUAL_IFACE_KEYWORDS = (
    "virtual", "vbox", "vmware", "wsl", "hyper-v", "vethernet",
    "tap", "tun", "nord", "wireguard", "tailscale", "zerotier",
    "npcap loopback", "loopback", "bluetooth", "docker", "host-only", "pseudo"
)

def _mac_propia():
    """Obtiene la MAC propia del sistema en la interfaz de red activa."""
    try:
        from scapy.all import conf, get_if_hwaddr
        conf.route.resync()
        active_iface = conf.route.route("0.0.0.0")[0]
        mac = get_if_hwaddr(active_iface)
        if mac and mac != "00:00:00:00:00:00":
            return mac.lower()
    except Exception:
        pass
    try:
        node = uuid.getnode()
        mac_cand = ':'.join(f'{(node >> i) & 0xff:02x}' for i in range(40, -1, -8))
        return mac_cand.lower()
    except Exception:
        return "00:11:22:33:44:55"

def _mac_aleatoria(oui=None):
    """Genera MAC aleatoria unicast. Si oui='apple' usa prefijos Apple reales para más sigilo."""
    first_laa = (random.randint(0, 255) & 0xFC) | 0x02
    ouis = {
        "apple":   ["a4:c3:f0","3c:22:fb","00:cd:fe","f0:18:98","8c:85:90"],
        "samsung": ["00:07:ab","00:12:fb","00:1d:25","70:f9:27","d8:57:ef"],
        "generic": [f"{first_laa:02x}:{random.randint(0,255):02x}:{random.randint(0,255):02x}"],
=======
import time
import os

__all__ = [
    '_mac_propia', '_mac_aleatoria', '_gateway', '_ip_local', 
    '_obtener_mac', '_scan_rango'
]

def _mac_propia():
    """Obtiene la MAC propia del sistema."""
    node = uuid.getnode()
    return ':'.join(f'{(node >> i) & 0xff:02x}' for i in range(0, 48, 8))[::-1]

def _mac_aleatoria(oui=None):
    """Genera MAC aleatoria. Si oui='apple' usa prefijos Apple reales para más sigilo."""
    ouis = {
        "apple":   ["a4:c3:f0","3c:22:fb","00:cd:fe","f0:18:98","8c:85:90"],
        "samsung": ["00:07:ab","00:12:fb","00:1d:25","70:f9:27","d8:57:ef"],
        "generic": [f"{random.randint(0,255):02x}:{random.randint(0,255):02x}:{random.randint(0,255):02x}"],
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
    }
    base = random.choice(ouis.get(oui or "generic", ouis["generic"]))
    tail = ':'.join(f'{random.randint(0, 255):02x}' for _ in range(3))
    return f"{base}:{tail}"

def _gateway():
<<<<<<< HEAD
    """Obtiene el gateway por defecto de la ruta activa."""
    # 1. Intentar con Scapy de forma ultra-rápida (in-memory)
    try:
        from scapy.all import conf
        conf.route.resync()
        gw = conf.route.route("0.0.0.0")[2]
        if gw and gw != "0.0.0.0" and gw != "—":
            return gw
    except Exception:
        pass

    # 2. Fallback a PowerShell
    try:
        out = subprocess.check_output(
            ["powershell", "-Command",
             "(Get-NetRoute -DestinationPrefix '0.0.0.0/0' | Sort-Object RouteMetric | Select-Object -First 1).NextHop"],
            timeout=3, stderr=subprocess.DEVNULL, creationflags=0x08000000
        ).decode("utf-8", errors="ignore").strip()
        if out and out != "" and out != "0.0.0.0":  
            return out
    except Exception:
        pass

    return "—"

def _ip_local():
    """Obtiene la IP local conectando a un socket o consultando la interfaz activa."""
    # 1. Intentar mediante conexión UDP (funciona si hay conectividad saliente)
    for target in [("8.8.8.8", 80), ("1.1.1.1", 80)]:
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
                s.settimeout(1.5)
                s.connect(target)
                ip = s.getsockname()[0]
                if ip and ip != "127.0.0.1":
                    return ip
        except Exception:
            pass

    # 2. Fallback a la IP de salida de la ruta por defecto en Scapy (ideal para Wi-Fi sin Internet)
    try:
        from scapy.all import conf
        conf.route.resync()
        ip = conf.route.route("0.0.0.0")[1]
        if ip and ip != "127.0.0.1" and ip != "0.0.0.0":
            return ip
    except Exception:
        pass

    # 3. Fallback a hostname
    try:
        ip = socket.gethostbyname(socket.gethostname())
        if ip and not ip.startswith("127."):
            return ip
    except Exception:
        pass

    return "127.0.0.1"

def _listar_interfaces_fisicas():
    """Enumera todos los adaptadores de red reales (físicos Ethernet o Wi-Fi).

    Filtra e ignora interfaces virtuales (VirtualBox, VMware, WSL, Hyper-V, VPNs,
    túneles TAP/TUN, loopback y bluetooth) para asegurar que el escáner envíe
    los paquetes a través del adaptador físico real conectado al router.
    """
    fisicas = []
    try:
        from scapy.all import conf
        conf.route.resync()
        for iface in conf.ifaces.values():
            name = getattr(iface, "name", "")
            desc = getattr(iface, "description", "")
            ip = getattr(iface, "ip", "")
            mac = getattr(iface, "mac", "")
            combo = f"{name} {desc}".lower()

            if any(k in combo for k in _VIRTUAL_IFACE_KEYWORDS):
                continue
            if not ip or ip.startswith("127.") or ip.startswith("169.254."):
                continue

            # Buscar ruta 0.0.0.0/0 para este adaptador y su métrica
            gw = "—"
            metric = 9999
            for r in conf.route.routes:
                if r[4] == ip and r[0] == 0 and r[1] == 0:
                    gw = r[2]
                    metric = r[5]
                    break

            # Buscar la máscara/prefijo real de la subred directa
            cidr = 24
            rango = f"{ip.rsplit('.', 1)[0]}.0/24"
            for snet, smask, sgw, siface, sout_ip, smetric in conf.route.routes:
                if sout_ip == ip and smask not in (0, 0xFFFFFFFF):
                    net_str = socket.inet_ntoa(struct.pack('!I', snet))
                    c = bin(smask).count('1')
                    if c >= 16:
                        cidr = c
                        rango = str(ipaddress.ip_network(f"{net_str}/{c}", strict=False))
                        break

            fisicas.append({
                "name": name,
                "desc": desc,
                "ip": ip,
                "mac": str(mac).lower() if mac else "",
                "gateway": gw,
                "metric": metric,
                "rango": rango,
                "cidr": cidr,
                "iface": iface
            })

        # Ordenar: primero los adaptadores que tienen puerta de enlace y menor métrica
        fisicas.sort(key=lambda x: (0 if x["gateway"] != "—" else 1, x["metric"]))
    except Exception:
        pass
    return fisicas


def _detectar_red_local():
    """Detecta dinámicamente la configuración y el rango CIDR de la red física activa.

    Ignora adaptadores virtuales (VirtualBox, VMware, WSL, VPNs) y selecciona
    la interfaz física (Ethernet o Wi-Fi) conectada al router con su máscara correcta.
    """
    fisicas = _listar_interfaces_fisicas()
    if fisicas:
        primaria = fisicas[0]
        # Sincronizar la interfaz por defecto en Scapy
        try:
            from scapy.all import conf
            conf.iface = primaria["iface"]
        except Exception:
            pass

        return {
            "rango": primaria["rango"],
            "gateway": primaria["gateway"],
            "ip_local": primaria["ip"],
            "iface": primaria["iface"],
            "cidr": primaria["cidr"],
            "desc": primaria["desc"],
        }

    # Fallback si no se detectó por el método preferido
    gw = _gateway()
    ip = _ip_local()
    rango = "192.168.1.0/24"
    if ip != "127.0.0.1":
        octetos = ip.split(".")
        rango = f"{octetos[0]}.{octetos[1]}.{octetos[2]}.0/24"
    elif gw != "—":
        octetos = gw.split(".")
        rango = f"{octetos[0]}.{octetos[1]}.{octetos[2]}.0/24"

    return {
        "rango": rango,
        "gateway": gw,
        "ip_local": ip,
        "iface": None,
        "cidr": 24,
        "desc": "Adaptador estándar"
    }


def refresh_network_state():
    """Actualiza de forma sincronizada IP_LOCAL, GATEWAY y MAC en modulos.config."""
    info = _detectar_red_local()
    gw = info.get("gateway") or _gateway()
    ip = info.get("ip_local") or _ip_local()
    mac = _mac_propia()
    with _cfg._net_lock:
        _cfg.GATEWAY = gw
        _cfg.IP_LOCAL = ip
        _cfg.MAC = mac
    return info


def _consultar_tabla_arp_router_snmp(gw_ip, community="public", timeout=0.35):
    """Consulta la tabla ARP/DHCP del router vía SNMP v2c (OID ipNetToMediaPhysAddress).

    Permite ver dispositivos de ambas WiFis incluso si están en ahorro de energía
    o si el router aísla clientes. Si el router tiene SNMP deshabilitado (típico en ISP),
    falla de forma silenciosa e instantánea.
    """
    tabla = {}
    if not gw_ip or gw_ip in ("—", "0.0.0.0", "127.0.0.1"):
        return tabla

    try:
        from scapy.layers.snmp import SNMP, SNMPget, SNMPnext, SNMPvarbind
        from scapy.all import IP, UDP, sr1

        # OID estándar ipNetToMediaPhysAddress: 1.3.6.1.2.1.4.22.1.2
        oid_base = "1.3.6.1.2.1.4.22.1.2"
        oid_actual = oid_base
        for _ in range(30):  # límite de 30 entradas
            pkt = IP(dst=gw_ip)/UDP(sport=random.randint(40000, 60000), dport=161)/SNMP(
                community=community,
                PDU=SNMPnext(varbindlist=[SNMPvarbind(oid=oid_actual)])
            )
            resp = sr1(pkt, timeout=timeout, verbose=0)
            if not resp or not resp.haslayer(SNMP):
                break
            pdu = resp[SNMP].PDU
            if not hasattr(pdu, "varbindlist") or not pdu.varbindlist:
                break
            vb = pdu.varbindlist[0]
            oid_resp = str(vb.oid)
            if not oid_resp.startswith(oid_base) or oid_resp == oid_actual:
                break
            # El OID contiene la IP en los últimos 4 números: .1.3.6.1.2.1.4.22.1.2.ifIndex.ip1.ip2.ip3.ip4
            partes = oid_resp.split(".")
            if len(partes) >= 4:
                ip_cand = ".".join(partes[-4:])
                val = vb.value
                # Valor es la MAC en bytes o str
                if isinstance(val, bytes) and len(val) == 6:
                    mac_cand = ":".join(f"{b:02x}" for b in val)
                    tabla[ip_cand] = mac_cand.lower()
            oid_actual = oid_resp
    except Exception:
        pass
    return tabla

def _obtener_mac(ip, intentos=3):
    """ARP request unicast con reintentos y enlace a interfaz activa."""
    if not ip or ip == "—":
        return None
    try:
        from scapy.all import conf, srp, Ether, ARP
    except ImportError:
        return None
    
    active_iface = None
    try:
        route = conf.route.route(ip)
        if route and route[0]:
            active_iface = route[0]
    except Exception:
        pass

    kwargs = {"timeout": 1.5, "verbose": 0, "retry": 1}
    if active_iface:
        kwargs["iface"] = active_iface

    for _ in range(intentos):
        try:
            ans, _ = srp(Ether(dst="ff:ff:ff:ff:ff:ff") / ARP(pdst=ip), **kwargs)
            for _, r in ans:
                return r.hwsrc.lower()
        except Exception:
            pass
        time.sleep(0.2)
    return None

def _wake_up_wifi_hosts(rango_obj):
    """Despierta dispositivos en ahorro de energía en Wi-Fi (smartphones, IoT, tablets).
    
    Envía paquetes broadcast y multicast ligeros para que los chips Wi-Fi 802.11
    salgan del modo de suspensión (DTIM / Power Save) y respondan a las consultas ARP.
    """
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
            sock.settimeout(0.1)

            bcast_ip = str(getattr(rango_obj, "broadcast_address", "255.255.255.255"))

            # 1. Multicast mDNS ping (puerto 5353) despierta dispositivos iOS, macOS, Android, Chromecast
            m_probe = b"\x00\x00\x00\x00\x00\x01\x00\x00\x00\x00\x00\x00\x09_services\x07_dns-sd\x04_udp\x05local\x00\x00\x0c\x00\x01"
            m_apple = b"\x00\x00\x00\x00\x00\x01\x00\x00\x00\x00\x00\x00\x0c_device-info\x04_tcp\x05local\x00\x00\x10\x80\x01"
            for dst in ("224.0.0.251", bcast_ip):
                try:
                    sock.sendto(m_probe, (dst, 5353))
                    sock.sendto(m_apple, (dst, 5353))
                except OSError:
                    pass

            # 2. Multicast SSDP / UPnP ping (puerto 1900) despierta Smart TVs, routers, consolas, Alexa
            ssdp_probe = b'M-SEARCH * HTTP/1.1\r\nHOST: 239.255.255.250:1900\r\nMAN: "ssdp:discover"\r\nMX: 1\r\nST: ssdp:all\r\n\r\n'
            for dst in ("239.255.255.250", bcast_ip):
                try:
                    sock.sendto(ssdp_probe, (dst, 1900))
                except OSError:
                    pass

            # 3. NetBIOS Node Status broadcast (puerto 137) despierta equipos Windows, Samba y NAS
            nb_probe = b"\x12\x34\x00\x00\x00\x01\x00\x00\x00\x00\x00\x00\x20CKAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA\x00\x00\x21\x00\x01"
            for dst in ("255.255.255.255", bcast_ip):
                try:
                    sock.sendto(nb_probe, (dst, 137))
                except OSError:
                    pass

            # 4. WS-Discovery probe (puerto 3702) despierta impresoras, cámaras y dispositivos Windows WSD
            wsd_probe = (
                b'<?xml version="1.0" encoding="utf-8"?>'
                b'<soap:Envelope xmlns:soap="http://www.w3.org/2003/05/soap-envelope" xmlns:wsa="http://schemas.xmlsoap.org/ws/2004/08/addressing">'
                b'<soap:Header><wsa:To>urn:schemas-xmlsoap-org:ws:2005/04/discovery</wsa:To>'
                b'<wsa:Action>http://schemas.xmlsoap.org/ws/2005/04/discovery/Probe</wsa:Action>'
                b'</soap:Header><soap:Body><Probe xmlns="http://schemas.xmlsoap.org/ws/2005/04/discovery"/></soap:Body></soap:Envelope>'
            )
            try:
                sock.sendto(wsd_probe, ("239.255.255.250", 3702))
            except OSError:
                pass
    except Exception:
        pass


def _scan_subred_rutada(net, timeout=1.5):
    """Descubre dispositivos en subredes rutadas (donde no llega ARP de Capa 2).

    Utiliza sondeos concurrentes TCP connect a puertos comunes (80, 443, 62078, 445, 22, 8080, 8008)
    e ICMP echo para verificar qué IPs están vivas.
    """
    encontrados = {}
    import concurrent.futures

    # Puertos de prueba diagnóstica
    puertos_ping = (80, 443, 62078, 445, 22, 8080, 8008, 5353)
    hosts_a_probar = [str(h) for h in list(net.hosts())[:254]]
    tcp_to = min(0.25, max(0.08, float(timeout or 1.5) * 0.1))

    def _probar_ip(ip_str):
        # 1. Probar puertos TCP
        for p in puertos_ping:
            try:
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                    s.settimeout(tcp_to)
                    r = s.connect_ex((ip_str, p))
                    if r == 0:
                        return ip_str, True
            except Exception:
                pass

        # 2. Ping ICMP rápido si no respondió a TCP
        try:
            from scapy.all import IP, ICMP, sr1
            pkt = IP(dst=ip_str)/ICMP()
            resp = sr1(pkt, timeout=tcp_to, verbose=0)
            if resp:
                return ip_str, True
        except Exception:
            pass

        return ip_str, False

    with concurrent.futures.ThreadPoolExecutor(max_workers=30) as ex:
        resultados = ex.map(_probar_ip, hosts_a_probar)
        for ip_cand, viva in resultados:
            if viva:
                # En subredes rutadas, la MAC a nivel de enlace de capa 2 vista por el PC
                # sería la del router, por lo que marcamos que es una IP rutada.
                encontrados[ip_cand] = "00:00:00:00:00:00 (Rutado)"

    return encontrados


def _scan_rango(rango=None, timeout=3, inter=0.001, retry=1):
    """Escaneo híbrido multicanal y multisubred (ARP triple pasada + L3/L4 rutado + Wake-up + OS).
    
    Capacidades:
      1. Soporte para múltiples subredes separadas por comas (ej. '192.168.1.0/24, 192.168.2.0/24').
      2. Subred local (Capa 2): Triple barrido ARP con pausas intermedias para atrapar dispositivos lentos.
      3. Despierta dispositivos móviles/Wi-Fi en modo ahorro de energía antes de escanear.
      4. Lectura complementaria de la tabla ARP del kernel de Windows.
      5. Soporte para subredes rutadas (Capa 3).
    """
    global _ULTIMAS_ALERTAS_RED
    _ULTIMAS_ALERTAS_RED = []

    if not rango or str(rango).strip() in ("", "—"):
        info_local = _detectar_red_local()
        rango = info_local.get("rango") or "192.168.1.0/24"

    subredes_str = [s.strip() for s in str(rango).split(",") if s.strip()]
    dispositivos_map = {}  # ip -> mac

    try:
        from scapy.all import srp, Ether, ARP, conf
    except ImportError:
        return []

    # Interfaz activa para Scapy
    iface = None
    try:
        conf.route.resync()
        iface = conf.route.route("0.0.0.0")[0]
    except Exception:
        pass

    for sub_str in subredes_str:
        try:
            net = ipaddress.ip_network(sub_str, strict=False)
        except Exception:
            continue

        if net.version != 4:
            continue

        if net.num_addresses > _MAX_ARP_HOSTS:
            _ULTIMAS_ALERTAS_RED.append(
                f"Subred {net} demasiado grande ({net.num_addresses} hosts). Limitado a /{max(20, net.prefixlen)} para evitar saturación."
            )
            net = ipaddress.ip_network(f"{net.network_address}/20", strict=False)

        # 1. Despertar dispositivos Wi-Fi y móviles
        _wake_up_wifi_hosts(net)
        time.sleep(0.05)

        # 2. Barrido ARP de Scapy (con reintentos)
        kwargs = {"timeout": timeout, "verbose": 0, "retry": retry, "inter": inter}
        if iface:
            kwargs["iface"] = iface

        try:
            # Primera pasada ARP
            ans, _ = srp(Ether(dst="ff:ff:ff:ff:ff:ff") / ARP(pdst=str(net)), **kwargs)
            for _, r in ans:
                ip_resp = getattr(r, "psrc", None)
                mac_resp = getattr(r, "hwsrc", None)
                if ip_resp and mac_resp:
                    dispositivos_map[ip_resp] = mac_resp.lower()

            # Si detectamos pocos dispositivos o para máxima fidelidad, segunda pasada rápida
            if len(dispositivos_map) < 3:
                time.sleep(0.1)
                kwargs2 = {"timeout": 1.0, "verbose": 0, "retry": 0}
                if iface:
                    kwargs2["iface"] = iface
                ans2, _ = srp(Ether(dst="ff:ff:ff:ff:ff:ff") / ARP(pdst=str(net)), **kwargs2)
                for _, r in ans2:
                    ip_resp = getattr(r, "psrc", None)
                    mac_resp = getattr(r, "hwsrc", None)
                    if ip_resp and mac_resp:
                        dispositivos_map[ip_resp] = mac_resp.lower()
        except Exception:
            pass

        # 3. Mergear con la tabla ARP del sistema Windows (por si algún host no respondió a broadcast)
        try:
            flags = 0x08000000 if os.name == "nt" else 0
            raw_arp = subprocess.check_output(
                ["arp", "-a"], timeout=5, stderr=subprocess.DEVNULL, creationflags=flags
            )
            out_arp = raw_arp.decode("utf-8", errors="ignore")
            for line in out_arp.splitlines():
                partes = line.split()
                if len(partes) >= 2:
                    ip_c = partes[0].strip()
                    mac_c = partes[1].strip().replace("-", ":").lower()
                    if re.match(r"^([0-9a-f]{2}[:-]){5}([0-9a-f]{2})$", mac_c) and mac_c not in ("ff:ff:ff:ff:ff:ff", "00:00:00:00:00:00"):
                        try:
                            if ipaddress.ip_address(ip_c) in net:
                                if ip_c not in dispositivos_map:
                                    dispositivos_map[ip_c] = mac_c
                        except Exception:
                            pass
        except Exception:
            pass

    # Ordenar por IP numérica
    def _ip_key(item):
        try:
            return socket.inet_aton(item[0])
        except Exception:
            return b""

    return sorted(list(dispositivos_map.items()), key=_ip_key)
=======
    """Obtiene el gateway por defecto. Usa ruta del sistema como fallback rápido."""
    try:
        import subprocess
        # Método rápido sin necesidad de Scapy
        out = subprocess.check_output(
            ["powershell", "-Command",
             "(Get-NetRoute -DestinationPrefix '0.0.0.0/0' | Sort-Object RouteMetric | Select-Object -First 1).NextHop"],
            timeout=4, stderr=subprocess.DEVNULL, creationflags=0x08000000
        ).decode("utf-8", errors="ignore").strip()
        if out and out != "":  
            return out
    except Exception:
        pass
    try:
        from scapy.all import conf
        return conf.route.route("0.0.0.0")[2]
    except Exception:
        return "—"

def _ip_local():
    """Obtiene la IP local conectando a un servidor externo (con timeout)."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(3)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"

def _obtener_mac(ip, intentos=3):
    """ARP request con reintentos para mayor fiabilidad."""
    try:
        from scapy.all import srp, Ether, ARP
    except ImportError:
        return None
    
    for _ in range(intentos):
        try:
            ans, _ = srp(Ether(dst="ff:ff:ff:ff:ff:ff") / ARP(pdst=ip),
                         timeout=1.5, verbose=0, retry=1)
            for _, r in ans:
                return r.hwsrc
        except Exception:
            pass
        time.sleep(0.3)
    return None

def _scan_rango(rango, timeout=3):
    """Escanea el rango ARP y devuelve lista de (ip, mac)."""
    try:
        from scapy.all import srp, Ether, ARP
    except ImportError:
        return []
    
    try:
        ans, _ = srp(Ether(dst="ff:ff:ff:ff:ff:ff") / ARP(pdst=rango),
                     timeout=timeout, verbose=0)
        return [(r.psrc, r.hwsrc) for _, r in ans]
    except Exception:
        return []
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
