"""
Gestión de incidencias de red.

Propósito:
Usar la plantilla XML en views/incidencias/incidencia.xml para capturar
incidencias desde la consola y persistirlas en Network_Logs.jsonl.
"""

import os
import json
import uuid
import xml.etree.ElementTree as ET
import ipaddress
from datetime import datetime

from Output import ARCHIVO_LOG, BASE_DIR, actualizar_jsonl, guardar_jsonl

PLANTILLA_INCIDENCIA = os.path.join(
    BASE_DIR, "views", "incidencias", "incidencia.xml"
)


def cargar_plantilla_incidencia():
    """
    Lee la plantilla XML de incidencia y muestra sus campos.

    Autor: Alumno
    Fecha de creación: 2026-11-23

    Parámetros:
    Ninguno.

    Salida:
    dict: Campos de la plantilla.
    """
    campos = {}
    print("\nPlantilla XML de incidencia:")

    try:
        arbol = ET.parse(PLANTILLA_INCIDENCIA)
        raiz = arbol.getroot()
        if raiz.attrib:
            print("Atributos:")
            for clave, valor in raiz.attrib.items():
                print(f"  - {clave}: {valor}")
        for hijo in raiz:
            campos[hijo.tag] = (hijo.text or "").strip()
            if not campos[hijo.tag]:
                campos[hijo.tag] = input(f"Valor para '{hijo.tag}': ").strip()
            print(f"  - {hijo.tag}: {campos[hijo.tag] or '(vacío / a completar)'}")
    except FileNotFoundError:
        print(f"No se encontró: {PLANTILLA_INCIDENCIA}")
    except ET.ParseError as e:
        print(f"XML inválido: {e}")

    return campos


def validar_ip(valor):
    """Comprueba que una dirección sea IPv4 válida o acepta N/D."""
    if valor.upper() in ("N/D", "ND", "SIN IP"):
        return True
    try:
        ipaddress.IPv4Address(valor)
        return True
    except ipaddress.AddressValueError:
        return False


def registrar_incidencia():
    """
    Solicita datos de una incidencia y los guarda en JSONL.

    Autor: Alumno
    Fecha de creación: 2026-11-23

    Parámetros:
    Ninguno.

    Salida:
    dict: Incidencia registrada.
    """
    print("\n--- Registrar incidencia ---")
    campos = cargar_plantilla_incidencia()

    titulo = input("Título de la incidencia: ").strip()
    if not titulo:
        titulo = "Sin título"

    descripcion = input("Descripción breve: ").strip()
    if not descripcion:
        descripcion = "Sin descripción"

    estados_validos = ("abierta", "en_proceso", "cerrada")
    while True:
        estado = input("Estado [abierta]: ").strip().lower() or "abierta"
        if estado in estados_validos:
            break
        print("Estado inválido. Usa: abierta, en_proceso o cerrada.")

    while True:
        ip_afectada = input("IP del dispositivo afectado [N/D]: ").strip() or "N/D"
        if validar_ip(ip_afectada):
            break
        print("IP inválida. Usa una dirección IPv4 válida o N/D.")

    prioridades_validas = ("baja", "media", "alta", "critica")
    while True:
        prioridad = input("Prioridad [media]: ").strip().lower() or "media"
        if prioridad in prioridades_validas:
            break
        print("Prioridad inválida. Usa: baja, media, alta o critica.")

    fecha = datetime.now().date().isoformat()
    incidencia_id = str(uuid.uuid4())

    incidencia = {
        "timestamp": datetime.now().isoformat(),
        "tipo": "incidencia",
        "id": incidencia_id,
        "titulo": titulo,
        "descripcion": descripcion,
        "estado": estado,
        "ip_afectada": ip_afectada,
        "fecha": fecha,
        "prioridad": prioridad,
    }

    ok = guardar_jsonl(incidencia, ARCHIVO_LOG)
    if ok:
        print("Incidencia guardada en Network_Logs.jsonl")
    else:
        print("No se pudo guardar la incidencia.")

    guardar_xml = input("¿Guardar también una copia XML? (s/n): ").strip().lower()
    if guardar_xml in ("s", "si", "sí"):
        raiz_nueva = ET.Element("incidencia")
        for clave, valor in incidencia.items():
            if clave not in ("timestamp", "tipo"):
                ET.SubElement(raiz_nueva, clave).text = str(valor)
        carpeta = os.path.join(BASE_DIR, "views", "incidencias")
        os.makedirs(carpeta, exist_ok=True)
        ruta = os.path.join(carpeta, f"{incidencia_id}.xml")
        ET.ElementTree(raiz_nueva).write(ruta, encoding="utf-8", xml_declaration=True)
        print(f"Copia XML guardada en {ruta}")

    return incidencia


def consultar_incidencias():
    """
    Lee Network_Logs.jsonl y muestra solo registros tipo incidencia.

    Autor: Alumno
    Fecha de creación: 2026-11-23

    Parámetros:
    Ninguno.

    Salida:
    list: Incidencias encontradas.
    """
    print("\n--- Consultar incidencias ---")
    encontradas = []
    estados_validos = ("abierta", "en_proceso", "cerrada")
    while True:
        estado_filtro = input(
            "Filtrar por estado (abierta/en_proceso/cerrada; Enter=todas): "
        ).strip().lower()
        if not estado_filtro or estado_filtro in estados_validos:
            break
        print("Filtro inválido. Usa abierta, en_proceso, cerrada o Enter.")

    palabra = input("Buscar palabra en el título (Enter=omitir): ").strip().lower()
    lineas_invalidas = 0
    try:
        with open(ARCHIVO_LOG, "r", encoding="utf-8") as archivo:
            for linea in archivo:
                linea = linea.strip()
                if not linea:
                    continue
                try:
                    registro = json.loads(linea)
                except json.JSONDecodeError:
                    lineas_invalidas += 1
                    continue
                coincide_estado = not estado_filtro or registro.get("estado") == estado_filtro
                coincide_palabra = not palabra or palabra in str(registro.get("titulo", "")).lower()
                if registro.get("tipo") == "incidencia" and coincide_estado and coincide_palabra:
                    encontradas.append(registro)
                    print(
                        f"  - [{registro.get('estado')}] "
                        f"{registro.get('id', 'sin-id')} {registro.get('titulo')}: "
                        f"{registro.get('descripcion')} | IP={registro.get('ip_afectada', 'N/D')}"
                    )
    except FileNotFoundError:
        print("Aún no existe Network_Logs.jsonl.")
    except (OSError, UnicodeDecodeError) as e:
        print(f"No se pudo leer el archivo de incidencias: {e}")

    if lineas_invalidas:
        print(f"Líneas inválidas ignoradas: {lineas_invalidas}")

    if not encontradas:
        print("No hay incidencias registradas.")

    return encontradas


def gestionar_incidencias():
    """
    Submenú simple para registrar o consultar incidencias.

    Autor: Alumno
    Fecha de creación: 2026-11-23

    Parámetros:
    Ninguno.

    Salida:
    None
    """
    print("\n--- Incidencias ---")
    print("1. Registrar nueva incidencia")
    print("2. Consultar incidencias")
    print("3. Cerrar una incidencia existente")
    print("0. Volver")
    opcion = input("Elige una opción: ").strip()

    if opcion == "1":
        registrar_incidencia()
    elif opcion == "2":
        consultar_incidencias()
    elif opcion == "3":
        cerrar_incidencia()
    elif opcion == "0":
        print("Volviendo al menú principal...")
    else:
        print("Opción no válida.")


def cerrar_incidencia():
    """Cierra una incidencia abierta buscando por su id."""
    if not os.path.exists(ARCHIVO_LOG):
        print("Aún no existe Network_Logs.jsonl.")
        return None

    incidencia_id = input("ID de la incidencia a cerrar: ").strip()
    if not incidencia_id:
        print("Debes indicar un ID.")
        return None

    cambios = {
        "estado": "cerrada",
        "fecha_cierre": datetime.now().isoformat(),
    }
    ok = actualizar_jsonl(
        ARCHIVO_LOG,
        lambda registro: registro.get("tipo") == "incidencia"
        and registro.get("id") == incidencia_id
        and registro.get("estado") != "cerrada",
        cambios,
    )
    if ok:
        print(f"Incidencia {incidencia_id} cerrada.")
    else:
        print("No se encontró una incidencia abierta con ese ID.")
    return incidencia_id if ok else None
