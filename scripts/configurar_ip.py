"""
Configuración de IP del dispositivo.

Propósito:
Permitir practicar el flujo de cambio de dirección IP.
IMPORTANTE: en este proyecto SOLO se SIMULA el cambio.

==============================================================================
ADVERTENCIA DE SEGURIDAD / LABORATORIO
------------------------------------------------------------------------------
NO ejecutes comandos reales de cambio de IP, máscara o gateway en las
computadoras del laboratorio. Eso puede romper la conectividad del aula,
afectar a otros alumnos y violar las políticas institucionales.

Este módulo SOLO puede usarse con cambios REALES en:
  - Tu propia computadora personal
  - Una máquina virtual de práctica que TÚ controles
  - Un entorno autorizado explícitamente por el docente

En clase: usa únicamente la función configurar_ip_simulada().
==============================================================================
"""

from datetime import datetime
import ipaddress
import socket

from Output import ARCHIVO_LOG, guardar_jsonl, guardar_en_inventario


def validar_ipv4(valor):
    """Devuelve True si el valor tiene formato IPv4 válido."""
    try:
        ipaddress.IPv4Address(valor)
        return True
    except ipaddress.AddressValueError:
        return False


def validar_mascara(mascara):
    """Comprueba que la máscara tenga una forma válida y contigua."""
    try:
        ipaddress.IPv4Network(f"0.0.0.0/{mascara}", strict=False)
        return True
    except ipaddress.NetmaskValueError:
        return False


def pedir_confirmacion():
    """Pide una confirmación válida y devuelve True solo para 's'."""
    while True:
        respuesta = input("¿Continuar con la simulación? (s/n) [s]: ").strip().lower() or "s"
        if respuesta in ("s", "si", "sí"):
            return True
        if respuesta in ("n", "no"):
            return False
        print("Respuesta inválida. Escribe 's' para continuar o 'n' para cancelar.")


def _ejemplo_cambio_real_comentado():
    """
    Referencia COMENTADA de cómo se cambiaría la IP en Windows.

    Autor: Christian Tapia 
    Fecha de creación: 2026-11-23

    Parámetros:
    Ninguno.

    Salida:
    None
    """
    # ----------------------------------------------------------------------
    # COMANDO REAL (NO DESCOMENTAR EN LABORATORIO)
    # Solo para equipos propios / VM personal.
    #
    # import subprocess
    #
    # interfaz = "Ethernet"          # o el nombre de tu adaptador
    # nueva_ip = "192.168.1.50"
    # mascara = "255.255.255.0"
    # gateway = "192.168.1.1"
    #
    # subprocess.run([
    #     "netsh", "interface", "ip", "set", "address",
    #     f"name={interfaz}", "static", nueva_ip, mascara, gateway
    # ], check=True)
    #
    # En Linux (también COMENTADO / solo equipo propio):
    # subprocess.run([
    #     "sudo", "ip", "addr", "add", f"{nueva_ip}/24", "dev", "eth0"
    # ], check=True)
    # ----------------------------------------------------------------------
    pass


def configurar_ip_simulada():
    """
    Simula el proceso de cambiar la IP: pide datos, muestra pasos
    fingidos y registra el intento en Network_Logs.jsonl.

    Autor: Christian Tapia
    Fecha de creación: 2026-11-23

    Parámetros:
    Ninguno.

    Salida:
    dict: Registro del cambio simulado.
    """
    print("\n--- Configurar IP (SIMULACIÓN) ---")
    print("Recuerda: en el laboratorio NO se cambia la IP real.")
    print("Este flujo solo simula el proceso y guarda un registro.\n")

    # Código mínimo ejecutable: solicita datos y finge el proceso.
    interfaz = input("Nombre de la interfaz [Ethernet]: ").strip() or "Ethernet"

    while True:
        nueva_ip = input("Nueva IP [192.168.1.50]: ").strip() or "192.168.1.50"
        if validar_ipv4(nueva_ip):
            break
        print("Nueva IP inválida. Usa una dirección IPv4 válida.")

    while True:
        mascara = input("Máscara [255.255.255.0]: ").strip() or "255.255.255.0"
        if validar_mascara(mascara):
            break
        print("Máscara inválida. Usa una máscara IPv4 contigua.")

    while True:
        gateway = input("Gateway [192.168.1.1]: ").strip() or "192.168.1.1"
        if validar_ipv4(gateway):
            break
        print("Gateway inválido. Usa una dirección IPv4 válida.")

    try:
        if ipaddress.IPv4Address(nueva_ip) not in ipaddress.IPv4Network(
            f"{gateway}/{mascara}", strict=False
        ):
            print("Advertencia: la nueva IP y el gateway no pertenecen a la misma red.")
    except (ipaddress.AddressValueError, ipaddress.NetmaskValueError):
        print("No fue posible comprobar si la IP y el gateway están en la misma red.")

    if not pedir_confirmacion():
        print("Simulación cancelada. No se guardó ningún registro.")
        return {"resultado": "cancelado"}

    print("\nSimulando configuración...")
    print(f"  [1/4] Seleccionando interfaz: {interfaz}")
    print(f"  [2/4] Asignando IP estática: {nueva_ip}")
    print(f"  [3/4] Aplicando máscara: {mascara}")
    print(f"  [4/4] Configurando gateway: {gateway}")
    print("Simulación completada (NO se modificó la red real).\n")

    # Referencia educativa: el cambio real permanece comentado.
    _ejemplo_cambio_real_comentado()

    registro = {
        "timestamp": datetime.now().isoformat(),
        "tipo": "configuracion_ip_simulada",
        "interfaz": interfaz,
        "ip": nueva_ip,
        "mascara": mascara,
        "gateway": gateway,
        "hostname": socket.gethostname(),
        "resultado": "simulado",
        "aviso": "No ejecutar en equipos del laboratorio",
    }

    ok = guardar_jsonl(registro, ARCHIVO_LOG)
    if ok:
        print("Registro guardado en Network_Logs.jsonl")
    else:
        print("No se pudo guardar el registro.")

    resumen = {
        "timestamp": registro["timestamp"],
        "tipo": "actualizacion_ip_simulada",
        "hostname": registro["hostname"],
        "ip": nueva_ip,
        "estado": "actualizado",
    }
    ok_inventario = guardar_en_inventario(resumen)
    if ok_inventario:
        print("Resumen agregado a Inventario_Red.jsonl")
    else:
        print("No se pudo agregar el resumen al inventario.")

    print("\nResumen:")
    print(f"{'Campo':<12} {'Valor':<25}")
    print("-" * 37)
    print(f"{'Interfaz':<12} {interfaz:<25}")
    print(f"{'IP':<12} {nueva_ip:<25}")
    print(f"{'Máscara':<12} {mascara:<25}")
    print(f"{'Gateway':<12} {gateway:<25}")

    return registro
