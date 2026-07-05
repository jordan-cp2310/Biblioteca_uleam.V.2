from typing import List, Optional, Tuple
from datetime import datetime
from models.usuario import Usuario
from services.archivos import leer_json, escribir_json, buscar_por_campo, generar_id
from services.validaciones import validar_usuario, es_email_uleam, DOMINIO_ULEAM
from services.seguridad import hash_simple
from services.config import ARCHIVOS
from services.logs import log_success, log_audit, log_warning
from core.permisos import requiere_permiso, requiere_rol
from core.autenticacion import obtener_usuario_actual

def inicializar_admin():
    usuarios = leer_json(ARCHIVOS['usuarios'])
    admins = [u for u in usuarios if u.get('rol') == 'admin' and u.get('activo', True)]
    if not admins:
        admin = Usuario(id='ADMIN001', nombre='Administrador', apellido='DISSEB', email='admin@biblioteca.uleam.edu.ec', telefono='', direccion='', rol='admin', username='admin', password_hash=hash_simple('Admin1234'), activo=True, notas='Cuenta de administrador del sistema. Solo el admin puede crear usuarios.')
        usuarios.append(admin.to_dict())
        escribir_json(ARCHIVOS['usuarios'], usuarios)
        log_success('Usuario admin creado por defecto', modulo='usuarios')
        return True
    return False

def _verificar_solo_admin_crea() -> Tuple[bool, str]:
    usuario_actual = obtener_usuario_actual()
    if not usuario_actual:
        return (False, 'Debe iniciar sesión para realizar esta acción.')
    if usuario_actual.get('rol') != 'admin':
        return (False, '❌ Solo el Administrador del Sistema puede crear nuevos usuarios. Si necesita una cuenta, contacte al administrador de la biblioteca DISSEB-ULEAM.')
    return (True, '')

@requiere_permiso('agregar_usuario')
def agregar_usuario(datos: dict, creado_por: str='sistema') -> Tuple[bool, str]:
    permitido, msg_error = _verificar_solo_admin_crea()
    if not permitido:
        log_warning(f'Intento de crear usuario sin ser admin. Creado_por: {creado_por}', modulo='usuarios')
        return (False, msg_error)
    rol = datos.get('rol', 'estudiante')
    email = datos.get('email', '').strip()
    if not datos.get('username') and es_email_uleam(email):
        datos['username'] = email
    if not datos.get('username') and email:
        datos['username'] = email.split('@')[0]
    ok, errores = validar_usuario(datos)
    if not ok:
        return (False, 'Errores de validación:\n• ' + '\n• '.join(errores))
    usuarios = leer_json(ARCHIVOS['usuarios'])
    username = datos.get('username', '').strip()
    email_norm = email.lower()
    for u in usuarios:
        if u.get('activo', True):
            if u.get('username', '').lower() == username.lower():
                return (False, f"El nombre de usuario '{username}' ya está en uso.")
            if u.get('email', '').lower() == email_norm:
                return (False, f"El email '{email}' ya está registrado en el sistema.")
    password = datos.get('password', '')
    if not password:
        from services.seguridad import generar_token
        if es_email_uleam(email):
            identificador = email.split('@')[0]
            password = f'Uleam{identificador.capitalize()}2024'
        else:
            password = generar_token(8)
    nuevo_usuario = Usuario(id=generar_id('USR'), nombre=datos.get('nombre', '').strip(), apellido=datos.get('apellido', '').strip(), email=email, telefono=datos.get('telefono', '').strip(), direccion=datos.get('direccion', '').strip(), rol=rol, username=username, password_hash=hash_simple(password), activo=True, notas=datos.get('notas', ''))
    usuarios.append(nuevo_usuario.to_dict())
    escribir_json(ARCHIVOS['usuarios'], usuarios)
    log_success(f'Usuario creado: {username} (rol: {rol})', usuario_id=creado_por, modulo='usuarios')
    if es_email_uleam(email):
        return (True, f"✅ Usuario ULEAM '{username}' creado exitosamente.\n🔑 Contraseña temporal: {password}\n📧 Puede ingresar con su email: {email}\n⚠️  Solicite al usuario que cambie su contraseña en el primer inicio de sesión.")
    return (True, f"✅ Usuario '{username}' creado exitosamente.\n🔑 Contraseña: {password}")

@requiere_permiso('ver_usuarios')
def obtener_todos_los_usuarios(solo_activos: bool=True) -> List[dict]:
    usuarios = leer_json(ARCHIVOS['usuarios'])
    if solo_activos:
        return [u for u in usuarios if u.get('activo', True)]
    return usuarios

@requiere_permiso('ver_usuarios')
def obtener_usuario_por_id(usuario_id: str) -> Optional[dict]:
    usuarios = leer_json(ARCHIVOS['usuarios'])
    return buscar_por_campo(usuarios, 'id', usuario_id)

def obtener_usuario_por_username(username: str) -> Optional[dict]:
    usuarios = leer_json(ARCHIVOS['usuarios'])
    resultado = buscar_por_campo(usuarios, 'username', username)
    if resultado:
        return resultado
    resultado = buscar_por_campo(usuarios, 'email', username.lower())
    return resultado

@requiere_permiso('ver_usuarios')
def buscar_usuarios(termino: str) -> List[dict]:
    usuarios = leer_json(ARCHIVOS['usuarios'])
    activos = [u for u in usuarios if u.get('activo', True)]
    termino = termino.strip().lower()
    if not termino:
        return activos
    resultado = []
    for u in activos:
        if termino in u.get('nombre', '').lower() or termino in u.get('apellido', '').lower() or termino in u.get('username', '').lower() or (termino in u.get('email', '').lower()) or (termino in u.get('id', '').lower()):
            resultado.append(u)
    return resultado

@requiere_permiso('editar_usuario')
def actualizar_usuario(usuario_id: str, datos: dict, modificado_por: str='sistema') -> Tuple[bool, str]:
    usuarios = leer_json(ARCHIVOS['usuarios'])
    encontrado = False
    for u in usuarios:
        if u.get('id') == usuario_id:
            campos_editables = ['nombre', 'apellido', 'telefono', 'direccion', 'notas', 'avatar']
            for campo in campos_editables:
                if campo in datos:
                    u[campo] = datos[campo].strip() if isinstance(datos[campo], str) else datos[campo]
            usuario_actual = obtener_usuario_actual()
            if 'rol' in datos and usuario_actual and (usuario_actual.get('rol') == 'admin'):
                u['rol'] = datos['rol']
            encontrado = True
            break
    if not encontrado:
        return (False, 'Usuario no encontrado.')
    escribir_json(ARCHIVOS['usuarios'], usuarios)
    log_audit(f'Usuario actualizado: {usuario_id}', usuario_id=modificado_por, modulo='usuarios')
    return (True, 'Usuario actualizado exitosamente.')

@requiere_permiso('eliminar_usuario')
def desactivar_usuario(usuario_id: str, eliminado_por: str='sistema') -> Tuple[bool, str]:
    if usuario_id == 'ADMIN001':
        return (False, 'No se puede desactivar al administrador principal.')
    usuarios = leer_json(ARCHIVOS['usuarios'])
    for u in usuarios:
        if u.get('id') == usuario_id:
            prestamos = leer_json(ARCHIVOS['prestamos'])
            prestamos_activos = [p for p in prestamos if p.get('usuario_id') == usuario_id and p.get('estado') == 'activo']
            if prestamos_activos:
                return (False, f'El usuario tiene {len(prestamos_activos)} préstamo(s) activo(s). Devuélvalos primero.')
            u['activo'] = False
            escribir_json(ARCHIVOS['usuarios'], usuarios)
            log_audit(f'Usuario desactivado: {usuario_id}', usuario_id=eliminado_por, modulo='usuarios')
            return (True, 'Usuario desactivado exitosamente.')
    return (False, 'Usuario no encontrado.')

def actualizar_estadisticas_usuario(usuario_id: str, delta_prestamos: int=0, delta_multas: float=0.0):
    usuarios = leer_json(ARCHIVOS['usuarios'])
    for u in usuarios:
        if u.get('id') == usuario_id:
            u['prestamos_activos'] = max(0, u.get('prestamos_activos', 0) + delta_prestamos)
            if delta_prestamos > 0:
                u['total_prestamos'] = u.get('total_prestamos', 0) + delta_prestamos
            u['multas_pendientes'] = max(0.0, round(u.get('multas_pendientes', 0.0) + delta_multas, 2))
            break
    escribir_json(ARCHIVOS['usuarios'], usuarios)

def obtener_usuarios_por_rol(rol: str) -> List[dict]:
    usuarios = leer_json(ARCHIVOS['usuarios'])
    return [u for u in usuarios if u.get('rol') == rol and u.get('activo', True)]
