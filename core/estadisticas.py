from typing import Dict, List
from datetime import datetime, timedelta
from services.archivos import leer_json
from services.config import ARCHIVOS
from services.recursividad import merge_sort, suma_recursiva
from core.permisos import requiere_permiso

@requiere_permiso('ver_estadisticas')
def obtener_dashboard() -> Dict:
    libros = leer_json(ARCHIVOS['libros'])
    usuarios = leer_json(ARCHIVOS['usuarios'])
    prestamos = leer_json(ARCHIVOS['prestamos'])
    multas = leer_json(ARCHIVOS['multas'])
    libros_activos = [l for l in libros if l.get('activo', True)]
    usuarios_activos = [u for u in usuarios if u.get('activo', True)]
    prestamos_activos = [p for p in prestamos if p.get('estado') in ('activo', 'renovado')]
    multas_pendientes = [m for m in multas if m.get('estado') == 'pendiente']
    return {'libros': {'total': len(libros_activos), 'disponibles': sum((1 for l in libros_activos if l.get('cantidad_disponible', 0) > 0)), 'agotados': sum((1 for l in libros_activos if l.get('cantidad_disponible', 0) == 0)), 'ejemplares_totales': sum((l.get('cantidad_total', 0) for l in libros_activos))}, 'usuarios': {'total': len(usuarios_activos), 'por_rol': _contar_por_campo(usuarios_activos, 'rol'), 'con_multas': sum((1 for u in usuarios_activos if u.get('multas_pendientes', 0) > 0))}, 'prestamos': {'activos': len(prestamos_activos), 'total_historico': len(prestamos), 'devueltos': sum((1 for p in prestamos if p.get('estado') == 'devuelto')), 'vencidos': _contar_vencidos(prestamos_activos)}, 'multas': {'pendientes': len(multas_pendientes), 'monto_pendiente': round(sum((m.get('monto_total', 0) for m in multas_pendientes)), 2), 'total_recaudado': round(sum((m.get('monto_total', 0) for m in multas if m.get('estado') == 'pagada')), 2)}}

@requiere_permiso('ver_estadisticas')
def libros_mas_prestados(limite: int=10) -> List[Dict]:
    prestamos = leer_json(ARCHIVOS['prestamos'])
    libros = leer_json(ARCHIVOS['libros'])
    conteo = {}
    for p in prestamos:
        lid = p.get('libro_id', '')
        conteo[lid] = conteo.get(lid, 0) + 1
    resultado = []
    for libro in libros:
        if libro.get('activo', True):
            lid = libro.get('id', '')
            resultado.append({**libro, 'veces_prestado': conteo.get(lid, 0)})
    resultado = merge_sort(resultado, 'veces_prestado', ascendente=False)
    return resultado[:limite]

@requiere_permiso('ver_estadisticas')
def usuarios_mas_activos(limite: int=10) -> List[Dict]:
    usuarios = leer_json(ARCHIVOS['usuarios'])
    activos = [u for u in usuarios if u.get('activo', True) and u.get('rol') == 'cliente']
    ordenados = merge_sort(activos, 'total_prestamos', ascendente=False)
    return ordenados[:limite]

@requiere_permiso('ver_estadisticas')
def prestamos_por_mes(anio: int=None) -> List[Dict]:
    if not anio:
        anio = datetime.now().year
    prestamos = leer_json(ARCHIVOS['prestamos'])
    meses = {i: 0 for i in range(1, 13)}
    nombres_meses = {1: 'Enero', 2: 'Febrero', 3: 'Marzo', 4: 'Abril', 5: 'Mayo', 6: 'Junio', 7: 'Julio', 8: 'Agosto', 9: 'Septiembre', 10: 'Octubre', 11: 'Noviembre', 12: 'Diciembre'}
    for p in prestamos:
        try:
            fecha = datetime.fromisoformat(p.get('fecha_prestamo', ''))
            if fecha.year == anio:
                meses[fecha.month] += 1
        except ValueError:
            continue
    return [{'mes': nombres_meses[m], 'numero_mes': m, 'cantidad': cant} for m, cant in meses.items()]

@requiere_permiso('ver_estadisticas')
def libros_por_categoria() -> List[Dict]:
    libros = leer_json(ARCHIVOS['libros'])
    activos = [l for l in libros if l.get('activo', True)]
    conteo = _contar_por_campo(activos, 'categoria')
    resultado = [{'categoria': cat, 'cantidad': cant} for cat, cant in conteo.items()]
    return merge_sort(resultado, 'cantidad', ascendente=False)

@requiere_permiso('ver_estadisticas')
def tendencia_multas(dias: int=30) -> List[Dict]:
    multas = leer_json(ARCHIVOS['multas'])
    inicio = datetime.now() - timedelta(days=dias)
    conteo_dia = {}
    for m in multas:
        try:
            fecha = datetime.fromisoformat(m.get('fecha_generacion', ''))
            if fecha >= inicio:
                dia = fecha.strftime('%Y-%m-%d')
                conteo_dia[dia] = conteo_dia.get(dia, 0) + 1
        except ValueError:
            continue
    resultado = [{'fecha': d, 'cantidad': c} for d, c in sorted(conteo_dia.items())]
    return resultado

@requiere_permiso('ver_estadisticas')
def tasa_devolucion_a_tiempo() -> Dict:
    prestamos = leer_json(ARCHIVOS['prestamos'])
    devueltos = [p for p in prestamos if p.get('estado') == 'devuelto']
    if not devueltos:
        return {'a_tiempo': 0, 'tarde': 0, 'porcentaje_tiempo': 0}
    from models.prestamo import Prestamo
    a_tiempo = 0
    tarde = 0
    for p in devueltos:
        obj = Prestamo.from_dict(p)
        if obj.dias_retraso() == 0:
            a_tiempo += 1
        else:
            tarde += 1
    total = a_tiempo + tarde
    return {'a_tiempo': a_tiempo, 'tarde': tarde, 'porcentaje_tiempo': round(a_tiempo / total * 100, 1) if total > 0 else 0}

def _contar_por_campo(lista: List[Dict], campo: str) -> Dict:
    conteo = {}
    for item in lista:
        val = item.get(campo, 'Desconocido')
        conteo[val] = conteo.get(val, 0) + 1
    return conteo

def _contar_vencidos(prestamos_activos: List[Dict]) -> int:
    from models.prestamo import Prestamo
    return sum((1 for p in prestamos_activos if Prestamo.from_dict(p).esta_vencido()))
