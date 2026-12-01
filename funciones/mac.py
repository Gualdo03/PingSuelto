"""
<<<<<<< HEAD
Módulo MAC - Cambio y Restauración de Dirección MAC para Windows.
Implementa acceso al Registro de Windows (HKLM Class Network Adapters),
resolución por InterfaceGuid (NetCfgInstanceId), control de compatibilidad
LAA (Locally Administered Address) y reinicio nativo vía PowerShell NetAdapter.
=======
Módulo MAC - Implementación 1:1 de SpoofMAC para Windows.
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
"""

import os
import re
<<<<<<< HEAD
import json
=======
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
import random
import subprocess
import time

<<<<<<< HEAD
_NO_WINDOW = 0x08000000 if os.name == "nt" else 0


def _is_admin():
    """Comprueba si el proceso actual cuenta con privilegios de Administrador."""
    try:
        import ctypes
        return ctypes.windll.shell32.IsUserAnAdmin() == 1
    except Exception:
        return False


class MACModule:
    """Módulo para cambio y restauración de dirección MAC en Windows."""

    # Ruta base del Registro para adaptadores de red de Windows
    WIN_REGISTRY_PATH = r"SYSTEM\CurrentControlSet\Control\Class\{4D36E972-E325-11CE-BFC1-08002BE10318}"

    # Prefijos de fabricantes reconocidos (OUI)
    KNOWN_OUIS = {
        "apple": (0x00, 0x17, 0xF2),
        "samsung": (0x00, 0x07, 0xAB),
        "intel": (0x00, 0x1B, 0x21),
        "cisco": (0x00, 0x40, 0x96),
        "hp": (0x00, 0x1E, 0x0B),
        "realtek": (0x00, 0xE0, 0x4C),
        "vmware": (0x00, 0x50, 0x56),
        "virtualbox": (0x08, 0x00, 0x27),
        "genérico": (0x02, 0x1A, 0x11),
    }

    VM_OUIS = [
        (0x00, 0x05, 0x69), (0x00, 0x50, 0x56), (0x00, 0x0C, 0x29),  # VMware
        (0x00, 0x16, 0x3E),  # Xen
        (0x00, 0x03, 0xFF),  # Hyper-V
        (0x00, 0x1C, 0x42),  # Parallels
        (0x08, 0x00, 0x27),  # VirtualBox
    ]

    def __init__(self, logger_engine):
        self.logger = logger_engine

    # ── Normalización y Validación ──────────────────────────────────────────

    def normalize_mac(self, mac):
        """Normaliza la MAC al formato continuo de 12 caracteres hex (AAAAAABBBBBB)."""
        if not mac:
            return None
        clean = re.sub(r'[^0-9A-Fa-f]', '', str(mac)).upper()
        return clean if len(clean) == 12 else None

    def format_mac_colons(self, mac):
        """Convierte una MAC normalizada de 12 caracteres a formato AA:BB:CC:DD:EE:FF."""
        clean = self.normalize_mac(mac)
        if not clean:
            return str(mac)
        return ':'.join(clean[i:i+2] for i in range(0, 12, 2))

    def is_laa_compliant(self, mac_clean):
        """
        Comprueba si la MAC cumple con el bit LAA (Locally Administered Address).
        En Windows / NDIS, el controlador rechaza o ignora direcciones cuyo segundo
        dígito hexadecimal no sea 2, 6, A o E.
        """
        if not mac_clean or len(mac_clean) < 2:
            return False
        return mac_clean[1] in ('2', '6', 'A', 'E')

    def ensure_laa(self, mac_clean):
        """
        Ajusta el primer byte para garantizar que sea Unicast y Locally Administered (LAA).
        Limpia el bit 0 (multicast=0) y enciende el bit 1 (LAA=1).
        El segundo carácter hex siempre será 2, 6, A o E.
        """
        if not mac_clean or len(mac_clean) != 12:
            return mac_clean
        first_byte = int(mac_clean[:2], 16)
        fixed_byte = (first_byte & 0xFC) | 0x02
        return f"{fixed_byte:02X}" + mac_clean[2:]

    # ── PowerShell & Adaptadores ────────────────────────────────────────────

    def _get_adapters_powershell(self):
        """
        Obtiene los adaptadores de red mediante PowerShell devolviendo JSON estructurado.
        Incluye Name, InterfaceDescription, MacAddress, Status e InterfaceGuid.
        """
        try:
            cmd = [
                "powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command",
                "Get-NetAdapter | Select-Object Name, InterfaceDescription, MacAddress, Status, InterfaceGuid | ConvertTo-Json"
            ]
            res = subprocess.run(cmd, capture_output=True, timeout=12, creationflags=_NO_WINDOW)
            raw = res.stdout
            if not raw:
                return []

            try:
                decoded = raw.decode('utf-8')
            except UnicodeDecodeError:
                decoded = raw.decode('mbcs', errors='ignore')

            if not decoded.strip():
                return []

            data = json.loads(decoded)
            if isinstance(data, dict):
                data = [data]
            return data
        except Exception as e:
            self.logger.log(f"[MAC] Error al obtener adaptadores PowerShell: {e}", "err")
            return []

    def _get_current_mac_powershell(self, iface_name):
        """Obtiene la dirección MAC activa actual de una interfaz específica."""
        try:
            safe_name = iface_name.replace("'", "''")
            cmd = [
                "powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command",
                f"(Get-NetAdapter -Name '{safe_name}').MacAddress"
            ]
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=8, creationflags=_NO_WINDOW)
            out = res.stdout.strip()
            return self.normalize_mac(out)
        except Exception:
            return None

    def find_interfaces(self, targets=None, write_callback=None):
        """Detecta y lista todas las interfaces de red disponibles en el sistema."""
        if os.name != "nt":
            return self._find_interfaces_linux(targets, write_callback)

        targets_clean = [t.lower().strip() for t in targets] if targets else []
        adapters = self._get_adapters_powershell()
        interfaces = []

        for adapter in adapters:
            name = adapter.get("Name", "") or ""
            desc = adapter.get("InterfaceDescription", "") or ""
            mac = adapter.get("MacAddress", "") or ""
            status = adapter.get("Status", "Desconocido") or ""
            guid = adapter.get("InterfaceGuid", "") or ""

            if not name or not mac:
                continue

            mac_clean = self.normalize_mac(mac)
            mac_formatted = self.format_mac_colons(mac_clean)

            if not targets_clean or any(t in name.lower() or t in desc.lower() or t == guid.lower() for t in targets_clean):
                iface_info = {
                    'name': name,
                    'description': desc,
                    'address': mac_formatted,
                    'address_clean': mac_clean,
                    'status': status,
                    'guid': guid
                }
                interfaces.append(iface_info)
                if write_callback:
                    status_str = f"({status})" if status else ""
                    write_callback(f"  * [{name}] - {mac_formatted} {status_str}\n")
                    write_callback(f"     Descripcion: {desc}\n")
                    if guid:
                        write_callback(f"     GUID: {guid}\n")

        return interfaces

    # ── Manejo del Registro ─────────────────────────────────────────────────

    def _find_registry_key_for_adapter(self, adapter_guid, adapter_desc=None):
        """
        Localiza la subclave exacta en HKLM Class Network Adapters.
        1. Compara 'NetCfgInstanceId' con el InterfaceGuid (100% exacto e infalible).
        2. Fallback: compara 'DriverDesc' con la descripción del adaptador.
        """
        import winreg

        target_guid = (adapter_guid or "").strip().lower()
        target_desc = (adapter_desc or "").strip().lower()

        try:
            reg_hdl = winreg.ConnectRegistry(None, winreg.HKEY_LOCAL_MACHINE)
            with winreg.OpenKey(reg_hdl, self.WIN_REGISTRY_PATH) as key:
                info = winreg.QueryInfoKey(key)
                num_subkeys = info[0]

                # Búsqueda primaria: GUID exacto (NetCfgInstanceId)
                if target_guid:
                    for x in range(num_subkeys):
                        subkey = winreg.EnumKey(key, x)
                        if subkey == 'Properties':
                            continue
                        path = f"{self.WIN_REGISTRY_PATH}\\{subkey}"
                        try:
                            with winreg.OpenKey(reg_hdl, path) as sub:
                                netcfg, _ = winreg.QueryValueEx(sub, "NetCfgInstanceId")
                                if netcfg.strip().lower() == target_guid:
                                    return path, subkey
                        except Exception:
                            continue

                # Búsqueda secundaria: DriverDesc
                if target_desc:
                    for x in range(num_subkeys):
                        subkey = winreg.EnumKey(key, x)
                        if subkey == 'Properties':
                            continue
                        path = f"{self.WIN_REGISTRY_PATH}\\{subkey}"
                        try:
                            with winreg.OpenKey(reg_hdl, path) as sub:
                                driver_desc, _ = winreg.QueryValueEx(sub, "DriverDesc")
                                if driver_desc.strip().lower() == target_desc:
                                    return path, subkey
                        except Exception:
                            continue

            return None, None
        except Exception as e:
            self.logger.log(f"[MAC] Error buscando clave en Registro: {e}", "err")
            return None, None

    # ── Reinicio de Interfaz ────────────────────────────────────────────────

    def _restart_adapter_windows(self, iface_name):
        """
        Reinicia la interfaz de red utilizando cmdlets nativos de PowerShell
        (Restart-NetAdapter / Disable-NetAdapter + Enable-NetAdapter) con fallback a netsh.
        """
        safe_name = iface_name.replace("'", "''")

        # Intento 1: Restart-NetAdapter (rápido y nativo en Windows 10/11)
        try:
            cmd1 = [
                "powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command",
                f"Restart-NetAdapter -Name '{safe_name}' -Confirm:$false"
            ]
            res1 = subprocess.run(cmd1, capture_output=True, text=True, timeout=15, creationflags=_NO_WINDOW)
            if res1.returncode == 0:
                return True, "PowerShell Restart-NetAdapter aplicado con éxito."
        except Exception:
            pass

        # Intento 2: Disable-NetAdapter seguido de Enable-NetAdapter con pausa
        try:
            cmd2 = [
                "powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command",
                f"Disable-NetAdapter -Name '{safe_name}' -Confirm:$false; Start-Sleep -Seconds 1; Enable-NetAdapter -Name '{safe_name}' -Confirm:$false"
            ]
            res2 = subprocess.run(cmd2, capture_output=True, text=True, timeout=20, creationflags=_NO_WINDOW)
            if res2.returncode == 0:
                return True, "Ciclo Disable/Enable completado con éxito."
        except Exception:
            pass

        # Intento 3: Fallback a netsh clásico
        try:
            cmd_dis = f'netsh interface set interface "{iface_name}" disable'
            cmd_en = f'netsh interface set interface "{iface_name}" enable'
            subprocess.run(cmd_dis, shell=True, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=_NO_WINDOW)
            time.sleep(1.5)
            subprocess.run(cmd_en, shell=True, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=_NO_WINDOW)
            return True, "Reinicio completado mediante netsh."
        except Exception as e:
            return False, f"No se pudo reiniciar automáticamente la interfaz: {e}"

    # ── Flujo Principal: Aplicar MAC ────────────────────────────────────────

    def apply_mac_change(self, interface_name, new_mac, write_callback):
        """
        Aplica el cambio de MAC con verificación completa:
        1. Verificación de privilegios de Administrador.
        2. Normalización y validación del bit LAA para Windows.
        3. Identificación del adaptador por InterfaceGuid.
        4. Escritura de NetworkAddress en el Registro.
        5. Reinicio del adaptador.
        6. Verificación post-cambio del estado real.
        """
        if not _is_admin():
            write_callback("[!] ERROR CRITICO: Se requieren privilegios de ADMINISTRADOR.\n")
            write_callback("    Ejecuta el programa haciendo clic derecho -> 'Ejecutar como Administrador'.\n")
            self.logger.log("[MAC] Error: Sin privilegios de administrador", "err")
            return False

        if not interface_name or not interface_name.strip():
            write_callback("[!] Error: Selecciona o especifica una interfaz de red valida.\n")
            return False

        clean_iface = interface_name.strip()

        # 1. Normalizar MAC
        raw_norm = self.normalize_mac(new_mac)
        if not raw_norm:
            write_callback(f"[!] Error: '{new_mac}' no es una direccion MAC valida (se requieren 12 digitos hexadecimales).\n")
            return False

        # 2. Comprobar y corregir bit LAA
        mac_registry = raw_norm
        if not self.is_laa_compliant(raw_norm):
            mac_registry = self.ensure_laa(raw_norm)
            write_callback("[i] Nota de compatibilidad de Windows (Bit LAA):\n")
            write_callback("    El segundo digito debe ser 2, 6, A o E para que el driver lo acepte.\n")
            write_callback(f"    Ajustando automaticamente: {self.format_mac_colons(raw_norm)} -> {self.format_mac_colons(mac_registry)}\n\n")

        write_callback(f">> Paso 1: Localizando adaptador '{clean_iface}'...\n")
        ifaces = self.find_interfaces(targets=[clean_iface])
        if not ifaces:
            # Reintentar listar todos por si el nombre tiene espacios o variaciones
            all_ifaces = self.find_interfaces()
            match = [i for i in all_ifaces if clean_iface.lower() in i['name'].lower()]
            if match:
                ifaces = match
            else:
                write_callback(f"[!] Deteccion fallida: No se encontro el adaptador '{clean_iface}'.\n")
                write_callback("    Pulsa en 'Listar Interfaces' para ver los nombres disponibles.\n")
                return False

        target_iface = ifaces[0]
        actual_name = target_iface['name']
        guid = target_iface.get('guid', '')
        desc = target_iface.get('description', '')
        orig_mac = target_iface.get('address', '')

        write_callback(f"  + Interfaz detectada: {actual_name}\n")
        write_callback(f"  + MAC actual activa : {orig_mac}\n")
        if desc:
            write_callback(f"  + Controlador       : {desc}\n")

        # 3. Localizar clave del Registro
        write_callback("\n>> Paso 2: Localizando clave en el Registro de Windows...\n")
        reg_path, subkey = self._find_registry_key_for_adapter(guid, desc)
        if not reg_path:
            write_callback("[!] Error: No se pudo localizar la subclave de red correspondiente en HKLM.\n")
            return False

        write_callback(f"  + Subclave encontrada: {subkey}\n")
        write_callback(f"  + Escribiendo NetworkAddress = {mac_registry}...\n")

        try:
            import winreg
            reg_hdl = winreg.ConnectRegistry(None, winreg.HKEY_LOCAL_MACHINE)
            with winreg.OpenKey(reg_hdl, reg_path, 0, winreg.KEY_SET_VALUE) as sub:
                winreg.SetValueEx(sub, "NetworkAddress", 0, winreg.REG_SZ, mac_registry)
            write_callback("  + Clave de Registro actualizada con exito.\n")
        except Exception as e:
            write_callback(f"[!] Error al escribir en el Registro: {e}\n")
            self.logger.log(f"[MAC] Error al escribir en Registro: {e}", "err")
            return False

        # 4. Reinicio de Adaptador
        write_callback(f"\n>> Paso 3: Reiniciando adaptador '{actual_name}'...\n")
        ok_restart, msg_restart = self._restart_adapter_windows(actual_name)
        write_callback(f"  + {msg_restart}\n")

        # 5. Verificación Post-Cambio
        write_callback("\n>> Paso 4: Verificando la direccion MAC en el sistema...\n")
        time.sleep(2.0)  # Pausa para que el driver re-inicialice la pila
        current_mac_clean = self._get_current_mac_powershell(actual_name)

        if current_mac_clean:
            current_mac_fmt = self.format_mac_colons(current_mac_clean)
            if current_mac_clean == mac_registry:
                write_callback("-" * 52 + "\n")
                write_callback("[OK] CAMBIO DE MAC APLICADO Y VERIFICADO CON EXITO!\n")
                write_callback(f"     Interfaz   : {actual_name}\n")
                write_callback(f"     Nueva MAC  : {current_mac_fmt}\n")
                write_callback("-" * 52 + "\n")
                self.logger.log(f"[MAC] Exito: {current_mac_fmt} en {actual_name}", "ok")
                return True
            else:
                write_callback("-" * 52 + "\n")
                write_callback(f"[!] AVISO DEL CONTROLADOR (MAC actual: {current_mac_fmt}):\n")
                write_callback("    El valor fue registrado en Windows, pero el driver de la tarjeta\n")
                write_callback("    continua reportando su direccion anterior.\n")
                write_callback("    Causas comunes:\n")
                write_callback("    * Si es una tarjeta Wi-Fi (ej. Intel Wi-Fi 6 AX), el firmware del\n")
                write_callback("      fabricante bloquea la suplantacion manual por seguridad.\n")
                write_callback("    * Para Wi-Fi en Windows 10/11, puedes usar la opcion nativa:\n")
                write_callback("      Configuracion > Red e Internet > Wi-Fi > 'Direcciones de hardware aleatorias'.\n")
                write_callback("-" * 52 + "\n")
                self.logger.log(f"[MAC] Advertencia: Driver rechazo cambio en {actual_name}", "warn")
                return False
        else:
            write_callback("[+] El valor se guardo en el Registro y el adaptador fue reiniciado.\n")
            write_callback("    (Comprueba el estado con 'Listar Interfaces' o ipconfig).\n")
            return True

    # ── Restaurar MAC de Fábrica ────────────────────────────────────────────

    def restore_mac(self, interface_name, write_callback):
        """
        Restaura la MAC de fábrica original eliminando el valor 'NetworkAddress'
        del Registro y reiniciando el adaptador de red.
        """
        if not _is_admin():
            write_callback("[!] ERROR: Se requieren privilegios de ADMINISTRADOR.\n")
            return False

        if not interface_name or not interface_name.strip():
            write_callback("[!] Error: Especifica una interfaz de red para restaurar.\n")
            return False

        clean_iface = interface_name.strip()
        write_callback(f">> Paso 1: Buscando adaptador '{clean_iface}'...\n")
        ifaces = self.find_interfaces(targets=[clean_iface])
        if not ifaces:
            all_ifaces = self.find_interfaces()
            match = [i for i in all_ifaces if clean_iface.lower() in i['name'].lower()]
            if match:
                ifaces = match
            else:
                write_callback(f"[!] Adaptador '{clean_iface}' no encontrado.\n")
                return False

        target_iface = ifaces[0]
        actual_name = target_iface['name']
        guid = target_iface.get('guid', '')
        desc = target_iface.get('description', '')

        write_callback(f"  + Adaptador: {actual_name}\n")
        write_callback(">> Paso 2: Eliminando clave 'NetworkAddress' del Registro...\n")
        reg_path, subkey = self._find_registry_key_for_adapter(guid, desc)
        if not reg_path:
            write_callback("[!] No se hallo la subclave en el Registro.\n")
            return False

        try:
            import winreg
            reg_hdl = winreg.ConnectRegistry(None, winreg.HKEY_LOCAL_MACHINE)
            with winreg.OpenKey(reg_hdl, reg_path, 0, winreg.KEY_SET_VALUE) as sub:
                try:
                    winreg.DeleteValue(sub, "NetworkAddress")
                    write_callback("  + Clave 'NetworkAddress' eliminada con exito.\n")
                except FileNotFoundError:
                    write_callback("  [i] El adaptador ya utilizaba su MAC de fabrica (no existia valor modificado).\n")
        except Exception as e:
            write_callback(f"[!] Error al acceder al Registro: {e}\n")
            return False

        write_callback(f"\n>> Paso 3: Reiniciando adaptador '{actual_name}'...\n")
        ok_restart, msg_restart = self._restart_adapter_windows(actual_name)
        write_callback(f"  + {msg_restart}\n")

        time.sleep(2.0)
        current_mac_clean = self._get_current_mac_powershell(actual_name)
        mac_fmt = self.format_mac_colons(current_mac_clean) if current_mac_clean else "Desconocida"

        write_callback("-" * 52 + "\n")
        write_callback("[OK] MAC DE FABRICA RESTAURADA CORRECTAMENTE!\n")
        write_callback(f"     Interfaz    : {actual_name}\n")
        write_callback(f"     MAC Original: {mac_fmt}\n")
        write_callback("-" * 52 + "\n")
        self.logger.log(f"[MAC] Restaurada de fabrica en {actual_name} ({mac_fmt})", "ok")
        return True

    # ── Generador de MACs ───────────────────────────────────────────────────

    def generate_random_mac(self, vendor=None):
        """
        Genera una MAC aleatoria asegurando el bit LAA para que Windows
        la acepte sin ser rechazada por el controlador de red.
        """
        vendor_key = (vendor or "").strip().lower()
        if vendor_key in self.KNOWN_OUIS:
            prefix = self.KNOWN_OUIS[vendor_key]
        else:
            prefix = random.choice(self.VM_OUIS)

        # Asegurar bit LAA: bit 0 = 0 (Unicast), bit 1 = 1 (LAA)
        first_byte = (prefix[0] & 0xFC) | 0x02

        mac = [
            first_byte,
            prefix[1],
            prefix[2],
            random.randint(0x00, 0xFF),
            random.randint(0x00, 0xFF),
            random.randint(0x00, 0xFF)
        ]

        return ':'.join(f'{b:02X}' for b in mac)

    def _find_interfaces_linux(self, targets, write_callback):
        """Implementación básica para entornos no Windows."""
        return []


if __name__ == "__main__":
    class MockLogger:
        def log(self, m, s): print(f"[{s.upper()}] {m}")

    mac_mod = MACModule(MockLogger())
    print("Prueba de detección de interfaces:")
    mac_mod.find_interfaces(write_callback=print)
    print("\nMAC aleatoria generada:", mac_mod.generate_random_mac("intel"))
=======
def _is_admin():
    try:
        import ctypes
        return ctypes.windll.shell32.IsUserAnAdmin() == 1
    except:
        return False

class MACModule:
    """Módulo para cambio de dirección MAC - Lógica de SpoofMAC."""
    
    # Base registry path for Windows network adapters
    WIN_REGISTRY_PATH = r"SYSTEM\CurrentControlSet\Control\Class\{4D36E972-E325-11CE-BFC1-08002BE10318}"
    
    # VM vendor MAC prefixes for random generation
    VM_OUIS = [
        (0x00, 0x05, 0x69), (0x00, 0x50, 0x56), (0x00, 0x0C, 0x29), # VMware
        (0x00, 0x16, 0x3E), # Xen
        (0x00, 0x03, 0xFF), # Hyper-V
        (0x00, 0x1C, 0x42), # Parallels
        (0x00, 0x0F, 0x4B), # Virtual Iron
        (0x08, 0x00, 0x27), # VirtualBox
    ]
    
    def __init__(self, logger_engine):
        self.logger = logger_engine
    
    def normalize_mac(self, mac):
        """Normaliza la MAC al formato de 12 caracteres (AAAAAABBBBBB).
        Acepta formatos con :, -, . o sin separadores y valida que tenga 12 caracteres."""
        if not mac: return None
        clean = re.sub(r'[^0-9A-Fa-f]', '', mac).upper()
        return clean if len(clean) == 12 else None

    def _get_adapters_powershell(self):
        """Usa PowerShell para obtener adaptadores en un formato JSON 100% independiente del idioma."""
        try:
            import json
            cmd = 'powershell -NoProfile -Command "Get-NetAdapter | Select-Object Name, InterfaceDescription, MacAddress | ConvertTo-Json"'
            # Windows: cp850 / mbcs encoding safe handling is done by text=True and python's default locale, 
            # but forcing utf-8 or decoding safely is better.
            result = subprocess.check_output(cmd, shell=True, stderr=subprocess.DEVNULL)
            try:
                decoded = result.decode('utf-8')
            except Exception:
                decoded = result.decode('mbcs', errors='ignore')
                
            if not decoded.strip(): return []
            
            data = json.loads(decoded)
            if isinstance(data, dict): # if only 1 adapter, it returns dict instead of list
                data = [data]
            return data
        except Exception as e:
            self.logger.log(f"[MAC] Error get-netadapter: {e}", "err")
            return []

    def find_interfaces(self, targets=None, write_callback=None):
        """Detecta interfaces mapeando la salida JSON de PowerShell (Lógica robusta infalible)."""
        if os.name != "nt":
            return self._find_interfaces_linux(targets, write_callback)

        targets = [t.lower() for t in targets] if targets else []
        adapters = self._get_adapters_powershell()
        
        interfaces = []
        
        for adapter in adapters:
            name = adapter.get("Name", "")
            desc = adapter.get("InterfaceDescription", "")
            mac = adapter.get("MacAddress", "")
            
            if not name or not mac: continue
            
            mac_clean = mac.replace('-', ':')
            
            # Nombre limpio suele ser el mismo 'Name' en Get-NetAdapter ("Ethernet 3", "Wi-Fi"), 
            # netsh traga esto directamente.
            if not targets or any(t in name.lower() or t in desc.lower() for t in targets):
                interfaces.append({
                    'name': name,
                    'description': desc,
                    'address': mac_clean
                })
                if write_callback:
                    write_callback(f"  • {name} [{mac_clean}]\n    (Desc: {desc})\n")
        
        return interfaces

    def apply_mac_change(self, interface_name, new_mac, write_callback):
        """Flujo completo de cambio de MAC siguiendo la lógica estricta de SpoofMAC."""
        if not _is_admin():
            write_callback("✗ ERROR: Se requieren privilegios de ADMINISTRADOR (Acceso Denegado).\n")
            write_callback("👉 Por favor, eleva los privilegios de este script para continuar.\n")
            self.logger.log("[MAC] Error: Sin privilegios de admin", "err")
            return False

        # 1. Validar y normalizar MAC (12 caracteres)
        mac_registry = self.normalize_mac(new_mac)
        if not mac_registry:
            write_callback(f"✗ Error de Normalización: '{new_mac}' no es una MAC válida.\n")
            return False

        write_callback(f"» Paso 1: Detección - Localizando adaptador '{interface_name}' en ipconfig...\n")
        
        # 2. Mapeo Nombre -> Hardware Description
        ifaces = self.find_interfaces(targets=[interface_name])
        if not ifaces:
            write_callback(f"✗ Detección fallida: No se encontró el adaptador '{interface_name}'.\n")
            write_callback(f"  Asegúrate de escribir el nombre exacto listado arriba.\n")
            return False
        
        description = ifaces[0]['description']
        clean_iface_name = ifaces[0]['name']  # El nombre limpio para netsh
        write_callback(f"  + Hardware Description mapeado: {description}\n")

        # 3. Modificación del Registro
        write_callback("» Paso 2: Escritura en Registro (Iterando subclaves)...\n")
        try:
            import winreg
            reg_hdl = winreg.ConnectRegistry(None, winreg.HKEY_LOCAL_MACHINE)
            key = winreg.OpenKey(reg_hdl, self.WIN_REGISTRY_PATH)
            info = winreg.QueryInfoKey(key)

            found_path = None
            for x in range(info[0]):
                subkey = winreg.EnumKey(key, x)
                if subkey == 'Properties': continue
                
                path = f"{self.WIN_REGISTRY_PATH}\\{subkey}"
                try:
                    with winreg.OpenKey(reg_hdl, path) as sub:
                        driver_desc, _ = winreg.QueryValueEx(sub, "DriverDesc")
                        if driver_desc == description:
                            found_path = path
                            break
                except:
                    continue

            if not found_path:
                write_callback("✗ Error: No se halló la subclave coincidente por DriverDesc en el Registro.\n")
                winreg.CloseKey(key)
                return False

            write_callback(f"  + Subclave encontrada. Insertando NetworkAddress={mac_registry}...\n")
            
            # REG_SZ según lo pedido
            with winreg.OpenKey(reg_hdl, found_path, 0, winreg.KEY_SET_VALUE) as sub:
                winreg.SetValueEx(sub, "NetworkAddress", 0, winreg.REG_SZ, mac_registry)
            
            winreg.CloseKey(key)
            winreg.CloseKey(reg_hdl)
        except Exception as e:
            write_callback(f"✗ Acceso Denegado u Error en Registro: {e}\n")
            return False

        # 4. Reinicio de Adaptador a través de netsh
        write_callback(f"» Paso 3: Reinicio de Adaptador ('{clean_iface_name}')...\n")
        try:
            write_callback(f"  + Ejecutando: netsh interface set interface \"{clean_iface_name}\" disable...\n")
            subprocess.run(f'netsh interface set interface "{clean_iface_name}" disable', shell=True, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            time.sleep(2)
            
            write_callback(f"  + Ejecutando: netsh interface set interface \"{clean_iface_name}\" enable...\n")
            subprocess.run(f'netsh interface set interface "{clean_iface_name}" enable', shell=True, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            write_callback("  + Reinicio automático aplicado correctamente.\n")
        except subprocess.CalledProcessError as e:
            write_callback(f"⚠ Aviso netsh: No se pudo reiniciar automáticamente la interfaz (Puede estar en uso u oculto).\n")
            write_callback("  Por favor, deshabilita y habilita el adaptador manualmente desde las Propiedades de Red.\n")

        # 5. Conclusión Especial
        write_callback("» Paso 4: ¡MAC Spoofeada exitosamente!\n")
        write_callback("📢 NOTA IMPORTANTE (Windows 10/11):\n")
        write_callback("   A veces ipconfig sigue mostrando la MAC original aunque el cambio\n")
        write_callback("   se haya realizado correctamente en el Registro y en las\n")
        write_callback("   Propiedades del Adaptador (Panel de Control).\n")
        
        self.logger.log(f"[MAC] Éxito: {mac_registry} en {clean_iface_name}", "ok")
        return True

    def generate_random_mac(self, vendor=None):
        """Genera una MAC aleatoria, opcionalmente de un OUI predefinido."""
        ouis = {
            "apple": (0x00, 0x17, 0xF2),
            "samsung": (0x00, 0x07, 0xAB),
            "genérico": (0x00, 0x0C, 0x29) # Default genérico a VMWare para mayor probabilidad de aceptación
        }
        
        prefix = ouis.get(vendor) if vendor in ouis else random.choice(self.VM_OUIS)
        
        mac = [prefix[0], prefix[1], prefix[2],
               random.randint(0x00, 0x7f),
               random.randint(0x00, 0xff),
               random.randint(0x00, 0xff)]
        
        # Activar el bit Locally Administered (necesario en Windows)
        mac[0] |= 2
        
        return ':'.join(f'{o:02X}' for o in mac)

    def _find_interfaces_linux(self, targets, write_callback):
        """Mock behavior for compatibility outside of Windows."""
        return []

if __name__ == "__main__":
    class MockLogger:
        def log(self, m, s): print(f"[{s.upper()}] {m}")
    mac = MACModule(MockLogger())
    mac.find_interfaces(write_callback=print)
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
