import json
import os
from pathlib import Path
BASE_DIR = Path(__file__).parent.parent
DATOS_DIR = BASE_DIR / 'datos'
ASSETS_DIR = BASE_DIR / 'assets'
REPORTES_DIR = BASE_DIR / 'reportes'
BACKUPS_DIR = BASE_DIR / 'backups'
LOGS_DIR = BASE_DIR / 'datos'
ARCHIVOS = {'libros': DATOS_DIR / 'libros.json', 'usuarios': DATOS_DIR / 'usuarios.json', 'prestamos': DATOS_DIR / 'prestamos.json', 'multas': DATOS_DIR / 'multas.json', 'roles': DATOS_DIR / 'roles.json', 'logs': DATOS_DIR / 'logs.json', 'configuracion': DATOS_DIR / 'configuracion.json'}
CONFIG_DEFAULT = {'biblioteca': {'nombre': 'Biblioteca Municipal', 'direccion': 'Av. Principal 123', 'telefono': '555-0100', 'email': 'biblioteca@ejemplo.com', 'logo': 'assets/logo.png'}, 'prestamos': {'dias_prestamo': 14, 'max_renovaciones': 2, 'max_prestamos_por_usuario': 5, 'dias_renovacion': 7}, 'multas': {'monto_por_dia': 0.5, 'moneda': 'USD', 'gracia_dias': 1}, 'sistema': {'tema': 'light', 'idioma': 'es', 'backup_automatico': True, 'frecuencia_backup': 'diario', 'notificaciones_email': False, 'dias_aviso_vencimiento': 2}, 'seguridad': {'intentos_login': 3, 'tiempo_bloqueo': 15, 'session_timeout': 60, 'require_password_complex': True}}

def cargar_configuracion() -> dict:
    ruta = ARCHIVOS['configuracion']
    if ruta.exists():
        try:
            with open(ruta, 'r', encoding='utf-8') as f:
                config = json.load(f)
            for seccion, valores in CONFIG_DEFAULT.items():
                if seccion not in config:
                    config[seccion] = valores
                else:
                    for clave, valor in valores.items():
                        if clave not in config[seccion]:
                            config[seccion][clave] = valor
            return config
        except (json.JSONDecodeError, IOError):
            return CONFIG_DEFAULT.copy()
    return CONFIG_DEFAULT.copy()

def guardar_configuracion(config: dict) -> bool:
    try:
        DATOS_DIR.mkdir(parents=True, exist_ok=True)
        with open(ARCHIVOS['configuracion'], 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=4, ensure_ascii=False)
        return True
    except IOError:
        return False

def obtener_valor(seccion: str, clave: str, default=None):
    config = cargar_configuracion()
    return config.get(seccion, {}).get(clave, default)
CONFIG = cargar_configuracion()
