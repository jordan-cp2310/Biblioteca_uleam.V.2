import zipfile
import shutil
import os
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Tuple, Optional
from services.config import BASE_DIR, DATOS_DIR, BACKUPS_DIR, ARCHIVOS

def crear_backup(nombre: Optional[str]=None) -> Tuple[bool, str]:
    try:
        BACKUPS_DIR.mkdir(parents=True, exist_ok=True)
        if not nombre:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            nombre = f'backup_{timestamp}.zip'
        if not nombre.endswith('.zip'):
            nombre += '.zip'
        ruta_backup = BACKUPS_DIR / nombre
        with zipfile.ZipFile(ruta_backup, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for nombre_archivo, ruta in ARCHIVOS.items():
                if ruta.exists():
                    zipf.write(ruta, arcname=f'datos/{ruta.name}')
            config_ruta = BASE_DIR / 'datos' / 'configuracion.json'
            if config_ruta.exists():
                zipf.write(config_ruta, arcname='datos/configuracion.json')
            import json
            metadata = {'fecha_creacion': datetime.now().isoformat(), 'version': '1.0', 'archivos_incluidos': [str(r.name) for r in ARCHIVOS.values() if r.exists()]}
            zipf.writestr('backup_metadata.json', json.dumps(metadata, indent=2, ensure_ascii=False))
        tamanio = ruta_backup.stat().st_size
        tamanio_str = _formatear_tamanio(tamanio)
        return (True, f'Backup creado: {nombre} ({tamanio_str})')
    except Exception as e:
        return (False, f'Error al crear backup: {str(e)}')

def restaurar_backup(ruta_backup: str) -> Tuple[bool, str]:
    try:
        ruta = Path(ruta_backup)
        if not ruta.exists():
            return (False, 'El archivo de backup no existe.')
        if not zipfile.is_zipfile(ruta):
            return (False, 'El archivo no es un ZIP válido.')
        crear_backup(f'pre_restauracion_{datetime.now().strftime('%Y%m%d_%H%M%S')}')
        with zipfile.ZipFile(ruta, 'r') as zipf:
            nombres = zipf.namelist()
            datos_archivos = [n for n in nombres if n.startswith('datos/')]
            if not datos_archivos:
                return (False, 'El backup no contiene archivos de datos.')
            DATOS_DIR.mkdir(parents=True, exist_ok=True)
            for nombre_zip in datos_archivos:
                nombre_archivo = Path(nombre_zip).name
                ruta_destino = DATOS_DIR / nombre_archivo
                with zipf.open(nombre_zip) as src, open(ruta_destino, 'wb') as dst:
                    dst.write(src.read())
        return (True, f'Restauración exitosa desde {ruta.name}. Se restauraron {len(datos_archivos)} archivos.')
    except Exception as e:
        return (False, f'Error al restaurar backup: {str(e)}')

def listar_backups() -> List[Dict]:
    if not BACKUPS_DIR.exists():
        return []
    backups = []
    for archivo in sorted(BACKUPS_DIR.glob('*.zip'), reverse=True):
        stat = archivo.stat()
        backups.append({'nombre': archivo.name, 'ruta': str(archivo), 'tamanio': _formatear_tamanio(stat.st_size), 'tamanio_bytes': stat.st_size, 'fecha_modificacion': datetime.fromtimestamp(stat.st_mtime).isoformat(), 'fecha_display': datetime.fromtimestamp(stat.st_mtime).strftime('%d/%m/%Y %H:%M')})
    return backups

def eliminar_backup(nombre: str) -> Tuple[bool, str]:
    ruta = BACKUPS_DIR / nombre
    if not ruta.exists():
        return (False, 'El backup no existe.')
    try:
        ruta.unlink()
        return (True, f"Backup '{nombre}' eliminado.")
    except OSError as e:
        return (False, f'Error al eliminar: {str(e)}')

def limpiar_backups_antiguos(mantener: int=10) -> Tuple[bool, str]:
    backups = listar_backups()
    if len(backups) <= mantener:
        return (True, f'No hay backups para limpiar (total: {len(backups)}).')
    eliminados = 0
    for backup in backups[mantener:]:
        ok, _ = eliminar_backup(backup['nombre'])
        if ok:
            eliminados += 1
    return (True, f'Se eliminaron {eliminados} backups antiguos.')

def obtener_info_backup(ruta_backup: str) -> Optional[Dict]:
    try:
        import json
        with zipfile.ZipFile(ruta_backup, 'r') as zipf:
            if 'backup_metadata.json' in zipf.namelist():
                with zipf.open('backup_metadata.json') as f:
                    return json.load(f)
    except Exception:
        pass
    return None

def _formatear_tamanio(bytes_size: int) -> str:
    for unidad in ['B', 'KB', 'MB', 'GB']:
        if bytes_size < 1024:
            return f'{bytes_size:.1f} {unidad}'
        bytes_size /= 1024
    return f'{bytes_size:.1f} TB'

def backup_automatico_si_necesario() -> bool:
    from services.config import obtener_valor
    if not obtener_valor('sistema', 'backup_automatico', True):
        return False
    hoy = datetime.now().strftime('%Y%m%d')
    backups = listar_backups()
    for backup in backups:
        if hoy in backup['nombre']:
            return False
    ok, _ = crear_backup()
    return ok
