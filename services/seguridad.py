import hashlib
import secrets
import hmac
import base64
from datetime import datetime, timedelta
from typing import Optional, Tuple

def hash_password(password: str, salt: Optional[str]=None) -> Tuple[str, str]:
    if salt is None:
        salt = secrets.token_hex(16)
    pwd_hash = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt.encode('utf-8'), 100000)
    return (base64.b64encode(pwd_hash).decode('utf-8'), salt)

def verificar_password(password: str, hash_guardado: str, salt: str) -> bool:
    nuevo_hash, _ = hash_password(password, salt)
    return hmac.compare_digest(nuevo_hash, hash_guardado)

def hash_simple(password: str) -> str:
    return hashlib.sha256(password.encode('utf-8')).hexdigest()

def verificar_hash_simple(password: str, hash_guardado: str) -> bool:
    return hmac.compare_digest(hash_simple(password), hash_guardado)

def generar_token(longitud: int=32) -> str:
    return secrets.token_urlsafe(longitud)

def generar_codigo_verificacion(longitud: int=6) -> str:
    return ''.join([str(secrets.randbelow(10)) for _ in range(longitud)])
_sesiones_activas: dict = {}
_intentos_fallidos: dict = {}
_usuarios_bloqueados: dict = {}

def crear_sesion(usuario_id: str, timeout_minutos: int=60) -> str:
    token = generar_token()
    expira = datetime.now() + timedelta(minutes=timeout_minutos)
    _sesiones_activas[token] = {'usuario_id': usuario_id, 'expira': expira.isoformat(), 'creada': datetime.now().isoformat()}
    return token

def validar_sesion(token: str) -> Optional[str]:
    if token not in _sesiones_activas:
        return None
    sesion = _sesiones_activas[token]
    try:
        expira = datetime.fromisoformat(sesion['expira'])
        if datetime.now() > expira:
            cerrar_sesion(token)
            return None
    except ValueError:
        return None
    return sesion['usuario_id']

def cerrar_sesion(token: str):
    _sesiones_activas.pop(token, None)

def registrar_intento_fallido(username: str, max_intentos: int=3, bloqueo_minutos: int=15):
    if username not in _intentos_fallidos:
        _intentos_fallidos[username] = 0
    _intentos_fallidos[username] += 1
    if _intentos_fallidos[username] >= max_intentos:
        _usuarios_bloqueados[username] = datetime.now() + timedelta(minutes=bloqueo_minutos)
        _intentos_fallidos[username] = 0

def esta_bloqueado(username: str) -> Tuple[bool, int]:
    if username not in _usuarios_bloqueados:
        return (False, 0)
    desbloqueo = _usuarios_bloqueados[username]
    if datetime.now() >= desbloqueo:
        del _usuarios_bloqueados[username]
        return (False, 0)
    restantes = int((desbloqueo - datetime.now()).total_seconds() / 60) + 1
    return (True, restantes)

def limpiar_intentos(username: str):
    _intentos_fallidos.pop(username, None)

def obtener_intentos(username: str) -> int:
    return _intentos_fallidos.get(username, 0)
