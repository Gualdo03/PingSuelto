"""
<<<<<<< HEAD
Utilidades del sistema - elevación de privilegios, registro de Windows y análisis de entorno
=======
Utilidades del sistema - elevación de privilegios y registro de Windows
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
"""

import os
import sys
import ctypes
import subprocess
import threading
import time
import socket
<<<<<<< HEAD
import json
=======
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe

__all__ = [
    '_is_admin', '_auto_elevate', '_restart_admin', '_win_registry_set_hostname',
    '_win_registry_set_ttl', '_win_set_ip_forwarding', '_clean_network_traces', 'is_sandbox',
<<<<<<< HEAD
    '_win_registry_get_hostname', '_win_registry_get_ttl', '_win_registry_delete_ttl',
    '_load_ghost_backup', '_save_ghost_backup', '_win_firewall_get_icmp_block',
    '_win_firewall_set_icmp_block', '_win_registry_get_llmnr_disabled',
    '_win_registry_set_llmnr_disabled', '_win_registry_set_tcp_evasion',
    '_win_registry_get_tcp_evasion', '_clean_network_traces_deep', 'get_sandbox_diagnostics'
]

# Ruta persistente de respaldo de Ghost
_DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
_GHOST_BACKUP_PATH = os.path.join(_DATA_DIR, "ghost_backup.json")


=======
    '_win_registry_get_hostname', '_win_registry_get_ttl', '_win_registry_delete_ttl'
]

>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
def _is_admin():
    """Verifica si el script se ejecuta con privilegios de administrador."""
    try:
        if os.name == 'nt':
<<<<<<< HEAD
=======
            import ctypes
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
            return ctypes.windll.shell32.IsUserAnAdmin() != 0
        return os.getuid() == 0
    except Exception:
        return False

<<<<<<< HEAD

def _get_elevation_target():
    """Devuelve (ejecutable, nShowCmd) prefiriendo pythonw.exe en modo GUI para evitar consolas visibles."""
    if "--debug" in sys.argv or "--console" in sys.argv:
        return sys.executable, 1
    exe_dir = os.path.dirname(sys.executable)
    exe_name = os.path.basename(sys.executable).lower()
    if exe_name.startswith("python") and not exe_name.startswith("pythonw"):
        pythonw = os.path.join(exe_dir, "pythonw.exe")
        if os.path.exists(pythonw):
            return pythonw, 1
        return sys.executable, 0
    return sys.executable, 1


=======
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
def _auto_elevate():
    """Si no somos admin en Windows, intentamos re-lanzar con runas."""
    try:
        if os.name == 'nt' and not ctypes.windll.shell32.IsUserAnAdmin():
            script = os.path.abspath(sys.argv[0])
<<<<<<< HEAD
            cwd = os.path.dirname(script) or os.getcwd()
            params = ' '.join(['-B', f'"{script}"'] + [f'"{a}"' for a in sys.argv[1:]])
            target_exe, show_cmd = _get_elevation_target()
            ret = ctypes.windll.shell32.ShellExecuteW(None, "runas", target_exe, params, cwd, show_cmd)
=======
            params = ' '.join([f'"{script}"'] + [f'"{a}"' for a in sys.argv[1:]])
            ret = ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, params, os.getcwd(), 1)
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
            if ret > 32:  # Éxito: la nueva instancia elevada se ha lanzado
                sys.exit(0)
    except Exception:
        pass  # Si falla, continuar sin admin

<<<<<<< HEAD

=======
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
def _restart_admin():
    """Reinicia el programa con privilegios de administrador."""
    try:
        script = os.path.abspath(sys.argv[0])
<<<<<<< HEAD
        cwd = os.path.dirname(script) or os.getcwd()
        params = ' '.join(['-B', f'"{script}"'] + [f'"{a}"' for a in sys.argv[1:]])
        target_exe, show_cmd = _get_elevation_target()
        ctypes.windll.shell32.ShellExecuteW(None, "runas", target_exe, params, cwd, show_cmd)
    except Exception as e:
        raise Exception(f"No se pudo elevar privilegios: {e}")


# ── Hostname y Registro ──────────────────────────────────────────────────────

=======
        params = ' '.join([f'"{script}"'] + [f'"{a}"' for a in sys.argv[1:]])
        ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, params, os.getcwd(), 1)
    except Exception as e:
        raise Exception(f"No se pudo elevar privilegios: {e}")

>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
def _win_registry_set_hostname(hostname):
    """Cambia el hostname en el registro de Windows."""
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Services\Tcpip\Parameters", 0, winreg.KEY_ALL_ACCESS) as key:
            winreg.SetValueEx(key, "Hostname", 0, winreg.REG_SZ, hostname)
            winreg.SetValueEx(key, "NV Hostname", 0, winreg.REG_SZ, hostname)
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\ComputerName\ComputerName", 0, winreg.KEY_ALL_ACCESS) as key:
            winreg.SetValueEx(key, "ComputerName", 0, winreg.REG_SZ, hostname)
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\ComputerName\ActiveComputerName", 0, winreg.KEY_ALL_ACCESS) as key:
            winreg.SetValueEx(key, "ComputerName", 0, winreg.REG_SZ, hostname)
        return True
    except Exception as e:
        raise Exception(f"Error en registro: {e}")

<<<<<<< HEAD

=======
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
def _win_registry_get_hostname():
    """Obtiene el hostname original del registro de Windows."""
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Services\Tcpip\Parameters") as key:
            val, _ = winreg.QueryValueEx(key, "Hostname")
            return val
    except Exception:
<<<<<<< HEAD
        try:
            return socket.gethostname()
        except Exception:
            return None


# ── TTL y Pila TCP/IP ────────────────────────────────────────────────────────
=======
        return None
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe

def _win_registry_get_ttl():
    """Obtiene el TTL por defecto del registro (None si no existe)."""
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Services\Tcpip\Parameters") as key:
            val, _ = winreg.QueryValueEx(key, "DefaultTTL")
            return val
    except Exception:
        return None

<<<<<<< HEAD

=======
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
def _win_registry_delete_ttl():
    """Elimina la clave DefaultTTL para restaurar el comportamiento por defecto de Windows."""
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Services\Tcpip\Parameters", 0, winreg.KEY_ALL_ACCESS) as key:
            winreg.DeleteValue(key, "DefaultTTL")
        return True
    except Exception:
        return False

<<<<<<< HEAD

=======
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
def _win_registry_set_ttl(ttl=64):
    """Cambia el TTL por defecto en el registro de Windows."""
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Services\Tcpip\Parameters", 0, winreg.KEY_ALL_ACCESS) as key:
            winreg.SetValueEx(key, "DefaultTTL", 0, winreg.REG_DWORD, ttl)
        return True
    except Exception as e:
        raise Exception(f"Error en registro: {e}")

<<<<<<< HEAD

def _win_registry_set_tcp_evasion(preset="linux"):
    """
    Ajusta opciones de ventana TCP y timestamps en el registro para aproximar
    la firma de la pila TCP/IP a Linux o restaurarla al estándar de Windows.
    """
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Services\Tcpip\Parameters", 0, winreg.KEY_ALL_ACCESS) as key:
            if preset == "linux":
                # Tamaño de ventana típico de Linux (5840 / 29200) y timestamps habilitados (1)
                winreg.SetValueEx(key, "TcpWindowSize", 0, winreg.REG_DWORD, 5840)
                winreg.SetValueEx(key, "GlobalMaxTcpWindowSize", 0, winreg.REG_DWORD, 5840)
                winreg.SetValueEx(key, "Tcp1323Opts", 0, winreg.REG_DWORD, 1)
            elif preset == "windows":
                winreg.SetValueEx(key, "TcpWindowSize", 0, winreg.REG_DWORD, 65535)
                winreg.SetValueEx(key, "GlobalMaxTcpWindowSize", 0, winreg.REG_DWORD, 65535)
                winreg.SetValueEx(key, "Tcp1323Opts", 0, winreg.REG_DWORD, 3)
            elif preset == "restore":
                for val_name in ["TcpWindowSize", "GlobalMaxTcpWindowSize", "Tcp1323Opts"]:
                    try:
                        winreg.DeleteValue(key, val_name)
                    except FileNotFoundError:
                        pass
        return True
    except Exception as e:
        raise Exception(f"Error configurando TCP Evasion: {e}")


def _win_registry_get_tcp_evasion():
    """Lee las opciones de ventana TCP actuales."""
    res = {"TcpWindowSize": None, "GlobalMaxTcpWindowSize": None, "Tcp1323Opts": None}
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Services\Tcpip\Parameters") as key:
            for k in res.keys():
                try:
                    val, _ = winreg.QueryValueEx(key, k)
                    res[k] = val
                except FileNotFoundError:
                    res[k] = None
    except Exception:
        pass
    return res


=======
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
def _win_set_ip_forwarding(enable=True):
    """Activa/desactiva IP Forwarding en Windows."""
    try:
        import winreg
        value = 1 if enable else 0
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Services\Tcpip\Parameters", 0, winreg.KEY_ALL_ACCESS) as key:
            winreg.SetValueEx(key, "IPEnableRouter", 0, winreg.REG_DWORD, value)
        return True
    except Exception:
        return False

<<<<<<< HEAD

# ── Persistencia y Respaldo de Ghost ─────────────────────────────────────────

def _load_ghost_backup():
    """Carga los parámetros originales guardados en disco."""
    try:
        if os.path.exists(_GHOST_BACKUP_PATH):
            with open(_GHOST_BACKUP_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception:
        pass
    return None


def _save_ghost_backup(hostname, ttl, extra=None):
    """Guarda el respaldo original en disco de forma segura."""
    try:
        os.makedirs(_DATA_DIR, exist_ok=True)
        backup_data = {
            "original_hostname": hostname,
            "original_ttl": ttl,
            "saved_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "extra": extra or {}
        }
        with open(_GHOST_BACKUP_PATH, "w", encoding="utf-8") as f:
            json.dump(backup_data, f, indent=4)
        return True
    except Exception:
        return False


# ── Modo Sigilo de Red (Firewall ICMP & LLMNR) ───────────────────────────────

_FIREWALL_ICMP_RULE_V4 = "PhantomGhost_Block_ICMPv4"
_FIREWALL_ICMP_RULE_V6 = "PhantomGhost_Block_ICMPv6"


def _win_firewall_get_icmp_block():
    """Devuelve True si la regla de bloqueo de ICMP en el firewall de Windows está activa."""
    try:
        cmd = ["netsh", "advfirewall", "firewall", "show", "rule", f"name={_FIREWALL_ICMP_RULE_V4}"]
        res = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                             creationflags=0x08000000, check=False)
        return res.returncode == 0
    except Exception:
        return False


def _win_firewall_set_icmp_block(block=True):
    """Bloquea o desbloquea las peticiones ICMP Echo (Ping) mediante el firewall de Windows."""
    if not _is_admin():
        raise PermissionError("Se requieren privilegios de Administrador para modificar el Firewall.")
    try:
        # Siempre eliminar reglas existentes primero para evitar duplicados
        subprocess.run(["netsh", "advfirewall", "firewall", "delete", "rule", f"name={_FIREWALL_ICMP_RULE_V4}"],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=0x08000000, check=False)
        subprocess.run(["netsh", "advfirewall", "firewall", "delete", "rule", f"name={_FIREWALL_ICMP_RULE_V6}"],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=0x08000000, check=False)

        if block:
            # Añadir reglas de bloqueo estricto de entrada para ICMP Echo (tipo 8 en v4, 128 en v6)
            cmd_v4 = [
                "netsh", "advfirewall", "firewall", "add", "rule",
                f"name={_FIREWALL_ICMP_RULE_V4}", "dir=in", "action=block",
                "protocol=icmpv4:8,any", "profile=any"
            ]
            cmd_v6 = [
                "netsh", "advfirewall", "firewall", "add", "rule",
                f"name={_FIREWALL_ICMP_RULE_V6}", "dir=in", "action=block",
                "protocol=icmpv6:128,any", "profile=any"
            ]
            r1 = subprocess.run(cmd_v4, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                creationflags=0x08000000, check=False)
            r2 = subprocess.run(cmd_v6, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                creationflags=0x08000000, check=False)
            return (r1.returncode == 0 and r2.returncode == 0)
        return True
    except Exception as e:
        raise Exception(f"Error modificando reglas de Firewall: {e}")


def _win_registry_get_llmnr_disabled():
    """Comprueba si la resolución multicast LLMNR está deshabilitada en el registro."""
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"Software\Policies\Microsoft\Windows NT\DNSClient") as key:
            val, _ = winreg.QueryValueEx(key, "EnableMulticast")
            return val == 0
    except Exception:
        return False


def _win_registry_set_llmnr_disabled(disable=True):
    """Habilita o deshabilita LLMNR (puerto 5355 UDP) en las directivas de Windows."""
    if not _is_admin():
        raise PermissionError("Se requieren privilegios de Administrador para modificar políticas de DNS.")
    try:
        import winreg
        key_path = r"Software\Policies\Microsoft\Windows NT\DNSClient"
        key = winreg.CreateKeyEx(winreg.HKEY_LOCAL_MACHINE, key_path, 0, winreg.KEY_ALL_ACCESS)
        with key:
            if disable:
                winreg.SetValueEx(key, "EnableMulticast", 0, winreg.REG_DWORD, 0)
            else:
                try:
                    winreg.DeleteValue(key, "EnableMulticast")
                except FileNotFoundError:
                    pass
        return True
    except Exception as e:
        raise Exception(f"Error en configuración de LLMNR: {e}")


# ── Purga Anti-Forense de Red ────────────────────────────────────────────────

def _clean_network_traces():
    """Limpia rastros básicos de red (DNS, ARP, NetBIOS)."""
    return _clean_network_traces_deep(deep=False)


def _clean_network_traces_deep(deep=True):
    """
    Purga exhaustiva de rastros de red:
    - Flush DNS
    - Purgado de tabla ARP y caché de vecinos (netsh)
    - Purgado y renovación de nombres NetBIOS (nbtstat -R y -RR)
    - Cierre de sesiones SMB y recursos de red abiertos (net use * /delete)
    - Re-registro dinámico de DNS para actualizar el nuevo Hostname (ipconfig /registerdns)
    """
    results = {"dns": False, "arp": False, "netbios": False, "smb": False, "registerdns": False}
    flags = 0x08000000 if os.name == 'nt' else 0

    try:
        # 1. Flush DNS
        r_dns = subprocess.run(["ipconfig", "/flushdns"], check=False,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=flags)
        results["dns"] = (r_dns.returncode == 0)

        # 2. PowerShell DNS Cache si está disponible
        try:
            subprocess.run(["powershell", "-NoProfile", "-Command", "Clear-DnsClientCache"],
                           check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=flags)
        except Exception:
            pass

        if _is_admin():
            # 3. Borrar tabla ARP y caché de interfaces TCP/IP
            subprocess.run(["arp", "-d", "*"], check=False,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=flags)
            subprocess.run(["netsh", "interface", "ip", "delete", "arpcache"], check=False,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=flags)
            results["arp"] = True

            # 4. NetBIOS reload y release/refresh
            subprocess.run(["nbtstat", "-R"], check=False,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=flags)
            if deep:
                subprocess.run(["nbtstat", "-RR"], check=False,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=flags)
            results["netbios"] = True

            if deep:
                # 5. Desconectar sesiones SMB abiertas
                subprocess.run(["net", "use", "*", "/delete", "/y"], check=False,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=flags)
                results["smb"] = True

                # 6. Registrar nuevo nombre de host en el servidor DHCP / DNS local
                subprocess.run(["ipconfig", "/registerdns"], check=False,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=flags)
                results["registerdns"] = True

        return True
    except Exception:
        return False


# ── Diagnóstico y Detección de Sandbox / Entorno Virtual ─────────────────────

def get_sandbox_diagnostics():
    """
    Inspección heurística multidimensional de entorno:
    - Procesos residentes de VMs
    - OUI de adaptadores de red
    - Fabricante, producto y BIOS del sistema (Registro de Windows)
    - Modelos de unidades de almacenamiento (SCSI/IDE)
    """
    flags = 0x08000000 if os.name == 'nt' else 0
    indicators = []

    try:
        # A. Procesos en ejecución
        vm_procs = {
            'vboxservice.exe': 'VirtualBox Guest Additions',
            'vboxtray.exe': 'VirtualBox Tray Agent',
            'vmtoolsd.exe': 'VMware Tools Daemon',
            'vmusrvc.exe': 'VMware User Process',
            'qemu-ga.exe': 'QEMU Guest Agent',
            'prl_cc.exe': 'Parallels Control Center',
            'vmsrvc.exe': 'Hyper-V Integration Components'
        }
        try:
            tasklist_out = subprocess.check_output('tasklist', stderr=subprocess.DEVNULL,
                                                   creationflags=flags).decode('utf-8', 'ignore').lower()
            for proc, desc in vm_procs.items():
                if proc in tasklist_out:
                    indicators.append(f"Proceso detectado: {desc} ({proc})")
        except Exception:
            pass

        # B. OUI de Adaptadores de red
        vm_ouis = {
            '08-00-27': 'VirtualBox OUI',
            '00-05-69': 'VMware OUI',
            '00-0c-29': 'VMware OUI',
            '00-50-56': 'VMware OUI',
            '00-16-3e': 'Xen OUI',
            '00-03-ff': 'Hyper-V OUI',
            '00-1c-42': 'Parallels OUI',
            '52-54-00': 'QEMU / KVM OUI'
        }
        try:
            mac_out = subprocess.check_output('getmac', stderr=subprocess.DEVNULL,
                                              creationflags=flags).decode('utf-8', 'ignore').lower()
            for oui, desc in vm_ouis.items():
                if oui in mac_out:
                    indicators.append(f"Adaptador de red VM: {desc} ({oui})")
        except Exception:
            pass

        # C. Inspección de BIOS y Fabricante en Registro
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\Description\System\BIOS") as key:
                for prop in ["SystemManufacturer", "SystemProductName", "BaseBoardManufacturer", "BIOSVersion"]:
                    try:
                        val, _ = winreg.QueryValueEx(key, prop)
                        val_str = str(val).lower()
                        for target in ["vmware", "virtualbox", "innotek", "qemu", "kvm", "bochs", "xen", "parallels"]:
                            if target in val_str:
                                indicators.append(f"BIOS/Fabricante VM: {prop} = '{val}'")
                                break
                        if "microsoft corporation" in val_str and "virtual" in val_str:
                            indicators.append(f"BIOS Hyper-V: {prop} = '{val}'")
                    except FileNotFoundError:
                        pass
        except Exception:
            pass

        # D. Inspección de Unidades de Almacenamiento (SCSI/Disk)
        try:
            import winreg
            base_scsi = r"HARDWARE\DEVICEMAP\Scsi"
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, base_scsi) as scsi_key:
                port_idx = 0
                while True:
                    try:
                        port_name = winreg.EnumKey(scsi_key, port_idx)
                        port_idx += 1
                        port_path = f"{base_scsi}\\{port_name}"
                        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, port_path) as pkey:
                            bus_idx = 0
                            while True:
                                try:
                                    bus_name = winreg.EnumKey(pkey, bus_idx)
                                    bus_idx += 1
                                    bus_path = f"{port_path}\\{bus_name}\\Target Id 0\\Logical Unit Id 0"
                                    try:
                                        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, bus_path) as dev_key:
                                            ident, _ = winreg.QueryValueEx(dev_key, "Identifier")
                                            ident_lower = str(ident).lower()
                                            for disk_vm in ["vbox", "vmware", "qemu", "virtual", "red hat"]:
                                                if disk_vm in ident_lower:
                                                    indicators.append(f"Disco Virtual detectado: '{ident}'")
                                                    break
                                    except Exception:
                                        pass
                                except OSError:
                                    break
                    except OSError:
                        break
        except Exception:
            pass

    except Exception:
        pass

    return {
        "is_sandbox": len(indicators) > 0,
        "indicators": indicators
    }


def is_sandbox():
    """Detecta si el programa corre en una máquina virtual o sandbox (compatibilidad hacia atrás)."""
    diag = get_sandbox_diagnostics()
    return diag["is_sandbox"]
=======
def _clean_network_traces():
    """Limpia rastros de red (DNS, ARP, NetBIOS)."""
    try:
        # Flush DNS
        subprocess.run(["ipconfig", "/flushdns"], check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        
        if _is_admin():
            # Borrar tabla ARP
            subprocess.run(["arp", "-d", "*"], check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            # Reiniciar NetBIOS
            subprocess.run(["nbtstat", "-R"], check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return True
        return False
    except Exception:
        return False

def is_sandbox():
    """Detecta si el programa corre en una máquina virtual o sandbox."""
    try:
        # Procesos conocidos de VMs
        vm_procs = ['vboxservice.exe', 'vboxtray.exe', 'vmtoolsd.exe', 'vmusrvc.exe']
        tasklist_out = subprocess.check_output('tasklist', stderr=subprocess.DEVNULL, creationflags=0x08000000).decode('utf-8', 'ignore').lower()
        if any(p in tasklist_out for p in vm_procs):
            return True
            
        # OUI de adaptadores de red de VMs populares (ej: VirtualBox, VMWare)
        mac_out = subprocess.check_output('getmac', stderr=subprocess.DEVNULL, creationflags=0x08000000).decode('utf-8', 'ignore').lower()
        vm_ouis = ['08-00-27', '00-05-69', '00-0c-29', '00-50-56', '00-1c-42']
        if any(oui in mac_out for oui in vm_ouis):
            return True
            
        return False
    except Exception:
        return False
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
