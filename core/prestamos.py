from typing import List, Optional, Tuple
from datetime import datetime, timedelta
from models.prestamo import Prestamo
from services.archivos import leer_json, escribir_json, buscar_por_campo, generar_id
from services.config import ARCHIVOS, obtener_valor
from services.logs import log_success, log_audit, log_warning
from core.permisos import requiere_permiso, verificar_acceso

@requiere_permiso('crear_prestamo')
def crear_prestamo(libro_id: str, usuario_id: str, bibliotecario_id: str='') -> Tuple[bool, str]:
    libros = leer_json(ARCHIVOS['libros'])
    usuarios = leer_json(ARCHIVOS['usuarios'])
    prestamos = leer_json(ARCHIVOS['prestamos'])
    libro = buscar_por_campo(libros, 'id', libro_id)
    if not libro or not libro.get('activo', True):
        return (False, 'Libro no encontrado o inactivo.')
    if libro.get('cantidad_disponible', 0) <= 0:
        return (False, f"No hay ejemplares disponibles de '{libro.get('titulo', '')}'.")
    usuario = buscar_por_campo(usuarios, 'id', usuario_id)
    if not usuario or not usuario.get('activo', True):
        return (False, 'Usuario no encontrado o inactivo.')
    prestamos_vencidos = []

    for p in prestamos:

         if p.get('usuario_id') == usuario_id:

             if p.get('estado') in ('activo', 'renovado'):

                 obj = Prestamo.from_dict(p)

                 if obj.esta_vencido():

                     prestamos_vencidos.append(p)
    if prestamos_vencidos:

         return (
             False,
             'El usuario tiene préstamos vencidos. Debe devolverlos antes de solicitar nuevos libros.'
        )                
    if usuario.get('multas_pendientes', 0) > 0:
        return (False, f'El usuario tiene multas pendientes de ${usuario['multas_pendientes']:.2f}.')
    max_prestamos = obtener_valor('prestamos', 'max_prestamos_por_usuario', 5)
    if usuario.get('prestamos_activos', 0) >= max_prestamos:
        return (False, f'El usuario alcanzó el límite de {max_prestamos} préstamos activos.')
    prestamo_existente = [p for p in prestamos if p.get('libro_id') == libro_id and p.get('usuario_id') == usuario_id and (p.get('estado') == 'activo')]
    if prestamo_existente:
        return (False, 'El usuario ya tiene prestado este libro.')
    paginas = int(libro.get('paginas',0)or 0)
    if paginas <= 100:
        dias = 7
    elif paginas <= 200:
        dias = 15
    elif paginas<= 400:
        dias =21
    else:
        dias =30        
    fecha_prestamo = datetime.now()
    fecha_vencimiento = fecha_prestamo + timedelta(days=dias)
    nuevo_prestamo = Prestamo(id=generar_id('PRE'), libro_id=libro_id, usuario_id=usuario_id, fecha_prestamo=fecha_prestamo.isoformat(), fecha_vencimiento=fecha_vencimiento.isoformat(), estado='activo', bibliotecario_id=bibliotecario_id, max_renovaciones=obtener_valor('prestamos', 'max_renovaciones', 2))
    prestamos.append(nuevo_prestamo.to_dict())
    for lib in libros:
        if lib.get('id') == libro_id:
            lib['cantidad_disponible'] = lib.get('cantidad_disponible', 1) - 1
            break
    for usr in usuarios:
        if usr.get('id') == usuario_id:
            usr['prestamos_activos'] = usr.get('prestamos_activos', 0) + 1
            usr['total_prestamos'] = usr.get('total_prestamos', 0) + 1
            break
    escribir_json(ARCHIVOS['prestamos'], prestamos)
    escribir_json(ARCHIVOS['libros'], libros)
    escribir_json(ARCHIVOS['usuarios'], usuarios)
    log_success(f'Préstamo creado: {nuevo_prestamo.id} | Libro: {libro.get('titulo', '')} | Usuario: {usuario.get('username', '')}', usuario_id=bibliotecario_id or usuario_id, modulo='prestamos')
    return (True,
            f'Prestamos creado exitosamente.'
            f'Libro de {paginas}  paginas'
            f'Plazo: {dias} dias'
            f'Vence: {fecha_vencimiento.strftime("%d/%m/%Y")}'
    )
@requiere_permiso('devolver_prestamo')
def devolver_prestamo(prestamo_id: str, procesado_por: str='') -> Tuple[bool, str, Optional[dict]]:
    prestamos = leer_json(ARCHIVOS['prestamos'])
    libros = leer_json(ARCHIVOS['libros'])
    usuarios = leer_json(ARCHIVOS['usuarios'])
    prestamo_dict = buscar_por_campo(prestamos, 'id', prestamo_id)
    if not prestamo_dict:
        return (False, 'Préstamo no encontrado.', None)
    if prestamo_dict.get('estado') == 'devuelto':
        return (False, 'Este préstamo ya fue devuelto.', None)
    prestamo_obj = Prestamo.from_dict(prestamo_dict)
    fecha_devolucion = datetime.now()
    multa = None
    dias_retraso = prestamo_obj.dias_retraso()
    gracia = obtener_valor('multas', 'gracia_dias', 1)
    if dias_retraso > gracia:
        from core.multas import _crear_multa_interna
        multa = _crear_multa_interna(prestamo_dict, dias_retraso - gracia)
    for p in prestamos:
        if p.get('id') == prestamo_id:
            p['estado'] = 'devuelto'
            p['fecha_devolucion'] = fecha_devolucion.isoformat()
            if multa:
                p['multa_generada'] = True
                p['multa_id'] = multa.get('id', '')
            break
    for lib in libros:
        if lib.get('id') == prestamo_dict.get('libro_id'):
            lib['cantidad_disponible'] = min(lib.get('cantidad_total', 0), lib.get('cantidad_disponible', 0) + 1)
            break
    for usr in usuarios:
        if usr.get('id') == prestamo_dict.get('usuario_id'):
            usr['prestamos_activos'] = max(0, usr.get('prestamos_activos', 0) - 1)
            if multa:
                usr['multas_pendientes'] = round(usr.get('multas_pendientes', 0.0) + multa.get('monto_total', 0), 2)
            break
    escribir_json(ARCHIVOS['prestamos'], prestamos)
    escribir_json(ARCHIVOS['libros'], libros)
    escribir_json(ARCHIVOS['usuarios'], usuarios)
    log_audit(f'Devolución: {prestamo_id}', usuario_id=procesado_por, modulo='prestamos')
    if multa:
        return (True, f'Devolución registrada. ⚠️ Multa generada: ${multa.get('monto_total', 0):.2f} ({dias_retraso - gracia} días de retraso).', multa)
    return (True, 'Devolución registrada exitosamente. Sin multas.', None)

@requiere_permiso('renovar_prestamo')
def renovar_prestamo(prestamo_id: str, renovado_por: str='') -> Tuple[bool, str]:
    prestamos = leer_json(ARCHIVOS['prestamos'])
    prestamo_dict = buscar_por_campo(prestamos, 'id', prestamo_id)
    if not prestamo_dict:
        return (False, 'Préstamo no encontrado.')
    prestamo_obj = Prestamo.from_dict(prestamo_dict)
    if not prestamo_obj.puede_renovar():
        if prestamo_obj.estado == 'devuelto':
            return (False, 'El préstamo ya fue devuelto.')
        if prestamo_obj.esta_vencido():
            return (False, 'No se puede renovar un préstamo vencido. Debe devolverlo primero.')
        return (False, f'Se alcanzó el máximo de {prestamo_obj.max_renovaciones} renovaciones.')
    dias_renovacion = obtener_valor('prestamos', 'dias_renovacion', 7)
    nueva_vencimiento = datetime.fromisoformat(prestamo_dict['fecha_vencimiento']) + timedelta(days=dias_renovacion)
    for p in prestamos:
        if p.get('id') == prestamo_id:
            p['fecha_vencimiento'] = nueva_vencimiento.isoformat()
            p['renovaciones'] = p.get('renovaciones', 0) + 1
            p['estado'] = 'renovado'
            break
    escribir_json(ARCHIVOS['prestamos'], prestamos)
    log_audit(f'Renovación: {prestamo_id}', usuario_id=renovado_por, modulo='prestamos')
    return (True, f'Préstamo renovado. Nueva fecha de vencimiento: {nueva_vencimiento.strftime('%d/%m/%Y')}')

@requiere_permiso('ver_prestamos')
def obtener_todos_los_prestamos(estado: str=None) -> List[dict]:
    prestamos = leer_json(ARCHIVOS['prestamos'])
    if estado:
        return [p for p in prestamos if p.get('estado') == estado]
    return prestamos

def obtener_prestamos_usuario(usuario_id: str) -> List[dict]:
    prestamos = leer_json(ARCHIVOS['prestamos'])
    return [p for p in prestamos if p.get('usuario_id') == usuario_id]

def obtener_prestamos_vencidos() -> List[dict]:
    prestamos = leer_json(ARCHIVOS['prestamos'])
    vencidos = []
    for p in prestamos:
        if p.get('estado') in ('activo', 'renovado'):
            obj = Prestamo.from_dict(p)
            if obj.esta_vencido():
                p['dias_retraso'] = obj.dias_retraso()
                vencidos.append(p)
    return vencidos

def verificar_vencimientos_proximos() -> List[dict]:
    dias_aviso = obtener_valor('sistema', 'dias_aviso_vencimiento', 2)
    prestamos = leer_json(ARCHIVOS['prestamos'])
    proximos = []
    limite = datetime.now() + timedelta(days=dias_aviso)
    for p in prestamos:
        if p.get('estado') in ('activo', 'renovado'):
            try:
                vencimiento = datetime.fromisoformat(p.get('fecha_vencimiento', ''))
                if datetime.now() < vencimiento <= limite:
                    obj = Prestamo.from_dict(p)
                    if not obj.esta_vencido():
                        dias_restantes = (vencimiento - datetime.now()).days
                        p['dias_restantes'] = dias_restantes
                        proximos.append(p)
            except ValueError:
                continue
    return proximos
