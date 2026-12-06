"""
Escaneo / mapeo de red.

Propósito:
Descubrir hosts en la red local (de forma simulada o real) y registrar
los resultados en Inventario_Red.jsonl a través de Output.py.
"""

import random
import ipaddress
import re
import subprocess
import platform
from datetime import datetime

from Output import guardar_en_inventario


def validar_rango_red(rango):
    """Valida un rango IPv4/CIDR y devuelve la red normalizada."""
    if not re.fullmatch(r"\d{1,3}(?:\.\d{1,3}){3}/\d{1,2}", rango):
        return None
    try:
        red = ipaddress.ip_network(rango, strict=False)
    except ValueError:
        return None
    if red.version != 4 or red.prefixlen > 30:
        return None
    return red


def responder_ping(ip):
    """
    Comprueba una sola dirección IP mediante ping.
    Debe usarse únicamente con autorización y en equipo propio.
    """
    sistema = platform.system().lower()
    comando = (
        ["ping", "-n", "1", "-w", "1000", ip]
        if sistema == "windows"
        else ["ping", "-c", "1", "-W", "1", ip]
    )
    try:
        resultado = subprocess.run(
            comando,
            capture_output=True,
            text=True,
            timeout=3,
        )
        return resultado.returncode == 0
    except (subprocess.SubprocessError, OSError):
        return False


def obtener_latencia_simulada(ip):
    """Calcula una latencia ficticia para un host simulado."""
    del ip
    return random.randint(1, 150)


def generar_host_simulado(indice):
    """
    Crea un diccionario con datos ficticios de un host de red.

    Autor: Christian Tapia
    Fecha de creación: 2026-11-23

    Parámetros:
    indice (int): Número de host dentro del escaneo actual.

    Salida:
    dict: Datos mínimos del host descubierto.
    """
    octetos = [random.randint(0, 255) for _ in range(6)]
    mac = ":".join(f"{valor:02X}" for valor in octetos)
    ip_base = getattr(generar_host_simulado, "_prefijo_red", "192.168.1.0/24")
    red = validar_rango_red(ip_base)
    if red is None:
        red = ipaddress.ip_network("192.168.1.0/24")
    hosts = list(red.hosts())
    usados = getattr(generar_host_simulado, "_ips_usadas", set())
    disponibles = [str(host) for host in hosts if str(host) not in usados]
    if not disponibles:
        disponibles = [str(host) for host in hosts]
    ip = random.choice(disponibles)
    usados.add(ip)
    generar_host_simulado._ips_usadas = usados

    puerto = random.choice([22, 80, 443, 3389, None])
    estado = random.choice(["activo", "inactivo"])
    hostname = f"host-{indice:03d}"
    hostname_resuelto = hostname

    return {
        "timestamp": datetime.now().isoformat(),
        "tipo": "host_descubierto",
        "indice": indice,
        "ip": ip,
        "mac": mac,
        "hostname": hostname_resuelto,
        "puerto_abierto": puerto,
        "latencia_ms": obtener_latencia_simulada(ip),
        "estado": estado,
    }


def escanear_red(ping_real=None):
    """
    Solicita parámetros de escaneo, simula el descubrimiento de hosts
    y guarda cada hallazgo en el inventario.

    Autor: Alumno
    Fecha de creación: 2026-11-23

    Parámetros:
    Ninguno.

    Salida:
    list: Lista de hosts "descubiertos" en esta ejecución.
    """
    print("\n--- Escaneo / mapeo de red ---")
    print("Este módulo simula el descubrimiento de dispositivos.")

    # Código mínimo ejecutable: pide cantidad y genera hosts ficticios.
    entrada = input("¿Cuántos hosts simular? [3]: ").strip() or "3"
    while True:
        try:
            cantidad = int(entrada)
            if cantidad <= 0:
                raise ValueError
            break
        except ValueError:
            entrada = input("Ingresa un entero positivo [3]: ").strip() or "3"

    while True:
        rango = input("Rango de red [192.168.1.0/24]: ").strip() or "192.168.1.0/24"
        red = validar_rango_red(rango)
        if red is None:
            print("Formato inválido o rango demasiado amplio. Usa una red /30 a /24.")
            continue
        generar_host_simulado._prefijo_red = str(red)
        break

    hosts_disponibles = list(red.hosts())
    if cantidad > len(hosts_disponibles):
        print(
            f"La red tiene {len(hosts_disponibles)} hosts disponibles. "
            f"Se ajustará la cantidad a ese máximo."
        )
        cantidad = len(hosts_disponibles)

    if ping_real is None:
        confirmacion = input(
            "¿Verificar respuestas reales con ping? Solo si está autorizado (s/n) [n]: "
        ).strip().lower() or "n"
        ping_real = confirmacion in ("s", "si", "sí")

    generar_host_simulado._ips_usadas = set()

    hosts = []
    modo = "reales" if ping_real else "simulados"
    print(f"Escaneando {cantidad} host(s) {modo}...")
    for i in range(1, cantidad + 1):
        host = generar_host_simulado(i)
        if ping_real and not responder_ping(host["ip"]):
            print(f"  [SIN RESPUESTA] Host {i}: {host['ip']}")
            continue
        if ping_real:
            host["estado"] = "activo"
            host["latencia_ms"] = 1
        hosts.append(host)
        ok = guardar_en_inventario(host)
        estado = "OK" if ok else "ERROR"
        print(f"  [{estado}] Host {i}: {host['ip']} ({host['estado']})")

    print(f"Escaneo terminado. {len(hosts)} registro(s) en Inventario_Red.jsonl")
    return hosts
