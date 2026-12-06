import platform
import socket
import subprocess
from datetime import datetime

from Output import ARCHIVO_LOG, guardar_jsonl

try:
    import psutil
except ImportError:
    psutil = None


def obtener_ip_local():
    """Obtiene la IP local sin requerir conexión permanente."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as conexion:
            conexion.connect(("8.8.8.8", 80))
            return conexion.getsockname()[0]
    except OSError:
        try:
            return socket.gethostbyname(socket.gethostname())
        except socket.gaierror:
            return "127.0.0.1"


def obtener_mac_local():
    """Obtiene la dirección MAC de una interfaz activa cuando es posible."""
    if psutil:
        for interfaces in psutil.net_if_addrs().values():
            for direccion in interfaces:
                mac = getattr(direccion, "address", "")
                if (
                    mac
                    and mac != "00:00:00:00:00:00"
                    and ":" in mac
                ):
                    return mac
    return "No disponible"


def obtener_info_dispositivo():
    """Construye un diccionario con la información básica del dispositivo."""
    data = {
        "timestamp": datetime.now().isoformat(),
        "hostname": socket.gethostname(),
        "fqdn": socket.getfqdn(),
        "ip": obtener_ip_local(),
        "mac": obtener_mac_local(),
        "system": platform.system(),
        "release": platform.release(),
        "version": platform.version(),
        "machine": platform.machine(),
        "processor": platform.processor() or "No disponible",
        "python_version": platform.python_version(),
    }

    if psutil:
        data.update({
            "cpu_count_logical": psutil.cpu_count(),
            "cpu_count_physical": psutil.cpu_count(logical=False),
            "memory_total": psutil.virtual_memory().total,
            "memory_available": psutil.virtual_memory().available,
            "disk_partitions": [
                {
                    "device": particion.device,
                    "mountpoint": particion.mountpoint,
                    "fstype": particion.fstype,
                }
                for particion in psutil.disk_partitions()
            ],
            "network_interfaces": {
                nombre: [
                    {
                        "family": str(direccion.family),
                        "address": direccion.address,
                        "netmask": direccion.netmask,
                    }
                    for direccion in direcciones
                ]
                for nombre, direcciones in psutil.net_if_addrs().items()
            },
        })

    return data


def guardar_info_dispositivo(jsonl_file=ARCHIVO_LOG):
    """
    Obtiene información del dispositivo mediante librerías Python
    y la agrega a un archivo JSONL.
    """
    data = obtener_info_dispositivo()
    return guardar_jsonl(data, jsonl_file)


def guardar_comando_red(jsonl_file=ARCHIVO_LOG):
    """
    Ejecuta ipconfig o ifconfig dependiendo del sistema operativo
    y guarda la salida en JSONL.
    """
    sistema = platform.system()

    try:
        if sistema.lower() == "windows":
            resultado = subprocess.run(
                ["ipconfig", "/all"],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="ignore",
                timeout=10,
                check=False,
            )
            salida = resultado.stdout
            comando = "ipconfig /all"
        else:
            resultado = subprocess.run(
                ["ip", "addr", "show"],
                capture_output=True,
                text=True,
                timeout=10,
                check=False,
            )
            salida = resultado.stdout
            comando = "ip addr show"
            if resultado.returncode != 0:
                resultado = subprocess.run(
                    ["ifconfig"],
                    capture_output=True,
                    text=True,
                    timeout=10,
                    check=False,
                )
                salida = resultado.stdout
                comando = "ifconfig"

        data = {
            "timestamp": datetime.now().isoformat(),
            "command": comando,
            "output": salida,
            "returncode": resultado.returncode,
        }

        return guardar_jsonl(data, jsonl_file)

    except Exception as e:
        return guardar_jsonl({
            "timestamp": datetime.utcnow().isoformat(),
            "error": str(e),
        }, jsonl_file)
