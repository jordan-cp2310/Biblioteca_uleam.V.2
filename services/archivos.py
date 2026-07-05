import json
import os
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime

def asegurar_directorio(ruta: Path):
    ruta.parent.mkdir(parents=True, exist_ok=True)

def leer_json(ruta: Path) -> List[Dict]:
    if not ruta.exists():
        return []
    try:
        with open(ruta, 'r', encoding='utf-8') as f:
            datos = json.load(f)
            return datos if isinstance(datos, list) else []
    except (json.JSONDecodeError, IOError, OSError):
        return []

def escribir_json(ruta: Path, datos: List[Dict]) -> bool:
    try:
        asegurar_directorio(ruta)
        with open(ruta, 'w', encoding='utf-8') as f:
            json.dump(datos, f, indent=4, ensure_ascii=False)
        return True
    except (IOError, OSError, TypeError):
        return False

def leer_json_dict(ruta: Path) -> Dict:
    if not ruta.exists():
        return {}
    try:
        with open(ruta, 'r', encoding='utf-8') as f:
            datos = json.load(f)
            return datos if isinstance(datos, dict) else {}
    except (json.JSONDecodeError, IOError, OSError):
        return {}

def escribir_json_dict(ruta: Path, datos: Dict) -> bool:
    try:
        asegurar_directorio(ruta)
        with open(ruta, 'w', encoding='utf-8') as f:
            json.dump(datos, f, indent=4, ensure_ascii=False)
        return True
    except (IOError, OSError, TypeError):
        return False

def buscar_por_campo(datos: List[Dict], campo: str, valor: Any) -> Optional[Dict]:
    for item in datos:
        if item.get(campo) == valor:
            return item
    return None

def filtrar_por_campo(datos: List[Dict], campo: str, valor: Any) -> List[Dict]:
    return [item for item in datos if item.get(campo) == valor]

def actualizar_elemento(datos: List[Dict], id_campo: str, id_valor: Any, nuevos_datos: Dict) -> bool:
    for i, item in enumerate(datos):
        if item.get(id_campo) == id_valor:
            datos[i].update(nuevos_datos)
            return True
    return False

def eliminar_elemento(datos: List[Dict], id_campo: str, id_valor: Any) -> bool:
    for item in datos:
        if item.get(id_campo) == id_valor:
            item['activo'] = False
            return True
    return False

def eliminar_fisicamente(datos: List[Dict], id_campo: str, id_valor: Any) -> List[Dict]:
    return [item for item in datos if item.get(id_campo) != id_valor]

def generar_id(prefijo: str='') -> str:
    ts = datetime.now().strftime('%Y%m%d%H%M%S%f')
    return f'{prefijo}{ts}' if prefijo else ts

def exportar_csv(datos: List[Dict], ruta: Path) -> bool:
    try:
        import csv
        if not datos:
            return False
        asegurar_directorio(ruta)
        with open(ruta, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=datos[0].keys())
            writer.writeheader()
            writer.writerows(datos)
        return True
    except Exception:
        return False

def obtener_tamanio_archivo(ruta: Path) -> str:
    if not ruta.exists():
        return '0 B'
    size = ruta.stat().st_size
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size < 1024:
            return f'{size:.1f} {unit}'
        size /= 1024
    return f'{size:.1f} TB'
