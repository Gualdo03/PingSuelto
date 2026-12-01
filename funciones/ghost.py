"""
<<<<<<< HEAD
Módulo GHOST - Ocultación, Evasión de Huella y Anti-Forense Avanzado.
Integra suplantación de Hostname, ofuscación de pila TCP/IP, modo sigilo de firewall (ICMP),
supresión de LLMNR/NetBIOS, perfiles coordinados 1-clic con el módulo MAC,
persistencia de respaldo seguro y purga forense profunda.
"""

import os
import random
import socket
import subprocess
import threading
from modulos.system_utils import (
    _is_admin,
    _win_registry_set_hostname,
    _win_registry_get_hostname,
    _win_registry_set_ttl,
    _win_registry_get_ttl,
    _win_registry_delete_ttl,
    _win_registry_set_tcp_evasion,
    _win_registry_get_tcp_evasion,
    _win_firewall_get_icmp_block,
    _win_firewall_set_icmp_block,
    _win_registry_get_llmnr_disabled,
    _win_registry_set_llmnr_disabled,
    _clean_network_traces_deep,
    get_sandbox_diagnostics,
    is_sandbox,
    _load_ghost_backup,
    _save_ghost_backup,
)


class GhostModule:
    """Módulo para ocultación, evasión de red y mantenimiento anti-forense."""

    # Perfiles predefinidos para suplantación coordinada de identidad
    PRESET_PROFILES = {
        "apple": {
            "label": "🍎 Apple MacBook Pro (macOS)",
            "host_prefix": "MacBook-Pro-",
            "ttl": 64,
            "tcp_preset": "linux",
            "oui_vendor": "apple",
            "desc": "Perfil Apple: TTL 64, TCP Window 5840 y OUI Apple",
        },
        "linux": {
            "label": "🐧 Servidor Ubuntu (Linux)",
            "host_prefix": "ubuntu-srv-",
            "ttl": 64,
            "tcp_preset": "linux",
            "oui_vendor": "realtek",
            "desc": "Perfil Linux: TTL 64, TCP Window 5840 y OUI Realtek",
        },
        "printer": {
            "label": "🖨️ Impresora HP LaserJet (IoT)",
            "host_prefix": "HP-LaserJet-",
            "ttl": 64,
            "tcp_preset": "linux",
            "oui_vendor": "hp",
            "desc": "Perfil IoT/Impresora: TTL 64 y OUI HP",
        },
        "cisco": {
            "label": "🌐 Router Cisco IOS (Infraestructura)",
            "host_prefix": "GW-Cisco-Core-",
            "ttl": 255,
            "tcp_preset": "restore",
            "oui_vendor": "cisco",
            "desc": "Perfil Gateway: TTL 255 y OUI Cisco",
        },
        "win11": {
            "label": "🪟 Windows 11 Corporativo",
            "host_prefix": "DESKTOP-",
            "ttl": 128,
            "tcp_preset": "windows",
            "oui_vendor": "intel",
            "desc": "Perfil Windows estándar: TTL 128 y OUI Intel",
        },
    }

    def __init__(self, logger_engine, mac_module=None):
        self.logger = logger_engine
        self.mac_module = mac_module

        # 1. Recuperar o inicializar respaldo persistente en disco
        backup = _load_ghost_backup()
        current_host = _win_registry_get_hostname() or socket.gethostname()
        current_ttl = _win_registry_get_ttl()

        if backup:
            self.original_hostname = backup.get("original_hostname") or current_host
            self.original_ttl = backup.get("original_ttl")
        else:
            self.original_hostname = current_host
            self.original_ttl = current_ttl
            # Si somos admin, guardar respaldo inicial automático en data/ghost_backup.json
            if _is_admin():
                _save_ghost_backup(self.original_hostname, self.original_ttl)

    def set_mac_module(self, mac_module):
        """Asocia el módulo MAC para cambios coordinados."""
        self.mac_module = mac_module

    def get_system_info(self):
        """Retorna la información completa de huella y telemetría de red del sistema."""
        try:
            reg_host = _win_registry_get_hostname()
        except Exception:
            reg_host = None
        current_hostname = reg_host or socket.gethostname()

        try:
            current_ttl = _win_registry_get_ttl()
        except Exception:
            current_ttl = None

        diag = get_sandbox_diagnostics()
        backup = _load_ghost_backup()

        return {
            "hostname": current_hostname,
            "original_hostname": self.original_hostname or current_hostname,
            "ttl": current_ttl if current_ttl is not None else 128,
            "is_ttl_custom": current_ttl is not None,
            "tcp_evasion": _win_registry_get_tcp_evasion(),
            "is_sandbox": diag.get("is_sandbox", False),
            "sandbox_indicators": diag.get("indicators", []),
            "is_admin": _is_admin(),
            "icmp_blocked": _win_firewall_get_icmp_block(),
            "llmnr_disabled": _win_registry_get_llmnr_disabled(),
            "has_persistent_backup": backup is not None,
            "backup_date": backup.get("saved_at", "—") if backup else None,
        }

    # ── Hostname Spoofing ────────────────────────────────────────────────────

    def spoof_hostname(self, nuevo_nombre, write_callback):
        """Cambia el hostname del sistema y fuerza la actualización dinámica en red."""
        if not nuevo_nombre:
            return "Introduce un nuevo nombre de host."

=======
Módulo GHOST - Ocultación y evasión avanzada
"""

import threading
import subprocess
from modulos.system_utils import (
    _is_admin, _win_registry_set_hostname, _win_registry_set_ttl, 
    _clean_network_traces, _win_registry_get_hostname, 
    _win_registry_get_ttl, _win_registry_delete_ttl
)

class GhostModule:
    """Módulo para ocultación y evasión de red."""
    
    def __init__(self, logger_engine):
        self.logger = logger_engine
        self.original_hostname = _win_registry_get_hostname()
        self.original_ttl = _win_registry_get_ttl()
    
    def spoof_hostname(self, nuevo_nombre, write_callback):
        """Cambia el hostname del sistema."""
        if not nuevo_nombre:
            return "Introduce un nuevo nombre de host."
        
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
        if not _is_admin():
            write_callback("✗ ERROR: Se requieren privilegios de ADMINISTRADOR.\n")
            self.logger.log("[GHOST] Error: Sin privilegios admin", "err")
            return "Se requieren privilegios de administrador"
<<<<<<< HEAD

        write_callback(f"» Intentando cambiar hostname a '{nuevo_nombre}'...\n")
        try:
            _win_registry_set_hostname(nuevo_nombre)
            write_callback("✔ Hostname modificado en el registro del sistema.\n")

            # Forzar actualización dinámica en red sin obligar a apagar el equipo
            write_callback("  [+] Notificando al servidor DNS/DHCP local (ipconfig /registerdns)...\n")
            flags = 0x08000000 if os.name == 'nt' else 0
            subprocess.run(["ipconfig", "/registerdns"], check=False,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=flags)
            subprocess.run(["nbtstat", "-RR"], check=False,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=flags)

            write_callback("✔ Identidad propagada en red. Se recomienda reinicio para aplicaciones legacy.\n")
=======
        
        write_callback(f"» Intentando cambiar hostname a '{nuevo_nombre}'...\n")
        try:
            _win_registry_set_hostname(nuevo_nombre)
            write_callback("✔ Hostname modificado en el registro. Requiere reinicio para tener efecto total.\n")
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
            self.logger.log(f"[GHOST] Hostname → {nuevo_nombre}", "ok")
            return "Hostname cambiado correctamente"
        except Exception as e:
            write_callback(f"✗ Error Registro: {e}\n")
            self.logger.log(f"[GHOST] Error Registro: {e}", "err")
            return f"Error: {e}"
<<<<<<< HEAD

    # ── Evasión de Pila TCP/IP ───────────────────────────────────────────────

    def emulate_ttl(self, write_callback, ttl=64, adjust_tcp_stack=True):
        """
        Emula TTL de red y ajusta parámetros de ventana TCP (RFC 1323) para aproximar
        la firma analizada por herramientas de fingerprinting de SO (Nmap, p0f).
        """
        if not _is_admin():
            write_callback("✗ ERROR: Se requieren privilegios de ADMINISTRADOR.\n")
            return "Se requieren privilegios de administrador"

        perfil = (
            "Linux / Android / macOS" if ttl == 64
            else ("Windows Estándar" if ttl == 128
                  else ("Router / Cisco" if ttl == 255
                        else f"Personalizado ({ttl})"))
        )

        write_callback(f"» Configurando DefaultTTL a {ttl} ({perfil})...\n")
        try:
            _win_registry_set_ttl(ttl)
            write_callback(f"✔ DefaultTTL a {ttl} aplicado en el registro.\n")

            if adjust_tcp_stack:
                if ttl == 64:
                    _win_registry_set_tcp_evasion("linux")
                    write_callback("✔ Pila TCP ajustada: TcpWindowSize=5840, Tcp1323Opts=1 (Firma Linux/macOS).\n")
                elif ttl == 128:
                    _win_registry_set_tcp_evasion("windows")
                    write_callback("✔ Pila TCP ajustada: TcpWindowSize=65535, Tcp1323Opts=3 (Firma Windows).\n")
                else:
                    _win_registry_set_tcp_evasion("restore")

            self.logger.log(f"[GHOST] TTL → {ttl} ({perfil})", "ok")
            return f"TTL cambiado a {ttl}"
        except Exception as e:
            write_callback(f"✗ Error Registro: {e}\n")
            return f"Error: {e}"

    # ── Modo Sigilo de Red (Firewall ICMP & LLMNR) ───────────────────────────

    def toggle_icmp_stealth(self, enable_block, write_callback):
        """Bloquea o desbloquea las respuestas ICMP Echo (Ping) ante escaneos de presencia."""
        if not _is_admin():
            write_callback("✗ ERROR: Se requieren privilegios de ADMINISTRADOR para modificar el Firewall.\n")
            return False

        accion = "Activando BLOQUEO ICMP (Invisible a Ping/Nmap)..." if enable_block else "Restaurando respuestas ICMP estándar..."
        write_callback(f"» {accion}\n")
        try:
            success = _win_firewall_set_icmp_block(enable_block)
            if success:
                estado = "ACTIVO (Ping bloquedo)" if enable_block else "DESACTIVADO (Ping normal)"
                write_callback(f"✔ Modo Sigilo ICMP: {estado}.\n")
                self.logger.log(f"[GHOST] Firewall ICMP → {estado}", "ok")
                return True
            else:
                write_callback("✗ Error al aplicar reglas en el Firewall de Windows.\n")
                return False
        except Exception as e:
            write_callback(f"✗ Error Firewall: {e}\n")
            self.logger.log(f"[GHOST] Error Firewall: {e}", "err")
            return False

    def toggle_llmnr_stealth(self, disable_llmnr, write_callback):
        """Habilita o deshabilita la resolución multicast LLMNR (evasión de Responder)."""
        if not _is_admin():
            write_callback("✗ ERROR: Se requieren privilegios de ADMINISTRADOR.\n")
            return False

        accion = "Deshabilitando difusión LLMNR (Silencio de red)..." if disable_llmnr else "Habilitando LLMNR estándar..."
        write_callback(f"» {accion}\n")
        try:
            _win_registry_set_llmnr_disabled(disable_llmnr)
            estado = "SILENCIADO (LLMNR deshabilitado)" if disable_llmnr else "ESTÁNDAR (LLMNR activo)"
            write_callback(f"✔ Directiva LLMNR: {estado}.\n")
            self.logger.log(f"[GHOST] LLMNR → {estado}", "ok")
            return True
        except Exception as e:
            write_callback(f"✗ Error LLMNR: {e}\n")
            self.logger.log(f"[GHOST] Error LLMNR: {e}", "err")
            return False

    # ── Purga Anti-Forense Profunda ──────────────────────────────────────────

    def clean_traces(self, write_callback, deep=True):
        """Limpia rastros de red globales en segundo plano."""
        write_callback("» Iniciando purga anti-forense de red...\n")
        self.logger.log("[GHOST] Purga anti-forense solicitada", "warn")
        threading.Thread(target=self._clean_traces_thread, args=(write_callback, deep), daemon=True).start()
        return "Iniciando purga..."

    def _clean_traces_thread(self, write_callback, deep=True):
        """Hilo de ejecución para la purga profunda."""
        try:
            write_callback("  [+] Vaciando caché de resolución DNS (ipconfig /flushdns)...\n")
            write_callback("  [+] Vaciando caché DnsClient (PowerShell)...\n")

            if _is_admin():
                write_callback("  [+] Purgando tabla ARP y caché de vecinos (netsh delete arpcache)...\n")
                write_callback("  [+] Liberando y recargando nombres NetBIOS (nbtstat -R, -RR)...\n")
                if deep:
                    write_callback("  [+] Cerrando sesiones SMB y recursos de red abiertos (net use * /delete)...\n")
                    write_callback("  [+] Re-registrando interfaces en el servicio de nombres (ipconfig /registerdns)...\n")
            else:
                write_callback("  [!] Operaciones ARP, NetBIOS y SMB omitidas (requieren privilegios de Administrador).\n")

            _clean_network_traces_deep(deep=deep)
            write_callback("✔ Purga anti-forense completada exitosamente.\n")
            self.logger.log("[GHOST] Purga anti-forense finalizada", "ok")
        except Exception as e:
            write_callback(f"✗ Error durante la purga: {e}\n")
            self.logger.log(f"[GHOST] Error en purga: {e}", "err")

    # ── Modo Fantasma 1-Clic (Perfiles Coordinados) ──────────────────────────

    def apply_full_profile(self, profile_key, interface_name, write_callback):
        """
        Aplica un perfil unificado y coherente de identidad:
        Hostname + TTL + Pila TCP + MAC OUI coordinada (si se selecciona interfaz).
        """
        if not _is_admin():
            write_callback("✗ ERROR: Se requieren privilegios de ADMINISTRADOR para aplicar un perfil completo.\n")
            return False

        profile = self.PRESET_PROFILES.get(profile_key)
        if not profile:
            write_callback(f"✗ Perfil '{profile_key}' no reconocido.\n")
            return False

        write_callback(f"\n🎭 ════ APLICANDO MODO FANTASMA: {profile['label']} ════\n")
        write_callback(f"ℹ️ {profile['desc']}\n")

        # 1. Generar nuevo Hostname
        prefix = profile["host_prefix"]
        rand_suf = f"{random.randint(100, 999)}" if "HP" in prefix else f"{random.randint(10, 99)}"
        if "DESKTOP" in prefix:
            rand_suf = f"{random.randint(10000, 99999):X}"
        nuevo_hostname = f"{prefix}{rand_suf}"

        self.spoof_hostname(nuevo_hostname, write_callback)

        # 2. Aplicar TTL y evasión TCP
        self.emulate_ttl(write_callback, ttl=profile["ttl"], adjust_tcp_stack=True)

        # 3. Aplicar MAC Spoofing si se indicó interfaz y el módulo MAC está disponible
        if interface_name and self.mac_module:
            try:
                oui_vendor = profile.get("oui_vendor")
                nueva_mac = self.mac_module.generate_random_mac(vendor=oui_vendor)
                write_callback(f"» Coordinando MAC Spoofing para interfaz '{interface_name}' (OUI: {oui_vendor})...\n")
                exito_mac = self.mac_module.apply_mac_change(interface_name, nueva_mac, write_callback)
                if exito_mac:
                    write_callback(f"✔ MAC cambiada exitosamente a: {self.mac_module.format_mac_colons(nueva_mac)}\n")
            except Exception as e:
                write_callback(f"⚠️ Aviso MAC: {e}\n")

        # 4. Limpieza automática de rastros
        self.clean_traces(write_callback, deep=True)
        write_callback(f"✔ MODO FANTASMA '{profile['label']}' ACTIVO Y COHERENTE.\n\n")
        self.logger.log(f"[GHOST] Perfil aplicado: {profile['label']}", "ok")
        return True

    # ── Restauración de Fábrica ──────────────────────────────────────────────

    def restore_ghost(self, write_callback, interface_name=None):
        """Restaura todos los parámetros originales (de fábrica o desde el respaldo en disco)."""
        if not _is_admin():
            write_callback("✗ ERROR: Se requieren privilegios de ADMINISTRADOR para restaurar.\n")
            return

        write_callback("\n🔄 ════ RESTAURANDO PARÁMETROS ORIGINALES DEL SISTEMA ════\n")

        # Leer respaldo persistente de disco si está disponible
        backup = _load_ghost_backup()
        target_hostname = (backup.get("original_hostname") if backup else None) or self.original_hostname
        target_ttl = (backup.get("original_ttl") if backup else None) or self.original_ttl

        try:
            # 1. Restaurar Hostname
            if target_hostname:
                _win_registry_set_hostname(target_hostname)
                write_callback(f"✔ Hostname restaurado al original: '{target_hostname}'.\n")

            # 2. Restaurar TTL
            if target_ttl is not None:
                _win_registry_set_ttl(target_ttl)
                write_callback(f"✔ TTL restaurado a {target_ttl}.\n")
            else:
                _win_registry_delete_ttl()
                write_callback("✔ Clave DefaultTTL eliminada (restaurado comportamiento por defecto de Windows).\n")

            # 3. Restaurar opciones TCP
            _win_registry_set_tcp_evasion("restore")
            write_callback("✔ Opciones de pila TCP restauradas a valores predeterminados.\n")

            # 4. Desactivar bloqueo ICMP (Firewall)
            _win_firewall_set_icmp_block(False)
            write_callback("✔ Reglas de Firewall ICMP restauradas (Respuestas Ping normales).\n")

            # 5. Restaurar directiva LLMNR
            _win_registry_set_llmnr_disabled(False)
            write_callback("✔ Directiva LLMNR restaurada.\n")

            # 6. Restaurar MAC si se indicó interfaz
            if interface_name and self.mac_module:
                write_callback(f"» Restaurando MAC original de interfaz '{interface_name}'...\n")
                self.mac_module.restore_mac(interface_name, write_callback)

            # 7. Purga de rastros de cierre
            _clean_network_traces_deep(deep=True)
            write_callback("✔ Purga de rastros completada.\n")

            self.logger.log("[GHOST] Parámetros originales restaurados exitosamente", "ok")
            write_callback("📢 Se recomienda reiniciar el equipo para completar la propagación total.\n\n")
=======
    
    def emulate_ttl(self, write_callback):
        """Emula TTL de Linux (64)."""
        if not _is_admin():
            write_callback("✗ ERROR: Se requieren privilegios de ADMINISTRADOR.\n")
            return "Se requieren privilegios de administrador"
        
        write_callback("» Cambiando DefaultTTL a 64 (Emulación Linux)....\n")
        try:
            _win_registry_set_ttl(64)
            write_callback("✔ TTL a 64 aplicado. Los escáneres te verán como Linux.\n")
            self.logger.log("[GHOST] TTL → 64", "ok")
            return "TTL cambiado a 64"
        except Exception as e:
            write_callback(f"✗ Error Registro: {e}\n")
            return f"Error: {e}"
    
    def clean_traces(self, write_callback):
        """Limpia rastros de red."""
        write_callback("» Limpiando rastros de red globales...\n")
        self.logger.log("[GHOST] Limpieza de rastros", "warn")
        threading.Thread(target=self._clean_traces_thread, args=(write_callback,), daemon=True).start()
        return "Iniciando limpieza de rastros..."
    
    def _clean_traces_thread(self, write_callback):
        """Hilo para limpieza de rastros."""
        try:
            write_callback("  [+] Flush DNS...\n")
            admin_clean = _clean_network_traces()
            
            if admin_clean:
                write_callback("  [+] Borrando tabla ARP...\n")
                write_callback("  [+] Reiniciando NetBIOS...\n")
            else:
                write_callback("  [!] ARP/NetBIOS requieren ser Administrador. Se omite.\n")
                
            write_callback("✔ Limpieza completada.\n")
            self.logger.log("[GHOST] Limpieza fina", "ok")
        except Exception as e:
            write_callback(f"✗ Error limpiando: {e}\n")

    def restore_ghost(self, write_callback):
        """Restaura el Hostname y TTL originales."""
        if not _is_admin():
            write_callback("✗ ERROR: Se requieren privilegios de ADMINISTRADOR.\n")
            return
            
        write_callback("» Restaurando valores originales de fábrica...\n")
        try:
            if self.original_hostname:
                _win_registry_set_hostname(self.original_hostname)
                write_callback(f"✔ Hostname restaurado a '{self.original_hostname}'.\n")
            
            if self.original_ttl is not None:
                _win_registry_set_ttl(self.original_ttl)
                write_callback(f"✔ TTL restaurado a {self.original_ttl}.\n")
            else:
                _win_registry_delete_ttl()
                write_callback("✔ TTL restaurado al valor por defecto (clave eliminada).\n")
                
            self.logger.log("[GHOST] Parámetros originales restaurados", "ok")
            write_callback("📢 Requiere reinicio para tener efecto total.\n")
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
        except Exception as e:
            write_callback(f"✗ Error Restaurando: {e}\n")
            self.logger.log(f"[GHOST] Error Restaurando: {e}", "err")
