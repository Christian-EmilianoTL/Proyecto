"""
Reportes de consola a partir de archivos JSONL.

Propósito:
Leer Network_Logs.jsonl e Inventario_Red.jsonl y mostrar resúmenes
claros en pantalla (conteos, estados, últimos registros).
"""

import json
import os
from datetime import datetime
from collections import Counter

from Output import ARCHIVO_INVENTARIO, ARCHIVO_LOG, BASE_DIR, guardar_texto


def leer_jsonl(nombre_archivo):
    """
    Lee un archivo JSONL completo y devuelve una lista de dicts.

    Autor: Alumno
    Fecha de creación: 2026-11-23

    Parámetros:
    nombre_archivo (str): Ruta del archivo .jsonl.

    Salida:
    list: Registros leídos (lista vacía si el archivo no existe).
    """
    registros = []
    invalidas = 0
    try:
        with open(nombre_archivo, "r", encoding="utf-8") as archivo:
            for linea in archivo:
                linea = linea.strip()
                if not linea:
                    continue
                try:
                    registros.append(json.loads(linea))
                except json.JSONDecodeError as e:
                    invalidas += 1
                    print(f"Línea inválida en {nombre_archivo}: {e}")
    except FileNotFoundError:
        print(f"Archivo no encontrado: {nombre_archivo}")
    except (OSError, UnicodeDecodeError) as e:
        print(f"No se pudo leer '{nombre_archivo}': {e}")
    if invalidas:
        print(f"Líneas inválidas ignoradas: {invalidas}")
    return registros


def validar_fecha(fecha):
    """Valida una fecha con formato YYYY-MM-DD."""
    try:
        datetime.strptime(fecha, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def generar_resumen(registros):
    """Devuelve conteos y porcentajes para una lista de registros."""
    conteo = resumen_por_tipo(registros)
    total = len(registros)
    return {
        tipo: {
            "cantidad": cantidad,
            "porcentaje": (cantidad / total * 100) if total else 0,
        }
        for tipo, cantidad in conteo.items()
    }


def resumen_por_tipo(registros):
    """
    Cuenta cuántos registros hay de cada 'tipo'.

    Autor: Alumno
    Fecha de creación: 2026-11-23

    Parámetros:
    registros (list): Lista de diccionarios leídos del JSONL.

    Salida:
    dict: Mapa {tipo: cantidad}.
    """
    conteo = {}
    for registro in registros:
        tipo = registro.get("tipo", registro.get("estado", "sin_tipo"))
        conteo[tipo] = conteo.get(tipo, 0) + 1

    return dict(sorted(conteo.items(), key=lambda item: (-item[1], str(item[0]))))


def mostrar_reportes():
    """
    Genera y muestra reportes básicos de logs e inventario.

    Autor: Alumno
    Fecha de creación: 2026-11-23

    Parámetros:
    Ninguno.

    Salida:
    None
    """
    print("\n--- Reportes ---")

    logs = leer_jsonl(ARCHIVO_LOG)
    inventario = leer_jsonl(ARCHIVO_INVENTARIO)

    print(f"\nNetwork_Logs.jsonl: {len(logs)} registro(s)")
    resumen_logs = generar_resumen(logs)
    for tipo, datos in resumen_logs.items():
        print(f"  - {tipo}: {datos['cantidad']} ({datos['porcentaje']:.1f}%)")

    # Conteo rápido de eventos de tráfico bloqueados (campo 'estado').
    bloqueados = [r for r in logs if r.get("estado") == "BLOQUEADO"]
    print(f"  - eventos BLOQUEADO: {len(bloqueados)}")

    permitidos = [r for r in logs if r.get("estado") == "PERMITIDO"]
    sospechosos = [r for r in logs if r.get("estado") == "SOSPECHOSO"]
    print(f"  - eventos PERMITIDO: {len(permitidos)}")
    print(f"  - eventos SOSPECHOSO: {len(sospechosos)}")

    print(f"\nInventario_Red.jsonl: {len(inventario)} registro(s)")
    resumen_inventario = generar_resumen(inventario)
    for tipo, datos in resumen_inventario.items():
        print(f"  - {tipo}: {datos['cantidad']} ({datos['porcentaje']:.1f}%)")

    filtrar_fecha = input("\n¿Filtrar registros por fecha? (s/n): ").strip().lower()
    if filtrar_fecha in ("s", "si", "sí"):
        fecha = input("Fecha (YYYY-MM-DD): ").strip()
        if validar_fecha(fecha):
            logs = [r for r in logs if str(r.get("timestamp", "")).startswith(fecha)]
            inventario = [r for r in inventario if str(r.get("timestamp", "")).startswith(fecha)]
            print(f"Registros de logs en {fecha}: {len(logs)}")
            print(f"Registros de inventario en {fecha}: {len(inventario)}")
        else:
            print("Formato de fecha inválido.")

    print("\nÚltimos 5 registros de Network_Logs:")
    for registro in logs[-5:]:
        print(f"  {registro}")

    print("\nÚltimos 5 registros de Inventario:")
    for registro in inventario[-5:]:
        print(f"  {registro}")

    conteo_ips = Counter(r.get("ip") for r in inventario if r.get("ip"))
    repetidas = {ip: cantidad for ip, cantidad in conteo_ips.items() if cantidad > 1}
    if repetidas:
        print("\nIPs repetidas:")
        for ip, cantidad in repetidas.items():
            print(f"  - {ip}: {cantidad}")
    else:
        print("\nNo se detectaron IPs repetidas.")

    protocolos = Counter(r.get("protocolo", "N/D") for r in logs if r.get("protocolo"))
    if protocolos:
        print("\nEventos por protocolo:")
        for protocolo, cantidad in sorted(protocolos.items(), key=lambda item: item[0]):
            print(f"  - {protocolo}: {cantidad}")

    puertos = Counter()
    for registro in logs:
        lista_puertos = registro.get("puerto_destino")
        if isinstance(lista_puertos, list):
            puertos.update(lista_puertos)
    if puertos:
        print("\nPuertos destino más frecuentes:")
        for puerto, cantidad in puertos.most_common(5):
            print(f"  - {puerto}: {cantidad}")

    exportar = input("\n¿Exportar este resumen a archivo de texto? (s/n): ").strip().lower()
    if exportar in ("s", "si", "sí"):
        ruta = os.path.join(BASE_DIR, "Resumen_Reportes.txt")
        contenido = [
            "RESUMEN DE REPORTES",
            f"Network_Logs.jsonl: {len(logs)} registro(s)",
        ]
        contenido.extend(f"{tipo}: {cantidad}" for tipo, cantidad in resumen_por_tipo(logs).items())
        contenido.append(f"Inventario_Red.jsonl: {len(inventario)} registro(s)")
        contenido.extend(f"{tipo}: {cantidad}" for tipo, cantidad in resumen_por_tipo(inventario).items())
        contenido.append("Últimos registros de Network_Logs:")
        contenido.extend(json.dumps(r, ensure_ascii=False) for r in logs[-5:])
        contenido.append("Últimos registros de Inventario:")
        contenido.extend(json.dumps(r, ensure_ascii=False) for r in inventario[-5:])
        if repetidas:
            contenido.append("IPs repetidas:")
            contenido.extend(f"{ip}: {cantidad}" for ip, cantidad in repetidas.items())
        if guardar_texto("\n".join(contenido), ruta):
            print(f"Resumen exportado a {ruta}")

    if logs:
        print("\nÚltimo registro de Network_Logs:")
        print(f"  {logs[-1]}")

    if inventario:
        print("\nÚltimo registro de Inventario_Red:")
        print(f"  {inventario[-1]}")

    if not logs and not inventario:
        print("No hay datos aún. Usa las opciones 1, 2, 4, 5 o 7 del menú.")
