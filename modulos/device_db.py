"""
Base de datos de dispositivos de red.

Almacena información de dispositivos descubiertos en escaneos:
  • MAC (clave primaria) — identifica al dispositivo de forma única
  • Última IP vista, SO, hostname, fabricante, rol
  • Alias y notas personalizadas del usuario
  • Timestamps de primera vez visto y última vez visto

Permite que al re-escanear la red, los dispositivos conocidos
muestren su alias/nombre personalizado automáticamente.
"""

import os
import json
import time
<<<<<<< HEAD
import shutil
import tempfile
import threading

from modulos.discovery import _es_hostname_valido, _normalizar_mac

# Ruta del archivo de base de datos (JSON para simplicidad y portabilidad)
_DB_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
_DB_FILE = os.path.join(_DB_DIR, "devices.json")
_DB_BACKUP = os.path.join(_DB_DIR, "devices.json.bak")
_lock = threading.Lock()


class _DBReadError(Exception):
    """Error interno cuando el archivo JSON existe pero no pudo leerse/parsearse."""


def _norm_mac_key(mac):
    """Normaliza una clave MAC para indexación uniforme en BD."""
    raw = (mac or "").strip().lower()
    if not raw:
        return ""
    return _normalizar_mac(raw) or raw


def _load_db_strict():
    """Carga la base de datos desde disco; intenta respaldo .bak si el principal está corrupto."""
    if not os.path.exists(_DB_FILE):
        return {}
    try:
        with open(_DB_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, dict):
                return data
            raise ValueError("Formato raíz inválido")
    except Exception as e:
        if os.path.exists(_DB_BACKUP):
            try:
                with open(_DB_BACKUP, "r", encoding="utf-8") as fb:
                    data = json.load(fb)
                    if isinstance(data, dict):
                        return data
            except Exception:
                pass
        raise _DBReadError(f"Error leyendo BD de dispositivos: {e}") from e


def _load_db():
    """Carga la base de datos desde disco. Devuelve dict {mac: {...}} para lecturas seguras."""
    try:
        return _load_db_strict()
    except Exception:
        return {}


def _save_db(db):
    """Guarda la base de datos en disco de forma atómica con respaldo .bak previo."""
    os.makedirs(_DB_DIR, exist_ok=True)
    if os.path.exists(_DB_FILE):
        try:
            shutil.copy2(_DB_FILE, _DB_BACKUP)
        except Exception:
            pass
    fd, tmp_path = tempfile.mkstemp(prefix=".devices_", suffix=".tmp", dir=_DB_DIR)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(db, f, ensure_ascii=False, indent=2)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, _DB_FILE)
    except Exception:
        try:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
        except Exception:
            pass


def _upsert_device_in_db(db, mac, ip=None, os_name=None, hostname=None,
                         fabricante=None, rol=None, alias=None, notas=None,
                         os_conf=None, os_source=None, hostname_source=None):
    """Inserta o actualiza un dispositivo sobre el diccionario en memoria `db`."""
    mac_key = _norm_mac_key(mac)
    if not mac_key:
        return

    now = time.strftime("%Y-%m-%d %H:%M:%S")

    if mac_key in db:
        dev = db[mac_key]
        if ip is not None:
            dev["ip"] = ip
        # No sobrescribir SO conocido con 'Desconocido'
        if os_name is not None and str(os_name).strip() != "":
            if not (os_name in ("Desconocido", "Móvil / Tablet") and dev.get("os") and dev["os"] not in ("Desconocido", "Móvil / Tablet")):
                dev["os"] = os_name
                if os_conf is not None:
                    dev["os_conf"] = os_conf
                if os_source is not None:
                    dev["os_source"] = os_source

        # Solo guardar si es un hostname informativo y válido
        if hostname is not None and str(hostname).strip() != "":
            if _es_hostname_valido(hostname, ip):
                is_manual = hostname_source in ("Manual", "Manual (Usuario)")
                # Si el hostname propuesto es igual al alias, no pisar el hostname real existente
                if dev.get("hostname") and dev["hostname"] not in ("Desconocido", "", None) and hostname == dev.get("alias") and not is_manual:
                    pass
                else:
                    dev["hostname"] = hostname
                    if hostname_source is not None:
                        dev["hostname_source"] = hostname_source
            elif not dev.get("hostname") or not _es_hostname_valido(dev.get("hostname"), ip):
                dev["hostname"] = ""

        # Preservar fabricante específico si el nuevo es Desconocido
        if fabricante is not None and str(fabricante).strip() != "":
            if not (fabricante == "Desconocido" and dev.get("fabricante") and dev["fabricante"] != "Desconocido"):
                dev["fabricante"] = fabricante

        if rol is not None:
            dev["rol"] = rol
        if alias is not None:
            dev["alias"] = alias
        if notas is not None:
            dev["notas"] = notas
        dev["last_seen"] = now
    else:
        valid_host = hostname if (hostname and _es_hostname_valido(hostname, ip)) else ""
        db[mac_key] = {
            "mac": mac_key,
            "ip": ip or "",
            "os": os_name or "",
            "os_conf": os_conf or 0,
            "os_source": os_source or "",
            "hostname": valid_host,
            "hostname_source": (hostname_source or "") if valid_host else "",
            "fabricante": fabricante or "",
            "rol": rol or "",
            "alias": alias or "",
            "notas": notas or "",
            "first_seen": now,
            "last_seen": now,
        }


def guardar_dispositivo(mac, ip=None, os_name=None, hostname=None,
                        fabricante=None, rol=None, alias=None, notas=None,
                        os_conf=None, os_source=None, hostname_source=None):
    """Guarda o actualiza un dispositivo en la base de datos (JSON persistente).

    Preservación inteligente: Nunca sobrescribe un SO ni un Hostname ya confirmados
    con 'Desconocido'. Evita sobrescribir la BD si el archivo actual está corrupto.
    """
    if not _norm_mac_key(mac):
        return

    with _lock:
        try:
            db = _load_db_strict()
        except _DBReadError:
            return
        _upsert_device_in_db(
            db, mac=mac, ip=ip, os_name=os_name, hostname=hostname,
            fabricante=fabricante, rol=rol, alias=alias, notas=notas,
            os_conf=os_conf, os_source=os_source, hostname_source=hostname_source,
        )
=======
import threading

# Ruta del archivo de base de datos (JSON para simplicidad y portabilidad)
_DB_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
_DB_FILE = os.path.join(_DB_DIR, "devices.json")
_lock = threading.Lock()


def _load_db():
    """Carga la base de datos desde disco. Devuelve dict {mac: {...}}."""
    try:
        if os.path.exists(_DB_FILE):
            with open(_DB_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception:
        pass
    return {}


def _save_db(db):
    """Guarda la base de datos en disco."""
    try:
        os.makedirs(_DB_DIR, exist_ok=True)
        with open(_DB_FILE, "w", encoding="utf-8") as f:
            json.dump(db, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def guardar_dispositivo(mac, ip=None, os_name=None, hostname=None,
                        fabricante=None, rol=None, alias=None, notas=None):
    """Guarda o actualiza un dispositivo en la base de datos.

    Si el dispositivo ya existe (misma MAC), actualiza los campos
    proporcionados y el timestamp de última vez visto.
    Si es nuevo, crea la entrada completa.

    Args:
        mac: MAC del dispositivo (clave primaria).
        ip: Última IP conocida.
        os_name: Sistema operativo detectado.
        hostname: Nombre de host resuelto.
        fabricante: Fabricante del adaptador de red (OUI).
        rol: Rol en la red (Gateway, Dispositivo, etc.).
        alias: Nombre personalizado del usuario.
        notas: Notas libres del usuario.
    """
    mac = (mac or "").strip().lower()
    if not mac:
        return

    with _lock:
        db = _load_db()
        now = time.strftime("%Y-%m-%d %H:%M:%S")

        if mac in db:
            # Actualizar dispositivo existente
            dev = db[mac]
            if ip is not None:
                dev["ip"] = ip
            if os_name is not None:
                dev["os"] = os_name
            if hostname is not None:
                dev["hostname"] = hostname
            if fabricante is not None:
                dev["fabricante"] = fabricante
            if rol is not None:
                dev["rol"] = rol
            if alias is not None:
                dev["alias"] = alias
            if notas is not None:
                dev["notas"] = notas
            dev["last_seen"] = now
        else:
            # Nuevo dispositivo
            db[mac] = {
                "mac": mac,
                "ip": ip or "",
                "os": os_name or "",
                "hostname": hostname or "",
                "fabricante": fabricante or "",
                "rol": rol or "",
                "alias": alias or "",
                "notas": notas or "",
                "first_seen": now,
                "last_seen": now,
            }

>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
        _save_db(db)


def guardar_escaneo(results):
<<<<<<< HEAD
    """Guarda todos los dispositivos de un escaneo en una única escritura atómica."""
    if not results:
        return
    with _lock:
        try:
            db = _load_db_strict()
        except _DBReadError:
            return
        for item in results:
            _upsert_device_in_db(
                db,
                mac=item.get("mac", ""),
                ip=item.get("ip"),
                os_name=item.get("os"),
                hostname=item.get("hostname"),
                fabricante=item.get("fabricante"),
                rol=item.get("rol"),
                alias=item.get("alias"),
                notas=item.get("notas"),
                os_conf=item.get("os_conf"),
                os_source=item.get("os_source"),
                hostname_source=item.get("hostname_source"),
            )
        _save_db(db)


def obtener_dispositivo(mac):
    """Obtiene la información de un dispositivo por su MAC."""
    mac_key = _norm_mac_key(mac)
    if not mac_key:
=======
    """Guarda todos los dispositivos de un escaneo.

    Args:
        results: Lista de dicts con {ip, mac, os, hostname, rol, fabricante}.
    """
    for item in results:
        guardar_dispositivo(
            mac=item.get("mac", ""),
            ip=item.get("ip"),
            os_name=item.get("os"),
            hostname=item.get("hostname"),
            fabricante=item.get("fabricante"),
            rol=item.get("rol"),
        )


def obtener_dispositivo(mac):
    """Obtiene la información de un dispositivo por su MAC.

    Returns:
        Dict con toda la info del dispositivo, o None si no existe.
    """
    mac = (mac or "").strip().lower()
    if not mac:
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
        return None

    with _lock:
        db = _load_db()
<<<<<<< HEAD
        return db.get(mac_key)


def obtener_o_restaurar_historial(mac):
    """Alias de compatibilidad para obtener el historial persistente de un dispositivo por su MAC."""
    return obtener_dispositivo(mac)


def obtener_dispositivo_por_ip(ip):
    """Obtiene el dispositivo visto más recientemente con la IP dada."""
    ip = (ip or "").strip()
    if not ip:
        return None

    with _lock:
        db = _load_db()
        matches = [dev for dev in db.values() if dev.get("ip") == ip]
    if not matches:
        return None
    matches.sort(key=lambda d: d.get("last_seen", ""), reverse=True)
    return matches[0]
=======
        return db.get(mac)
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe


def obtener_alias(mac):
    """Obtiene el alias de un dispositivo (o cadena vacía si no tiene).

    Returns:
        String con el alias, o "" si no tiene o no existe.
    """
    dev = obtener_dispositivo(mac)
    if dev:
        return dev.get("alias", "")
    return ""


def obtener_notas(mac):
    """Obtiene las notas de un dispositivo (o cadena vacía si no tiene)."""
    dev = obtener_dispositivo(mac)
    if dev:
        return dev.get("notas", "")
    return ""


def establecer_alias(mac, alias):
    """Establece o actualiza el alias de un dispositivo."""
    guardar_dispositivo(mac, alias=alias)


def establecer_notas(mac, notas):
    """Establece o actualiza las notas de un dispositivo."""
    guardar_dispositivo(mac, notas=notas)


<<<<<<< HEAD
def establecer_hostname(mac, hostname, source="Manual"):
    """Establece o actualiza el hostname de un dispositivo."""
    guardar_dispositivo(mac, hostname=hostname, hostname_source=source)


=======
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
def obtener_todos():
    """Devuelve todos los dispositivos de la base de datos.

    Returns:
        Dict {mac: {info...}}.
    """
    with _lock:
        return _load_db()


def enriquecer_resultados(results):
    """Enriquece resultados de escaneo con datos de la base de datos.

    Para cada dispositivo en results, busca en la BD por MAC y añade:
      - alias (si existe)
      - notas (si existen)
      - known (True si estaba en la BD)
<<<<<<< HEAD
      - hostname y OS previos si no se detectaron en este escaneo
=======
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe

    Args:
        results: Lista de dicts del escaneo.

    Returns:
        La misma lista con campos adicionales.
    """
    with _lock:
        db = _load_db()

    for item in results:
<<<<<<< HEAD
        mac = _norm_mac_key(item.get("mac", ""))
=======
        mac = (item.get("mac", "") or "").strip().lower()
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
        if mac and mac in db:
            dev = db[mac]
            item["alias"] = dev.get("alias", "")
            item["notas"] = dev.get("notas", "")
            item["known"] = True
<<<<<<< HEAD
            if not item.get("hostname") or item.get("hostname") in ("Desconocido", "—", ""):
                h_cand = dev.get("hostname", "")
                if _es_hostname_valido(h_cand, item.get("ip")):
                    item["hostname"] = h_cand
                else:
                    item["hostname"] = "—"
            elif not _es_hostname_valido(item.get("hostname"), item.get("ip")):
                item["hostname"] = "—"
            if not item.get("os") or item.get("os") in ("Desconocido", "Móvil / Tablet"):
                if dev.get("os") and dev.get("os") not in ("Desconocido", "Móvil / Tablet"):
                    item["os"] = dev.get("os")
=======
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
        else:
            item.setdefault("alias", "")
            item.setdefault("notas", "")
            item["known"] = False

    return results


def eliminar_dispositivo(mac):
    """Elimina un dispositivo de la base de datos."""
<<<<<<< HEAD
    mac_key = _norm_mac_key(mac)
    if not mac_key:
        return

    with _lock:
        try:
            db = _load_db_strict()
        except _DBReadError:
            return
        if mac_key in db:
            del db[mac_key]
=======
    mac = (mac or "").strip().lower()
    if not mac:
        return

    with _lock:
        db = _load_db()
        if mac in db:
            del db[mac]
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
            _save_db(db)
