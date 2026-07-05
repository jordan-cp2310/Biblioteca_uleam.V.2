import re
from typing import Tuple, List
DOMINIO_ULEAM = '@uleam.edu.ec'
ROLES_REQUIEREN_ULEAM = ['estudiante', 'docente', 'investigador', 'director', 'bibliotecario', 'tecnico_biblioteca', 'oficinista', 'auxiliar_servicios']

def es_email_uleam(email: str) -> bool:
    return email.strip().lower().endswith(DOMINIO_ULEAM)

def validar_email(email: str) -> Tuple[bool, str]:
    patron = '^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}$'
    if not email:
        return (False, 'El email no puede estar vacío.')
    if re.match(patron, email):
        return (True, '')
    return (False, 'El formato del email no es válido.')

def validar_email_uleam(email: str, rol: str) -> Tuple[bool, str]:
    ok, msg = validar_email(email)
    if not ok:
        return (False, msg)
    if rol in ROLES_REQUIEREN_ULEAM:
        if not es_email_uleam(email):
            return (False, f"El rol '{rol}' requiere un correo institucional ULEAM (ejemplo: e1234567890{DOMINIO_ULEAM})")
    return (True, '')

def validar_isbn(isbn: str) -> Tuple[bool, str]:
    isbn_limpio = isbn.replace('-', '').replace(' ', '')
    if len(isbn_limpio) == 10:
        if not isbn_limpio[:-1].isdigit():
            return (False, 'ISBN-10 inválido.')
        return (True, '')
    elif len(isbn_limpio) == 13:
        if not isbn_limpio.isdigit():
            return (False, 'ISBN-13 inválido.')
        return (True, '')
    return (False, 'El ISBN debe tener 10 o 13 dígitos.')

def validar_telefono(telefono: str) -> Tuple[bool, str]:
    limpio = re.sub('[\\s\\-\\(\\)\\+]', '', telefono)
    if len(limpio) < 7 or len(limpio) > 15:
        return (False, 'El teléfono debe tener entre 7 y 15 dígitos.')
    if not limpio.isdigit():
        return (False, 'El teléfono solo puede contener dígitos.')
    return (True, '')

def validar_password(password: str, compleja: bool=True) -> Tuple[bool, str]:
    if len(password) < 8:
        return (False, 'La contraseña debe tener al menos 8 caracteres.')
    if compleja:
        if not re.search('[A-Z]', password):
            return (False, 'La contraseña debe tener al menos una mayúscula.')
        if not re.search('[a-z]', password):
            return (False, 'La contraseña debe tener al menos una minúscula.')
        if not re.search('\\d', password):
            return (False, 'La contraseña debe tener al menos un número.')
    return (True, '')

def validar_username(username: str) -> Tuple[bool, str]:
    if len(username) < 4:
        return (False, 'El usuario debe tener al menos 4 caracteres.')
    if len(username) > 50:
        return (False, 'El usuario no puede superar 50 caracteres.')
    if '@' in username:
        return validar_email(username)
    if not re.match('^[a-zA-Z0-9_.]+$', username):
        return (False, 'El usuario solo puede contener letras, números, punto y guión bajo.')
    return (True, '')

def validar_anio(anio: int) -> Tuple[bool, str]:
    from datetime import datetime
    anio_actual = datetime.now().year
    if anio < 1400 or anio > anio_actual:
        return (False, f'El año debe estar entre 1400 y {anio_actual}.')
    return (True, '')

def validar_cantidad(cantidad: int) -> Tuple[bool, str]:
    if cantidad < 0:
        return (False, 'La cantidad no puede ser negativa.')
    if cantidad > 9999:
        return (False, 'La cantidad no puede superar 9999.')
    return (True, '')

def validar_monto(monto: float) -> Tuple[bool, str]:
    if monto < 0:
        return (False, 'El monto no puede ser negativo.')
    if monto > 99999:
        return (False, 'El monto es demasiado alto.')
    return (True, '')

def validar_no_vacio(valor: str, campo: str='Campo') -> Tuple[bool, str]:
    if not valor or not valor.strip():
        return (False, f'{campo} no puede estar vacío.')
    return (True, '')

def validar_libro(datos: dict) -> Tuple[bool, List[str]]:
    errores = []
    ok, msg = validar_no_vacio(datos.get('titulo', ''), 'Título')
    if not ok:
        errores.append(msg)
    ok, msg = validar_no_vacio(datos.get('autor', ''), 'Autor')
    if not ok:
        errores.append(msg)
    ok, msg = validar_isbn(datos.get('isbn', ''))
    if not ok:
        errores.append(msg)
    ok, msg = validar_no_vacio(datos.get('categoria', ''), 'Categoría')
    if not ok:
        errores.append(msg)
    try:
        anio = int(datos.get('anio_publicacion', 0))
        ok, msg = validar_anio(anio)
        if not ok:
            errores.append(msg)
    except (ValueError, TypeError):
        errores.append('El año de publicación debe ser un número.')
    try:
        cant = int(datos.get('cantidad_total', 0))
        ok, msg = validar_cantidad(cant)
        if not ok:
            errores.append(msg)
    except (ValueError, TypeError):
        errores.append('La cantidad debe ser un número.')
    return (len(errores) == 0, errores)

def validar_usuario(datos: dict) -> Tuple[bool, List[str]]:
    errores = []
    ok, msg = validar_no_vacio(datos.get('nombre', ''), 'Nombre')
    if not ok:
        errores.append(msg)
    ok, msg = validar_no_vacio(datos.get('apellido', ''), 'Apellido')
    if not ok:
        errores.append(msg)
    rol = datos.get('rol', 'estudiante')
    email = datos.get('email', '')
    ok, msg = validar_email_uleam(email, rol)
    if not ok:
        errores.append(msg)
    ok, msg = validar_username(datos.get('username', ''))
    if not ok:
        errores.append(msg)
    if datos.get('telefono'):
        ok, msg = validar_telefono(datos['telefono'])
        if not ok:
            errores.append(msg)
    return (len(errores) == 0, errores)
