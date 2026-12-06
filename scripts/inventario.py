"""
Inventario de dispositivos descubiertos.

Propósito:
Leer Inventario_Red.jsonl, mostrar los dispositivos en pantalla y
usar la plantilla XML de views/dispositivos/dispositivo.xml como guía
de campos.
"""

import json
import os
import xml.etree.ElementTree as ET
import ipaddress

from Output import ARCHIVO_INVENTARIO, BASE_DIR

PLANTILLA_DISPOSITIVO = os.path.join(
    BASE_DIR, "views", "dispositivos", "dispositivo.xml"
)


def cargar_plantilla_dispositivo():
    """
    Lee la plantilla XML de un dispositivo y la muestra en consola.

    Autor: Alumno
    Fecha de creación: 2026-11-23

    Parámetros:
    Ninguno.

    Salida:
    dict: Campos leídos de la plantilla (o vacío si falla).
    """
    print("\nPlantilla XML de dispositivo:")
    campos = {}

    try:
        arbol = ET.parse(PLANTILLA_DISPOSITIVO)
        raiz = arbol.getroot()
        if raiz.attrib:
            print("Atributos:")
            for clave, valor in raiz.attrib.items():
                print(f"  - {clave}: {valor}")
        for hijo in raiz:
            campos[hijo.tag] = (hijo.text or "").strip()
            if not campos[hijo.tag]:
                campos[hijo.tag] = input(f"Valor para '{hijo.tag}': ").strip()
            print(f"  - {hijo.tag}: {campos[hijo.tag] or '(vacío)'}")
    except FileNotFoundError:
        print(f"No se encontró la plantilla: {PLANTILLA_DISPOSITIVO}")
    except ET.ParseError as e:
        print(f"XML inválido: {e}")

    return campos


def validar_ipv4(valor):
    """Comprueba si una cadena tiene formato IPv4 válido."""
    try:
        ipaddress.IPv4Address(valor)
        return True
    except (ipaddress.AddressValueError, ipaddress.NetmaskValueError):
        return False


def leer_inventario(nombre_archivo=ARCHIVO_INVENTARIO):
    """
    Lee línea por línea el archivo de inventario JSONL.

    Autor: Alumno
    Fecha de creación: 2026-11-23

    Parámetros:
    nombre_archivo (str): Ruta del archivo Inventario_Red.jsonl.

    Salida:
    list: Lista de diccionarios (un registro por línea).
    """
    registros = []
    lineas_invalidas = 0

    try:
        with open(nombre_archivo, "r", encoding="utf-8") as archivo:
            for linea in archivo:
                linea = linea.strip()
                if not linea:
                    continue
                try:
                    registro = json.loads(linea)
                except json.JSONDecodeError:
                    lineas_invalidas += 1
                    continue
                if registro.get("tipo") == "host_descubierto":
                    registros.append(registro)
    except FileNotFoundError:
        print(f"El archivo '{nombre_archivo}' aún no existe.")
        print("Ejecuta primero la opción 2 (Escanear / mapear red).")
    except (OSError, UnicodeDecodeError) as e:
        print(f"No se pudo leer el inventario: {e}")

    if lineas_invalidas:
        print(f"Líneas inválidas ignoradas: {lineas_invalidas}")

    activos = sum(r.get("estado") == "activo" for r in registros)
    print(f"Hosts activos: {activos}")

    def clave_ip(registro):
        try:
            return int(ipaddress.ip_address(registro.get("ip", "0.0.0.0")))
        except ValueError:
            return 0

    registros.sort(key=clave_ip)

    return registros


def ver_inventario():
    """
    Muestra la plantilla XML y el inventario actual en consola.

    Autor: Alumno
    Fecha de creación: 2026-11-23

    Parámetros:
    Ninguno.

    Salida:
    list: Registros del inventario mostrados.
    """
    print("\n--- Inventario de dispositivos ---")
    cargar_plantilla_dispositivo()

    registros = leer_inventario()
    if not registros:
        print("Inventario vacío.")
        return registros

    from collections import Counter

    conteo_ip = Counter(registro.get("ip") for registro in registros)
    print(f"\nTotal de registros: {len(registros)}")
    print(f"{'#':<4} {'IP':<16} {'Estado':<12} {'Tipo':<20}")
    print("-" * 52)
    for i, registro in enumerate(registros, start=1):
        tipo = registro.get("tipo", "N/D")
        marca = " [DUPLICADO]" if conteo_ip.get(registro.get("ip"), 0) > 1 else ""
        print(
            f"{i:<4} {registro.get('ip', 'N/D'):<16} "
            f"{registro.get('estado', 'N/D'):<12} {tipo:<20}{marca}"
        )

    busqueda = input("\nBuscar por IP (Enter para omitir): ").strip()
    if busqueda:
        if not validar_ipv4(busqueda):
            print("Formato de IP inválido.")
            coincidencias = []
        else:
            coincidencias = [r for r in registros if r.get("ip") == busqueda]
        print(f"Coincidencias: {len(coincidencias)}")
        for registro in coincidencias:
            print(f"  {registro}")

    exportar = input("¿Exportar el inventario a archivo .txt? (s/n): ").strip().lower()
    if exportar in ("s", "si", "sí"):
        from Output import guardar_texto, BASE_DIR
        ruta = os.path.join(BASE_DIR, "Inventario_Red.txt")
        contenido = "\n".join(json.dumps(r, ensure_ascii=False) for r in registros)
        if guardar_texto(contenido, ruta):
            print(f"Inventario exportado a {ruta}")

    return registros
