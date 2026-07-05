from typing import Optional, Tuple
from datetime import datetime
from services.archivos import leer_json, escribir_json, buscar_por_campo
from services.seguridad import hash_simple, verificar_hash_simple, crear_sesion, cerrar_sesion, validar_sesion, registrar_intento_fallido, esta_bloqueado, limpiar_intentos, obtener_intentos
from services.config import ARCHIVOS, obtener_valor
from services.logs import log_audit, log_warning, log_error
DOMINIO_ULEAM = '@uleam.edu.ec'
_sesion_actual = {'token': None, 'usuario': None, 'rol': None, 'permisos': []}

def _buscar_usuario_por_credencial(credencial: str) -> Optional[dict]:
    usuarios = leer_json(ARCHIVOS['usuarios'])
    resultado = buscar_por_campo(usuarios, 'username', credencial)
    if resultado:
        return resultado
    credencial_lower = credencial.lower()
    for u in usuarios:
        if u.get('email', '').lower() == credencial_lower:
            return u
    return None

def iniciar_sesion(username: str, password: str) -> Tuple[bool, str, Optional[dict]]:
    credencial = username.strip()
    bloqueado, minutos = esta_bloqueado(credencial)
    if bloqueado:
        return (False, f'Cuenta bloqueada. Intente en {minutos} minuto(s).', None)
    usuario = _buscar_usuario_por_credencial(credencial)
    if not usuario:
        registrar_intento_fallido(credencial)
        intentos = obtener_intentos(credencial)
        max_intentos = obtener_valor('seguridad', 'intentos_login', 3)
        restantes = max_intentos - intentos
        log_warning(f"Intento de login fallido: '{credencial}' no encontrado", modulo='auth')
        return (False, f'Usuario o contraseña incorrectos. Intentos restantes: {restantes}', None)
    if not usuario.get('activo', True):
        log_warning(f'Intento de login en cuenta inactiva: {credencial}', modulo='auth')
        return (False, 'La cuenta está desactivada. Contacte al administrador de la biblioteca.', None)
    if not verificar_hash_simple(password, usuario.get('password_hash', '')):
        registrar_intento_fallido(credencial, max_intentos=obtener_valor('seguridad', 'intentos_login', 3), bloqueo_minutos=obtener_valor('seguridad', 'tiempo_bloqueo', 15))
        intentos = obtener_intentos(credencial)
        max_intentos = obtener_valor('seguridad', 'intentos_login', 3)
        restantes = max_intentos - intentos
        log_warning(f'Contraseña incorrecta para: {credencial}', modulo='auth')
        return (False, f'Usuario o contraseña incorrectos. Intentos restantes: {restantes}', None)
    limpiar_intentos(credencial)
    timeout = obtener_valor('seguridad', 'session_timeout', 60)
    token = crear_sesion(usuario['id'], timeout)
    usuarios = leer_json(ARCHIVOS['usuarios'])
    for u in usuarios:
        if u.get('id') == usuario['id']:
            u['ultimo_acceso'] = datetime.now().isoformat()
    escribir_json(ARCHIVOS['usuarios'], usuarios)
    permisos = _obtener_permisos_rol(usuario.get('rol', 'estudiante'))
    _sesion_actual['token'] = token
    _sesion_actual['usuario'] = usuario
    _sesion_actual['rol'] = usuario.get('rol', 'estudiante')
    _sesion_actual['permisos'] = permisos
    log_audit(f'Login exitoso: {credencial} (rol: {usuario.get('rol')})', usuario_id=usuario['id'], modulo='auth')
    return (True, 'Inicio de sesión exitoso.', usuario)

def cerrar_sesion_actual() -> bool:
    if _sesion_actual['token']:
        usuario = _sesion_actual.get('usuario', {})
        log_audit(f'Logout: {usuario.get('username', 'N/D')}', usuario_id=usuario.get('id', 'sistema'), modulo='auth')
        cerrar_sesion(_sesion_actual['token'])
        _sesion_actual['token'] = None
        _sesion_actual['usuario'] = None
        _sesion_actual['rol'] = None
        _sesion_actual['permisos'] = []
        return True
    return False

def obtener_usuario_actual() -> Optional[dict]:
    return _sesion_actual.get('usuario')

def obtener_rol_actual() -> Optional[str]:
    return _sesion_actual.get('rol')

def obtener_permisos_actuales() -> list:
    return _sesion_actual.get('permisos', [])

def tiene_permiso(permiso: str) -> bool:
    permisos = obtener_permisos_actuales()
    return 'todos' in permisos or permiso in permisos

def hay_sesion_activa() -> bool:
    token = _sesion_actual.get('token')
    if not token:
        return False
    usuario_id = validar_sesion(token)
    if not usuario_id:
        _sesion_actual['token'] = None
        _sesion_actual['usuario'] = None
        _sesion_actual['rol'] = None
        _sesion_actual['permisos'] = []
        return False
    return True

def cambiar_password(usuario_id: str, password_actual: str, nuevo_password: str) -> Tuple[bool, str]:
    from services.validaciones import validar_password
    from services.config import obtener_valor
    usuarios = leer_json(ARCHIVOS['usuarios'])
    usuario = next((u for u in usuarios if u.get('id') == usuario_id), None)
    if not usuario:
        return (False, 'Usuario no encontrado.')
    if not verificar_hash_simple(password_actual, usuario.get('password_hash', '')):
        return (False, 'La contraseña actual es incorrecta.')
    compleja = obtener_valor('seguridad', 'require_password_complex', True)
    ok, msg = validar_password(nuevo_password, compleja)
    if not ok:
        return (False, msg)
    for u in usuarios:
        if u.get('id') == usuario_id:
            u['password_hash'] = hash_simple(nuevo_password)
    escribir_json(ARCHIVOS['usuarios'], usuarios)
    log_audit(f'Cambio de contraseña', usuario_id=usuario_id, modulo='auth')
    return (True, 'Contraseña cambiada exitosamente.')

def _obtener_permisos_rol(rol: str) -> list:
    roles = leer_json(ARCHIVOS['roles'])
    rol_data = buscar_por_campo(roles, 'id', rol)
    if rol_data:
        return rol_data.get('permisos', [])
    return ['ver_libros']

def resetear_password_admin(usuario_id: str, nuevo_password: str, admin_id: str) -> Tuple[bool, str]:
    usuario_admin = obtener_usuario_actual()
    if not usuario_admin or usuario_admin.get('rol') != 'admin':
        return (False, 'Solo los administradores pueden resetear contraseñas.')
    usuarios = leer_json(ARCHIVOS['usuarios'])
    encontrado = False
    for u in usuarios:
        if u.get('id') == usuario_id:
            u['password_hash'] = hash_simple(nuevo_password)
            encontrado = True
            break
    if not encontrado:
        return (False, 'Usuario no encontrado.')
    escribir_json(ARCHIVOS['usuarios'], usuarios)
    log_audit(f'Reset de contraseña por admin para usuario {usuario_id}', usuario_id=admin_id, modulo='auth')
    return (True, 'Contraseña reseteada exitosamente.')
