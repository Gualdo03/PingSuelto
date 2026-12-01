"""
Descubrimiento de dispositivos con IP dinámica.

Permite localizar la IP *actual* de un equipo en la red local aunque su
IP cambie (DHCP), usando tres estrategias:

  1. Mapeo por dirección MAC de hardware (capa 2):
     La MAC física del adaptador es fija (salvo aleatorización MAC).
     Pipeline de búsqueda:
       a) Caché ARP local del SO (instantáneo, sin tráfico)
       b) ARP unicast a la última IP conocida (rápido, 1 paquete)
       c) ARP scan completo de la subred (lento pero exhaustivo)

  2. Inspección de nombres de host (mDNS / NetBIOS / LLMNR):
     Dispositivos como iPhones anuncian su nombre en la red
     (ej. "iPhone.local"). Se resuelve ese nombre vía
     mDNS (multicast 224.0.0.251:5353), NetBIOS/NBNS (broadcast
     UDP 137), o LLMNR (multicast 224.0.0.252:5355) para obtener
     la IP en tiempo real. Los tres protocolos se consultan en
     paralelo para máxima velocidad.

  3. Identificación de fabricante por OUI:
     A partir de los 3 primeros bytes de la MAC se identifica el
     fabricante (Apple, Samsung, etc.) para dar contexto al usuario.
"""

import os
<<<<<<< HEAD
import re
=======
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
import random
import socket
import struct
import subprocess
import ipaddress
import threading
import time

import modulos.config as _cfg
<<<<<<< HEAD
from modulos.network_core import _obtener_mac, _scan_rango, _detectar_red_local
=======
from modulos.network_core import _obtener_mac, _scan_rango
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe

__all__ = [
    '_normalizar_mac', 'es_ip', 'es_mac', 'clasificar_objetivo',
    '_subred_local', '_buscar_ip_por_mac', '_buscar_ip_por_mac_cache',
    '_buscar_ip_por_mac_rapido', '_mdns_resolver',
    '_netbios_resolver', '_llmnr_resolver', '_resolver_hostname',
<<<<<<< HEAD
    '_resolver_hostname_de_ip', '_resolver_objetivo', '_fabricante_mac',
    '_es_mac_aleatoria', '_decodificar_modelo_apple', '_consultar_mdns_servicios',
    '_evaluar_huella_dhcp', '_resolver_hostname_cascada', '_deducir_sistema_operativo',
    '_extraer_records_dns', '_resolver_snmp_sysname', '_es_hostname_valido',
    '_pista_os_por_hostname', '_pista_os_por_ssdp',
=======
    '_resolver_objetivo', '_fabricante_mac',
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
]


# ── Tabla OUI de fabricantes comunes ──────────────────────────────────
# Prefijos MAC (3 bytes) → nombre del fabricante.
# Se usa para mostrar información útil al usuario durante el escaneo.
_OUI_TABLE = {
<<<<<<< HEAD
    # Apple (iPhone, iPad, Mac, Apple Watch, Apple TV)
=======
    # Apple
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
    "a4:c3:f0": "Apple", "3c:22:fb": "Apple", "00:cd:fe": "Apple",
    "f0:18:98": "Apple", "8c:85:90": "Apple", "dc:a9:04": "Apple",
    "f0:d4:f6": "Apple", "ac:bc:32": "Apple", "78:7b:8a": "Apple",
    "14:98:77": "Apple", "a8:5c:2c": "Apple", "d0:03:4b": "Apple",
    "b0:34:95": "Apple", "28:6a:ba": "Apple", "e0:b5:2d": "Apple",
    "88:66:a5": "Apple", "6c:4d:73": "Apple", "f4:5c:89": "Apple",
    "38:f9:d3": "Apple", "c8:69:cd": "Apple", "7c:d1:c3": "Apple",
<<<<<<< HEAD
    "f8:ff:c2": "Apple", "34:c0:59": "Apple", "bc:d1:1f": "Apple",
    "f0:99:bf": "Apple", "1c:1a:c0": "Apple", "30:9c:23": "Apple",
    "e4:9a:79": "Apple", "ac:de:48": "Apple", "04:48:9a": "Apple",
    "44:00:10": "Apple", "e4:e0:a6": "Apple", "2c:f0:ee": "Apple",
    "d8:9e:3f": "Apple", "b8:78:26": "Apple",

    # HP / Hewlett Packard Enterprise
    "6c:4b:90": "HP", "3c:d9:2b": "HP", "00:25:b3": "HP",
    "00:1e:0b": "HP", "70:5a:0f": "HP", "fc:15:b4": "HP",
    "d4:c9:ef": "HP", "2c:44:fd": "HP", "34:64:a9": "HP",
    "a0:d3:c1": "HP", "00:1f:29": "HP", "08:2e:5f": "HP",
    "ec:8e:b5": "HP", "74:46:a0": "HP", "18:60:24": "HP",
    "b4:ad:a3": "HP", "9c:8e:99": "HP", "10:60:4b": "HP",
    "28:92:4a": "HP",

    # Dell
    "18:66:da": "Dell", "ec:f4:bb": "Dell", "f8:bc:12": "Dell",
    "d4:be:d9": "Dell", "00:14:22": "Dell", "00:21:70": "Dell",
    "b8:85:84": "Dell", "74:e6:e2": "Dell", "5c:f9:dd": "Dell",
    "98:90:96": "Dell", "e4:54:e8": "Dell", "24:b6:fd": "Dell",
    "4c:76:25": "Dell",

    # Lenovo
    "54:e1:ad": "Lenovo", "8c:16:45": "Lenovo", "e8:6a:64": "Lenovo",
    "00:26:9e": "Lenovo", "48:2a:e3": "Lenovo", "38:ba:f8": "Lenovo",
    "60:cf:5f": "Lenovo", "a4:bb:6d": "Lenovo", "c8:5b:76": "Lenovo",
    "70:70:8b": "Lenovo", "00:21:cc": "Lenovo",

    # Samsung (Galaxy, Smart TV, Tablets)
=======
    # Samsung
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
    "00:07:ab": "Samsung", "00:12:fb": "Samsung", "00:1d:25": "Samsung",
    "70:f9:27": "Samsung", "d8:57:ef": "Samsung", "8c:77:12": "Samsung",
    "50:01:bb": "Samsung", "a8:f2:74": "Samsung", "e4:7c:f9": "Samsung",
    "30:07:4d": "Samsung", "78:ab:bb": "Samsung", "5c:3c:27": "Samsung",
<<<<<<< HEAD
    "f4:09:d8": "Samsung", "34:14:5f": "Samsung", "64:1c:ae": "Samsung",
    "a4:70:d6": "Samsung", "3c:bb:fd": "Samsung", "94:65:2d": "Samsung",
    "24:4b:fe": "Samsung", "50:77:05": "Samsung", "e8:50:8b": "Samsung",

    # Xiaomi / Redmi / POCO
    "28:6c:07": "Xiaomi", "64:cc:2e": "Xiaomi", "7c:1c:4e": "Xiaomi",
    "9c:99:a0": "Xiaomi", "fc:64:ba": "Xiaomi", "34:ce:00": "Xiaomi",
    "50:8f:4c": "Xiaomi", "58:41:20": "Xiaomi", "20:34:fb": "Xiaomi",
    "68:54:5a": "Xiaomi", "78:11:dc": "Xiaomi", "a4:45:19": "Xiaomi",
    "04:cf:4b": "Xiaomi",

    # Huawei / Honor
    "00:e0:fc": "Huawei", "48:46:fb": "Huawei", "70:72:3c": "Huawei",
    "88:66:39": "Huawei", "c0:70:09": "Huawei", "24:09:95": "Huawei",
    "4c:b1:6c": "Huawei", "d8:49:0b": "Huawei", "7c:60:97": "Huawei",
    "f8:01:13": "Huawei", "e8:08:8b": "Huawei", "10:47:80": "Huawei",

    # Espressif (Dispositivos IoT, ESP32, ESP8266, Domótica)
    "24:0a:c4": "Espressif IoT", "30:ae:a4": "Espressif IoT",
    "84:0d:8e": "Espressif IoT", "a4:e5:7c": "Espressif IoT",
    "bc:dd:c2": "Espressif IoT", "cc:50:e3": "Espressif IoT",
    "dc:4f:22": "Espressif IoT", "ec:94:cb": "Espressif IoT",
    "24:62:ab": "Espressif IoT", "68:c6:3a": "Espressif IoT",
    "7c:df:a1": "Espressif IoT", "80:7d:3a": "Espressif IoT",
    "94:b9:7e": "Espressif IoT", "c4:4f:33": "Espressif IoT",
    "e8:31:cd": "Espressif IoT", "40:22:d8": "Espressif IoT",

    # Raspberry Pi
    "b8:27:eb": "Raspberry Pi", "dc:a6:32": "Raspberry Pi",
    "e4:5f:01": "Raspberry Pi", "28:cd:c1": "Raspberry Pi",
    "d8:3a:dd": "Raspberry Pi",

    # Google (Chromecast, Pixel, Nest, Home)
    "54:60:09": "Google", "64:16:66": "Google", "a4:77:33": "Google",
    "d8:6c:63": "Google", "f8:8f:ca": "Google", "30:fd:38": "Google",
    "44:07:0b": "Google", "e8:9e:b4": "Google", "7c:2e:bd": "Google",
    "f4:03:04": "Google",

    # Amazon (Echo, Echo Dot, Echo Show, Fire TV, Kindle)
    "00:fc:8b": "Amazon", "44:65:0d": "Amazon", "68:37:e9": "Amazon",
    "68:54:fd": "Amazon", "74:75:48": "Amazon", "84:d6:d0": "Amazon",
    "a0:02:dc": "Amazon", "ac:63:be": "Amazon", "fc:a6:67": "Amazon",
    "50:dc:e7": "Amazon", "08:57:fb": "Amazon", "cc:9e:a2": "Amazon",
    "0c:47:c9": "Amazon", "18:74:2e": "Amazon", "34:d2:70": "Amazon",
    "38:f7:3d": "Amazon", "40:b4:cd": "Amazon", "4c:ef:c0": "Amazon",
    "68:9a:87": "Amazon", "78:e1:03": "Amazon", "88:71:b1": "Amazon",
    "a4:c7:de": "Amazon", "b4:7c:9c": "Amazon", "cc:44:63": "Amazon",
    "f0:81:73": "Amazon", "f0:27:2d": "Amazon", "1c:12:b0": "Amazon",
    "3c:5c:c4": "Amazon", "6c:56:97": "Amazon", "74:c2:46": "Amazon",
    "90:a8:22": "Amazon", "a0:d0:dc": "Amazon", "b0:05:94": "Amazon",
    "d0:59:b0": "Amazon", "e4:f0:42": "Amazon", "f8:0f:f9": "Amazon",

    # TP-Link (Routers, APs, Bombillas Kasa/Tapo)
    "50:c7:bf": "TP-Link", "c0:25:e9": "TP-Link", "54:c8:0f": "TP-Link",
    "18:a6:f7": "TP-Link", "60:32:b1": "TP-Link", "00:31:92": "TP-Link",
    "14:cc:20": "TP-Link", "30:de:4b": "TP-Link", "50:d4:f7": "TP-Link",
    "64:70:02": "TP-Link", "98:da:c4": "TP-Link", "b0:be:76": "TP-Link",
    "e8:48:b8": "TP-Link", "ec:17:2f": "TP-Link", "f4:f2:6d": "TP-Link",

    # Asus
    "04:d9:f5": "Asus", "08:60:6e": "Asus", "1c:87:2c": "Asus",
    "2c:4d:54": "Asus", "ac:9e:17": "Asus", "b0:6e:bf": "Asus",
    "d8:50:e6": "Asus", "00:1f:c6": "Asus", "f0:79:59": "Asus",

    # Netgear
    "00:1f:33": "Netgear", "08:36:c9": "Netgear", "20:e5:2a": "Netgear",
    "84:1b:5e": "Netgear", "9c:3d:cf": "Netgear", "a0:04:60": "Netgear",
    "c0:ff:d4": "Netgear", "2c:30:33": "Netgear", "e0:46:9a": "Netgear",

    # D-Link
    "00:17:9a": "D-Link", "00:1e:58": "D-Link", "1c:7e:e5": "D-Link",
    "28:10:7b": "D-Link", "78:54:2e": "D-Link", "b8:a3:86": "D-Link",
    "c0:a0:bb": "D-Link", "14:d6:4d": "D-Link",

    # Ubiquiti / UniFi
    "00:27:22": "Ubiquiti", "24:a4:3c": "Ubiquiti", "44:d9:e7": "Ubiquiti",
    "68:d7:9a": "Ubiquiti", "78:8a:20": "Ubiquiti", "80:2a:a8": "Ubiquiti",
    "b4:fb:e4": "Ubiquiti", "dc:9f:db": "Ubiquiti", "74:ac:b9": "Ubiquiti",

    # Cisco / Linksys
    "00:00:0c": "Cisco", "00:01:42": "Cisco", "00:1b:2a": "Cisco",
    "00:24:14": "Cisco", "10:f3:11": "Cisco", "44:ad:d9": "Cisco",
    "58:97:bd": "Cisco", "c4:72:95": "Cisco", "00:18:ba": "Linksys",

    # Microsoft
    "00:50:f2": "Microsoft", "28:18:78": "Microsoft",
    "7c:1e:52": "Microsoft", "dc:b4:c4": "Microsoft",
    "00:15:5d": "Microsoft (Hyper-V)", "00:12:5a": "Microsoft",
    "28:cd:1c": "Microsoft",

    # Intel
    "00:1e:64": "Intel", "3c:97:0e": "Intel", "68:05:ca": "Intel",
    "a0:36:9f": "Intel", "b4:d5:bd": "Intel", "48:a4:72": "Intel",
    "8c:8d:28": "Intel", "dc:8b:28": "Intel", "f8:63:3f": "Intel",
    "34:e6:ad": "Intel", "84:1b:77": "Intel",

    # Realtek
    "00:e0:4c": "Realtek", "52:54:00": "Realtek/QEMU", "00:13:3b": "Realtek",
    "00:26:b9": "Realtek", "08:00:27": "VirtualBox",

    # Sony (PlayStation, TV)
    "00:13:a9": "Sony", "00:1a:80": "Sony", "00:24:8d": "Sony",
    "f8:d0:bd": "Sony", "fc:0f:e6": "Sony", "30:f7:72": "Sony",
    "70:26:05": "Sony",

    # LG (Smart TV, WebOS)
    "00:1f:6b": "LG", "10:f9:6f": "LG", "20:3d:66": "LG",
    "3c:cd:5d": "LG", "64:99:5d": "LG", "a8:23:fe": "LG",
    "cc:2d:8c": "LG",

    # Synology / QNAP (NAS)
    "00:11:32": "Synology", "24:5e:be": "Synology", "00:08:9b": "QNAP",

    # Tuya / Domótica Smart Life
    "68:57:2d": "Tuya Smart", "70:89:76": "Tuya Smart",
    "84:f3:eb": "Tuya Smart", "d8:1f:12": "Tuya Smart",

    # Nintendo
    "00:09:bf": "Nintendo", "00:17:ab": "Nintendo", "00:19:1d": "Nintendo",
    "00:1b:7a": "Nintendo", "00:1f:32": "Nintendo", "00:21:47": "Nintendo",
    "00:22:d7": "Nintendo", "00:24:1e": "Nintendo", "00:25:a0": "Nintendo",
    "00:26:59": "Nintendo", "34:af:2c": "Nintendo", "7c:bb:8a": "Nintendo",
    "98:b6:e9": "Nintendo", "d8:6b:f7": "Nintendo", "e0:e7:51": "Nintendo",

    # Roku
    "00:0d:4b": "Roku", "08:05:81": "Roku", "20:82:c0": "Roku",
    "84:ea:99": "Roku", "ac:ae:19": "Roku", "b0:a7:37": "Roku",
    "cc:6d:a0": "Roku", "d8:31:34": "Roku", "dc:3a:5e": "Roku",

    # Impresoras (Canon, Epson, Brother)
    "00:00:85": "Canon", "00:1e:8f": "Canon", "18:0c:ac": "Canon", "70:85:c2": "Canon",
    "00:00:48": "Epson", "00:26:ab": "Epson", "44:d2:44": "Epson", "64:eb:8c": "Epson",
    "00:80:77": "Brother", "00:1b:a9": "Brother", "30:05:5c": "Brother", "e0:d5:5e": "Brother",

    # ZTE (Routers ONT / APs)
    "00:1e:73": "ZTE", "08:18:1a": "ZTE", "48:28:2f": "ZTE",
    "a4:7e:39": "ZTE", "d4:76:ea": "ZTE", "f4:f6:47": "ZTE",
    "10:2c:6b": "ZTE", "68:db:54": "ZTE", "70:9f:2d": "ZTE",
    "98:f5:37": "ZTE", "c8:64:c7": "ZTE",

    # AVM (FRITZ!Box)
    "00:04:0e": "FRITZ!Box", "34:31:c4": "FRITZ!Box",
    "9c:c7:a6": "FRITZ!Box", "e0:28:6d": "FRITZ!Box",

    # Routers ISP habituales en España / Europa (Movistar, Vodafone, Orange)
    "48:8f:5a": "Router (Arris)", "00:15:d1": "Router (Arris)", "90:3e:ab": "Router (Arris)",
    "00:19:70": "Router (Sagemcom)", "7c:03:4c": "Router (Sagemcom)", "e4:5d:51": "Router (Sagemcom)",
    "78:96:82": "Router (Mitrastar)", "cc:35:40": "Router (Mitrastar)", "e4:c3:2a": "Router (Mitrastar)",
    "00:1e:40": "Router (Askey)", "74:31:70": "Router (Askey)", "ec:22:80": "Router (Askey)",
=======
    # Xiaomi / Redmi
    "28:6c:07": "Xiaomi", "64:cc:2e": "Xiaomi", "7c:1c:4e": "Xiaomi",
    "9c:99:a0": "Xiaomi", "fc:64:ba": "Xiaomi", "34:ce:00": "Xiaomi",
    # Huawei
    "00:e0:fc": "Huawei", "48:46:fb": "Huawei", "70:72:3c": "Huawei",
    "88:66:39": "Huawei", "c0:70:09": "Huawei", "24:09:95": "Huawei",
    # Microsoft
    "00:50:f2": "Microsoft", "28:18:78": "Microsoft",
    "7c:1e:52": "Microsoft", "dc:b4:c4": "Microsoft",
    # Intel (portátiles Windows comunes)
    "00:1e:64": "Intel", "3c:97:0e": "Intel", "68:05:ca": "Intel",
    "a0:36:9f": "Intel", "b4:d5:bd": "Intel", "48:a4:72": "Intel",
    # Realtek (adaptadores USB Wi-Fi baratos)
    "00:e0:4c": "Realtek", "52:54:00": "Realtek",
    # TP-Link
    "50:c7:bf": "TP-Link", "c0:25:e9": "TP-Link", "54:c8:0f": "TP-Link",
    "18:a6:f7": "TP-Link", "60:32:b1": "TP-Link",
    # Routers / ISP comunes
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
    "00:1a:2b": "Router", "00:18:01": "Router",
}


<<<<<<< HEAD
def _es_mac_aleatoria(mac):
    """Comprueba si una MAC es administrada localmente (aleatoria/privada).
    
    Por estándar IEEE 802, el bit U/L (Universal/Local) es el bit 1 del primer octeto.
    Cuando es 1 (y bit I/G es 0 para unicast), el segundo dígito hexadecimal es 2, 6, A o E.
    Típica de iOS/iPadOS ('Dirección Wi-Fi privada'), Android y Windows con privacidad Wi-Fi.
    """
    norm = _normalizar_mac(mac)
    if not norm:
        return False
    try:
        primer_byte = int(norm[:2], 16)
        return (primer_byte & 0x02) != 0 and (primer_byte & 0x01) == 0
    except Exception:
        return False


def _fabricante_mac(mac):
    """Identifica el fabricante a partir del OUI (3 primeros bytes).

    Si la dirección es una MAC aleatoria o privada, devuelve explícitamente:
    'MAC aleatoria (probable móvil/tablet)' para orientar al usuario.
=======
def _fabricante_mac(mac):
    """Identifica el fabricante a partir del OUI (3 primeros bytes).

    Devuelve el nombre del fabricante o 'Desconocido'.
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
    """
    norm = _normalizar_mac(mac)
    if not norm:
        return "Desconocido"
    oui = norm[:8]  # "aa:bb:cc"
<<<<<<< HEAD
    fab = _OUI_TABLE.get(oui)
    if fab:
        return fab

    if _es_mac_aleatoria(norm):
        return "MAC aleatoria (probable móvil/tablet)"

    return "Desconocido"
=======
    return _OUI_TABLE.get(oui, "Desconocido")
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe


# ── Clasificación y normalización ─────────────────────────────────────
def _normalizar_mac(texto):
    """Normaliza una MAC a formato aa:bb:cc:dd:ee:ff (minúsculas).

<<<<<<< HEAD
    Acepta separadores ':', '-', formato Cisco 'aabb.ccdd.eeff' y formato plano de 12 hex.
=======
    Acepta separadores ':', '-' o '.' y también formato plano de 12 hex.
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
    Devuelve None si no es una MAC válida.
    """
    if not texto:
        return None
<<<<<<< HEAD
    t = str(texto).strip().lower()
    if "." in t and ":" not in t and "-" not in t:
        grupos = t.split(".")
        if len(grupos) == 3 and all(len(g) == 4 for g in grupos):
            t = "".join(grupos)
    t = t.replace("-", ":")
=======
    t = str(texto).strip().lower().replace("-", ":").replace(".", ":")
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
    partes = t.split(":")
    if len(partes) == 1 and len(partes[0]) == 12:
        partes = [partes[0][i:i + 2] for i in range(0, 12, 2)]
    if len(partes) != 6 or any(len(p) != 2 for p in partes):
        return None
    try:
        bytes(int(p, 16) for p in partes)
    except ValueError:
        return None
    return ":".join(partes)


def es_ip(texto):
    """True si el texto es una dirección IPv4/IPv6 válida."""
    try:
        ipaddress.ip_address(str(texto).strip())
        return True
    except ValueError:
        return False


def es_mac(texto):
    """True si el texto es una MAC válida."""
    return _normalizar_mac(texto) is not None


def clasificar_objetivo(texto):
    """Clasifica la entrada del usuario: 'ip' | 'mac' | 'host' | None."""
    t = (texto or "").strip()
    if not t:
        return None
    if es_ip(t):
        return "ip"
    if es_mac(t):
        return "mac"
    return "host"


def _subred_local():
<<<<<<< HEAD
    """Rango CIDR de la subred local detectado dinámicamente."""
    try:
        info = _detectar_red_local()
        if info and info.get("rango"):
            return info["rango"]
    except Exception:
        pass
=======
    """Rango CIDR de la subred local (a partir del gateway o IP local)."""
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
    gw = _cfg.GATEWAY
    if gw and gw != "—":
        partes = str(gw).split(".")
        if len(partes) == 4:
            return f"{'.'.join(partes[:3])}.0/24"
    ip = _cfg.IP_LOCAL
    if ip and ip != "127.0.0.1":
        try:
            return str(ipaddress.ip_network(f"{ip}/24", strict=False))
        except ValueError:
            pass
    return "192.168.1.0/24"


# ══════════════════════════════════════════════════════════════════════
# ESTRATEGIA 1: MAPEO POR MAC DE HARDWARE (CAPA 2)
# ══════════════════════════════════════════════════════════════════════

def _buscar_ip_por_mac_cache(mac_objetivo):
    """Busca la IP asociada a una MAC en la caché ARP local del SO.

    Es instantáneo y no genera tráfico de red. Consulta la tabla ARP
    que el SO ya tiene en memoria (comando 'arp -a' en Windows).
    Devuelve la IP o None.
    """
    mac_norm = _normalizar_mac(mac_objetivo)
    if not mac_norm:
        return None
    try:
        out = subprocess.check_output(
            ["arp", "-a"], timeout=4,
            stderr=subprocess.DEVNULL,
            creationflags=0x08000000  # CREATE_NO_WINDOW
        ).decode("utf-8", errors="ignore")
        # Formato Windows: "  192.168.1.50     aa-bb-cc-dd-ee-ff     dinámico"
        for linea in out.splitlines():
            partes = linea.split()
            if len(partes) >= 2:
                mac_linea = _normalizar_mac(partes[1])
                if mac_linea == mac_norm:
                    ip_cand = partes[0].strip()
                    if es_ip(ip_cand):
                        return ip_cand
    except Exception:
        pass
    return None


def _buscar_ip_por_mac_rapido(mac_objetivo, ultima_ip):
    """ARP unicast dirigido a la última IP conocida del objetivo.

    Envía un solo paquete ARP a la IP donde se vio por última vez.
    Si la MAC que responde coincide, la IP sigue siendo válida.
    Mucho más rápido que un scan completo de la subred.
    Devuelve la IP si coincide, None si no.
    """
    mac_norm = _normalizar_mac(mac_objetivo)
    if not mac_norm or not ultima_ip:
        return None
    try:
        mac_resp = _obtener_mac(ultima_ip, intentos=2)
        if mac_resp and _normalizar_mac(mac_resp) == mac_norm:
            return ultima_ip
    except Exception:
        pass
    return None


def _buscar_ip_por_mac(mac_objetivo, rango=None, timeout=3, ultima_ip=None):
    """Localiza la IP actual de un dispositivo por su MAC de hardware.

    Pipeline de búsqueda (de más rápido a más lento):
      1. Caché ARP local (instantáneo, sin tráfico de red)
      2. ARP unicast a la última IP conocida (1 paquete)
      3. ARP scan completo de la subred (broadcast a /24)

    Args:
        mac_objetivo: MAC a buscar (cualquier formato).
        rango: Rango CIDR a escanear (None = subred local).
        timeout: Timeout del scan completo.
        ultima_ip: Última IP conocida (para verificación rápida).

    Returns:
        (ip, metodo) — ip es None si no se encontró.
        metodo es 'cache' | 'unicast' | 'scan' | None.
    """
    mac_norm = _normalizar_mac(mac_objetivo)
    if not mac_norm:
        return None, None

    # 1) Caché ARP local (instantáneo)
    ip = _buscar_ip_por_mac_cache(mac_norm)
    if ip:
        return ip, "caché ARP"

    # 2) ARP unicast a última IP conocida (rápido, 1 pkt)
    if ultima_ip:
        ip = _buscar_ip_por_mac_rapido(mac_norm, ultima_ip)
        if ip:
            return ip, "unicast ARP"

    # 3) Scan completo de la subred (lento pero exhaustivo)
    rango = rango or _subred_local()
    try:
        for ip, mac in _scan_rango(rango, timeout):
            if _normalizar_mac(mac) == mac_norm:
                return ip, "scan L2"
    except Exception:
        pass
    return None, None


# Wrapper de compatibilidad: las llamadas antiguas que esperan solo IP
# siguen funcionando (devuelve solo la IP, ignora el método).
_buscar_ip_por_mac_simple = _buscar_ip_por_mac  # alias interno


# ══════════════════════════════════════════════════════════════════════
# ESTRATEGIA 2: INSPECCIÓN DE NOMBRES DE HOST
# ══════════════════════════════════════════════════════════════════════

# ── 2a: mDNS (Bonjour / Avahi) ──────────────────────────────────────
def _extraer_registros_a(respuesta):
<<<<<<< HEAD
    """Extrae las IPs (registros A) de una respuesta DNS cruda con comprobación estricta de límites."""
    ips = []
    try:
        if len(respuesta) < 12:
            return ips
        qd = struct.unpack(">H", respuesta[4:6])[0]
        an = struct.unpack(">H", respuesta[6:8])[0]
        off = 12
        n_len = len(respuesta)

        def _saltar_nombre(o):
            """Avanza sobre un nombre DNS (con compresión de punteros y límite seguro)."""
            steps = 0
            while o < n_len and steps < 128:
                steps += 1
                ln = respuesta[o]
                if ln & 0xC0 == 0xC0:
                    return o + 2 if o + 2 <= n_len else n_len
=======
    """Extrae las IPs (registros A) de una respuesta DNS cruda."""
    ips = []
    try:
        qd = struct.unpack(">H", respuesta[4:6])[0]
        an = struct.unpack(">H", respuesta[6:8])[0]
        off = 12

        def _saltar_nombre(o):
            """Avanza sobre un nombre DNS (con compresión de punteros)."""
            while o < len(respuesta):
                ln = respuesta[o]
                if ln & 0xC0 == 0xC0:          # puntero comprimido
                    return o + 2
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
                o += 1
                if ln == 0:
                    return o
                o += ln
<<<<<<< HEAD
            return n_len

        for _ in range(min(qd, 32)):
            off = _saltar_nombre(off) + 4
            if off > n_len:
                return ips
        for _ in range(min(an, 64)):
            off = _saltar_nombre(off)
            if off + 10 > n_len:
                break
            rtype = struct.unpack(">H", respuesta[off:off + 2])[0]
            rdlen = struct.unpack(">H", respuesta[off + 8:off + 10])[0]
            if off + 10 + rdlen > n_len:
                break
            rdata = respuesta[off + 10:off + 10 + rdlen]
            off += 10 + rdlen
            if rtype == 1 and rdlen == 4:
=======
            return o

        for _ in range(qd):                   # sección de preguntas
            off = _saltar_nombre(off) + 4
        for _ in range(an):                   # sección de respuestas
            off = _saltar_nombre(off)
            if off + 10 > len(respuesta):
                break
            rtype = struct.unpack(">H", respuesta[off:off + 2])[0]
            rdlen = struct.unpack(">H", respuesta[off + 8:off + 10])[0]
            rdata = respuesta[off + 10:off + 10 + rdlen]
            off += 10 + rdlen
            if rtype == 1 and rdlen == 4:     # registro A
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
                ips.append(".".join(str(b) for b in rdata))
    except Exception:
        pass
    return ips


<<<<<<< HEAD
def _encode_dns_qname(nombre: str) -> bytes | None:
    """Codifica un nombre DNS validando longitudes de etiqueta RFC (1..63)."""
    labels = []
    for part in nombre.split("."):
        if not part:
            continue
        raw = part.encode("ascii", "ignore")
        if not raw or len(raw) > 63:
            return None
        labels.append(bytes([len(raw)]) + raw)
    if not labels:
        return None
    return b"".join(labels) + b"\x00"


=======
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
def _mdns_resolver(nombre, timeout=3):
    """Resuelve un hostname vía mDNS (multicast 224.0.0.251:5353).

    Es el método habitual de iPhones, Macs y dispositivos Linux
    (ej. 'iPhone.local'). Devuelve la IP o None.
    """
    nombre = (nombre or "").strip().strip(".").lower()
    if not nombre:
        return None
    if not nombre.endswith(".local"):
        nombre += ".local"

<<<<<<< HEAD
    qname_bytes = _encode_dns_qname(nombre)
    if not qname_bytes:
        return None

    tid = random.randint(0, 0xFFFF)
    cabecera = struct.pack(">HHHHHH", tid, 0x0000, 1, 0, 0, 0)
    consulta = cabecera + qname_bytes + struct.pack(">HH", 1, 0x8001)

    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            sock.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 4)
            try:
                mreq = struct.pack("4s4s",
                                   socket.inet_aton("224.0.0.251"),
                                   socket.inet_aton("0.0.0.0"))
                sock.setsockopt(socket.IPPROTO_IP, socket.IP_ADD_MEMBERSHIP, mreq)
            except OSError:
                pass
            sock.sendto(consulta, ("224.0.0.251", 5353))
            time.sleep(0.1)
            sock.sendto(consulta, ("224.0.0.251", 5353))
            deadline = time.monotonic() + max(0.2, float(timeout))
            while True:
                rem = deadline - time.monotonic()
                if rem <= 0:
                    break
                sock.settimeout(rem)
                datos, _ = sock.recvfrom(4096)
                if len(datos) < 12 or not (datos[2] & 0x80):
                    continue
                for ip in _extraer_registros_a(datos):
                    return ip
    except (socket.timeout, OSError):
        pass
=======
    tid = random.randint(0, 0xFFFF)
    # mDNS estándar: flags 0x0000 (sin recursión), QU bit en clase
    cabecera = struct.pack(">HHHHHH", tid, 0x0000, 1, 0, 0, 0)
    etiquetas = b"".join(
        bytes([len(l)]) + l.encode("ascii", "ignore")
        for l in nombre.split(".")
    )
    # Clase 0x8001 = unicast-response + IN (QU query, más fiable)
    consulta = cabecera + etiquetas + b"\x00" + struct.pack(">HH", 1, 0x8001)

    sock = None
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 4)
        # Unirse al grupo multicast para recibir respuestas
        try:
            mreq = struct.pack("4s4s",
                               socket.inet_aton("224.0.0.251"),
                               socket.inet_aton("0.0.0.0"))
            sock.setsockopt(socket.IPPROTO_IP, socket.IP_ADD_MEMBERSHIP, mreq)
        except OSError:
            pass  # No fatal si falla el join
        sock.settimeout(timeout)
        # Enviar 2 veces para mayor fiabilidad (mDNS puede perder paquetes)
        sock.sendto(consulta, ("224.0.0.251", 5353))
        time.sleep(0.1)
        sock.sendto(consulta, ("224.0.0.251", 5353))
        while True:
            datos, _ = sock.recvfrom(4096)
            if len(datos) < 12:
                continue
            for ip in _extraer_registros_a(datos):
                return ip
    except (socket.timeout, OSError):
        pass
    finally:
        if sock:
            try:
                sock.close()
            except OSError:
                pass
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
    return None


# ── 2b: NetBIOS / NBNS (broadcast UDP 137) ──────────────────────────
def _codificar_nombre_netbios(nombre):
    """Codifica un nombre al formato NetBIOS de 32 caracteres (16 bytes)."""
    limpio = (nombre or "").upper()[:15].replace("-", " ").replace("_", " ")
    raw = (limpio.ljust(15) + "\x00").encode("ascii", "ignore")
    return "".join(
        chr(65 + ((b >> 4) & 0x0F)) + chr(65 + (b & 0x0F)) for b in raw
    )


def _analizar_nbns(datos, tid):
<<<<<<< HEAD
    """Parsea una respuesta NBNS de forma dinámica validando límites."""
    try:
        n_len = len(datos)
        if n_len < 12:
            return None
        if struct.unpack(">H", datos[:2])[0] != tid:
            return None
        qd = struct.unpack(">H", datos[4:6])[0]
        an = struct.unpack(">H", datos[6:8])[0]
        if an < 1:
            return None
        off = 12

        def _skip_nb_name(o):
            steps = 0
            while o < n_len and steps < 64:
                steps += 1
                ln = datos[o]
                if ln & 0xC0 == 0xC0:
                    return o + 2 if o + 2 <= n_len else n_len
                o += 1
                if ln == 0:
                    return o
                o += ln
            return n_len

        for _ in range(min(qd, 8)):
            off = _skip_nb_name(off) + 4
            if off > n_len:
                return None
        off = _skip_nb_name(off)
        if off + 10 > n_len:
            return None
        rdlen = struct.unpack(">H", datos[off + 8:off + 10])[0]
        rdata_off = off + 10
        if rdlen < 6 or rdata_off + rdlen > n_len:
            return None
        # En NBNS NB (0x0020): 2 bytes NB flags + 4 bytes IPv4
        ip_off = rdata_off + 2
        if ip_off + 4 > n_len:
            return None
        return ".".join(str(b) for b in datos[ip_off:ip_off + 4])
=======
    """Parsea una respuesta NBNS y extrae la IP del equipo (si la hay)."""
    try:
        if len(datos) < 61:
            return None
        if struct.unpack(">H", datos[:2])[0] != tid:
            return None
        if struct.unpack(">H", datos[6:8])[0] < 1:      # ANCOUNT
            return None
        # La respuesta empieza en 12 (cabecera) + 37 (pregunta NBNS)
        if datos[49] == 0xC0:                            # nombre comprimido
            rd = 61
        else:                                            # nombre completo (33 B)
            rd = 92
        if len(datos) < rd + 4:
            return None
        if struct.unpack(">H", datos[rd - 2:rd])[0] != 4:  # RDLENGTH
            return None
        return ".".join(str(b) for b in datos[rd:rd + 4])
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
    except Exception:
        return None


def _netbios_resolver(nombre, timeout=3):
<<<<<<< HEAD
    """Resuelve un hostname vía NetBIOS Name Service (broadcast UDP 137)."""
=======
    """Resuelve un hostname vía NetBIOS Name Service (broadcast UDP 137).

    Es el método habitual de equipos Windows (ej. 'DESKTOP-PC').
    Devuelve la IP o None.
    """
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
    nombre = (nombre or "").strip()
    if not nombre:
        return None

<<<<<<< HEAD
=======
    # Quitar sufijo .local si viene
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
    if nombre.lower().endswith(".local"):
        nombre = nombre[:-6]

    tid = random.randint(0, 0xFFFF)
    cabecera = struct.pack(">HHHHHH", tid, 0x0110, 1, 0, 0, 0)
    pregunta = (b"\x20" + _codificar_nombre_netbios(nombre).encode("ascii")
<<<<<<< HEAD
                + b"\x00" + struct.pack(">HH", 0x0020, 0x0001))
    paquete = cabecera + pregunta

    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
            sock.sendto(paquete, ("255.255.255.255", 137))
            deadline = time.monotonic() + max(0.2, float(timeout))
            while True:
                rem = deadline - time.monotonic()
                if rem <= 0:
                    break
                sock.settimeout(rem)
                datos, _ = sock.recvfrom(2048)
                ip = _analizar_nbns(datos, tid)
                if ip:
                    return ip
    except (socket.timeout, OSError):
        pass
=======
                + struct.pack(">HH", 0x0020, 0x0001))
    paquete = cabecera + pregunta

    sock = None
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        sock.settimeout(timeout)
        sock.sendto(paquete, ("255.255.255.255", 137))
        while True:
            datos, _ = sock.recvfrom(2048)
            ip = _analizar_nbns(datos, tid)
            if ip:
                return ip
    except (socket.timeout, OSError):
        pass
    finally:
        if sock:
            sock.close()
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
    return None


# ── 2c: LLMNR — Link-Local Multicast Name Resolution ────────────────
def _llmnr_resolver(nombre, timeout=3):
<<<<<<< HEAD
    """Resuelve un hostname vía LLMNR (multicast 224.0.0.252:5355)."""
    nombre = (nombre or "").strip().strip(".")
    if not nombre:
        return None
    if nombre.lower().endswith(".local"):
        nombre = nombre[:-6]

    qname_bytes = _encode_dns_qname(nombre)
    if not qname_bytes:
        return None

    tid = random.randint(0, 0xFFFF)
    cabecera = struct.pack(">HHHHHH", tid, 0x0000, 1, 0, 0, 0)
    consulta = cabecera + qname_bytes + struct.pack(">HH", 1, 1)

    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            sock.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 1)
            sock.sendto(consulta, ("224.0.0.252", 5355))
            deadline = time.monotonic() + max(0.2, float(timeout))
            while True:
                rem = deadline - time.monotonic()
                if rem <= 0:
                    break
                sock.settimeout(rem)
                datos, _ = sock.recvfrom(4096)
                if len(datos) < 12:
                    continue
                resp_tid = struct.unpack(">H", datos[:2])[0]
                if resp_tid != tid:
                    continue
                for ip in _extraer_registros_a(datos):
                    return ip
    except (socket.timeout, OSError):
        pass
=======
    """Resuelve un hostname vía LLMNR (multicast 224.0.0.252:5355).

    LLMNR es el protocolo de resolución de nombres usado por Windows
    cuando DNS falla. Muchos equipos Windows responden a LLMNR incluso
    si no responden a NetBIOS. Devuelve la IP o None.
    """
    nombre = (nombre or "").strip().strip(".")
    if not nombre:
        return None
    # Quitar sufijo .local si viene
    if nombre.lower().endswith(".local"):
        nombre = nombre[:-6]

    tid = random.randint(0, 0xFFFF)
    # LLMNR: flags 0x0000, 1 pregunta, 0 respuestas
    cabecera = struct.pack(">HHHHHH", tid, 0x0000, 1, 0, 0, 0)
    etiquetas = b"".join(
        bytes([len(l)]) + l.encode("ascii", "ignore")
        for l in nombre.split(".")
    )
    # Tipo A (1), Clase IN (1)
    consulta = cabecera + etiquetas + b"\x00" + struct.pack(">HH", 1, 1)

    sock = None
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 1)
        sock.settimeout(timeout)
        sock.sendto(consulta, ("224.0.0.252", 5355))
        while True:
            datos, _ = sock.recvfrom(4096)
            if len(datos) < 12:
                continue
            resp_tid = struct.unpack(">H", datos[:2])[0]
            if resp_tid != tid:
                continue
            for ip in _extraer_registros_a(datos):
                return ip
    except (socket.timeout, OSError):
        pass
    finally:
        if sock:
            try:
                sock.close()
            except OSError:
                pass
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
    return None


# ── Resolución concurrente de hostname ───────────────────────────────
def _resolver_hostname(nombre, timeout=3):
<<<<<<< HEAD
    """Resuelve un hostname por mDNS, NetBIOS y LLMNR en paralelo."""
=======
    """Resuelve un hostname por mDNS, NetBIOS y LLMNR en paralelo.

    Lanza los tres protocolos en hilos concurrentes y devuelve el
    primer resultado que llegue, sin esperar a que los demás terminen.
    Esto reduce drásticamente el tiempo de resolución comparado con
    intentar cada protocolo en serie.

    Devuelve (ip, metodo) — ip es None si no se resolvió.
    """
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
    nombre = (nombre or "").strip().strip(".")
    if not nombre:
        return None, None

    base = nombre[:-6] if nombre.lower().endswith(".local") else nombre

<<<<<<< HEAD
    resultado = {"ip": None, "metodo": None}
    res_lock = threading.Lock()
    encontrado = threading.Event()

    def _intentar(fn, args, metodo_nombre):
        try:
            ip = fn(*args)
            if ip:
                with res_lock:
                    if not encontrado.is_set():
                        resultado["ip"] = ip
                        resultado["metodo"] = metodo_nombre
                        encontrado.set()
        except Exception:
            pass

=======
    # Resultado compartido entre hilos
    resultado = {"ip": None, "metodo": None}
    encontrado = threading.Event()

    def _intentar(fn, args, metodo_nombre):
        """Ejecuta un resolver y guarda el primer resultado."""
        try:
            ip = fn(*args)
            if ip and not encontrado.is_set():
                resultado["ip"] = ip
                resultado["metodo"] = metodo_nombre
                encontrado.set()
        except Exception:
            pass

    # Lanzar los 3 protocolos en paralelo
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
    hilos = [
        threading.Thread(target=_intentar,
                         args=(_mdns_resolver, (base, timeout), "mDNS"),
                         daemon=True),
        threading.Thread(target=_intentar,
                         args=(_netbios_resolver, (base, timeout), "NetBIOS"),
                         daemon=True),
        threading.Thread(target=_intentar,
                         args=(_llmnr_resolver, (base, timeout), "LLMNR"),
                         daemon=True),
    ]
    for h in hilos:
        h.start()

<<<<<<< HEAD
    encontrado.wait(timeout=timeout + 0.5)

    with res_lock:
        if resultado["ip"]:
            return resultado["ip"], resultado["metodo"]

=======
    # Esperar hasta que uno responda o todos expiren
    encontrado.wait(timeout=timeout + 1)

    if resultado["ip"]:
        return resultado["ip"], resultado["metodo"]

    # Último intento: mDNS con el nombre completo (por si tiene .local)
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
    if base != nombre:
        ip = _mdns_resolver(nombre, timeout=2)
        if ip:
            return ip, "mDNS"

    return None, None


# ══════════════════════════════════════════════════════════════════════
# RESOLUCIÓN UNIFICADA DE OBJETIVO
# ══════════════════════════════════════════════════════════════════════

def _resolver_objetivo(texto, rango=None, ultima_ip=None):
    """Resuelve cualquier tipo de objetivo (IP / MAC / hostname).

    Devuelve un dict {modo, ip, mac, detalle, fabricante} o None si
    la entrada está vacía.

    Args:
        texto: IP, MAC o hostname del objetivo.
        rango: Rango CIDR para escaneo MAC (None = autodetectar).
        ultima_ip: Última IP conocida (para verificación rápida MAC).
    """
    texto = (texto or "").strip()
    modo = clasificar_objetivo(texto)
    if modo is None:
        return None

    if modo == "ip":
        mac = _obtener_mac(texto)
        return {
            "modo": "ip",
            "ip": texto,
            "mac": mac,
            "detalle": "IP directa",
            "fabricante": _fabricante_mac(mac) if mac else "—",
        }

    if modo == "mac":
        mac = _normalizar_mac(texto)
        ip, metodo_busq = _buscar_ip_por_mac(mac, rango, ultima_ip=ultima_ip)
        return {
            "modo": "mac",
            "ip": ip,
            "mac": mac,
            "detalle": f"MAC → IP vía {metodo_busq}" if metodo_busq else "MAC (no encontrada)",
            "fabricante": _fabricante_mac(mac),
        }

    # modo == "host"
    ip, metodo = _resolver_hostname(texto)
    mac = _obtener_mac(ip) if ip else None
    return {
        "modo": "host",
        "ip": ip,
        "mac": mac,
        "detalle": f"Hostname ({metodo or 'sin resolver'})",
        "fabricante": _fabricante_mac(mac) if mac else "—",
    }
<<<<<<< HEAD


def _extraer_records_dns(dns_pkt):
    """Extrae todos los registros DNS de an, ar y ns de un paquete Scapy.

    Evita que el bucle se detenga en el primer registro, garantizando que se lean
    todos los registros TXT (model=iPad...), PTR y SRV devueltos por dispositivos Apple e IoT.
    """
    records = []
    if not dns_pkt:
        return records
    for cnt_f, list_f in (("ancount", "an"), ("arcount", "ar"), ("nscount", "ns")):
        cnt = getattr(dns_pkt, cnt_f, 0) or 0
        field = getattr(dns_pkt, list_f, None)
        if field is not None:
            if hasattr(field, "__getitem__"):
                for i in range(cnt):
                    try:
                        records.append(field[i])
                    except Exception:
                        pass
            elif hasattr(field, "__iter__"):
                for r in field:
                    records.append(r)
            else:
                records.append(field)
    return records


def _resolver_mdns_ptr(ip, timeout=0.4):
    """Resuelve el nombre mDNS enviando consulta PTR inversa (in-addr.arpa)."""
    try:
        octetos = str(ip).strip().split(".")
        if len(octetos) != 4:
            return None
        rev = f"{octetos[3]}.{octetos[2]}.{octetos[1]}.{octetos[0]}.in-addr.arpa"

        try:
            from scapy.all import DNS, DNSQR
            pkt_qu = bytes(DNS(rd=0, qd=DNSQR(qname=rev, qtype=12, qclass=0x8001)))
            pkt_qm = bytes(DNS(rd=0, qd=DNSQR(qname=rev, qtype=12, qclass=1)))
        except ImportError:
            return None

        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.settimeout(timeout)
        try:
            sock.sendto(pkt_qu, (ip, 5353))
            sock.sendto(pkt_qm, ("224.0.0.251", 5353))
            t_fin = time.time() + timeout
            while time.time() < t_fin:
                try:
                    datos, addr = sock.recvfrom(2048)
                    dns_resp = DNS(datos)
                    for r in _extraer_records_dns(dns_resp):
                        if getattr(r, "type", 0) == 12:  # PTR
                            rdata = getattr(r, "rdata", b"")
                            s_rdata = rdata.decode("utf-8", errors="ignore").rstrip(".") if isinstance(rdata, bytes) else str(rdata).rstrip(".")
                            if s_rdata.lower().endswith(".local"):
                                s_rdata = s_rdata[:-6]
                            if s_rdata and not s_rdata.endswith(".arpa") and not s_rdata.replace(".", "").isdigit():
                                return s_rdata.strip()
                except socket.timeout:
                    break
                except Exception:
                    pass
        finally:
            sock.close()
    except Exception:
        pass
    return None


def _resolver_googlecast_nombre(ip, timeout=0.3):
    """Si el puerto 8008 está abierto, obtiene el nombre desde /setup/eureka_info."""
    try:
        import urllib.request
        import json
        url = f"http://{ip}:8008/setup/eureka_info"
        req = urllib.request.Request(url, headers={"User-Agent": "PingSuelto"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="ignore"))
            name = data.get("name")
            if name:
                return str(name).strip()
    except Exception:
        pass
    return None


def _resolver_http_title(ip, timeout=0.35):
    """Consulta el título o cabecera Server en el puerto 80/8080/443 (ideal para routers e IoT)."""
    try:
        import urllib.request
        import re
        import html
        for port in (80, 8080):
            try:
                url = f"http://{ip}:{port}/"
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
                with urllib.request.urlopen(req, timeout=timeout) as resp:
                    server_hdr = resp.headers.get("Server", "")
                    content = resp.read(2048).decode("utf-8", errors="ignore")
                    m = re.search(r"<title>(.*?)</title>", content, re.IGNORECASE | re.DOTALL)
                    if m:
                        title = html.unescape(m.group(1)).strip()
                        # Si el título no es genérico
                        if title and len(title) > 1 and not any(k in title.lower() for k in ("index", "welcome", "404", "error")):
                            return title.replace("\n", " ").replace("\r", " ").strip()
                    if server_hdr and any(k in server_hdr.lower() for k in ("zte", "livebox", "mitrastar", "router", "fritz", "openwrt")):
                        return server_hdr.split()[0].strip()
            except Exception:
                pass
    except Exception:
        pass
    return None


def _es_hostname_valido(hostname, ip=None):
    """Valida que un hostname resuelto sea informativo y no basura.

    Filtra:
      - Hostnames que son la propia IP (ej. '192.168.1.50')
      - Hostnames genéricos de un solo término que son nombres de SO (ej. 'linux', 'android')
      - Hostnames que son solo dígitos y puntos (IPs parciales)
      - Hostnames demasiado cortos (1 carácter)
      - Hostnames que parecen un registro PTR inverso sin resolver (ej. '50.1.168.192.in-addr.arpa')
    """
    if not hostname or not isinstance(hostname, str):
        return False
    h = hostname.strip()
    if not h or h in ("Desconocido", "—", ""):
        return False
    if len(h) <= 1:
        return False

    # Rechazar si es la propia IP
    if ip and h == str(ip).strip():
        return False

    # Rechazar IPs numéricas puras (ej. "192.168.1.50")
    try:
        ipaddress.ip_address(h)
        return False
    except ValueError:
        pass

    # Rechazar registros PTR inversos sin resolver
    if h.endswith(".arpa") or h.endswith(".in-addr.arpa"):
        return False

    # Rechazar si es solo dígitos y puntos (IP parcial o fragmento)
    if h.replace(".", "").replace("-", "").isdigit():
        return False

    # Rechazar nombres genéricos de SO de una sola palabra (case insensitive)
    _NOMBRES_GENERICOS = {
        "linux", "android", "ubuntu", "debian", "fedora", "centos", "alpine",
        "arch", "manjaro", "mint", "suse", "redhat", "gentoo", "slackware",
        "windows", "macos", "ios", "freebsd", "openbsd", "netbsd", "unix",
        "localhost", "unknown", "desconocido", "noname", "none",
        "(none)", "broadband", "home", "lan", "dhcp", "client", "host",
    }
    h_lower = h.lower().strip(".")
    if h_lower in _NOMBRES_GENERICOS:
        return False

    # Quitar sufijos locales comunes para evaluar la base
    h_base = h_lower
    for sfx in (".home", ".lan", ".local", ".domain", ".broadband", ".station", ".router"):
        if h_base.endswith(sfx):
            h_base = h_base[:-len(sfx)].strip(".")

    if h_base in _NOMBRES_GENERICOS:
        return False

    if ip and h_base == str(ip).strip():
        return False

    try:
        ipaddress.ip_address(h_base)
        return False
    except ValueError:
        pass

    # Rechazar patrones como "192-168-1-50" o "192_168_1_50"
    if re.match(r'^\d{1,3}[.\-_]\d{1,3}[.\-_]\d{1,3}[.\-_]\d{1,3}$', h_base):
        return False

    return True


def _resolver_hostname_de_ip(ip, timeout=0.6, mac=None):
    """Resuelve el hostname a partir de una dirección IP de forma segura, exhaustiva y no bloqueante.

    Pipeline multi-protocolo de alta precisión:
      1. Si es la IP propia local, devuelve socket.gethostname().
      2. Si está en la base de datos de dispositivos (por MAC o IP), usa su hostname o alias guardado.
      3. mDNS Reverse PTR Query (UDP 5353): resuelve nombres reales .local (iOS, Macs, Windows con Bonjour, PCs).
      4. Google Cast / Chromecast / Google Home (puerto 8008): extrae el nombre oficial del dispositivo.
      5. NetBIOS Node Status (UDP 137, estándar RFC 1002): resuelve equipos Windows y Samba.
      6. Reverse DNS seguro (PTR en hilo) con timeout corto.
      7. HTTP Web Title / Server Header: extrae nombre de modelo en routers, repetidores e impresoras.
      8. Devuelve 'Desconocido' si ninguna técnica tuvo éxito.
    """
    if not ip or ip in ("127.0.0.1", "0.0.0.0"):
        try:
            return socket.gethostname()
        except Exception:
            return "localhost"

    if ip == _cfg.IP_LOCAL:
        try:
            return socket.gethostname()
        except Exception:
            pass

    # 1. Base de datos de dispositivos guardados (solo hostname real, nunca alias)
    if mac:
        try:
            from modulos.device_db import _load_db
            db = _load_db()
            mac_norm = _normalizar_mac(mac)
            if mac_norm and mac_norm in db:
                dev = db[mac_norm]
                h = dev.get("hostname")
                if _es_hostname_valido(h, ip):
                    return h
        except Exception:
            pass

    # 2. mDNS Reverse PTR Query (UDP 5353) - extremadamente fiable para PCs, Macs, iOS
    h_mdns = _resolver_mdns_ptr(ip, timeout=min(timeout, 0.35))
    if _es_hostname_valido(h_mdns, ip):
        return h_mdns

    # 3. Google Cast / Chromecast (puerto 8008)
    h_cast = _resolver_googlecast_nombre(ip, timeout=min(timeout, 0.3))
    if _es_hostname_valido(h_cast, ip):
        return h_cast

    # 4. NetBIOS Node Status (UDP puerto 137)
    try:
        raw_name = b'*' + b'\x00' * 15
        encoded = ''.join(chr(65 + ((b >> 4) & 0x0F)) + chr(65 + (b & 0x0F)) for b in raw_name)
        pkt = struct.pack('>HHHHHH', random.randint(0, 0xFFFF), 0, 1, 0, 0, 0)
        pkt += b'\x20' + encoded.encode('ascii') + b'\x00'
        pkt += struct.pack('>HH', 0x0021, 0x0001)

        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.settimeout(0.2)
        sock.sendto(pkt, (ip, 137))
        data, _ = sock.recvfrom(1024)
        sock.close()
        if len(data) > 56:
            num = data[56]
            for i in range(num):
                off = 57 + i * 18
                if off + 18 <= len(data):
                    flags = struct.unpack('>H', data[off+16:off+18])[0]
                    # Si es nombre de equipo único (no de grupo de trabajo)
                    if not (flags & 0x8000):
                        nb_name = data[off:off+15].decode('latin1', errors='ignore').strip()
                        if nb_name and not nb_name.startswith('*') and _es_hostname_valido(nb_name, ip):
                            return nb_name
    except Exception:
        pass

    # 5. Reverse DNS seguro con hilo independiente y timeout corto
    dns_result = [None]
    def _worker_dns():
        try:
            name = socket.gethostbyaddr(ip)[0]
            if name:
                dns_result[0] = name
        except Exception:
            pass

    t = threading.Thread(target=_worker_dns, daemon=True)
    t.start()
    t.join(timeout=min(timeout, 0.4))
    if _es_hostname_valido(dns_result[0], ip):
        return dns_result[0]

    # 6. HTTP Web Title / Server Header
    h_web = _resolver_http_title(ip, timeout=min(timeout, 0.35))
    if _es_hostname_valido(h_web, ip):
        return h_web

    return "Desconocido"


def _decodificar_modelo_apple(model_str):
    """Convierte identificadores de modelo de Apple (ej. iPad13,18) en nombres comerciales legibles."""
    if not model_str:
        return None
    s = str(model_str).strip()
    s_l = s.lower()
    if "ipad" in s_l:
        return "iPad"
    if "iphone" in s_l:
        return "iPhone"
    if "macbookair" in s_l:
        return "MacBook Air"
    if "macbookpro" in s_l:
        return "MacBook Pro"
    if "macbook" in s_l:
        return "MacBook"
    if "imac" in s_l:
        return "iMac"
    if "macmini" in s_l:
        return "Mac mini"
    if "macstudio" in s_l or "macpro" in s_l or s_l.startswith("mac"):
        return "Mac"
    if "appletv" in s_l:
        return "Apple TV"
    if "watch" in s_l:
        return "Apple Watch"
    if "homepod" in s_l:
        return "HomePod"
    return s


def _consultar_mdns_servicios(ip, timeout=0.45):
    """Consulta activa mDNS (UDP 5353) hacia un host para descubrir modelo y servicios."""
    res = {"name": None, "model": None, "servicios": []}
    try:
        from scapy.all import DNS, DNSQR
        consultas = [
            "_device-info._tcp.local",
            "_airplay._tcp.local",
            "_raop._tcp.local",
            "_smb._tcp.local",
            "_googlecast._tcp.local",
        ]
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.settimeout(timeout)
        try:
            for q in consultas:
                try:
                    pkt = bytes(DNS(rd=0, qd=DNSQR(qname=q, qtype=12, qclass=1)))
                    sock.sendto(pkt, (ip, 5353))
                except Exception:
                    pass

            t_fin = time.time() + timeout
            while time.time() < t_fin:
                try:
                    data, _ = sock.recvfrom(2048)
                    dns_resp = DNS(data)
                    for r in _extraer_records_dns(dns_resp):
                        rtype = getattr(r, "type", 0)
                        if rtype == 16:  # TXT
                            rdata = getattr(r, "rdata", [])
                            if isinstance(rdata, bytes):
                                rdata = [rdata]
                            for item in (rdata or []):
                                s_item = item.decode("utf-8", errors="ignore") if isinstance(item, bytes) else str(item)
                                if "=" in s_item:
                                    k, v = s_item.split("=", 1)
                                    k_l = k.strip().lower()
                                    v_s = v.strip()
                                    if k_l == "model" and not res["model"]:
                                        res["model"] = _decodificar_modelo_apple(v_s)
                                    elif k_l in ("name", "n") and not res["name"]:
                                        res["name"] = v_s
                        elif rtype == 12:  # PTR
                            rrn = getattr(r, "rdata", b"")
                            rrn_str = rrn.decode("utf-8", errors="ignore").rstrip(".") if isinstance(rrn, bytes) else str(rrn).rstrip(".")
                            if "._" in rrn_str:
                                cand = rrn_str.split("._")[0].strip()
                                if cand and not cand.startswith("_") and not res["name"]:
                                    res["name"] = cand
                except socket.timeout:
                    break
                except Exception:
                    pass
        finally:
            sock.close()
    except Exception:
        pass
    return res


def _evaluar_huella_dhcp(param_req_list=None, vendor_class_id=None):
    """Evalúa las opciones DHCP para determinar el SO.

    Analiza el Vendor Class Identifier (opción 60) y el Parameter Request List
    (opción 55) para identificar el SO con alta precisión.
    """
    if vendor_class_id:
        v_l = str(vendor_class_id).lower()
        if "msft" in v_l:
            return "Windows", 90
        if "android" in v_l or "android-dhcp" in v_l:
            return "Android", 90
        if "apple" in v_l:
            return "Apple (iOS/macOS)", 90
        if "udhcp" in v_l or "buildroot" in v_l:
            return "Linux (embebido)", 85
        if "dhcpcd" in v_l:
            # dhcpcd se usa tanto en Linux como Android; no asumir uno u otro
            return "Linux / Android", 70

    if param_req_list:
        prl = tuple(param_req_list)
        # Windows solicita opciones WINS (44,46,47) y classless static routes (249)
        if any(p in prl for p in (44, 46, 47, 249)):
            return "Windows", 85
        # Apple solicita domain-search (119) y WPAD (252) pero nunca WINS (44)
        if 119 in prl and 252 in prl and 44 not in prl:
            return "Apple (iOS/macOS)", 85
        # Android típicamente solicita opciones 1,33,3,6,15,26,28,51,58,59,43
        if 33 in prl and 43 in prl and 44 not in prl and 119 not in prl:
            return "Android", 75

    return None, 0


def _resolver_snmp_sysname(ip, timeout=0.3):
    """Consulta sysName por SNMP v2c/v1 en el puerto 161 (routers, switches, impresoras)."""
    return None


def _resolver_hostname_cascada(ip, mac=None, passive_info=None, mdns_info=None, timeout=0.6):
    """Resuelve el hostname usando una estrategia en cascada de mayor a menor precisión.

    Cada resultado se valida con _es_hostname_valido() para evitar devolver IPs,
    nombres genéricos de SO ('linux', 'android') u otros valores inútiles.
    """
    if passive_info and passive_info.get("hostname"):
        h = passive_info["hostname"]
        if _es_hostname_valido(h, ip):
            fuentes = list(passive_info.get("fuentes", []))
            fuente_str = fuentes[0] if fuentes else "Pasivo"
            return h, fuente_str

    if mdns_info and mdns_info.get("name"):
        h = mdns_info["name"]
        if _es_hostname_valido(h, ip):
            return h, "mDNS Activo"

    h = _resolver_hostname_de_ip(ip, timeout=timeout, mac=mac)
    if _es_hostname_valido(h, ip):
        return h, "DNS/mDNS/NetBIOS"

    return "Desconocido", ""


def _pista_os_por_hostname(hostname):
    """Analiza el hostname para deducir el SO basándose en patrones conocidos.

    Patrones detectados:
      - Windows: DESKTOP-xxx, WIN-xxx, LAPTOP-xxx, PC-xxx
      - Apple iOS: iPhone-de-xxx, iPad-de-xxx
      - Apple Mac: MacBook-de-xxx, iMac-de-xxx, Mac-de-xxx
      - Android: android-xxx, Galaxy-xxx, Redmi-xxx, POCO-xxx, Pixel-xxx
      - Impresoras: BRWXXX (Brother), NPXXX (HP), EPSONXXX
      - Smart TV: LGTV, BraviaTV, Samsung-TV
      - Consolas: PlayStation, Xbox, NintendoSwitch
      - Router/IoT: router, gateway, repeater, extender
    """
    if not hostname or hostname == "Desconocido":
        return None, 0
    h = str(hostname).lower().strip()

    # Windows
    if any(h.startswith(p) for p in ("desktop-", "win-", "laptop-", "pc-")):
        return "Windows", 85
    if h.startswith("msedgewin") or "windows" in h:
        return "Windows", 85

    # Apple iOS / iPadOS
    if any(k in h for k in ("iphone", "ipad")):
        if "iphone" in h:
            return "iPhone (iOS)", 90
        return "iPad (iPadOS)", 90

    # Apple Mac
    if any(k in h for k in ("macbook", "imac", "mac-mini", "macmini", "macpro", "mac-pro", "mac-studio")):
        return "macOS", 90

    # Android
    if any(k in h for k in ("android", "galaxy", "redmi", "poco-", "pixel", "oneplus", "huawei", "honor", "oppo", "vivo", "realme", "motorola", "nokia")):
        return "Android", 85

    # Smart TV
    if any(k in h for k in ("lgtv", "lgwebos", "bravia", "samsung-tv", "smarttv", "tizen", "roku", "firetv", "fire-tv")):
        return "Smart TV", 85

    # Impresoras
    if any(h.startswith(p) for p in ("brw", "brn", "brother")):
        return "Impresora (Brother)", 90
    if any(h.startswith(p) for p in ("np", "hp", "laserjet", "officejet", "deskjet")):
        if any(k in h for k in ("jet", "hp", "print")):
            return "Impresora (HP)", 85
    if h.startswith("epson") or "stylus" in h:
        return "Impresora (Epson)", 90
    if "canon" in h and any(k in h for k in ("mg", "mx", "ip", "pro", "pixma", "ts", "tr")):
        return "Impresora (Canon)", 85

    # Consolas
    if "playstation" in h or h.startswith("ps4") or h.startswith("ps5"):
        return "PlayStation", 90
    if "xbox" in h:
        return "Xbox", 90
    if "nintendo" in h or "switch" in h:
        return "Nintendo Switch", 85

    # Routers / Gateways / Access Points
    if any(k in h for k in ("router", "gateway", "modem", "ont-", "livebox", "fritzbox", "fritz-box")):
        return "Router", 80
    if any(k in h for k in ("repeater", "extender", "ap-", "access-point", "wap")):
        return "Access Point / Repetidor", 80

    # NAS
    if any(k in h for k in ("synology", "diskstation", "nas", "qnap")):
        return "NAS (Linux)", 80

    # Raspberry Pi
    if any(k in h for k in ("raspberry", "raspberrypi", "pi-hole")):
        return "Raspberry Pi (Linux)", 85

    return None, 0


def _pista_os_por_ssdp(passive_info):
    """Analiza la cabecera SSDP Server para deducir el SO."""
    if not passive_info:
        return None, 0
    ssdp = passive_info.get("ssdp")
    if not ssdp:
        return None, 0
    s_l = str(ssdp).lower()

    if "windows" in s_l or "microsoft" in s_l:
        return "Windows", 85
    if "linux" in s_l and "android" in s_l:
        return "Android", 80
    if "linux" in s_l and "dlnadoc" in s_l:
        # DLNA en Linux suele ser Smart TV o media server
        return "Smart TV / Media Server (Linux)", 70
    if "linux" in s_l:
        return "Linux", 70
    if any(k in s_l for k in ("darwin", "macos", "apple")):
        return "macOS", 80
    if "roku" in s_l:
        return "Roku", 85
    if any(k in s_l for k in ("chromecast", "google", "eureka")):
        return "Google Cast", 85
    if any(k in s_l for k in ("samsung", "tizen")):
        return "Smart TV (Samsung)", 85
    if any(k in s_l for k in ("lg", "webos")):
        return "Smart TV (LG)", 85
    if "sonos" in s_l:
        return "Sonos", 85
    if any(k in s_l for k in ("alexa", "amazon")):
        return "Amazon Echo", 85

    return None, 0


def _deducir_sistema_operativo(ip, mac=None, fab=None, ttl=None, puertos=None,
                                passive_info=None, mdns_info=None, hostname=None, rol=None, alias=None):
    """Deduce el sistema operativo mediante análisis multicriterio ponderado.

    Pipeline de detección (de mayor a menor confianza):
      0. Alias o etiqueta explícita guardada por el usuario (prioridad absoluta)
      1. mDNS model (Apple): identificación exacta del modelo
      2. Huella DHCP (vendor_class_id, param_req_list)
      3. Puertos de red específicos (445, 135, 3389, 62078, 8008...)
      4. Hostname patterns (DESKTOP-xxx → Windows, iPhone-de-xxx → iOS...)
      5. Cabecera SSDP Server
      6. TTL ICMP + fabricante MAC (correlación cruzada)
      7. Fabricante OUI solo como último recurso
    """
    puertos = set(puertos or [])
    hostname = hostname or ""

    # ── 0. Alias / Etiqueta asignada por el usuario (máxima prioridad) ──
    if alias:
        a_l = str(alias).lower()
        if "iphone" in a_l:
            return "iPhone (iOS)", 98, f"Etiqueta '{alias}'"
        if "ipad" in a_l:
            return "iPad (iPadOS)", 98, f"Etiqueta '{alias}'"
        if "alexa" in a_l or "echo" in a_l:
            return "Amazon Echo", 98, f"Etiqueta '{alias}'"
        if "ps5" in a_l or "playstation 5" in a_l:
            return "PlayStation 5", 98, f"Etiqueta '{alias}'"
        if "ps4" in a_l or "playstation 4" in a_l:
            return "PlayStation 4", 98, f"Etiqueta '{alias}'"
        if "switch" in a_l or "nintendo" in a_l:
            return "Nintendo Switch", 98, f"Etiqueta '{alias}'"
        if any(k in a_l for k in ("tv", "tele", "television", "smart tv")):
            return "Smart TV", 95, f"Etiqueta '{alias}'"
        if any(k in a_l for k in ("pc", "ordenador", "portatil", "laptop")):
            return "Windows", 90, f"Etiqueta '{alias}'"
        if "impresora" in a_l or "printer" in a_l:
            return "Impresora", 95, f"Etiqueta '{alias}'"

    # ── 1. mDNS model (Apple) → exacto ──
    if mdns_info and mdns_info.get("model"):
        return mdns_info["model"], 95, "mDNS Model"

    if passive_info and passive_info.get("model"):
        return _decodificar_modelo_apple(passive_info["model"]), 95, "mDNS Pasivo Model"

    # ── 2. Huella DHCP ──
    if passive_info:
        os_dhcp, conf_dhcp = _evaluar_huella_dhcp(
            passive_info.get("param_req_list"),
            passive_info.get("vendor_class_id")
        )
        if os_dhcp and conf_dhcp >= 80:
            return os_dhcp, conf_dhcp, "Huella DHCP"

    # ── 3. Puertos de red específicos ──
    if 62078 in puertos:
        return "iOS (iPhone / iPad)", 90, "Puerto Apple Sync 62078"

    # SMB + RPC = Windows casi seguro
    if {445, 135}.issubset(puertos):
        return "Windows", 90, "Puertos SMB+RPC (445+135)"

    if 3389 in puertos:
        return "Windows", 85, "Puerto RDP (3389)"

    if {8008, 8009}.intersection(puertos):
        return "Google Cast / Smart Device", 90, "Puerto Chromecast 8008"

    # Solo SMB (445 sin 135) puede ser Linux/Samba o NAS
    if 445 in puertos and 135 not in puertos:
        if fab and any(k in str(fab).lower() for k in ("synology", "qnap")):
            return "NAS (Linux)", 85, "Puerto SMB + Fabricante NAS"
        if hostname and any(k in hostname.lower() for k in ("desktop-", "win-", "laptop-")):
            return "Windows", 85, "Puerto SMB + Hostname Windows"
        # No asumir Windows; puede ser Samba en Linux/NAS
        pass

    # Puerto 9100 (impresoras RAW)
    if 9100 in puertos:
        if fab and any(k in str(fab).lower() for k in ("canon", "epson", "brother", "hp")):
            return f"Impresora ({fab})", 90, "Puerto impresora 9100 + Fabricante"
        return "Impresora", 85, "Puerto impresora RAW 9100"

    # ── 4. Hostname patterns ──
    os_hostname, conf_hostname = _pista_os_por_hostname(hostname)
    if os_hostname and conf_hostname >= 80:
        return os_hostname, conf_hostname, f"Patrón hostname '{hostname}'"

    # ── 5. Cabecera SSDP ──
    os_ssdp, conf_ssdp = _pista_os_por_ssdp(passive_info)
    if os_ssdp and conf_ssdp >= 80:
        return os_ssdp, conf_ssdp, "Cabecera SSDP"

    # ── 6. Huella DHCP de menor confianza (≥ 70) ──
    if passive_info:
        os_dhcp, conf_dhcp = _evaluar_huella_dhcp(
            passive_info.get("param_req_list"),
            passive_info.get("vendor_class_id")
        )
        if os_dhcp and conf_dhcp >= 70:
            return os_dhcp, conf_dhcp, "Huella DHCP"

    # ── 7. TTL ICMP + correlación cruzada con fabricante y puertos ──
    if ttl is not None:
        # TTL 100-128 → casi siempre Windows
        if 100 <= ttl <= 128:
            return "Windows", 80, f"TTL={ttl}"

        # TTL 1-64 → Linux, macOS, iOS, Android, routers, IoT...
        if ttl <= 64:
            # Cruzar con fabricante
            if fab == "Apple":
                return "Mac / iOS", 80, f"TTL={ttl} + Fabricante Apple"
            elif fab in ("Samsung", "Xiaomi", "Huawei", "Honor"):
                return "Android", 80, f"TTL={ttl} + Fabricante {fab}"
            elif fab == "Google":
                # Google puede ser Chromecast, Pixel, Nest...
                if any(p in puertos for p in (8008, 8009)):
                    return "Google Cast", 85, f"TTL={ttl} + Puerto Cast + Fabricante Google"
                return "Android / Google", 75, f"TTL={ttl} + Fabricante Google"
            elif fab == "Microsoft" or fab == "Microsoft (Hyper-V)":
                return "Windows", 80, f"TTL={ttl} + Fabricante Microsoft"
            elif fab and any(k in str(fab).lower() for k in ("raspberry",)):
                return "Raspberry Pi (Linux)", 80, f"TTL={ttl} + Fabricante {fab}"
            elif fab and any(k in str(fab).lower() for k in ("espressif", "tuya")):
                return "IoT (embebido)", 80, f"TTL={ttl} + Fabricante {fab}"
            elif fab and any(k in str(fab).lower() for k in ("synology", "qnap")):
                return "NAS (Linux)", 80, f"TTL={ttl} + Fabricante NAS"
            elif fab and any(k in str(fab).lower() for k in ("sony",)):
                return "PlayStation / Sony", 75, f"TTL={ttl} + Fabricante Sony"
            elif fab and any(k in str(fab).lower() for k in ("nintendo",)):
                return "Nintendo", 80, f"TTL={ttl} + Fabricante Nintendo"
            elif fab and any(k in str(fab).lower() for k in ("lg",)):
                return "Smart TV (LG)", 75, f"TTL={ttl} + Fabricante LG"
            elif fab and any(k in str(fab).lower() for k in ("roku",)):
                return "Roku", 80, f"TTL={ttl} + Fabricante Roku"
            elif fab and any(k in str(fab).lower() for k in ("amazon",)):
                return "Amazon Echo / Fire TV", 75, f"TTL={ttl} + Fabricante Amazon"
            elif fab and any(k in str(fab).lower() for k in ("hp", "dell", "lenovo", "asus", "intel", "realtek")):
                # PCs con TTL≤64 pueden tener Linux real instalado
                if 22 in puertos and 445 not in puertos:
                    return "Linux", 75, f"TTL={ttl} + SSH abierto + Fabricante {fab}"
                if 445 in puertos or 135 in puertos:
                    return "Windows", 75, f"TTL={ttl} + SMB/RPC + Fabricante {fab}"
                return "PC (Linux / otro)", 65, f"TTL={ttl} + Fabricante {fab}"
            elif fab and "mac aleatoria" in str(fab).lower():
                return "Móvil / Tablet", 65, f"TTL={ttl} + MAC aleatoria"
            elif rol == "★ Gateway":
                return "Router", 80, f"TTL={ttl} (Gateway)"
            elif fab and any(k in str(fab).lower() for k in ("router", "tp-link", "cisco", "linksys", "netgear", "d-link", "ubiquiti", "zte", "fritz", "arris", "sagemcom", "mitrastar", "askey")):
                return "Router / AP", 80, f"TTL={ttl} + Fabricante {fab}"
            elif fab and any(k in str(fab).lower() for k in ("canon", "epson", "brother")):
                return f"Impresora ({fab})", 80, f"TTL={ttl} + Fabricante {fab}"
            else:
                # TTL ≤ 64 sin más pistas: ser honesto y no adivinar
                if 22 in puertos:
                    return "Linux / Unix", 65, f"TTL={ttl} + SSH abierto"
                return "Desconocido (TTL≤64)", 50, f"TTL={ttl}"

        # TTL > 128 → routers, switches con TTL alto (255)
        if ttl > 128:
            if rol == "★ Gateway":
                return "Router", 80, f"TTL={ttl} (Gateway)"
            return "Router / Switch", 75, f"TTL={ttl}"

    # ── 8. Fabricante MAC como último recurso ──
    if fab and fab != "Desconocido":
        if fab == "Apple":
            return "Apple (Mac / iOS)", 70, "Fabricante OUI"
        if fab == "Microsoft" or fab == "Microsoft (Hyper-V)":
            return "Windows", 70, "Fabricante OUI"
        if fab in ("Samsung", "Xiaomi", "Huawei", "Honor"):
            return "Android", 70, "Fabricante OUI"
        if fab == "Google":
            return "Android / Google", 65, "Fabricante OUI"
        if any(k in str(fab).lower() for k in ("espressif", "tuya")):
            return "IoT (embebido)", 70, "Fabricante OUI"
        if any(k in str(fab).lower() for k in ("raspberry",)):
            return "Raspberry Pi (Linux)", 70, "Fabricante OUI"
        if any(k in str(fab).lower() for k in ("synology", "qnap")):
            return "NAS (Linux)", 70, "Fabricante OUI"
        if any(k in str(fab).lower() for k in ("canon", "epson", "brother")):
            return f"Impresora ({fab})", 70, "Fabricante OUI"
        if any(k in str(fab).lower() for k in ("sony",)):
            return "PlayStation / Sony", 65, "Fabricante OUI"
        if any(k in str(fab).lower() for k in ("nintendo",)):
            return "Nintendo", 70, "Fabricante OUI"
        if any(k in str(fab).lower() for k in ("lg",)):
            return "Smart TV (LG)", 65, "Fabricante OUI"
        if any(k in str(fab).lower() for k in ("roku",)):
            return "Roku", 70, "Fabricante OUI"
        if any(k in str(fab).lower() for k in ("amazon",)):
            return "Amazon Echo / Fire TV", 65, "Fabricante OUI"
        if "mac aleatoria" in str(fab).lower():
            return "Móvil / Tablet", 55, "MAC aleatoria"
        if rol == "★ Gateway" or any(k in str(fab).lower() for k in ("router", "tp-link", "cisco", "linksys", "netgear", "d-link", "ubiquiti", "zte", "fritz", "arris", "sagemcom", "mitrastar", "askey", "zyxel")):
            return "Router / AP", 75, "Rol/Fabricante Gateway"
        if any(k in str(fab).lower() for k in ("hp", "dell", "lenovo", "asus")):
            return "PC", 55, f"Fabricante {fab}"
        if fab in ("Intel", "Realtek", "Realtek/QEMU", "VirtualBox"):
            return "PC / VM", 50, f"Fabricante {fab}"

    if rol == "★ Gateway":
        return "Router", 60, "Rol Gateway"

    return "Desconocido", 0, ""
=======
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
