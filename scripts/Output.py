"""
Módulo de salida de archivos.

Propósito:
Centralizar la creación y escritura de archivos JSONL del proyecto.
Ningún otro script debe abrir/escribir .jsonl directamente: usa las
funciones de este módulo.
"""

import json
import os
import tempfile

# ==========================================
# Configuración Global
# ==========================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

ARCHIVO_LOG = os.path.join(BASE_DIR, "Network_Logs.jsonl")
ARCHIVO_INVENTARIO = os.path.join(BASE_DIR, "Inventario_Red.jsonl")


def guardar_jsonl(registro, nombre_archivo=ARCHIVO_LOG):
    """
    Crea el archivo JSONL si no existe y agrega un registro en una línea.

    Autor: Alumno
    Fecha de creación: 2026-11-23

    Parámetros:
    registro (dict): Datos que se van a guardar.
    nombre_archivo (str): Ruta del archivo .jsonl de destino.

    Salida:
    bool: True si la escritura fue exitosa, False en caso de error.
    """
    if not isinstance(registro, dict):
        print("Error al guardar el log: el registro debe ser un diccionario.")
        return False

    try:
        carpeta = os.path.dirname(os.path.abspath(nombre_archivo))
        os.makedirs(carpeta, exist_ok=True)
        with open(nombre_archivo, "a", encoding="utf-8") as archivo:
            archivo.write(json.dumps(registro, ensure_ascii=False) + "\n")
        return True
    except (OSError, TypeError, ValueError) as e:
        print(f"Error al guardar el log: {e}")
        return False


def guardar_en_inventario(registro):
    """
    Guarda un registro en Inventario_Red.jsonl.

    Autor: Alumno
    Fecha de creación: 2026-11-23

    Parámetros:
    registro (dict): Datos del dispositivo o host descubierto.

    Salida:
    bool: True si la escritura fue exitosa, False en caso de error.
    """
    return guardar_jsonl(registro, ARCHIVO_INVENTARIO)


def guardar_texto(texto, nombre_archivo):
    """
    Guarda texto plano y devuelve True si la escritura fue exitosa.
    """
    if not isinstance(texto, str):
        print("Error al guardar el texto: el contenido debe ser texto.")
        return False

    try:
        carpeta = os.path.dirname(os.path.abspath(nombre_archivo))
        os.makedirs(carpeta, exist_ok=True)
        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(texto)
        return True
    except (OSError, UnicodeError) as e:
        print(f"Error al guardar el texto: {e}")
        return False


def actualizar_jsonl(archivo, coincidencia, cambios):
    """
    Actualiza la primera línea JSONL que cumple la función coincidencia.

    retorno:
    bool: True si encontró y guardó el registro, False en caso contrario.
    """
    if not os.path.exists(archivo):
        return False
    if not callable(coincidencia):
        print("Error: la coincidencia debe ser una función.")
        return False
    if not isinstance(cambios, dict):
        print("Error: los cambios deben estar en un diccionario.")
        return False

    try:
        with open(archivo, "r", encoding="utf-8") as fuente:
            registros = []
            lineas_invalidas = 0
            for linea in fuente:
                if not linea.strip():
                    continue
                try:
                    registros.append(json.loads(linea))
                except json.JSONDecodeError:
                    lineas_invalidas += 1

        if lineas_invalidas:
            print(f"Líneas JSON inválidas ignoradas: {lineas_invalidas}")

        for indice, registro in enumerate(registros):
            if coincidencia(registro):
                registros[indice].update(cambios)
                break
        else:
            return False

        carpeta = os.path.dirname(os.path.abspath(archivo))
        descriptor, temporal = tempfile.mkstemp(
            dir=carpeta,
            prefix=".actualizacion-",
            suffix=".jsonl",
            text=True,
        )
        try:
            with os.fdopen(descriptor, "w", encoding="utf-8") as destino:
                for registro in registros:
                    destino.write(json.dumps(registro, ensure_ascii=False) + "\n")
            os.replace(temporal, archivo)
        except Exception:
            if os.path.exists(temporal):
                os.remove(temporal)
            raise
        return True
    except (OSError, TypeError, ValueError) as e:
        print(f"No se pudo actualizar el archivo: {e}")
        return False
