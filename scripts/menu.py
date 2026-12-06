"""
Menú principal de consola.

Propósito:
Mostrar un menú numerado, pedir la opción al alumno y llamar a la
función correspondiente de cada módulo del proyecto.
"""

import os

from MiDispositivo import guardar_comando_red, guardar_info_dispositivo
from configurar_ip import configurar_ip_simulada
from escanear_red import escanear_red
from generador_logs import leer_logs_bloqueados, mostrar_info_red, simular_trafico
from incidencias import gestionar_incidencias
from inventario import ver_inventario
from reportes import mostrar_reportes

intentos_invalidos = 0


def mostrar_opciones():
    """
    Imprime las opciones disponibles del menú.

    Autor: Christian Tapia
    Fecha de creación: 2026-11-23

    Parámetros:
    Ninguno.

    Salida:
    None
    """
    print("\n========================================")
    print("  INTEGRADORA - MAPEO Y CONFIGURACIÓN")
    print("========================================")
    print("1. Ver información del dispositivo local")
    print("2. Escanear / mapear red")
    print("3. Ver inventario de dispositivos")
    print("4. Configurar IP del dispositivo (simulado)")
    print("5. Registrar / consultar incidencias")
    print("6. Ver reportes de logs")
    print("7. Generar tráfico simulado")
    print("0. Salir")
    print("========================================")


def ejecutar_opcion(opcion):
    """
    Ejecuta la acción asociada a la opción elegida.

    Autor: Christian Tapia
    Fecha de creación: 2026-11-23

    Parámetros:
    opcion (str): Número de opción capturado desde input().

    Salida:
    bool: False si el usuario eligió salir, True en caso contrario.
    """
    global intentos_invalidos

    if opcion == "1":
        print("\n--- Dispositivo local ---")
        mostrar_info_red()
        mostrar_resumido = input("¿Mostrar solo hostname e IP? (s/n): ").strip().lower()
        if mostrar_resumido in ("s", "si", "sí"):
            info = __import__("generador_logs").obtener_info_red()
            print(f"hostname: {info['hostname']}")
            print(f"ip: {info['ip_local']}")

        ok_info = guardar_info_dispositivo()
        ok_comando = guardar_comando_red()
        if ok_info and ok_comando:
            print("Datos e información de red guardados correctamente.")
        else:
            print("Error: no se pudieron guardar todos los datos en Network_Logs.jsonl")

    elif opcion == "2":
        escanear_red()

    elif opcion == "3":
        ver_inventario()

    elif opcion == "4":
        configurar_ip_simulada()

    elif opcion == "5":
        gestionar_incidencias()

    elif opcion == "6":
        mostrar_reportes()

    elif opcion == "7":
        print("\n--- Generación de tráfico ---")
        while True:
            entrada = input("¿Cuántos eventos generar? [10]: ").strip() or "10"
            try:
                cantidad = int(entrada)
                if cantidad > 0:
                    break
            except ValueError:
                pass
            print("Ingresa un entero positivo.")
        simular_trafico(cantidad)
        filtrar = input("¿Mostrar solo eventos bloqueados? (s/n): ").strip().lower()
        if filtrar in ("s", "si", "sí"):
            leer_logs_bloqueados()

    elif opcion == "0":
        print("Saliendo del sistema. ¡Hasta luego!")
        return False

    else:
        print("Opción no válida. Intenta de nuevo.")
        intentos_invalidos += 1
        if intentos_invalidos >= 3:
            print("Ayuda: elige un número del 0 al 7 mostrado en el menú.")
            intentos_invalidos = 0
    if opcion in ("0", "1", "2", "3", "4", "5", "6", "7"):
        intentos_invalidos = 0

    return True


def mostrar_menu():
    """
    Bucle principal del menú de consola.

    Autor: Christian Tapia 
    Fecha de creación: 2026-11-23

    Parámetros:
    Ninguno.

    Salida:
    None
    """
    continuar = True
    while continuar:
        mostrar_opciones()
        opcion = input("Selecciona una opción: ").strip()
        continuar = ejecutar_opcion(opcion)
        if continuar:
            input("\nPresiona Enter para continuar...")
            os.system("cls")
