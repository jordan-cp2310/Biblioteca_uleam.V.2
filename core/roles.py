from typing import List, Optional, Tuple
from models.rol import Rol, ROLES_DEFAULT
from services.archivos import leer_json, escribir_json, buscar_por_campo, generar_id
from services.config import ARCHIVOS
from services.logs import log_audit, log_info
ROLES_SISTEMA = ['admin', 'director', 'bibliotecario', 'tecnico_biblioteca', 'oficinista', 'docente', 'estudiante', 'investigador', 'auxiliar_servicios']

def inicializar_roles():
    roles = leer_json(ARCHIVOS['roles'])
    if not roles:
        roles = [r.to_dict() for r in ROLES_DEFAULT]
        escribir_json(ARCHIVOS['roles'], roles)
        log_info('Roles ULEAM inicializados con valores predeterminados', modulo='roles')
    else:
        ids_existentes = {r.get('id') for r in roles}
        agregados = []
        for rol_default in ROLES_DEFAULT:
            if rol_default.id not in ids_existentes:
                roles.append(rol_default.to_dict())
                agregados.append(rol_default.id)
        if agregados:
            escribir_json(ARCHIVOS['roles'], roles)
            log_info(f'Nuevos roles ULEAM migrados: {agregados}', modulo='roles')
    return roles

def obtener_todos_los_roles() -> List[dict]:
    roles = leer_json(ARCHIVOS['roles'])
    return [r for r in roles if r.get('activo', True)]

def obtener_rol_por_id(rol_id: str) -> Optional[dict]:
    roles = leer_json(ARCHIVOS['roles'])
    return buscar_por_campo(roles, 'id', rol_id)

def crear_rol(datos: dict, creado_por: str='sistema') -> Tuple[bool, str]:
    roles = leer_json(ARCHIVOS['roles'])
    nombre = datos.get('nombre', '').strip()
    if not nombre:
        return (False, 'El nombre del rol no puede estar vacío.')
    if any((r.get('nombre', '').lower() == nombre.lower() for r in roles)):
        return (False, f"Ya existe un rol con el nombre '{nombre}'.")
    nuevo_rol = {'id': generar_id('ROL'), 'nombre': nombre, 'descripcion': datos.get('descripcion', ''), 'permisos': datos.get('permisos', []), 'activo': True, 'color': datos.get('color', '#3498db'), 'icono': datos.get('icono', '👤'), 'personalizado': True}
    roles.append(nuevo_rol)
    escribir_json(ARCHIVOS['roles'], roles)
    log_audit(f'Rol creado: {nombre}', usuario_id=creado_por, modulo='roles')
    return (True, f"Rol '{nombre}' creado exitosamente.")

def actualizar_rol(rol_id: str, datos: dict, modificado_por: str='sistema') -> Tuple[bool, str]:
    roles = leer_json(ARCHIVOS['roles'])
    for rol in roles:
        if rol.get('id') == rol_id:
            if rol_id in ROLES_SISTEMA:
                for campo in ('permisos', 'color', 'icono', 'descripcion'):
                    if campo in datos:
                        rol[campo] = datos[campo]
            else:
                rol.update({k: v for k, v in datos.items() if k != 'id'})
            escribir_json(ARCHIVOS['roles'], roles)
            log_audit(f'Rol actualizado: {rol_id}', usuario_id=modificado_por, modulo='roles')
            return (True, 'Rol actualizado exitosamente.')
    return (False, 'Rol no encontrado.')

def eliminar_rol(rol_id: str, eliminado_por: str='sistema') -> Tuple[bool, str]:
    if rol_id in ROLES_SISTEMA:
        return (False, 'No se pueden eliminar los roles institucionales de la ULEAM.')
    usuarios = leer_json(ARCHIVOS['usuarios'])
    en_uso = [u for u in usuarios if u.get('rol') == rol_id and u.get('activo', True)]
    if en_uso:
        return (False, f'No se puede eliminar: {len(en_uso)} usuario(s) tienen este rol.')
    roles = leer_json(ARCHIVOS['roles'])
    nuevos = [r for r in roles if r.get('id') != rol_id]
    if len(nuevos) == len(roles):
        return (False, 'Rol no encontrado.')
    escribir_json(ARCHIVOS['roles'], nuevos)
    log_audit(f'Rol eliminado: {rol_id}', usuario_id=eliminado_por, modulo='roles')
    return (True, 'Rol eliminado exitosamente.')

def obtener_permisos_disponibles() -> List[dict]:
    return [{'id': 'todos', 'nombre': 'Acceso Total', 'categoria': 'Sistema'}, {'id': 'ver_configuracion', 'nombre': 'Ver configuración', 'categoria': 'Sistema'}, {'id': 'editar_configuracion', 'nombre': 'Editar configuración', 'categoria': 'Sistema'}, {'id': 'gestionar_roles', 'nombre': 'Gestionar roles', 'categoria': 'Sistema'}, {'id': 'gestionar_backups', 'nombre': 'Gestionar backups', 'categoria': 'Sistema'}, {'id': 'ver_auditoria', 'nombre': 'Ver auditoría', 'categoria': 'Sistema'}, {'id': 'ver_libros', 'nombre': 'Ver / buscar libros', 'categoria': 'Catálogo'}, {'id': 'agregar_libro', 'nombre': 'Agregar libro', 'categoria': 'Catálogo'}, {'id': 'editar_libro', 'nombre': 'Editar libro', 'categoria': 'Catálogo'}, {'id': 'eliminar_libro', 'nombre': 'Eliminar libro', 'categoria': 'Catálogo'}, {'id': 'gestionar_catalogacion', 'nombre': 'Gestionar catalogación', 'categoria': 'Catálogo'}, {'id': 'ver_usuarios', 'nombre': 'Ver usuarios', 'categoria': 'Usuarios'}, {'id': 'agregar_usuario', 'nombre': 'Agregar usuario', 'categoria': 'Usuarios'}, {'id': 'editar_usuario', 'nombre': 'Editar usuario', 'categoria': 'Usuarios'}, {'id': 'eliminar_usuario', 'nombre': 'Eliminar usuario', 'categoria': 'Usuarios'}, {'id': 'ver_prestamos', 'nombre': 'Ver todos los préstamos', 'categoria': 'Circulación'}, {'id': 'ver_mis_prestamos', 'nombre': 'Ver mis préstamos', 'categoria': 'Circulación'}, {'id': 'crear_prestamo', 'nombre': 'Crear préstamo', 'categoria': 'Circulación'}, {'id': 'devolver_prestamo', 'nombre': 'Registrar devolución', 'categoria': 'Circulación'}, {'id': 'renovar_prestamo', 'nombre': 'Renovar préstamo', 'categoria': 'Circulación'}, {'id': 'solicitar_prestamo', 'nombre': 'Solicitar préstamo', 'categoria': 'Circulación'}, {'id': 'gestionar_reservas', 'nombre': 'Gestionar reservas', 'categoria': 'Circulación'}, {'id': 'ver_multas', 'nombre': 'Ver todas las multas', 'categoria': 'Multas'}, {'id': 'ver_mis_multas', 'nombre': 'Ver mis multas', 'categoria': 'Multas'}, {'id': 'registrar_pago', 'nombre': 'Registrar pago de multa', 'categoria': 'Multas'}, {'id': 'condonar_multa', 'nombre': 'Condonar multa', 'categoria': 'Multas'}, {'id': 'ver_reportes', 'nombre': 'Ver reportes', 'categoria': 'Reportes'}, {'id': 'exportar_reportes', 'nombre': 'Exportar reportes', 'categoria': 'Reportes'}, {'id': 'ver_estadisticas', 'nombre': 'Ver estadísticas', 'categoria': 'Reportes'}]
