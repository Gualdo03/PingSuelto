<<<<<<< HEAD
# ⚡ PingSuelto — Suite de Auditoría y Diagnóstico de Red LAN

> **Aplicación de escritorio modular para Windows enfocada en reconocimiento de red, auditoría de Capa 2, gestión de identidad de adaptadores y pruebas de resiliencia LAN.**  
> Desarrollada en Python con interfaz gráfica oscura en **CustomTkinter** (soporte High-DPI), ejecución silenciosa sin consola (`launch.bat`) y arquitectura multihilo no bloqueante.
=======
# ⚡ PhantomIntelligence v5 — Stealth Edition

> Herramienta de auditoría y análisis de redes LAN con interfaz gráfica avanzada. Diseñada para entornos controlados de pruebas de seguridad y educación en ciberseguridad.
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe

---

## 📋 Índice

<<<<<<< HEAD
1. [Descripción general](#-descripción-general)
2. [Módulos activos en la interfaz](#-módulos-activos-en-la-interfaz)
3. [Estructura del proyecto](#-estructura-del-proyecto)
4. [Tecnologías utilizadas](#-tecnologías-utilizadas)
5. [Requisitos del sistema](#-requisitos-del-sistema)
6. [Instalación](#-instalación)
7. [Uso y ejecución](#-uso-y-ejecución)
8. [Guía detallada de pestañas](#-guía-detallada-de-pestañas)
9. [Base de datos y archivos de datos](#-base-de-datos-y-archivos-de-datos)
10. [Aviso legal](#-aviso-legal)

---

## 📌 Descripción general

**PingSuelto** es una suite gráfica para **Windows 10 y Windows 11** que unifica herramientas de descubrimiento de dispositivos, auditoría ARP en Capa 2, suplantación de dirección MAC en el Registro de Windows, evasión de huella del sistema (**GHOST**) y generación controlada de carga de tráfico LAN (**Satura**).

La aplicación incorpora:
- **Auto-elevación de privilegios UAC** al iniciar cuando se requieren permisos de Administrador.
- **Pantalla de bienvenida (Splash Screen)**, barra superior con estado de privilegios e información de red en vivo (`Gateway`, `IP Local`, `MAC`), **Registro Global** con exportación/copia y barra inferior de estado de módulos activos.
- **Gestión volátil en memoria** para registros de ejecución (`LoggerEngine`) y manejadores de cierre seguro (`WM_DELETE_WINDOW`, `atexit`, `signal` y `SetConsoleCtrlHandler`) para restaurar la configuración de red al salir.

---

## ✨ Módulos activos en la interfaz

La interfaz principal (`main.py`) se organiza en **5 pestañas**:

| Pestaña | Módulo | Función principal | Capacidades destacadas |
|---|---|---|---|
| 🔍 **Escáner** | `funciones/scanner.py` | Descubrimiento y cartografiado LAN | • Escaneo híbrido: ARP activo + escucha pasiva (`DHCP`, `mDNS`, `SSDP`)<br>• Soporte multisubred CIDR y botón de refresco de rango (`🔄`)<br>• Despertar multicast Wi-Fi (`mDNS` / `SSDP`)<br>• Fingerprinting de SO y resolución de hostnames en cascada<br>• Filtro en tiempo real, edición de alias/notas y carga directa en **ARP**, **MAC** y **Satura** |
| ⚡ **ARP** | `funciones/arp.py` | Auditoría y control de tráfico L2 | • Objetivo por IP, MAC (seguimiento dinámico), hostname o `*`<br>• Modo **Network Kill** para subred completa<br>• Panel **⚙ Configuración Avanzada**: Dual-Vector, Blackhole LAA / OUI, Blindaje nativo con `Iphlpapi.dll`, Supresión IPv6 (RA Lifetime=0), modo Pasivo/Reactivo, Jitter Poisson, GARP unicast y NCSI throttling<br>• Consola de diagnóstico previo (`🔎 Resolver Objetivo`) |
| 🎭 **MAC** | `funciones/mac.py` | Gestión de dirección física NDIS | • Detección de adaptadores vía PowerShell (`Get-NetAdapter`)<br>• Escritura en el Registro de Windows (`NetworkAddress`)<br>• Cumplimiento automático del bit **LAA** (`2, 6, A, E`)<br>• Generador por OUI (`Intel`, `Apple`, `Samsung`, `Cisco`, `VMware`, `VirtualBox`, `Genérico`)<br>• Reinicio automático del adaptador y restauración de fábrica |
| 👻 **GHOST** | `funciones/ghost.py` | Huella del sistema y modo sigilo | • Telemetría en vivo (Hostname, TTL, ICMP, LLMNR, Entorno/VM, Respaldo)<br>• **Perfiles 1-Clic** coordinados (Hostname + TTL + pila TCP + MAC OUI)<br>• Bloqueo ICMP en Firewall de Windows y control de LLMNR<br>• Diagnóstico de entorno Sandbox/VM y purga de cachés de red<br>• Respaldo y restauración automática (`data/ghost_backup.json`) |
| ⚡ **Satura** | `funciones/stress.py` | Pruebas de carga y resiliencia LAN | • 15 modos para **PC** (Windows/Linux) y **Móviles** (iOS/Android)<br>• Auto-detección de perfil objetivo (`Auto`, `PC`, `Apple iOS`, `Android`, `Universal`)<br>• Panel plegable `⚙️ Ajustes`: hilos, duración (`Manual`, `10s`, `30s`, `60s`, `120s`), presets de puerto dinámicos y rotación de User-Agent<br>• Telemetría en vivo L2/ARP (`SendARP`), PPS, MB/s y volumen total |

---

## 📁 Estructura del proyecto

```text
PingSuelto/
│
├── main.py                         # Interfaz gráfica principal (CustomTkinter) y orquestador
├── launch.bat                      # Lanzador silencioso (pythonw -B, sin consola ni __pycache__)
├── requirements.txt                # Dependencias Python del proyecto
├── README.md                       # Documentación del proyecto
├── .env                            # Variables de entorno (PYTHONDONTWRITEBYTECODE=1)
├── .gitignore                      # Exclusiones de Git (logs, caches, respaldos, certificados)
│
├── img/                            # Recursos gráficos de la aplicación
│   ├── logo.jpg                    # Imagen de logotipo y splash screen
│   └── logo.ico                    # Icono de ventana y barra de tareas en Windows
│
├── modulos/                        # Infraestructura y utilidades compartidas
│   ├── config.py                   # Estado global de hilos, variables de red y paleta COL
│   ├── logger_engine.py            # Motor de logging thread-safe con modo volátil en RAM
│   ├── network_core.py             # Detección de interfaz activa, gateway, subredes y escaneo L2/L3
│   ├── discovery.py                # Tabla OUI, resolución mDNS/NetBIOS/LLMNR/SNMP y detección de SO
│   ├── device_db.py                # Persistencia atómica en JSON de dispositivos descubiertos
│   ├── system_utils.py             # Elevación UAC, Registro de Windows, Firewall y diagnóstico VM
│   └── ui_helpers.py               # Tema visual Obsidian Cyber y componentes reutilizables CTk
│
├── funciones/                      # Módulos funcionales
│   ├── scanner.py                  # Lógica de escaneo híbrido y análisis concurrente
│   ├── arp.py                      # Motor ARP L2, blindaje nativo Iphlpapi.dll y restauración
│   ├── mac.py                      # Cambio y restauración de MAC en adaptadores Windows
│   ├── ghost.py                    # Ocultación de identidad, TTL/TCP stack, sigilo y purga
│   ├── stress.py                   # Motor multihilo CPython/Scapy de pruebas de estrés LAN
│   ├── sniffer.py                  # Módulo auxiliar de captura BPF (no integrado en pestañas)
│   ├── dns_spoof.py                # Módulo auxiliar DNS/HTTP (no integrado en pestañas)
│   ├── universal_proxy.py          # Módulo auxiliar proxy reverso (no integrado en pestañas)
│   └── moodle_capture.py           # Módulo auxiliar HTTP de formularios (no integrado en pestañas)
│
├── data/                           # Datos de configuración y almacenamiento local
│   ├── devices.json                # Base de datos local de dispositivos escaneados
│   ├── useragents.txt              # Lista de User-Agents para pruebas HTTP
│   ├── pages/                      # Plantillas HTML auxiliares
│   └── phishlets/                  # Definiciones JSON de ejemplo para módulos auxiliares
│
└── logs/                           # Carpeta reservada para logs exportados (ignorada en Git)
```
=======
1. [Descripción](#-descripción)
2. [Características principales](#-características-principales)
3. [Tecnologías utilizadas](#-tecnologías-utilizadas)
4. [Estructura del proyecto](#-estructura-del-proyecto)
5. [Requisitos del sistema](#-requisitos-del-sistema)
6. [Instalación](#-instalación)
7. [Uso](#-uso)
8. [Módulos funcionales](#-módulos-funcionales)
9. [Configuración](#-configuración)
10. [Roadmap](#-roadmap)
11. [Aviso legal](#-aviso-legal)
12. [Licencia](#-licencia)

---

## 📌 Descripción

**PhantomIntelligence v5** es una aplicación de escritorio para Windows con interfaz gráfica desarrollada en **CustomTkinter**. Integra en una sola herramienta modular diversas técnicas de auditoría de redes locales (LAN): intercepción de tráfico ARP, falsificación de identidad de red (MAC/hostname), escaneo de dispositivos, captura de paquetes, redirección DNS y control de herramientas de supervisión remota.

Pensada para **laboratorios de ciberseguridad**, **formación técnica** y **pruebas de penetración en entornos autorizados**.

---

## ✨ Características principales

| Módulo | Descripción |
|---|---|
| 👻 **GHOST** | Spoofing de hostname, emulación de TTL Linux (64), limpieza de rastros de red (DNS, ARP, NetBIOS) y restauración de valores originales |
| ⚡ **ARP Spoofing** | Intercepción de tráfico con rate limiting dinámico, jitter aleatorio y falsificación del fabricante MAC (Apple, Samsung, Genérico) |
| 🎭 **MAC Spoofing** | Cambio de dirección MAC por interfaz, generación aleatoria por OUI de fabricante |
| 🔍 **Escáner LAN** | Descubrimiento de dispositivos en la red local mediante ARP scanning con identificación de fabricante |
| 💥 **DDoS Local** | Ataques de prueba: SYN Flood, Ping Flood, UDP Flood, HTTP GET/POST Flood con multithreading y rotación de User-Agent |
| 📡 **Sniffer** | Captura de paquetes en tiempo real con filtros BPF (HTTP, DNS, HTTPS, ARP) y contador de paquetes |
| 🌐 **DNS Spoofing** | Ataque MITM completo: ARP poisoning + interceptación DNS + servidor HTTP con páginas falsas seleccionables y captura de credenciales |
| 🪤 **CAPTURA** | Proxy Reverso Dinámico (estilo Evilginx) con soporte de phishlets JSON |

**Otras funciones transversales:**
- Auto-elevación de privilegios al iniciar (UAC, Windows)
- Detección de entorno sandbox/máquina virtual (VirtualBox, VMware)
- Motor de logging centralizado con colas thread-safe y límite de memoria
- Interfaz en tema oscuro con pestañas por módulo
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe

---

## 🛠 Tecnologías utilizadas

<<<<<<< HEAD
| Componente | Tecnología | Finalidad |
|---|---|---|
| **Lenguaje** | Python 3.10+ | Lógica de red, concurrencia y GUI |
| **Interfaz Gráfica** | CustomTkinter (`>=5.2.0`) + Pillow (`>=9.0.0`) | Interfaz oscura moderna, fuentes High-DPI e imágenes |
| **Paquetes L2 / L3** | Scapy (`>=2.5.0`) + Npcap | Envío y captura de tramas ARP, ICMP, ICMPv6, TCP y UDP |
| **Redes nativas** | `socket`, `ipaddress`, `struct`, `ctypes` (`Iphlpapi.dll`) | Sockets de alto rendimiento, mDNS, NetBIOS, LLMNR, SSDP y tabla ARP del kernel |
| **Sistema Windows** | `winreg`, PowerShell (`Get-NetAdapter`, `NetRoute`), `netsh` | Gestión de registro NDIS/TCP, Firewall ICMP y elevación UAC |
| **HTTP auxiliar** | `requests` (`>=2.28.0`) | Soporte para pruebas HTTP y utilidades auxiliares |
=======
| Tecnología | Uso |
|---|---|
| **Python 3.10+** | Lenguaje principal |
| **CustomTkinter** | Interfaz gráfica moderna (tema oscuro) |
| **Scapy** | ARP Spoofing, escaneo LAN, sniffer, DNS Spoofing |
| **Npcap** | Driver de captura de paquetes (Windows) |
| **requests** | Proxy reverso HTTP (forwarding al servidor original) |
| **winreg** | Modificación del registro de Windows (hostname, TTL) |
| **threading / queue** | Concurrencia thread-safe en todas las operaciones de red |
| **socketserver / http.server** | Servidor HTTP embebido para captura de credenciales |

---

## 📁 Estructura del proyecto

```
PhantomIntelligence_v5/
│
├── main.py                     # Punto de entrada. Clase PinguExit (UI principal)
│
├── modulos/                    # Módulos de soporte reutilizables
│   ├── config.py               # Variables globales, estado de hilos, colores de log
│   ├── logger_engine.py        # Motor de logging centralizado (thread-safe)
│   ├── network_core.py         # Funciones base de red: IP, gateway, MAC, ARP scan
│   ├── system_utils.py         # Elevación de privilegios, registro de Windows, sandbox check
│   └── ui_helpers.py           # Componentes UI reutilizables (botones, campos, áreas de texto)
│
├── funciones/                  # Módulos de funcionalidad por pestaña
│   ├── ghost.py                # Ocultación: hostname spoof, TTL, limpieza de rastros
│   ├── arp.py                  # ARP Spoofing con evasión (rate limiting, jitter, OUI)
│   ├── mac.py                  # MAC Spoofing y listado de interfaces
│   ├── scanner.py              # Escáner LAN (ARP scan por rango)
│   ├── ddos.py                 # Ataques de denegación de servicio locales
│   ├── sniffer.py              # Captura de paquetes con filtros BPF
│   ├── dns_spoof.py            # DNS Spoofing MITM (ARP + DNS + HTTP server)
│   ├── universal_proxy.py      # Proxy reverso dinámico con phishlets JSON
│   └── moodle_capture.py       # Servidor HTTP de captura de credenciales
│
├── data/
│   ├── useragents.txt          # Lista de User-Agents para rotación en DDoS HTTP
│   ├── pages/                  # Páginas HTML personalizadas para DNS Spoofing
│   └── phishlets/              # Configuraciones JSON de phishlets
│       ├── moodle.json         # Phishlet para plataformas Moodle
│       └── linkedin.json       # Phishlet para LinkedIn
│
├── requirements.txt            # Dependencias Python
├── .gitignore                  # Exclusiones de Git
└── README.md                   # Este archivo
```
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe

---

## 💻 Requisitos del sistema

<<<<<<< HEAD
- **Sistema operativo:** Windows 10 o Windows 11 (64-bit).
- **Python:** Versión **3.10 o superior**.
- **Privilegios de Administrador:** Necesarios para inyección de paquetes raw, tabla ARP nativa, reglas de Firewall y edición del Registro de Windows.
- **Npcap:** Requerido por Scapy en Windows:
  - Descargar desde [npcap.com](https://npcap.com/#download).
  - Durante la instalación, marcar la opción **"Install Npcap in WinPcap API-compatible Mode"**.
=======
- **Sistema operativo:** Windows 10 / 11 (64-bit)
- **Python:** 3.10 o superior
- **Privilegios:** Administrador (requerido para ARP, DNS, Sniffer, Firewall, registro de Windows)
- **Npcap:** Obligatorio para Scapy en Windows → [Descargar Npcap](https://npcap.com/#download)
  > ⚠️ Al instalar Npcap, activa la opción **"WinPcap API-compatible mode"**
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe

---

## 🚀 Instalación

<<<<<<< HEAD
### 1. Clonar o descargar el proyecto
```bash
git clone https://github.com/tu-usuario/PingSuelto.git
cd PingSuelto
```

### 2. Crear y activar un entorno virtual (recomendado)
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Instalar dependencias
=======
### 1. Clona el repositorio

```bash
git clone https://github.com/tu-usuario/PhantomIntelligence_v5.git
cd PhantomIntelligence_v5
```

### 2. Crea y activa un entorno virtual (recomendado)

```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Instala las dependencias

>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
```bash
pip install -r requirements.txt
```

<<<<<<< HEAD
---

## ▶️ Uso y ejecución

### Opción A: Lanzador silencioso (`launch.bat`)
Haz doble clic sobre **`launch.bat`** o ejecútalo desde terminal:
```cmd
launch.bat
```
Ejecuta `pythonw -B main.py` sin abrir ventana de consola negra y sin generar carpetas `__pycache__`.

### Opción B: Ejecución directa con Python
```powershell
python -B main.py
```
> Para abrir con consola de depuración visible, utiliza `python main.py --debug` o `--console`.  
> Si no se inicia como Administrador, la aplicación solicitará automáticamente elevación UAC.

---

## 🧩 Guía detallada de pestañas

### 🔍 Escáner LAN (`funciones/scanner.py`)
1. Detecta automáticamente el rango CIDR de la interfaz activa; puedes añadir múltiples subredes separadas por comas o usar **`🔄`** para recalcular el rango al cambiar de red.
2. Configura el **Timeout (s)** y pulsa **«🔍 Escanear Red»**:
   - Inicia una captura pasiva en paralelo (`DHCP` puertos 67/68, `mDNS` 5353 y `SSDP` 1900).
   - Realiza escaneo ARP y envía estímulos multicast para despertar dispositivos Wi-Fi en reposo.
   - Deduce el sistema operativo combinando TTL ICMP, puertos sondeados, OUI, firmas DHCP/mDNS/SSDP y hostnames.
   - Resuelve nombres mediante cascada (`mDNS`, `NetBIOS`, `LLMNR`, Reverse DNS y SNMP).
3. Permite filtrar en vivo por IP, MAC, fabricante, hostname o etiqueta, editar el **alias / hostname / notas** de cada equipo y enviarlo con un clic a **ARP**, **MAC** o **Satura**.

### ⚡ ARP (`funciones/arp.py`)
1. Introduce en **Objetivo** una IP, una dirección MAC (seguimiento automático si cambia su IP por DHCP), un hostname o `*` para múltiples objetivos, o utiliza **«☠ Network Kill»** para actuar sobre toda la subred detectada.
2. Pulsa **«🔎 Resolver Objetivo»** para inspeccionar el objetivo en la consola de diagnóstico antes de iniciar.
3. En **«⚙ Configuración Avanzada»** puedes ajustar:
   - **Evasión NIDS / IDS:** Rate Limiting dinámico, Jitter con distribución Poisson, GARP dirigido unicast, Evasión NCSI / Throttling y selección de MAC origen (Blackhole LAA o prefijos OUI).
   - **Blindaje Nativo Windows:** ARP Pinning del gateway mediante `CreateIpNetEntry2` en `Iphlpapi.dll` (sin invocar `netsh`) y supresión de IPv6 mediante Router Advertisement (`Lifetime = 0`).
   - **Anti-Forense y Sigilo:** Modo 100% Pasivo / Reactivo y Registro Volátil en RAM.
4. Al pulsar **«■ Detener»** (o cerrar la ventana), se restauran las tablas ARP, el reenvío IP y se retira el blindaje local.

### 🎭 MAC (`funciones/mac.py`)
1. Selecciona el adaptador en **«🔌 Interfaz de Red»** o pulsa **«🔄 Refrescar Adaptadores»**.
2. Escribe una MAC manual o genera una compatible con el bit **LAA** eligiendo fabricante (`Aleatorio`, `Intel`, `Apple`, `Samsung`, `Cisco`, `VMware`, `VirtualBox`, `Genérico`).
3. Pulsa **«⚡ Aplicar Cambio de MAC»** para actualizar el Registro NDIS y reiniciar brevemente el adaptador, o **«🔄 Restaurar de Fábrica»** para eliminar la entrada personalizada y recuperar la MAC original.

### 👻 GHOST (`funciones/ghost.py`)
- **Telemetría en tiempo real:** Muestra Hostname actual, TTL de red, estado del bloqueo ICMP, estado LLMNR, entorno (físico vs. VM/Sandbox) y existencia de respaldo en disco.
- **Modo Fantasma 1-Clic:** Aplica perfiles coordinados (`Apple MacBook`, `Servidor Ubuntu`, `Impresora HP`, `Router Cisco`, `Windows 11 Corp`) sincronizando Hostname, TTL, parámetros TCP (`TcpWindowSize` / `Tcp1323Opts`) y OUI en la interfaz elegida.
- **Modo Sigilo y Purga:**
  - **🛡️ Sigilo ICMP:** Bloquea o habilita respuestas ICMP Echo (ping) en el Firewall de Windows.
  - **🔇 Silencio LLMNR:** Habilita o deshabilita difusión multicast LLMNR desde el Registro.
  - **🔍 Sandbox Diag:** Analiza indicadores de virtualización o sandbox.
  - **🧹 Purga Forense:** Limpia cachés DNS, tabla ARP, NetBIOS y rastros de red locales.
  - **🔄 Restaurar Todo:** Revierte Hostname, TTL, pila TCP, Firewall ICMP y LLMNR a su estado original guardado en `data/ghost_backup.json`.

### ⚡ Satura (`funciones/stress.py`)
1. Introduce la **IP objetivo** (o cárgala desde el Escáner) y pulsa **🔍** para autodetectar si el destino es `PC`, `Apple iOS` o `Android`, ajustando modo y puertos recomendados.
2. Elige uno de los **15 modos disponibles**:
   - **Perfiles PC:** `PC Slowdown — Modo Extremo (Todos)`, `Tormenta IRQ / DPC`, `Saturar Ancho de Banda`, `Agotar Tabla Sockets`, `UDP Multi-Port (Ralentizar PC)`.
   - **Perfiles Móviles:** `Mobile Stress — Universal (iOS / Android / Radio)`, `Mobile Stress — Apple iOS (iPhone / iPad / mDNS)`, `Mobile Stress — Android (Samsung / Xiaomi / SSDP)`.
   - **Modos clásicos de red:** `UDP Flood`, `TCP Connection Flood`, `Slowloris (Slow HTTP)`, `HTTP GET Flood`, `HTTP POST Flood`, `SYN Flood`, `Ping Flood`.
3. Abre **«⚙️ Ajustes ▾»** para seleccionar perfil objetivo manual, número de hilos (`10`, `25`, `50`, `100` o personalizado), duración automática (`Manual`, `10s`, `30s`, `60s`, `120s`), presets de puerto y rotación de `User-Agent` (`data/useragents.txt`).
4. Supervisa el estado en vivo mediante los indicadores de respuesta L2 (`SendARP`), paquetes por segundo (`PPS`), ancho de banda (`MB/s` / `Mb/s`) y contador total.

---

## 💾 Base de datos y archivos de datos

### Base de datos de dispositivos (`data/devices.json`)
Almacena en formato JSON los equipos descubiertos por el escáner para conservar alias, notas e historial entre sesiones:

```json
{
  "00:11:22:33:44:55": {
    "mac": "00:11:22:33:44:55",
    "ip": "192.168.1.50",
    "os": "Windows",
    "hostname": "PC-EJEMPLO",
    "fabricante": "Intel",
    "rol": "Dispositivo",
    "alias": "Equipo de pruebas",
    "notas": "",
    "first_seen": "2026-01-01 10:00:00",
    "last_seen": "2026-01-01 10:05:00",
    "os_conf": 90,
    "os_source": "Puertos SMB+RPC (445+135)",
    "hostname_source": "DNS/mDNS/NetBIOS"
  }
}
```

> Tanto `data/ghost_backup.json`, `data/devices.json.bak` como `logs/` están excluidos en `.gitignore` para no exponer información local de tu equipo al subir cambios a un repositorio.
=======
### 4. Instala Npcap

Descarga e instala Npcap desde [https://npcap.com/#download](https://npcap.com/#download).
Activa **"WinPcap API-compatible mode"** durante la instalación.

---

## ▶️ Uso

Ejecuta el programa como **Administrador**:

```bash
python main.py
```

> La propia aplicación intentará auto-elevarse al iniciar mediante UAC (ShellExecuteW con `runas`). Si no lo hace automáticamente, ejecútala con clic derecho → *Ejecutar como administrador*.

La interfaz se abrirá con 8 pestañas. Selecciona el módulo que necesitas y sigue los controles en pantalla.

---

## 🧩 Módulos funcionales

### 👻 GHOST — Ocultación
- **Spoofear Hostname:** Cambia el nombre del equipo en el registro de Windows.
- **Emular TTL Linux:** Fija el DefaultTTL a 64 (los escáneres externos lo detectan como Linux).
- **Limpiar Rastros:** Flush DNS, borra tabla ARP, reinicia NetBIOS.
- **Restaurar Originales:** Revierte hostname y TTL a los valores previos a la ejecución.

### ⚡ ARP Spoofing
1. Introduce la **IP de la víctima** y el **Gateway** (se autodetecta).
2. Ajusta el intervalo, activa el rate limiting dinámico y el jitter aleatorio.
3. Elige opcionalmente spoofear el fabricante MAC (Apple, Samsung, Genérico).
4. Pulsa **▶ Iniciar ARP Spoof** → Pulsa **■ Detener + Restaurar** para limpiar.

### 🎭 MAC Spoofing
1. Introduce el nombre exacto de la interfaz (usa *📋 Listar Interfaces* si no lo sabes).
2. Escribe la MAC manualmente o genera una aleatoria por fabricante.
3. Pulsa **Aplicar MAC**.

### 🔍 Escáner LAN
1. El rango de red se autodetecta (ej. `192.168.1.0/24`).
2. Ajusta el timeout y pulsa **🔍 Escanear red**.
3. El resultado muestra IP, MAC y fabricante de cada dispositivo.

### 💥 DDoS Local
> ⚠️ Solo para entornos de laboratorio autorizados. Los modos SYN/UDP/Ping requieren Npcap.

1. Introduce la IP objetivo y el puerto.
2. Configura los hilos (1-1000) y el modo de ataque.
3. Activa la **Rotación U-A** para los modos HTTP.
4. Pulsa **▶ Lanzar DDoS** → **■ Detener** para parar.

### 📡 Sniffer
1. Escribe un filtro BPF o usa los presets (HTTP, DNS, HTTPS, ARP, Todo).
2. Pulsa **▶ Iniciar captura** → el contador de paquetes se actualiza en tiempo real.
3. Pulsa **■ Detener** para finalizar la captura.

### 🌐 DNS Spoofing
1. Introduce el **dominio** a interceptar (ej. `moodle.instituto.es`, sin `https://`).
2. Introduce la **IP de la víctima** (ej. `192.168.1.50`).
3. Selecciona la **página falsa** a mostrar (Moodle, Google, Login genérico, o archivos `.html` de `data/pages/`).
4. Pulsa **Iniciar Ataque DNS** → el sistema activa automáticamente:
   - **ARP Spoofing** bidireccional sobre la víctima
   - **IP Forwarding** (la víctima no pierde internet)
   - **DNS Spoofing** (intercepta las peticiones del dominio y responde con tu IP)
   - **Servidor HTTP** en puerto 80 (sirve la página falsa)
5. Las credenciales capturadas se guardan en `logs/dns_capturas.txt`.
6. Pulsa **Detener Todo** para restaurar ARP y parar todos los servicios.

### 🪤 CAPTURA (Proxy Reverso)
1. Introduce la URL real a clonar (ej. `https://moodle.ejemplo.com`).
2. Selecciona el phishlet JSON correspondiente (Moodle, LinkedIn…).
3. Pulsa **🎓 Activar Proxy Dinámico** → el proxy intercepta credenciales y cookies.
4. Los datos capturados se guardan en `logs/tokens.txt` y `logs/cookies.txt`.
---

## ⚙️ Configuración

### Phishlets personalizados

Los phishlets son archivos JSON ubicados en `data/phishlets/`. Puedes añadir el tuyo propio con este formato:

```json
{
    "name": "NombreDelServicio",
    "intercept_domains": ["palabra-clave-del-dominio"],
    "username_fields": ["nombre_campo_usuario"],
    "password_fields": ["nombre_campo_contraseña"]
}
```

### Proxy HTTPS (opcional)

Para activar el proxy en modo HTTPS necesitas un certificado SSL:

```
data/cert.pem    ← Certificado
data/key.pem     ← Clave privada
```

Puedes generar un certificado autofirmado con OpenSSL:

```bash
openssl req -x509 -newkey rsa:4096 -keyout data/key.pem -out data/cert.pem -days 365 -nodes
```

### User-Agents personalizados

Edita `data/useragents.txt` para añadir o cambiar los User-Agents usados en los modos DDoS HTTP. Un User-Agent por línea.

---

## 🗺 Roadmap

- [ ] Exportación de capturas del sniffer a `.pcap`
- [ ] Soporte de phishlets con captura de tokens OAuth / Bearer
- [ ] Modo HTTPS nativo en el proxy sin cert externo (certificado autofirmado auto-generado)
- [ ] Detección automática de interfaces de red para ARP y sniffer
- [ ] Dashboard de estadísticas en tiempo real (paquetes/s, bytes interceptados)
- [ ] Empaquetado como ejecutable `.exe` con PyInstaller
- [ ] Soporte experimental para Linux/macOS
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe

---

## ⚖️ Aviso legal

<<<<<<< HEAD
Esta herramienta ha sido desarrollada con fines **educativos, de investigación y de auditoría de seguridad en redes propias o entornos debidamente autorizados**.  
El uso indebido de las funcionalidades de red contra equipos, infraestructuras o redes sin consentimiento explícito del propietario es responsabilidad exclusiva del usuario.
=======
> **Esta herramienta está diseñada exclusivamente para uso en entornos de laboratorio, redes propias o redes en las que se disponga de autorización expresa por escrito.**
>
> El uso de esta herramienta contra sistemas o redes sin autorización es **ilegal** y puede acarrear responsabilidades penales y civiles según la legislación vigente.
>
> El autor no se hace responsable del uso indebido de este software.

---

## 👤 Autor / Créditos

Desarrollado como proyecto educativo de ciberseguridad.

- **Repositorio:** [github.com/tu-usuario/PhantomIntelligence_v5](https://github.com/tu-usuario/PhantomIntelligence_v5)
- **Contacto:** tu-email@ejemplo.com

---

## 📄 Licencia

Este proyecto se distribuye bajo la licencia **MIT**.

```
MIT License

Copyright (c) 2025

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
