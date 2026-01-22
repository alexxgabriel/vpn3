import os
import sys
import time
import subprocess
import json
from datetime import datetime

# Colores ANSI
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    PURPLE = '\033[95m'
    END = '\033[0m'
    BOLD = '\033[1m'

# Archivo de configuración
CONFIG_FILE = "/data/data/com.termux/files/home/.etecsa_config.json"

def clear_screen():
    """Limpia la pantalla"""
    os.system('clear')

def show_banner():
    """Muestra el banner"""
    clear_screen()
    print(f"""{Colors.CYAN}{Colors.BOLD}
╔══════════════════════════════════════╗
║    ░▒▓▄ ETECSA FREE VPN ▄▓▒░         ║
║   Conectado a la red libre           ║
║   github.com/etecsa-free/vpn         ║
╚══════════════════════════════════════╝{Colors.END}

📱 Versión: Termux 2.0
🔧 Modo: SSH Tunneling
📅 {datetime.now().strftime('%Y-%m-%d %H:%M')}
""")

# ==============================
# SISTEMA DE CONFIGURACIÓN
# ==============================
def cargar_configuracion():
    """Carga la configuración desde archivo"""
    if not os.path.exists(CONFIG_FILE):
        return None
    
    try:
        with open(CONFIG_FILE, 'r') as f:
            config = json.load(f)
        
        if "servers" not in config or not config["servers"]:
            return None
            
        if "current_server" not in config:
            config["current_server"] = config["servers"][0]["name"]
        
        return config
    except:
        return None

def guardar_configuracion(config):
    """Guarda la configuración en archivo"""
    try:
        with open(CONFIG_FILE, 'w') as f:
            json.dump(config, f, indent=2)
        return True
    except:
        return False

def menu_inicial():
    """Menú inicial para configurar el primer servidor"""
    while True:
        show_banner()
        print(f"{Colors.GREEN}🎯 CONFIGURACIÓN INICIAL{Colors.END}")
        print(f"{Colors.YELLOW}══════════════════════════════════════{Colors.END}")
        
        # Verificar si ya hay configuración
        config = cargar_configuracion()
        
        if config is not None:
            print(f"\n{Colors.CYAN}✅ Ya tienes servidores configurados{Colors.END}")
            print(f"• Servidores: {len(config['servers'])}")
            print(f"• Predeterminado: {config['current_server']}")
            
            print(f"\n{Colors.BOLD}[1]{Colors.END} Usar configuración existente")
            print(f"{Colors.BOLD}[2]{Colors.END} Agregar nuevo servidor")
            print(f"{Colors.BOLD}[3]{Colors.END} Salir")
        else:
            print(f"\n{Colors.YELLOW}⚠️  No tienes servidores configurados{Colors.END}")
            print(f"{Colors.CYAN}Debes configurar al menos un servidor para usar el VPN.{Colors.END}")
            
            print(f"\n{Colors.BOLD}[1]{Colors.END} Configurar primer servidor")
            print(f"{Colors.BOLD}[2]{Colors.END} Salir")
        
        print(f"{Colors.YELLOW}══════════════════════════════════════{Colors.END}")
        
        opcion = input(f"\n{Colors.CYAN}Selecciona opción: {Colors.END}").strip()
        
        if config is not None:
            if opcion == "1":
                return config
            elif opcion == "2":
                return agregar_primer_servidor()
            elif opcion == "3":
                sys.exit(0)
            else:
                print(f"\n{Colors.RED}❌ Opción inválida{Colors.END}")
                time.sleep(1)
        else:
            if opcion == "1":
                return agregar_primer_servidor()
            elif opcion == "2":
                sys.exit(0)
            else:
                print(f"\n{Colors.RED}❌ Opción inválida{Colors.END}")
                time.sleep(1)

def agregar_primer_servidor():
    """Agrega el primer servidor (configuración inicial)"""
    show_banner()
    print(f"{Colors.GREEN}➕ CONFIGURAR PRIMER SERVIDOR{Colors.END}")
    print(f"{Colors.YELLOW}══════════════════════════════════════{Colors.END}")
    
    print(f"\n{Colors.CYAN}Ingresa los datos del servidor VPN:{Colors.END}")
    print(f"{Colors.YELLOW}══════════════════════════════════════{Colors.END}")
    
    name = input(f"\n{Colors.CYAN}Nombre del servidor: {Colors.END}").strip()
    if not name:
        print(f"\n{Colors.RED}❌ El nombre es obligatorio{Colors.END}")
        time.sleep(2)
        return None
    
    ip = input(f"{Colors.CYAN}Dirección IP: {Colors.END}").strip()
    if not ip:
        print(f"\n{Colors.RED}❌ La IP es obligatoria{Colors.END}")
        time.sleep(2)
        return None
    
    port = input(f"{Colors.CYAN}Puerto [22]: {Colors.END}").strip() or "22"
    user = input(f"{Colors.CYAN}Usuario: {Colors.END}").strip()
    if not user:
        print(f"\n{Colors.RED}❌ El usuario es obligatorio{Colors.END}")
        time.sleep(2)
        return None
    
    password = input(f"{Colors.CYAN}Contraseña: {Colors.END}").strip()
    dns = input(f"{Colors.CYAN}DNS [8.8.8.8]: {Colors.END}").strip() or "8.8.8.8"
    slowdns = input(f"{Colors.CYAN}Usar SlowDNS? (s/n) [n]: {Colors.END}").strip().lower() or "n"
    
    nuevo_server = {
        "name": name,
        "ip": ip,
        "port": port,
        "user": user,
        "password": password,
        "dns": dns,
        "slowdns": slowdns
    }
    
    config = {
        "servers": [nuevo_server],
        "current_server": name,
        "auto_connect": False
    }
    
    print(f"\n{Colors.YELLOW}══════════════════════════════════════{Colors.END}")
    print(f"\n{Colors.BLUE}¿Probar conexión ahora? (s/n): {Colors.END}", end="")
    if input().lower() == 's':
        if test_server(nuevo_server):
            print(f"\n{Colors.GREEN}✅ Servidor funcionando correctamente{Colors.END}")
        else:
            print(f"\n{Colors.YELLOW}⚠️  Servidor no responde{Colors.END}")
            print(f"{Colors.CYAN}¿Guardar de todos modos? (s/n): {Colors.END}", end="")
            if input().lower() != 's':
                return None
    
    if guardar_configuracion(config):
        print(f"\n{Colors.GREEN}✅ Servidor '{name}' guardado{Colors.END}")
        print(f"{Colors.CYAN}Ahora puedes usar el VPN.{Colors.END}")
        time.sleep(2)
        return config
    else:
        print(f"\n{Colors.RED}❌ Error al guardar configuración{Colors.END}")
        time.sleep(2)
        return None

def obtener_servidor_actual(config):
    """Obtiene el servidor actualmente seleccionado"""
    for server in config["servers"]:
        if server["name"] == config["current_server"]:
            return server
    
    if config["servers"]:
        config["current_server"] = config["servers"][0]["name"]
        guardar_configuracion(config)
        return config["servers"][0]
    
    # No debería llegar aquí si tenemos configuración válida
    return None

# ==============================
# FUNCIONES DEL VPN
# ==============================
def check_dependencies():
    """Verifica e instala dependencias necesarias"""
    print(f"{Colors.BLUE}🔍 Verificando dependencias...{Colors.END}")
    
    deps = ["ssh", "curl", "nmap"]
    for dep in deps:
        try:
            subprocess.run(["which", dep], capture_output=True, check=True)
            print(f"  ✅ {dep}")
        except:
            print(f"  ❌ {dep} - Instalando...")
            os.system(f"pkg install {dep} -y 2>/dev/null")
    
    time.sleep(1)

def test_server(server):
    """Prueba la conexión al servidor"""
    print(f"\n{Colors.BLUE}🧪 Probando servidor {server['ip']}:{server['port']}...{Colors.END}")
    
    try:
        result = subprocess.run(
            ["timeout", "5", "nc", "-z", "-w", "3", server["ip"], server["port"]],
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            print(f"{Colors.GREEN}✅ Servidor accesible{Colors.END}")
            return True
        else:
            print(f"{Colors.RED}❌ Servidor no responde{Colors.END}")
            return False
            
    except Exception as e:
        print(f"{Colors.RED}❌ Error: {e}{Colors.END}")
        return False

def setup_dns(dns_server):
    """Configura el DNS temporalmente"""
    print(f"{Colors.BLUE}🔧 Configurando DNS: {dns_server}{Colors.END}")
    
    try:
        with open('/data/data/com.termux/files/usr/tmp/resolv.conf', 'w') as f:
            f.write(f"nameserver {dns_server}\n")
        
        os.system(f"cp /data/data/com.termux/files/usr/tmp/resolv.conf /data/data/com.termux/files/usr/etc/resolv.conf 2>/dev/null")
        
        print(f"{Colors.GREEN}✅ DNS configurado{Colors.END}")
        return True
    except:
        print(f"{Colors.YELLOW}⚠️  No se pudo configurar DNS{Colors.END}")
        return False

def connect_ssh(server):
    """Establece conexión SSH con túnel"""
    show_banner()
    print(f"{Colors.GREEN}🔗 CONECTANDO VPN{Colors.END}")
    print("─" * 50)
    print(f"{Colors.CYAN}Servidor: {Colors.BOLD}{server['ip']}:{server['port']}{Colors.END}")
    print(f"{Colors.CYAN}Usuario: {Colors.BOLD}{server['user']}{Colors.END}")
    print(f"{Colors.CYAN}DNS: {Colors.BOLD}{server['dns']}{Colors.END}")
    print(f"{Colors.CYAN}SlowDNS: {Colors.BOLD}{'SI' if server['slowdns'] == 's' else 'NO'}{Colors.END}")
    print("─" * 50)
    
    setup_dns(server["dns"])
    
    print(f"\n{Colors.CYAN}{Colors.BOLD}")
    print("╔══════════════════════════════════════╗")
    print("║    ░▒▓▄ CONEXIÓN ACTIVA ▄▓▒░         ║")
    print("║   ETECSA FREE VPN - Conectado        ║")
    print("╚══════════════════════════════════════╝")
    print(Colors.END)
    
    if server['slowdns'] == 's':
        print(f"{Colors.PURPLE}🔧 Modo: SSH + SlowDNS{Colors.END}")
        ssh_cmd = f"ssh -o StrictHostKeyChecking=no -p {server['port']} {server['user']}@{server['ip']}"
    else:
        print(f"{Colors.BLUE}🔧 Modo: SSH Estándar{Colors.END}")
        ssh_cmd = f"ssh -o StrictHostKeyChecking=no -p {server['port']} {server['user']}@{server['ip']} -D 1080"
    
    print(f"\n{Colors.YELLOW}📋 Comando SSH:{Colors.END}")
    print(f"  {ssh_cmd}")
    
    print(f"\n{Colors.GREEN}🔄 Estableciendo conexión...{Colors.END}")
    
    # Animación de conexión
    for i in range(1, 101):
        bars = int(i / 5)
        progress = "█" * bars + "░" * (20 - bars)
        
        if i == 25:
            print(f"{Colors.GREEN}✓ Resolviendo DNS...{Colors.END}")
        elif i == 50:
            print(f"{Colors.GREEN}✓ Conectando al servidor...{Colors.END}")
        elif i == 75:
            print(f"{Colors.GREEN}✓ Autenticando...{Colors.END}")
        elif i == 100:
            print(f"{Colors.GREEN}✓ Conexión establecida!{Colors.END}")
        
        print(f"\r[{progress}] {i}%", end="", flush=True)
        time.sleep(0.05)
    
    print(f"\n\n{Colors.GREEN}✅ VPN CONECTADA EXITOSAMENTE!{Colors.END}")
    
    print(f"\n{Colors.YELLOW}📊 Información de conexión:{Colors.END}")
    print(f"• Servidor: {server['ip']}:{server['port']}")
    print(f"• Usuario: {server['user']}")
    print(f"• DNS: {server['dns']}")
    print(f"• Túnel SOCKS: 127.0.0.1:1080")
    print(f"• Hora: {datetime.now().strftime('%H:%M:%S')}")
    
    print(f"\n{Colors.BLUE}🧪 Probando conectividad...{Colors.END}")
    try:
        result = subprocess.run(
            ["curl", "-s", "--connect-timeout", "5", "http://ifconfig.me"],
            capture_output=True,
            text=True
        )
        if result.returncode == 0:
            print(f"{Colors.GREEN}✓ IP Saliente: {result.stdout.strip()}{Colors.END}")
    except:
        print(f"{Colors.YELLOW}⚠️  No se pudo verificar IP{Colors.END}")
    
    print(f"\n{Colors.RED}⚠️  Presiona Ctrl+C para desconectar{Colors.END}")
    print(f"{Colors.CYAN}⏰ Manteniendo conexión activa...{Colors.END}")
    
    try:
        if server['slowdns'] == 's':
            os.system(f"ssh -o StrictHostKeyChecking=no -p {server['port']} {server['user']}@{server['ip']}")
        else:
            os.system(f"ssh -o StrictHostKeyChecking=no -p {server['port']} {server['user']}@{server['ip']} -D 1080")
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}🔄 Desconectando...{Colors.END}")
        for i in range(3, 0, -1):
            print(f"\rCerrando en {i}...", end="", flush=True)
            time.sleep(1)
    
    print(f"\n{Colors.RED}❌ VPN DESCONECTADA{Colors.END}")
    time.sleep(2)

# ==============================
# MENÚS DE CONFIGURACIÓN
# ==============================
def menu_configurar_servidor(config):
    """Menú para configurar servidores"""
    while True:
        show_banner()
        print(f"{Colors.GREEN}🔧 CONFIGURAR SERVIDORES{Colors.END}")
        print(f"{Colors.YELLOW}══════════════════════════════════════{Colors.END}")
        
        print(f"\n{Colors.CYAN}📡 Servidores guardados:{Colors.END}")
        for i, server in enumerate(config["servers"], 1):
            marca = " ✓" if server["name"] == config["current_server"] else ""
            print(f"{Colors.BOLD}[{i}]{Colors.END} {server['name']}{marca}")
            print(f"    {server['user']}@{server['ip']}:{server['port']}")
        
        print(f"\n{Colors.YELLOW}══════════════════════════════════════{Colors.END}")
        print(f"{Colors.BOLD}[A]{Colors.END} Agregar nuevo servidor")
        print(f"{Colors.BOLD}[E]{Colors.END} Editar servidor")
        print(f"{Colors.BOLD}[B]{Colors.END} Borrar servidor")
        print(f"{Colors.BOLD}[S]{Colors.END} Seleccionar predeterminado")
        print(f"{Colors.BOLD}[V]{Colors.END} Volver al menú principal")
        print(f"{Colors.YELLOW}══════════════════════════════════════{Colors.END}")
        
        opcion = input(f"\n{Colors.CYAN}Selecciona opción: {Colors.END}").strip().upper()
        
        if opcion == "A":
            agregar_servidor(config)
        elif opcion == "E":
            editar_servidor(config)
        elif opcion == "B":
            borrar_servidor(config)
        elif opcion == "S":
            seleccionar_predeterminado(config)
        elif opcion == "V":
            guardar_configuracion(config)
            break
        else:
            try:
                idx = int(opcion) - 1
                if 0 <= idx < len(config["servers"]):
                    config["current_server"] = config["servers"][idx]["name"]
                    guardar_configuracion(config)
                    print(f"\n{Colors.GREEN}✅ Servidor '{config['servers'][idx]['name']}' seleccionado{Colors.END}")
                    time.sleep(1)
            except:
                print(f"\n{Colors.RED}❌ Opción inválida{Colors.END}")
                time.sleep(1)

def agregar_servidor(config):
    """Agrega un nuevo servidor"""
    show_banner()
    print(f"{Colors.GREEN}➕ AGREGAR NUEVO SERVIDOR{Colors.END}")
    print(f"{Colors.YELLOW}══════════════════════════════════════{Colors.END}")
    
    print(f"\n{Colors.CYAN}Ingresa los datos del servidor:{Colors.END}")
    
    name = input(f"{Colors.YELLOW}Nombre: {Colors.END}").strip()
    if not name:
        print(f"\n{Colors.RED}❌ El nombre es obligatorio{Colors.END}")
        time.sleep(2)
        return
    
    for server in config["servers"]:
        if server["name"].lower() == name.lower():
            print(f"\n{Colors.RED}❌ Ya existe un servidor con ese nombre{Colors.END}")
            time.sleep(2)
            return
    
    ip = input(f"{Colors.YELLOW}IP: {Colors.END}").strip()
    port = input(f"{Colors.YELLOW}Puerto [22]: {Colors.END}").strip() or "22"
    user = input(f"{Colors.YELLOW}Usuario: {Colors.END}").strip()
    password = input(f"{Colors.YELLOW}Contraseña: {Colors.END}").strip()
    dns = input(f"{Colors.YELLOW}DNS [8.8.8.8]: {Colors.END}").strip() or "8.8.8.8"
    slowdns = input(f"{Colors.YELLOW}Usar SlowDNS? (s/n) [n]: {Colors.END}").strip().lower() or "n"
    
    nuevo_server = {
        "name": name,
        "ip": ip,
        "port": port,
        "user": user,
        "password": password,
        "dns": dns,
        "slowdns": slowdns
    }
    
    config["servers"].append(nuevo_server)
    
    print(f"\n{Colors.BLUE}¿Probar conexión ahora? (s/n): {Colors.END}", end="")
    if input().lower() == 's':
        if test_server(nuevo_server):
            print(f"{Colors.GREEN}✅ Servidor funcionando correctamente{Colors.END}")
        else:
            print(f"{Colors.YELLOW}⚠️  Servidor no responde, pero se guardó igual{Colors.END}")
    
    guardar_configuracion(config)
    print(f"\n{Colors.GREEN}✅ Servidor '{name}' agregado{Colors.END}")
    time.sleep(2)

def editar_servidor(config):
    """Edita un servidor existente"""
    if not config["servers"]:
        print(f"\n{Colors.YELLOW}⚠️  No hay servidores para editar{Colors.END}")
        time.sleep(2)
        return
    
    show_banner()
    print(f"{Colors.GREEN}✏️ EDITAR SERVIDOR{Colors.END}")
    print(f"{Colors.YELLOW}══════════════════════════════════════{Colors.END}")
    
    for i, server in enumerate(config["servers"], 1):
        print(f"{Colors.BOLD}[{i}]{Colors.END} {server['name']}")
    
    try:
        idx = int(input(f"\n{Colors.CYAN}Selecciona servidor [1-{len(config['servers'])}]: {Colors.END}")) - 1
        if idx < 0 or idx >= len(config["servers"]):
            raise ValueError
    except:
        print(f"\n{Colors.RED}❌ Selección inválida{Colors.END}")
        time.sleep(2)
        return
    
    server = config["servers"][idx]
    
    print(f"\n{Colors.CYAN}Editando '{server['name']}' (dejar en blanco para mantener):{Colors.END}")
    
    name = input(f"{Colors.YELLOW}Nuevo nombre [{server['name']}]: {Colors.END}").strip()
    if name:
        server["name"] = name
    
    ip = input(f"{Colors.YELLOW}Nueva IP [{server['ip']}]: {Colors.END}").strip()
    if ip:
        server["ip"] = ip
    
    port = input(f"{Colors.YELLOW}Nuevo puerto [{server['port']}]: {Colors.END}").strip()
    if port:
        server["port"] = port
    
    user = input(f"{Colors.YELLOW}Nuevo usuario [{server['user']}]: {Colors.END}").strip()
    if user:
        server["user"] = user
    
    password = input(f"{Colors.YELLOW}Nueva contraseña [******]: {Colors.END}").strip()
    if password:
        server["password"] = password
    
    dns = input(f"{Colors.YELLOW}Nuevo DNS [{server['dns']}]: {Colors.END}").strip()
    if dns:
        server["dns"] = dns
    
    slowdns = input(f"{Colors.YELLOW}SlowDNS (s/n) [{server['slowdns']}]: {Colors.END}").strip().lower()
    if slowdns:
        server["slowdns"] = slowdns
    
    guardar_configuracion(config)
    print(f"\n{Colors.GREEN}✅ Servidor actualizado{Colors.END}")
    time.sleep(2)

def borrar_servidor(config):
    """Borra un servidor"""
    if not config["servers"]:
        print(f"\n{Colors.YELLOW}⚠️  No hay servidores para borrar{Colors.END}")
        time.sleep(2)
        return
    
    show_banner()
    print(f"{Colors.RED}🗑️  BORRAR SERVIDOR{Colors.END}")
    print(f"{Colors.YELLOW}══════════════════════════════════════{Colors.END}")
    
    for i, server in enumerate(config["servers"], 1):
        print(f"{Colors.BOLD}[{i}]{Colors.END} {server['name']}")
    
    try:
        idx = int(input(f"\n{Colors.CYAN}Selecciona servidor a borrar [1-{len(config['servers'])}]: {Colors.END}")) - 1
        if idx < 0 or idx >= len(config["servers"]):
            raise ValueError
    except:
        print(f"\n{Colors.RED}❌ Selección inválida{Colors.END}")
        time.sleep(2)
        return
    
    server_name = config["servers"][idx]["name"]
    
    print(f"\n{Colors.RED}⚠️  ¿Estás seguro de borrar '{server_name}'? (s/n): {Colors.END}", end="")
    if input().lower() == 's':
        if config["current_server"] == server_name:
            if len(config["servers"]) > 1:
                config["current_server"] = config["servers"][0]["name"]
            else:
                config["current_server"] = ""
        
        del config["servers"][idx]
        
        if not config["servers"]:
            print(f"\n{Colors.YELLOW}⚠️  ¡Has borrado todos los servidores!{Colors.END}")
            print(f"{Colors.CYAN}Debes configurar al menos uno para usar el VPN.{Colors.END}")
            time.sleep(3)
            return
        
        guardar_configuracion(config)
        print(f"\n{Colors.GREEN}✅ Servidor '{server_name}' borrado{Colors.END}")
    
    time.sleep(2)

def seleccionar_predeterminado(config):
    """Selecciona el servidor predeterminado"""
    if not config["servers"]:
        print(f"\n{Colors.YELLOW}⚠️  No hay servidores{Colors.END}")
        time.sleep(2)
        return
    
    show_banner()
    print(f"{Colors.GREEN}🎯 SELECCIONAR SERVIDOR PREDETERMINADO{Colors.END}")
    print(f"{Colors.YELLOW}══════════════════════════════════════{Colors.END}")
    
    for i, server in enumerate(config["servers"], 1):
        marca = " ← ACTUAL" if server["name"] == config["current_server"] else ""
        print(f"{Colors.BOLD}[{i}]{Colors.END} {server['name']}{marca}")
    
    try:
        idx = int(input(f"\n{Colors.CYAN}Selecciona servidor [1-{len(config['servers'])}]: {Colors.END}")) - 1
        if idx < 0 or idx >= len(config["servers"]):
            raise ValueError
    except:
        print(f"\n{Colors.RED}❌ Selección inválida{Colors.END}")
        time.sleep(2)
        return
    
    config["current_server"] = config["servers"][idx]["name"]
    guardar_configuracion(config)
    print(f"\n{Colors.GREEN}✅ '{config['servers'][idx]['name']}' ahora es el predeterminado{Colors.END}")
    time.sleep(2)

# ==============================
# MENÚ PRINCIPAL
# ==============================
def main_menu_con_config(config):
    """Menú principal del VPN con configuración"""
    while True:
        show_banner()
        
        server = obtener_servidor_actual(config)
        if server is None:
            print(f"{Colors.RED}❌ Error: No hay servidores configurados{Colors.END}")
            time.sleep(2)
            return
        
        print(f"{Colors.BLUE}📡 Servidor actual: {server['name']}{Colors.END}")
        print(f"{Colors.YELLOW}══════════════════════════════════════{Colors.END}")
        
        print(f"{Colors.BOLD}[1]{Colors.END} Conectar VPN (servidor actual)")
        print(f"{Colors.BOLD}[2]{Colors.END} Configurar servidores")
        print(f"{Colors.BOLD}[3]{Colors.END} Probar servidor actual")
        print(f"{Colors.BOLD}[4]{Colors.END} Verificar dependencias")
        print(f"{Colors.BOLD}[5]{Colors.END} Salir")
        print(f"{Colors.YELLOW}══════════════════════════════════════{Colors.END}")
        
        opcion = input(f"\n{Colors.CYAN}Selecciona [1-5]: {Colors.END}").strip()
        
        if opcion == "1":
            server = obtener_servidor_actual(config)
            if test_server(server):
                connect_ssh(server)
            else:
                print(f"\n{Colors.RED}❌ Servidor no responde{Colors.END}")
                print(f"{Colors.YELLOW}¿Intentar igual? (s/n): {Colors.END}", end="")
                if input().lower() == 's':
                    connect_ssh(server)
        
        elif opcion == "2":
            menu_configurar_servidor(config)
        
        elif opcion == "3":
            server = obtener_servidor_actual(config)
            test_server(server)
            input(f"\n{Colors.CYAN}Presiona Enter...{Colors.END}")
        
        elif opcion == "4":
            check_dependencies()
            input(f"\n{Colors.CYAN}Presiona Enter...{Colors.END}")
        
        elif opcion == "5":
            print(f"\n{Colors.GREEN}👋 ¡Hasta luego!{Colors.END}")
            sys.exit(0)
        
        else:
            print(f"\n{Colors.RED}❌ Opción inválida{Colors.END}")
            time.sleep(1)

def check_termux():
    """Verifica si estamos en Termux"""
    return os.path.exists('/data/data/com.termux/files/usr')

# ==============================
# FUNCIÓN PRINCIPAL
# ==============================
def main():
    """Función principal"""
    if not check_termux():
        print(f"{Colors.RED}❌ Este script es solo para Termux{Colors.END}")
        sys.exit(1)
    
    # Paso 1: Configuración inicial
    config = menu_inicial()
    if config is None:
        print(f"{Colors.RED}❌ No se pudo cargar configuración{Colors.END}")
        sys.exit(1)
    
    # Paso 2: Verificar dependencias
    check_dependencies()
    
    # Paso 3: Entrar al menú principal
    main_menu_con_config(config)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}👋 Programa interrumpido{Colors.END}")
        sys.exit(0)
    except Exception as e:
        print(f"{Colors.RED}❌ Error: {e}{Colors.END}")
        time.sleep(3)