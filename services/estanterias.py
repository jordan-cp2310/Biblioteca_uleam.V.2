from typing import List, Dict, Optional, Tuple
from services.archivos import leer_json, escribir_json
from services.config import ARCHIVOS

def parsear_ubicacion(ubicacion: str) -> Tuple[str, int, int]:
    partes = ubicacion.upper().split('-')
    if len(partes) != 3:
        return ('A', 1, 1)
    try:
        return (partes[0], int(partes[1]), int(partes[2]))
    except ValueError:
        return ('A', 1, 1)

def formatear_ubicacion(seccion: str, estante: int, posicion: int) -> str:
    return f'{seccion.upper()}-{estante:02d}-{posicion:02d}'

def obtener_mapa_estanterias(libros: List[Dict]) -> Dict:
    mapa = {}
    for libro in libros:
        if not libro.get('activo', True):
            continue
        ub = libro.get('ubicacion_estanteria', '')
        if not ub:
            continue
        sec, est, pos = parsear_ubicacion(ub)
        mapa.setdefault(sec, {}).setdefault(est, {})[pos] = libro
    return mapa

def obtener_libros_por_seccion(libros: List[Dict], seccion: str) -> List[Dict]:
    resultado = []
    for libro in libros:
        if not libro.get('activo', True):
            continue
        sec, _, _ = parsear_ubicacion(libro.get('ubicacion_estanteria', ''))
        if sec.upper() == seccion.upper():
            resultado.append(libro)
    return resultado

def obtener_libros_por_estante(libros: List[Dict], seccion: str, estante: int) -> List[Dict]:
    resultado = []
    for libro in libros:
        if not libro.get('activo', True):
            continue
        sec, est, _ = parsear_ubicacion(libro.get('ubicacion_estanteria', ''))
        if sec.upper() == seccion.upper() and est == estante:
            resultado.append(libro)
    return resultado

def sugerir_ubicacion(libros: List[Dict], categoria: str) -> str:
    CATEGORIA_SECCION = {'Ficción': 'A', 'Ciencia': 'B', 'Historia': 'C', 'Tecnología': 'D', 'Arte': 'E', 'Filosofía': 'F', 'Derecho': 'G', 'Medicina': 'H', 'Educación': 'I', 'Infantil': 'J'}
    seccion = CATEGORIA_SECCION.get(categoria, 'Z')
    libros_seccion = obtener_libros_por_seccion(libros, seccion)
    if not libros_seccion:
        return formatear_ubicacion(seccion, 1, 1)
    posiciones_usadas = set()
    for libro in libros_seccion:
        _, est, pos = parsear_ubicacion(libro.get('ubicacion_estanteria', ''))
        posiciones_usadas.add((est, pos))
    for estante in range(1, 21):
        for posicion in range(1, 31):
            if (estante, posicion) not in posiciones_usadas:
                return formatear_ubicacion(seccion, estante, posicion)
    return formatear_ubicacion(seccion, 99, 99)

def validar_ubicacion(ubicacion: str) -> Tuple[bool, str]:
    if not ubicacion:
        return (True, '')
    partes = ubicacion.upper().split('-')
    if len(partes) != 3:
        return (False, 'Formato incorrecto. Use: SECCIÓN-ESTANTE-POSICIÓN (ej: A-01-03)')
    seccion, estante, posicion = partes
    if not seccion.isalpha() or len(seccion) != 1:
        return (False, 'La sección debe ser una sola letra (A-Z).')
    try:
        e = int(estante)
        p = int(posicion)
        if e < 1 or e > 99:
            return (False, 'El estante debe estar entre 01 y 99.')
        if p < 1 or p > 99:
            return (False, 'La posición debe estar entre 01 y 99.')
    except ValueError:
        return (False, 'Estante y posición deben ser números.')
    return (True, '')

def obtener_estadisticas_estanterias(libros: List[Dict]) -> Dict:
    secciones = {}
    sin_ubicacion = 0
    for libro in libros:
        if not libro.get('activo', True):
            continue
        ub = libro.get('ubicacion_estanteria', '')
        if not ub:
            sin_ubicacion += 1
            continue
        sec, _, _ = parsear_ubicacion(ub)
        secciones[sec] = secciones.get(sec, 0) + 1
    return {'secciones': secciones, 'total_secciones': len(secciones), 'sin_ubicacion': sin_ubicacion, 'total_libros_ubicados': sum(secciones.values())}

def reubicar_libro(libros: List[Dict], libro_id: str, nueva_ubicacion: str) -> Tuple[bool, str]:
    ok, msg = validar_ubicacion(nueva_ubicacion)
    if not ok:
        return (False, msg)
    for libro in libros:
        if libro.get('id') == libro_id:
            continue
        if libro.get('activo', True) and libro.get('ubicacion_estanteria', '').upper() == nueva_ubicacion.upper():
            return (False, f'La ubicación {nueva_ubicacion} ya está ocupada por: {libro.get('titulo', 'N/D')}')
    for libro in libros:
        if libro.get('id') == libro_id:
            libro['ubicacion_estanteria'] = nueva_ubicacion.upper()
            return (True, 'Ubicación actualizada correctamente.')
    return (False, 'Libro no encontrado.')
