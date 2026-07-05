from typing import Callable
from functools import wraps
from core.autenticacion import tiene_permiso, obtener_usuario_actual, hay_sesion_activa
from services.logs import log_warning

def requiere_permiso(permiso: str):

    def decorador(func: Callable):

        @wraps(func)
        def wrapper(*args, **kwargs):
            if not hay_sesion_activa():
                return (False, 'No hay sesión activa. Inicie sesión primero.')
            if not tiene_permiso(permiso):
                usuario = obtener_usuario_actual()
                username = usuario.get('username', 'N/D') if usuario else 'N/D'
                log_warning(f"Acceso denegado a '{func.__name__}' para '{username}' (falta: {permiso})", usuario_id=usuario.get('id', 'N/D') if usuario else 'N/D', modulo='permisos')
                return (False, f'No tienes permiso para realizar esta acción ({permiso}).')
            return func(*args, **kwargs)
        return wrapper
    return decorador

def requiere_sesion(func: Callable):

    @wraps(func)
    def wrapper(*args, **kwargs):
        if not hay_sesion_activa():
            return (False, 'No hay sesión activa. Inicie sesión primero.')
        return func(*args, **kwargs)
    return wrapper

def requiere_rol(*roles_permitidos: str):

    def decorador(func: Callable):

        @wraps(func)
        def wrapper(*args, **kwargs):
            if not hay_sesion_activa():
                return (False, 'No hay sesión activa.')
            usuario = obtener_usuario_actual()
            if not usuario:
                return (False, 'Usuario no encontrado.')
            rol_usuario = usuario.get('rol', '')
            if rol_usuario not in roles_permitidos:
                log_warning(f"Rol '{rol_usuario}' no autorizado para '{func.__name__}'. Permitidos: {roles_permitidos}", usuario_id=usuario.get('id', 'N/D'), modulo='permisos')
                return (False, 'No tienes el rol necesario para esta acción.')
            return func(*args, **kwargs)
        return wrapper
    return decorador

def verificar_acceso(permiso: str) -> tuple:
    if not hay_sesion_activa():
        return (False, 'Sesión no activa.')
    if not tiene_permiso(permiso):
        return (False, f'Permiso requerido: {permiso}')
    return (True, '')

def verificar_es_propietario(recurso_usuario_id: str) -> bool:
    usuario = obtener_usuario_actual()
    if not usuario:
        return False
    if tiene_permiso('todos'):
        return True
    return usuario.get('id') == recurso_usuario_id

def obtener_menu_por_rol() -> list:
    if not hay_sesion_activa():
        return []
    usuario = obtener_usuario_actual()
    if not usuario:
        return []
    todas_las_entradas = [{'id': 'libros', 'label': '📚 Catálogo de Libros', 'permiso': 'ver_libros'}, {'id': 'mis_prestamos', 'label': '📋 Mis Préstamos', 'permiso': 'ver_mis_prestamos'}, {'id': 'mis_multas', 'label': '💰 Mis Multas', 'permiso': 'ver_mis_multas'}, {'id': 'prestamos', 'label': '🔄 Circulación', 'permiso': 'ver_prestamos'}, {'id': 'usuarios', 'label': '👤 Usuarios', 'permiso': 'ver_usuarios'}, {'id': 'multas', 'label': '⚠️ Multas', 'permiso': 'ver_multas'}, {'id': 'reportes', 'label': '📊 Reportes', 'permiso': 'ver_reportes'}, {'id': 'estadisticas', 'label': '📈 Estadísticas', 'permiso': 'ver_estadisticas'}, {'id': 'auditoria', 'label': '🔍 Auditoría', 'permiso': 'ver_auditoria'}, {'id': 'configuracion', 'label': '⚙️ Configuración', 'permiso': 'editar_configuracion'}, {'id': 'backups', 'label': '💾 Backups', 'permiso': 'gestionar_backups'}, {'id': 'roles', 'label': '🎭 Roles', 'permiso': 'gestionar_roles'}]
    return [e for e in todas_las_entradas if tiene_permiso(e['permiso'])]

def es_personal_disseb() -> bool:
    usuario = obtener_usuario_actual()
    if not usuario:
        return False
    return usuario.get('rol') in ('admin', 'director', 'bibliotecario', 'tecnico_biblioteca', 'oficinista')

def es_comunidad_academica() -> bool:
    usuario = obtener_usuario_actual()
    if not usuario:
        return False
    return usuario.get('rol') in ('docente', 'estudiante', 'investigador')

def limite_prestamos_por_rol() -> int:
    usuario = obtener_usuario_actual()
    if not usuario:
        return 0
    limites = {'estudiante': 3, 'auxiliar_servicios': 1, 'docente': 8, 'investigador': 6, 'bibliotecario': 5, 'tecnico_biblioteca': 3, 'oficinista': 3, 'director': 5, 'admin': 0}
    return limites.get(usuario.get('rol', 'estudiante'), 3)

def dias_prestamo_por_rol() -> int:
    usuario = obtener_usuario_actual()
    if not usuario:
        return 14
    dias = {'estudiante': 14, 'auxiliar_servicios': 7, 'docente': 30, 'investigador': 21, 'bibliotecario': 14, 'tecnico_biblioteca': 14, 'oficinista': 14, 'director': 30, 'admin': 30}
    return dias.get(usuario.get('rol', 'estudiante'), 14)

def max_renovaciones_por_rol() -> int:
    usuario = obtener_usuario_actual()
    if not usuario:
        return 1
    renovaciones = {'estudiante': 1, 'auxiliar_servicios': 0, 'docente': 3, 'investigador': 2, 'bibliotecario': 2, 'tecnico_biblioteca': 1, 'oficinista': 1, 'director': 3, 'admin': 5}
    return renovaciones.get(usuario.get('rol', 'estudiante'), 1)

def puede_condonar_multa() -> bool:
    return tiene_permiso('condonar_multa')

def puede_gestionar_catalogacion() -> bool:
    return tiene_permiso('gestionar_catalogacion') or tiene_permiso('todos')
