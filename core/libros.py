from typing import List, Optional, Tuple
from datetime import datetime
from models.libro import Libro
from services.archivos import leer_json, escribir_json, buscar_por_campo, filtrar_por_campo, generar_id
from services.validaciones import validar_libro
from services.estanterias import sugerir_ubicacion, validar_ubicacion
from services.config import ARCHIVOS
from services.logs import log_info, log_success, log_error, log_audit
from services.recursividad import merge_sort, filtrar_recursivo
from core.permisos import requiere_permiso

@requiere_permiso('agregar_libro')
def agregar_libro(datos: dict, usuario_id: str='sistema') -> Tuple[bool, str]:
    ok, errores = validar_libro(datos)
    if not ok:
        return (False, 'Errores de validación:\n• ' + '\n• '.join(errores))
    libros = leer_json(ARCHIVOS['libros'])
    isbn = datos.get('isbn', '').replace('-', '')
    for libro in libros:
        if libro.get('isbn', '').replace('-', '') == isbn and libro.get('activo', True):
            return (False, f'Ya existe un libro con el ISBN {isbn}.')
    ubicacion = datos.get('ubicacion_estanteria', '')
    if not ubicacion:
        ubicacion = sugerir_ubicacion(libros, datos.get('categoria', ''))
    else:
        ok_ub, msg_ub = validar_ubicacion(ubicacion)
        if not ok_ub:
            return (False, msg_ub)
    cantidad_total = int(datos.get('cantidad_total', 1))
    nuevo_libro = Libro(id=generar_id('LIB'), titulo=datos.get('titulo', '').strip(), autor=datos.get('autor', '').strip(), isbn=isbn, categoria=datos.get('categoria', '').strip(), editorial=datos.get('editorial', '').strip(), anio_publicacion=int(datos.get('anio_publicacion', datetime.now().year)), cantidad_total=cantidad_total, cantidad_disponible=cantidad_total, ubicacion_estanteria=ubicacion.upper(), descripcion=datos.get('descripcion', '').strip(), idioma=datos.get('idioma', 'Español'), paginas=int(datos.get('paginas', 0)), imagen_portada=datos.get('imagen_portada', ''))
    libros.append(nuevo_libro.to_dict())
    escribir_json(ARCHIVOS['libros'], libros)
    log_success(f"Libro agregado: '{nuevo_libro.titulo}'", usuario_id=usuario_id, modulo='libros')
    return (True, f"Libro '{nuevo_libro.titulo}' agregado exitosamente. Ubicación: {ubicacion}")

@requiere_permiso('ver_libros')
def obtener_todos_los_libros(solo_activos: bool=True) -> List[dict]:
    libros = leer_json(ARCHIVOS['libros'])
    if solo_activos:
        return [l for l in libros if l.get('activo', True)]
    return libros

@requiere_permiso('ver_libros')
def obtener_libro_por_id(libro_id: str) -> Optional[dict]:
    libros = leer_json(ARCHIVOS['libros'])
    return buscar_por_campo(libros, 'id', libro_id)

@requiere_permiso('ver_libros')
def buscar_libros(termino: str, campo: str='todos') -> List[dict]:
    libros = leer_json(ARCHIVOS['libros'])
    activos = [l for l in libros if l.get('activo', True)]
    termino = termino.strip().lower()
    if not termino:
        return activos
    campos_busqueda = {'titulo': ['titulo'], 'autor': ['autor'], 'isbn': ['isbn'], 'categoria': ['categoria'], 'editorial': ['editorial'], 'todos': ['titulo', 'autor', 'isbn', 'categoria', 'editorial', 'descripcion']}
    campos = campos_busqueda.get(campo, campos_busqueda['todos'])
    filtros = [(c, termino) for c in campos]
    return filtrar_recursivo(activos, filtros[:1]) if len(filtros) == 1 else _buscar_en_multiples_campos(activos, termino, campos)

def _buscar_en_multiples_campos(libros: List[dict], termino: str, campos: List[str]) -> List[dict]:
    resultado = []
    for libro in libros:
        for campo in campos:
            if termino in str(libro.get(campo, '')).lower():
                resultado.append(libro)
                break
    return resultado

@requiere_permiso('ver_libros')
def filtrar_libros(categoria: str='', disponible: bool=None) -> List[dict]:
    libros = leer_json(ARCHIVOS['libros'])
    activos = [l for l in libros if l.get('activo', True)]
    if categoria:
        activos = [l for l in activos if l.get('categoria', '').lower() == categoria.lower()]
    if disponible is True:
        activos = [l for l in activos if l.get('cantidad_disponible', 0) > 0]
    elif disponible is False:
        activos = [l for l in activos if l.get('cantidad_disponible', 0) == 0]
    return activos

@requiere_permiso('editar_libro')
def actualizar_libro(libro_id: str, datos: dict, usuario_id: str='sistema') -> Tuple[bool, str]:
    libros = leer_json(ARCHIVOS['libros'])
    encontrado = False
    for libro in libros:
        if libro.get('id') == libro_id:
            if 'titulo' in datos:
                libro['titulo'] = datos['titulo'].strip()
            if 'autor' in datos:
                libro['autor'] = datos['autor'].strip()
            if 'categoria' in datos:
                libro['categoria'] = datos['categoria'].strip()
            if 'editorial' in datos:
                libro['editorial'] = datos['editorial'].strip()
            if 'anio_publicacion' in datos:
                libro['anio_publicacion'] = int(datos['anio_publicacion'])
            if 'descripcion' in datos:
                libro['descripcion'] = datos['descripcion'].strip()
            if 'idioma' in datos:
                libro['idioma'] = datos['idioma']
            if 'paginas' in datos:
                libro['paginas'] = int(datos['paginas'])
            if 'imagen_portada' in datos:
                libro['imagen_portada'] = datos['imagen_portada']
            if 'ubicacion_estanteria' in datos:
                ok, msg = validar_ubicacion(datos['ubicacion_estanteria'])
                if not ok:
                    return (False, msg)
                libro['ubicacion_estanteria'] = datos['ubicacion_estanteria'].upper()
            if 'cantidad_total' in datos:
                nueva_cant = int(datos['cantidad_total'])
                diferencia = nueva_cant - libro.get('cantidad_total', 0)
                libro['cantidad_total'] = nueva_cant
                libro['cantidad_disponible'] = max(0, libro.get('cantidad_disponible', 0) + diferencia)
            encontrado = True
            break
    if not encontrado:
        return (False, 'Libro no encontrado.')
    escribir_json(ARCHIVOS['libros'], libros)
    log_audit(f'Libro actualizado: {libro_id}', usuario_id=usuario_id, modulo='libros')
    return (True, 'Libro actualizado exitosamente.')

@requiere_permiso('eliminar_libro')
def eliminar_libro(libro_id: str, usuario_id: str='sistema') -> Tuple[bool, str]:
    libros = leer_json(ARCHIVOS['libros'])
    for libro in libros:
        if libro.get('id') == libro_id:
            if not libro.get('activo', True):
                return (False, 'El libro ya está desactivado.')
            prestamos = leer_json(ARCHIVOS['prestamos'])
            prestamos_activos = [p for p in prestamos if p.get('libro_id') == libro_id and p.get('estado') == 'activo']
            if prestamos_activos:
                return (False, f'No se puede eliminar: el libro tiene {len(prestamos_activos)} préstamo(s) activo(s).')
            libro['activo'] = False
            escribir_json(ARCHIVOS['libros'], libros)
            log_audit(f'Libro eliminado: {libro_id} - {libro.get('titulo', '')}', usuario_id=usuario_id, modulo='libros')
            return (True, f"Libro '{libro.get('titulo', '')}' eliminado exitosamente.")
    return (False, 'Libro no encontrado.')

def obtener_categorias() -> List[str]:
    libros = leer_json(ARCHIVOS['libros'])
    categorias = set((l.get('categoria', '') for l in libros if l.get('activo', True) and l.get('categoria')))
    return sorted(categorias)

def obtener_libro_por_isbn(isbn: str) -> Optional[dict]:
    libros = leer_json(ARCHIVOS['libros'])
    isbn_limpio = isbn.replace('-', '')
    for libro in libros:
        if libro.get('isbn', '').replace('-', '') == isbn_limpio and libro.get('activo', True):
            return libro
    return None

def ordenar_libros(libros: List[dict], campo: str='titulo', ascendente: bool=True) -> List[dict]:
    return merge_sort(libros, campo, ascendente)
