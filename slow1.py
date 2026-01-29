#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VPN FREE DNS - Para servidores con: IP/Server, Puerto, User, Password, NS, DNS, Public Key
"""

import os
import sys
import json
import time
import subprocess
import socket
import threading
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
    UNDERLINE = '\033[4m'

CONFIG_FILE = "/data/data/com.termux/files/home/.free_dns_vpn.json"

def clear_screen():
    os.system('clear')

def show_banner():
    clear_screen()
    print(f"""{Colors.CYAN}{Colors.BOLD}
╔══════════════════════════════════════╗
║        FREE DNS TUNNEL VPN           ║
║   Conecta con servidores gratuitos   ║
╚══════════════════════════════════════╝{Colors.END}

📱 Termux • 🤖 Android
🔧 Usa todos los datos del servidor
📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
""")

# ==============================
# FUNCIONES DE INSTALACIÓN
# ==============================
def instalar_dependencias():
    """Instala todas las dependencias necesarias"""
    show_banner()
    print(f"{Colors.BLUE}📦 INSTALANDO DEPENDENCIAS{Colors.END}")
    print(f"{Colors.YELLOW}══════════════════════════════════════{Colors.END}")
    
    # Actualizar paquetes primero
    print(f"\n{Colors.CYAN}🔄 Actualizando paquetes...{Colors.END}")
    os.system("pkg update -y 2>/dev/null && pkg upgrade -y 2>/dev/null")
    
    # Lista de herramientas necesarias
    herramientas = [
        "curl", "nmap", "git", "wget",
        "microsocks", "openssh", "iproute2"
    ]
    
    print(f"\n{Colors.CYAN}🔧 Instalando herramientas...{Colors.END}")
    for herramienta in herramientas:
        if os.system(f"which {herramienta} 2>/dev/null") != 0:
            print(f"  📥 Instalando {herramienta}...")
            os.system(f"pkg install {herramienta} -y 2>/dev/null")
            if os.system(f"which {herramienta} 2>/dev/null") == 0:
                print(f"  ✅ {herramienta}")
            else:
                print(f"  ❌ {herramienta} (falló)")
    
    # Instalar dns2tcp (el más importante)
    print(f"\n{Colors.CYAN}🚀 Instalando dns2tcp...{Colors.END}")
    
    if os.system("which dns2tcp 2>/dev/null") != 0:
        print("  📥 Descargando dns2tcp...")
        
        # Intentar varias fuentes
        fuentes = [
            "https://raw.githubusercontent.com/rixon-cochi/SF/main/dns2tcp",
            "https://raw.githubusercontent.com/alex-sector/dns2tcp/master/client/dns2tcpc"
        ]
        
        for fuente in fuentes:
            print(f"  🔗 Probando {fuente.split('/')[-2]}...")
            resultado = os.system(f"wget {fuente} -O /data/data/com.termux/files/usr/bin/dns2tcp 2>/dev/null")
            if resultado == 0:
                os.system("chmod +x /data/data/com.termux/files/usr/bin/dns2tcp 2>/dev/null")
                break
        
        # Verificar si se instaló
        if os.system("which dns2tcp 2>/dev/null") == 0:
            print(f"  ✅ dns2tcp instalado")
        else:
            print(f"  ❌ No se pudo instalar dns2tcp")
            print(f"  💡 Instala manualmente: pkg install dns2tcp")
    
    print(f"\n{Colors.GREEN}✅ Todas las dependencias instaladas{Colors.END}")
    time.sleep(2)

# ==============================
# FUNCIONES DE CONFIGURACIÓN
# ==============================
def cargar_configuracion():
    """Carga la configuración desde archivo"""
    if not os.path.exists(CONFIG_FILE):
        return {"servers": [], "current_server": ""}
    
    try:
        with open(CONFIG_FILE, 'r') as f:
            return json.load(f)
    except:
        return {"servers": [], "current_server": ""}

def guardar_configuracion(config):
    """Guarda la configuración en archivo"""
    try:
        with open(CONFIG_FILE, 'w') as f:
            json.dump(config, f, indent=2)
        return True
    except Exception as e:
        print(f"{Colors.RED}❌ Error al guardar: {e}{Colors.END}")
        return False

def agregar_servidor_free():
    """Agrega un servidor free con todos los datos"""
    show_banner()
    print(f"{Colors.GREEN}➕ AGREGAR SERVIDOR FREE{Colors.END}")
    print(f"{Colors.YELLOW}══════════════════════════════════════{Colors.END}")
    
    print(f"\n{Colors.CYAN}📋 Ingresa TODOS los datos del servidor:{Colors.END}")
    print(f"{Colors.YELLOW}(Usa los datos EXACTOS que te dieron){Colors.END}")
    
    server = {}
    
    # 1. Nombre (para identificarlo)
    server['name'] = input(f"\n{Colors.CYAN}Nombre para este servidor: {Colors.END}").strip()
    if not server['name']:
        print(f"{Colors.RED}❌ El nombre es obligatorio{Colors.END}")
        time.sleep(2)
        return None
    
    # 2. IP o Server (puede ser cualquiera)
    print(f"\n{Colors.CYAN}📡 Dirección del servidor:{Colors.END}")
    print(f"{Colors.YELLOW}Puedes poner IP o Dominio, el que te dieron{Colors.END}")
    
    direccion = input(f"{Colors.CYAN}IP o Dominio: {Colors.END}").strip()
    if not direccion:
        print(f"{Colors.RED}❌ La dirección es obligatoria{Colors.END}")
        time.sleep(2)
        return None
    
    # Detectar si es IP o Dominio
    try:
        socket.inet_aton(direccion)
        server['type'] = 'ip'
        server['ip'] = direccion
        server['server'] = direccion  # Mismo valor
        print(f"{Colors.GREEN}✅ Detectado: IP Address{Colors.END}")
    except socket.error:
        server['type'] = 'domain'
        server['server'] = direccion
        # Intentar resolver IP
        try:
            server['ip'] = socket.gethostbyname(direccion)
            print(f"{Colors.GREEN}✅ Detectado: Dominio → IP: {server['ip']}{Colors.END}")
        except:
            server['ip'] = ""
            print(f"{Colors.YELLOW}⚠️  Dominio (no se pudo resolver IP){Colors.END}")
    
    # 3. Puerto
    server['port'] = input(f"\n{Colors.CYAN}Puerto (ej: 53, 443, 22): {Colors.END}").strip()
    if not server['port']:
        server['port'] = "53"
    
    # 4. Usuario (si tiene)
    server['user'] = input(f"{Colors.CYAN}Usuario (si no tiene, dejar vacío): {Colors.END}").strip()
    
    # 5. Password (OBLIGATORIO)
    server['password'] = input(f"{Colors.CYAN}Password/Clave (OBLIGATORIO): {Colors.END}").strip()
    if not server['password']:
        print(f"{Colors.RED}❌ El password es obligatorio{Colors.END}")
        time.sleep(2)
        return None
    
    # 6. Nameserver (NS)
    server['ns'] = input(f"{Colors.CYAN}Nameserver (ej: ns1.servidor.com): {Colors.END}").strip()
    
    # 7. DNS a usar
    server['dns'] = input(f"{Colors.CYAN}DNS a configurar [1.1.1.1]: {Colors.END}").strip()
    if not server['dns']:
        server['dns'] = "1.1.1.1"
    
    # 8. Public Key (si tiene)
    server['public_key'] = input(f"{Colors.CYAN}Public Key (si no tiene, dejar vacío): {Colors.END}").strip()
    
    # 9. Protocolo (detectar automáticamente por puerto)
    if server['port'] in ['53', '443']:
        server['protocol'] = 'dns2tcp'
    elif server['port'] == '22':
        server['protocol'] = 'ssh'
    else:
        server['protocol'] = 'dns2tcp'  # Por defecto
    
    print(f"\n{Colors.GREEN}✅ Protocolo detectado: {server['protocol'].upper()}{Colors.END}")
    
    # 10. Recurso para dns2tcp (si aplica)
    if server['protocol'] == 'dns2tcp':
        print(f"\n{Colors.CYAN}¿Qué recurso usar?{Colors.END}")
        print(f"{Colors.BOLD}[1]{Colors.END} socks (proxy SOCKS5 - puerto 1080)")
        print(f"{Colors.BOLD}[2]{Colors.END} ssh (túnel SSH - puerto 22)")
        print(f"{Colors.BOLD}[3]{Colors.END} http (proxy HTTP - puerto 8080)")
        
        recurso_opcion = input(f"{Colors.CYAN}Opción [1]: {Colors.END}").strip() or "1"
        
        if recurso_opcion == "2":
            server['resource'] = 'ssh'
            server['local_port'] = '2222'
        elif recurso_opcion == "3":
            server['resource'] = 'http'
            server['local_port'] = '8080'
        else:
            server['resource'] = 'socks'
            server['local_port'] = '1080'
    
    # Mostrar resumen
    print(f"\n{Colors.YELLOW}══════════════════════════════════════{Colors.END}")
    print(f"{Colors.GREEN}📊 RESUMEN DEL SERVIDOR:{Colors.END}")
    print(f"• Nombre: {server['name']}")
    print(f"• Dirección: {direccion} ({server['type']})")
    if server['ip']:
        print(f"• IP: {server['ip']}")
    print(f"• Puerto: {server['port']}")
    if server['user']:
        print(f"• Usuario: {server['user']}")
    print(f"• Password: {'*' * len(server['password'])}")
    if server['ns']:
        print(f"• NS: {server['ns']}")
    print(f"• DNS: {server['dns']}")
    if server['public_key']:
        print(f"• Public Key: {server['public_key'][:20]}...")
    print(f"• Protocolo: {server['protocol'].upper()}")
    if server['protocol'] == 'dns2tcp':
        print(f"• Recurso: {server['resource']}")
        print(f"• Puerto local: {server['local_port']}")
    print(f"{Colors.YELLOW}══════════════════════════════════════{Colors.END}")
    
    # Confirmar
    print(f"\n{Colors.CYAN}¿Guardar este servidor? (s/n) [s]: {Colors.END}", end="")
    if input().lower() not in ['', 's', 'si', 'yes']:
        print(f"{Colors.YELLOW}⚠️  Cancelado{Colors.END}")
        time.sleep(1)
        return None
    
    # Guardar en configuración
    config = cargar_configuracion()
    config['servers'].append(server)
    
    if not config['current_server']:
        config['current_server'] = server['name']
    
    if guardar_configuracion(config):
        print(f"\n{Colors.GREEN}✅ Servidor '{server['name']}' guardado{Colors.END}")
        
        # Instalar dependencias si es la primera vez
        if len(config['servers']) == 1:
            print(f"\n{Colors.BLUE}📦 Instalando dependencias...{Colors.END}")
            instalar_dependencias()
        
        time.sleep(2)
        return config
    else:
        print(f"\n{Colors.RED}❌ Error al guardar{Colors.END}")
        time.sleep(2)
        return None

def obtener_servidor_actual(config):
    """Obtiene el servidor actualmente seleccionado"""
    if not config.get('servers'):
        return None
    
    for server in config['servers']:
        if server['name'] == config.get('current_server'):
            return server
    
    # Si no encuentra, usar el primero
    if config['servers']:
        config['current_server'] = config['servers'][0]['name']
        guardar_configuracion(config)
        return config['servers'][0]
    
    return None

# ==============================
# FUNCIONES DE CONEXIÓN
# ==============================
def setup_dns(dns_server):
    """Configura el DNS en el sistema"""
    try:
        # Guardar DNS original
        if not os.path.exists("/data/data/com.termux/files/home/.original_dns"):
            os.system("cat /data/data/com.termux/files/usr/etc/resolv.conf > /data/data/com.termux/files/home/.original_dns 2>/dev/null")
        
        # Configurar nuevo DNS
        with open('/data/data/com.termux/files/usr/etc/resolv.conf', 'w') as f:
            f.write(f"nameserver {dns_server}\n")
            f.write("nameserver 1.1.1.1\n")
        
        # Configurar DNS en propiedades de Android
        os.system(f"setprop net.dns1 {dns_server} 2>/dev/null")
        os.system("setprop net.dns2 1.1.1.1 2>/dev/null")
        
        print(f"{Colors.GREEN}✅ DNS configurado: {dns_server}{Colors.END}")
        return True
    except Exception as e:
        print(f"{Colors.YELLOW}⚠️  No se pudo configurar DNS: {e}{Colors.END}")
        return False

def restore_dns():
    """Restaura el DNS original"""
    try:
        if os.path.exists("/data/data/com.termux/files/home/.original_dns"):
            os.system("cp /data/data/com.termux/files/home/.original_dns /data/data/com.termux/files/usr/etc/resolv.conf 2>/dev/null")
        os.system("setprop net.dns1 8.8.8.8 2>/dev/null")
        os.system("setprop net.dns2 8.8.4.4 2>/dev/null")
        print(f"{Colors.GREEN}✅ DNS restaurado{Colors.END}")
    except:
        pass

def probar_servidor(server):
    """Prueba si el servidor está accesible"""
    print(f"\n{Colors.BLUE}🧪 Probando {server.get('server', server.get('ip', 'N/A'))}:{server['port']}...{Colors.END}")
    
    try:
        # Usar nc para probar conectividad
        result = subprocess.run(
            ["timeout", "3", "nc", "-z", "-w", "2", 
             server.get('ip', server.get('server', '')), 
             server['port']],
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            print(f"{Colors.GREEN}✅ Servidor accesible{Colors.END}")
            return True
        else:
            print(f"{Colors.YELLOW}⚠️  Servidor no responde{Colors.END}")
            return False
            
    except Exception as e:
        print(f"{Colors.RED}❌ Error: {e}{Colors.END}")
        return False

def conectar_dns2tcp(server):
    """Conecta usando dns2tcp (para servidores DNS tunneling)"""
    print(f"\n{Colors.PURPLE}🔄 Conectando con dns2tcp...{Colors.END}")
    
    # Crear configuración para dns2tcp
    config_content = f"""# Configuración para {server['name']}
domain = {server.get('server', server.get('ip', ''))}
resource = {server.get('resource', 'socks')}:{server.get('local_port', '1080')}
key = {server['password']}
server = {server.get('ip', server.get('server', ''))}
"""
    
    config_path = f"/data/data/com.termux/files/home/dns2tcp_{server['name']}.conf"
    with open(config_path, 'w') as f:
        f.write(config_content)
    
    print(f"{Colors.CYAN}📄 Configuración creada:{Colors.END}")
    print(config_content)
    
    # Configurar DNS
    setup_dns(server['dns'])
    
    # Iniciar proxy SOCKS local
    print(f"{Colors.BLUE}🔧 Iniciando proxy SOCKS local...{Colors.END}")
    os.system(f"pkill -f 'microsocks.*{server.get('local_port', '1080')}' 2>/dev/null")
    
    local_port = server.get('local_port', '1080')
    socks_cmd = f"microsocks -i 127.0.0.1 -p {local_port}"
    
    # Ejecutar microsocks en background
    socks_proc = subprocess.Popen(
        socks_cmd.split(),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )
    
    time.sleep(1)
    
    # Comando dns2tcp
    dns2tcp_cmd = f"dns2tcp -f {config_path} -d 1"
    
    print(f"\n{Colors.CYAN}📋 Comando dns2tcp:{Colors.END}")
    print(f"  {dns2tcp_cmd}")
    
    print(f"\n{Colors.GREEN}🔗 Proxy SOCKS disponible en:{Colors.END}")
    print(f"  • SOCKS5: 127.0.0.1:{local_port}")
    print(f"  • Sin autenticación")
    
    print(f"\n{Colors.CYAN}📱 Configura tus apps con:{Colors.END}")
    print(f"  • Tipo: SOCKS5")
    print(f"  • Servidor: 127.0.0.1")
    print(f"  • Puerto: {local_port}")
    
    print(f"\n{Colors.YELLOW}══════════════════════════════════════{Colors.END}")
    print(f"{Colors.GREEN}▶️  Iniciando conexión...{Colors.END}")
    print(f"{Colors.RED}⚠️  Presiona Ctrl+C para desconectar{Colors.END}")
    print(f"{Colors.YELLOW}══════════════════════════════════════{Colors.END}")
    
    try:
        # Ejecutar dns2tcp
        subprocess.run(dns2tcp_cmd.split())
        
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}🔄 Desconectando...{Colors.END}")
    finally:
        # Limpiar
        if socks_proc:
            socks_proc.terminate()
        restore_dns()
        print(f"{Colors.GREEN}✅ Conexión finalizada{Colors.END}")

def conectar_ssh(server):
    """Conecta usando SSH tradicional"""
    print(f"\n{Colors.PURPLE}🔑 Conectando con SSH...{Colors.END}")
    
    # Configurar DNS
    setup_dns(server['dns'])
    
    # Construir comando SSH
    ssh_cmd = f"ssh -o StrictHostKeyChecking=no "
    
    if server['port'] != '22':
        ssh_cmd += f"-p {server['port']} "
    
    # Añadir usuario si existe
    if server.get('user'):
        ssh_cmd += f"{server['user']}@"
    
    ssh_cmd += f"{server.get('ip', server.get('server', ''))} "
    ssh_cmd += f"-D 1080 -N"
    
    print(f"{Colors.CYAN}📋 Comando SSH:{Colors.END}")
    print(f"  {ssh_cmd}")
    
    print(f"\n{Colors.GREEN}🔗 Proxy SOCKS disponible en:{Colors.END}")
    print(f"  • SOCKS5: 127.0.0.1:1080")
    
    print(f"\n{Colors.YELLOW}══════════════════════════════════════{Colors.END}")
    print(f"{Colors.GREEN}▶️  Iniciando conexión SSH...{Colors.END}")
    print(f"{Colors.RED}⚠️  Presiona Ctrl+C para desconectar{Colors.END}")
    
    try:
        os.system(ssh_cmd)
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}🔄 Desconectando...{Colors.END}")
    finally:
        restore_dns()

def conectar_servidor(server):
    """Función principal de conexión"""
    show_banner()
    print(f"{Colors.GREEN}🔗 CONECTANDO A {server['name']}{Colors.END}")
    print(f"{Colors.YELLOW}══════════════════════════════════════{Colors.END}")
    
    # Mostrar información del servidor
    print(f"\n{Colors.CYAN}📊 INFORMACIÓN DEL SERVIDOR:{Colors.END}")
    print(f"• Nombre: {server['name']}")
    
    if server.get('type') == 'ip':
        print(f"• IP: {server.get('ip', 'N/A')}")
    else:
        print(f"• Dominio: {server.get('server', 'N/A')}")
        if server.get('ip'):
            print(f"• IP Resuelta: {server['ip']}")
    
    print(f"• Puerto: {server['port']}")
    if server.get('user'):
        print(f"• Usuario: {server['user']}")
    print(f"• Protocolo: {server.get('protocol', 'desconocido').upper()}")
    
    if server.get('protocol') == 'dns2tcp':
        print(f"• Recurso: {server.get('resource', 'socks')}")
        print(f"• Puerto Local: {server.get('local_port', '1080')}")
    
    print(f"• DNS: {server['dns']}")
    if server.get('ns'):
        print(f"• NS: {server['ns']}")
    if server.get('public_key'):
        print(f"• Public Key: {server['public_key'][:30]}...")
    
    print(f"{Colors.YELLOW}══════════════════════════════════════{Colors.END}")
    
    # Probar servidor primero
    print(f"\n{Colors.BLUE}🔍 Probando conectividad...{Colors.END}")
    if not probar_servidor(server):
        print(f"\n{Colors.YELLOW}⚠️  El servidor no responde{Colors.END}")
        print(f"{Colors.CYAN}¿Intentar conexión de todos modos? (s/n): {Colors.END}", end="")
        if input().lower() != 's':
            return
    
    # Conectar según protocolo
    protocolo = server.get('protocol', 'dns2tcp')
    
    if protocolo == 'dns2tcp':
        conectar_dns2tcp(server)
    elif protocolo == 'ssh':
        conectar_ssh(server)
    else:
        print(f"{Colors.RED}❌ Protocolo no soportado: {protocolo}{Colors.END}")
        time.sleep(2)

# ==============================
# MENÚS Y UTILIDADES
# ==============================
def ver_servidores(config):
    """Muestra todos los servidores guardados"""
    show_banner()
    print(f"{Colors.GREEN}📡 SERVIDORES GUARDADOS{Colors.END}")
    print(f"{Colors.YELLOW}══════════════════════════════════════{Colors.END}")
    
    if not config['servers']:
        print(f"\n{Colors.YELLOW}⚠️  No hay servidores guardados{Colors.END}")
        input(f"\n{Colors.CYAN}Presiona Enter...{Colors.END}")
        return
    
    for i, server in enumerate(config['servers'], 1):
        marca = " ← ACTUAL" if server['name'] == config.get('current_server') else ""
        print(f"\n{Colors.BOLD}[{i}]{Colors.END} {server['name']}{marca}")
        print(f"   📍 {server.get('server', server.get('ip', 'N/A'))}:{server['port']}")
        print(f"   🔧 {server.get('protocol', 'desconocido').upper()}")
        if server.get('user'):
            print(f"   👤 {server['user']}")
    
    input(f"\n{Colors.CYAN}Presiona Enter para continuar...{Colors.END}")

def eliminar_servidor(config):
    """Elimina un servidor"""
    show_banner()
    print(f"{Colors.RED}🗑️  ELIMINAR SERVIDOR{Colors.END}")
    print(f"{Colors.YELLOW}══════════════════════════════════════{Colors.END}")
    
    if not config['servers']:
        print(f"\n{Colors.YELLOW}⚠️  No hay servidores para eliminar{Colors.END}")
        time.sleep(2)
        return
    
    for i, server in enumerate(config['servers'], 1):
        print(f"{Colors.BOLD}[{i}]{Colors.END} {server['name']}")
    
    try:
        idx = int(input(f"\n{Colors.CYAN}Número del servidor a eliminar: {Colors.END}")) - 1
        if 0 <= idx < len(config['servers']):
            nombre = config['servers'][idx]['name']
            
            print(f"\n{Colors.RED}⚠️  ¿Eliminar '{nombre}'? (s/n): {Colors.END}", end="")
            if input().lower() == 's':
                # Si es el servidor actual, cambiar
                if config.get('current_server') == nombre:
                    if len(config['servers']) > 1:
                        config['current_server'] = config['servers'][0]['name'] if idx != 0 else config['servers'][1]['name']
                    else:
                        config['current_server'] = ""
                
                # Eliminar
                del config['servers'][idx]
                guardar_configuracion(config)
                print(f"\n{Colors.GREEN}✅ Servidor '{nombre}' eliminado{Colors.END}")
            else:
                print(f"\n{Colors.YELLOW}⚠️  Cancelado{Colors.END}")
        
        time.sleep(2)
    except:
        print(f"\n{Colors.RED}❌ Selección inválida{Colors.END}")
        time.sleep(2)

def menu_principal():
    """Menú principal del programa"""
    config = cargar_configuracion()
    
    while True:
        show_banner()
        
        # Mostrar servidor actual si hay
        server_actual = obtener_servidor_actual(config)
        
        if server_actual:
            print(f"{Colors.GREEN}📡 SERVIDOR ACTUAL:{Colors.END}")
            print(f"• {server_actual['name']}")
            print(f"• {server_actual.get('server', server_actual.get('ip', 'N/A'))}:{server_actual['port']}")
            print(f"• {server_actual.get('protocol', 'desconocido').upper()}")
            if server_actual.get('user'):
                print(f"• Usuario: {server_actual['user']}")
            print(f"{Colors.YELLOW}══════════════════════════════════════{Colors.END}")
        
        # Opciones del menú
        print(f"\n{Colors.BOLD}[1]{Colors.END} Conectar al servidor actual")
        print(f"{Colors.BOLD}[2]{Colors.END} Ver todos los servidores")
        print(f"{Colors.BOLD}[3]{Colors.END} Agregar nuevo servidor")
        print(f"{Colors.BOLD}[4]{Colors.END} Eliminar servidor")
        print(f"{Colors.BOLD}[5]{Colors.END} Instalar/Actualizar dependencias")
        print(f"{Colors.BOLD}[6]{Colors.END} Salir")
        
        # Si hay servidores, mostrar opción para seleccionar
        if config['servers']:
            print(f"\n{Colors.BOLD}[#]{Colors.END} Selecciona un servidor por número")
        
        print(f"{Colors.YELLOW}══════════════════════════════════════{Colors.END}")
        
        opcion = input(f"\n{Colors.CYAN}Selecciona opción: {Colors.END}").strip()
        
        if opcion == "1":
            if server_actual:
                conectar_servidor(server_actual)
            else:
                print(f"\n{Colors.YELLOW}⚠️  No hay servidor seleccionado{Colors.END}")
                time.sleep(2)
        
        elif opcion == "2":
            ver_servidores(config)
        
        elif opcion == "3":
            nuevo_config = agregar_servidor_free()
            if nuevo_config:
                config = nuevo_config
        
        elif opcion == "4":
            eliminar_servidor(config)
        
        elif opcion == "5":
            instalar_dependencias()
        
        elif opcion == "6":
            print(f"\n{Colors.GREEN}👋 ¡Hasta luego!{Colors.END}")
            restore_dns()  # Limpiar antes de salir
            sys.exit(0)
        
        else:
            # Intentar seleccionar servidor por número
            try:
                idx = int(opcion) - 1
                if 0 <= idx < len(config['servers']):
                    config['current_server'] = config['servers'][idx]['name']
                    guardar_configuracion(config)
                    print(f"\n{Colors.GREEN}✅ '{config['servers'][idx]['name']}' seleccionado{Colors.END}")
                    time.sleep(1)
                else:
                    print(f"\n{Colors.RED}❌ Opción inválida{Colors.END}")
                    time.sleep(1)
            except:
                print(f"\n{Colors.RED}❌ Opción inválida{Colors.END}")
                time.sleep(1)

# ==============================
# EJECUCIÓN PRINCIPAL
# ==============================
if __name__ == "__main__":
    try:
        # Verificar que estamos en Termux
        if not os.path.exists('/data/data/com.termux/files/usr'):
            print(f"{Colors.RED}❌ Este script es solo para Termux{Colors.END}")
            print(f"{Colors.YELLOW}Descarga Termux desde F-Droid o Play Store{Colors.END}")
            sys.exit(1)
        
        # Verificar permisos de almacenamiento
        if not os.path.exists('/data/data/com.termux/files/home'):
            print(f"{Colors.YELLOW}⚠️  Concede permisos de almacenamiento{Colors.END}")
            print(f"{Colors.CYAN}Ejecuta en Termux: termux-setup-storage{Colors.END}")
            sys.exit(1)
        
        # Iniciar menú principal
        menu_principal()
        
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}👋 Programa interrumpido{Colors.END}")
        restore_dns()
        sys.exit(0)
    except Exception as e:
        print(f"\n{Colors.RED}❌ Error crítico: {e}{Colors.END}")
        import traceback
        traceback.print_exc()
        time.sleep(5)