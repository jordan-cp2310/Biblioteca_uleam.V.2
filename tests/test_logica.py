import sys
import os
import pytest
import json
import tempfile
from pathlib import Path
ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

@pytest.fixture(scope='session', autouse=True)
def setup_session(tmp_path_factory):
    import services.config as cfg
    tmp = tmp_path_factory.mktemp('datos')
    for key in cfg.ARCHIVOS:
        cfg.ARCHIVOS[key] = tmp / cfg.ARCHIVOS[key].name
    from core.roles import inicializar_roles
    from core.usuarios import inicializar_admin
    inicializar_roles()
    inicializar_admin()
    from core.autenticacion import iniciar_sesion
    iniciar_sesion('admin', 'Admin1234')
    yield

class TestModeloLibro:

    def test_creacion(self):
        from models.libro import Libro
        l = Libro('L1', 'Título', 'Autor', '1234567890', 'Ficción', 'Editorial', 2020, 5, 5)
        assert l.titulo == 'Título'
        assert l.esta_disponible()

    def test_to_dict_from_dict(self):
        from models.libro import Libro
        l = Libro('L1', 'Título', 'Autor', '1234567890', 'Ficción', 'Editorial', 2020, 5, 3)
        d = l.to_dict()
        l2 = Libro.from_dict(d)
        assert l2.titulo == l.titulo
        assert l2.cantidad_disponible == 3

    def test_no_disponible(self):
        from models.libro import Libro
        l = Libro('L2', 'T', 'A', '123', 'Cat', 'Ed', 2020, 2, 0)
        assert not l.esta_disponible()

class TestModeloPrestamo:

    def test_creacion(self):
        from models.prestamo import Prestamo
        from datetime import datetime, timedelta
        ahora = datetime.now()
        p = Prestamo('P1', 'L1', 'U1', ahora.isoformat(), (ahora + timedelta(days=14)).isoformat())
        assert not p.esta_vencido()
        assert p.dias_retraso() == 0

    def test_vencido(self):
        from models.prestamo import Prestamo
        from datetime import datetime, timedelta
        pasado = datetime.now() - timedelta(days=5)
        inicio = pasado - timedelta(days=14)
        p = Prestamo('P2', 'L1', 'U1', inicio.isoformat(), pasado.isoformat())
        assert p.esta_vencido()
        assert p.dias_retraso() >= 5

    def test_puede_renovar(self):
        from models.prestamo import Prestamo
        from datetime import datetime, timedelta
        ahora = datetime.now()
        p = Prestamo('P3', 'L1', 'U1', ahora.isoformat(), (ahora + timedelta(days=14)).isoformat())
        assert p.puede_renovar()
        p.renovaciones = 2
        assert not p.puede_renovar()

class TestModeloMulta:

    def test_creacion_y_pago(self):
        from models.multa import Multa
        m = Multa('M1', 'P1', 'U1', 'L1', 5, 0.5, 2.5)
        assert not m.esta_pagada()
        m.estado = 'pagada'
        assert m.esta_pagada()

class TestValidaciones:

    def test_email_valido(self):
        from services.validaciones import validar_email
        ok, _ = validar_email('test@ejemplo.com')
        assert ok

    def test_email_invalido(self):
        from services.validaciones import validar_email
        ok, _ = validar_email('no-es-email')
        assert not ok

    def test_isbn_10(self):
        from services.validaciones import validar_isbn
        ok, _ = validar_isbn('0306406152')
        assert ok

    def test_isbn_13(self):
        from services.validaciones import validar_isbn
        ok, _ = validar_isbn('9780307474728')
        assert ok

    def test_isbn_invalido(self):
        from services.validaciones import validar_isbn
        ok, _ = validar_isbn('12345')
        assert not ok

    def test_password_compleja(self):
        from services.validaciones import validar_password
        ok, _ = validar_password('Admin1234', compleja=True)
        assert ok
        ok, _ = validar_password('simple', compleja=True)
        assert not ok

    def test_libro_valido(self):
        from services.validaciones import validar_libro
        ok, errs = validar_libro({'titulo': 'Test', 'autor': 'Autor', 'isbn': '9780307474728', 'categoria': 'Tech', 'anio_publicacion': 2020, 'cantidad_total': 3})
        assert ok
        assert errs == []

    def test_libro_sin_titulo(self):
        from services.validaciones import validar_libro
        ok, errs = validar_libro({'titulo': '', 'autor': 'A', 'isbn': '123', 'categoria': 'C'})
        assert not ok
        assert any(('Título' in e for e in errs))

class TestSeguridad:

    def test_hash_y_verificar(self):
        from services.seguridad import hash_simple, verificar_hash_simple
        h = hash_simple('Mi_Clave_123')
        assert verificar_hash_simple('Mi_Clave_123', h)
        assert not verificar_hash_simple('Otra_Clave', h)

    def test_generar_token(self):
        from services.seguridad import generar_token
        t1 = generar_token()
        t2 = generar_token()
        assert t1 != t2
        assert len(t1) > 0

    def test_sesion(self):
        from services.seguridad import crear_sesion, validar_sesion, cerrar_sesion
        token = crear_sesion('USR001', timeout_minutos=60)
        uid = validar_sesion(token)
        assert uid == 'USR001'
        cerrar_sesion(token)
        assert validar_sesion(token) is None

    def test_bloqueo(self):
        from services.seguridad import registrar_intento_fallido, esta_bloqueado, limpiar_intentos
        limpiar_intentos('test_user_bloqueo')
        for _ in range(3):
            registrar_intento_fallido('test_user_bloqueo', max_intentos=3, bloqueo_minutos=1)
        bloqueado, _ = esta_bloqueado('test_user_bloqueo')
        assert bloqueado
        limpiar_intentos('test_user_bloqueo')

class TestRecursividad:

    def test_merge_sort_ascendente(self):
        from services.recursividad import merge_sort
        datos = [{'k': 'c'}, {'k': 'a'}, {'k': 'b'}]
        res = merge_sort(datos, 'k')
        assert [d['k'] for d in res] == ['a', 'b', 'c']

    def test_merge_sort_descendente(self):
        from services.recursividad import merge_sort
        datos = [{'n': 1}, {'n': 3}, {'n': 2}]
        res = merge_sort(datos, 'n', ascendente=False)
        assert [d['n'] for d in res] == [3, 2, 1]

    def test_filtrado_recursivo(self):
        from services.recursividad import filtrar_recursivo
        datos = [{'cat': 'A', 'sub': 'x'}, {'cat': 'A', 'sub': 'y'}, {'cat': 'B', 'sub': 'x'}]
        res = filtrar_recursivo(datos, [('cat', 'a'), ('sub', 'x')])
        assert len(res) == 1 and res[0]['sub'] == 'x'

    def test_suma_recursiva(self):
        from services.recursividad import suma_recursiva
        assert suma_recursiva([1.0, 2.0, 3.0, 4.0]) == 10.0
        assert suma_recursiva([]) == 0.0

    def test_maximo_recursivo(self):
        from services.recursividad import maximo_recursivo
        assert maximo_recursivo([3.0, 1.0, 4.0, 1.0, 5.0]) == 5.0

    def test_contar_recursivo(self):
        from services.recursividad import contar_recursivo
        datos = [{'estado': 'activo'}, {'estado': 'devuelto'}, {'estado': 'activo'}]
        assert contar_recursivo(datos, 'estado', 'activo') == 2

class TestEstanterias:

    def test_validar_ubicacion_correcta(self):
        from services.estanterias import validar_ubicacion
        ok, _ = validar_ubicacion('A-01-03')
        assert ok

    def test_validar_ubicacion_incorrecta(self):
        from services.estanterias import validar_ubicacion
        ok, _ = validar_ubicacion('XX-99')
        assert not ok

    def test_parsear_ubicacion(self):
        from services.estanterias import parsear_ubicacion
        sec, est, pos = parsear_ubicacion('B-05-12')
        assert sec == 'B' and est == 5 and (pos == 12)

    def test_formatear_ubicacion(self):
        from services.estanterias import formatear_ubicacion
        assert formatear_ubicacion('A', 1, 3) == 'A-01-03'

    def test_sugerir_ubicacion(self):
        from services.estanterias import sugerir_ubicacion
        ub = sugerir_ubicacion([], 'Ciencia')
        assert ub.startswith('B-')

class TestCoreLibros:
    ISBN_TEST = '9780000000001'
    ISBN_TEST2 = '9780000000002'

    def test_agregar_libro(self):
        from core.libros import agregar_libro, obtener_todos_los_libros
        ok, msg = agregar_libro({'titulo': 'Python para Todos', 'autor': 'Severance', 'isbn': self.ISBN_TEST, 'categoria': 'Tecnología', 'editorial': 'TestEd', 'anio_publicacion': 2020, 'cantidad_total': 3}, usuario_id='ADMIN001')
        assert ok, msg
        libros = obtener_todos_los_libros()
        assert any((l['isbn'] == self.ISBN_TEST for l in libros))

    def test_obtener_libros(self):
        from core.libros import obtener_todos_los_libros
        libros = obtener_todos_los_libros()
        assert isinstance(libros, list)
        assert len(libros) >= 1

    def test_buscar_libro(self):
        from core.libros import buscar_libros
        from core.libros import agregar_libro
        agregar_libro({'titulo': 'Libro Buscable', 'autor': 'Autor', 'isbn': '9780000000099', 'categoria': 'Test', 'editorial': 'Ed', 'anio_publicacion': 2021, 'cantidad_total': 1}, usuario_id='ADMIN001')
        res = buscar_libros('Buscable')
        assert any(('Buscable' in l.get('titulo', '') for l in res))

    def test_agregar_y_eliminar_libro(self):
        from core.libros import agregar_libro, eliminar_libro, obtener_todos_los_libros
        ok, msg = agregar_libro({'titulo': 'Libro de Eliminar', 'autor': 'Tester', 'isbn': '9780000000003', 'categoria': 'Ciencia', 'editorial': 'TestEd', 'anio_publicacion': 2023, 'cantidad_total': 2}, usuario_id='ADMIN001')
        assert ok, msg
        libros = obtener_todos_los_libros()
        libro_test = next((l for l in libros if l['titulo'] == 'Libro de Eliminar'), None)
        assert libro_test is not None
        ok, msg = eliminar_libro(libro_test['id'], usuario_id='ADMIN001')
        assert ok, msg

    def test_isbn_duplicado(self):
        from core.libros import agregar_libro
        agregar_libro({'titulo': 'Original', 'autor': 'A', 'isbn': self.ISBN_TEST2, 'categoria': 'X', 'editorial': 'E', 'anio_publicacion': 2020, 'cantidad_total': 1}, usuario_id='ADMIN001')
        ok, msg = agregar_libro({'titulo': 'Duplicado', 'autor': 'A', 'isbn': self.ISBN_TEST2, 'categoria': 'X', 'editorial': 'E', 'anio_publicacion': 2020, 'cantidad_total': 1}, usuario_id='ADMIN001')
        assert not ok
        assert 'ISBN' in msg

class TestCoreUsuarios:

    def test_obtener_usuarios(self):
        from core.usuarios import obtener_todos_los_usuarios
        usuarios = obtener_todos_los_usuarios()
        assert any((u['username'] == 'admin' for u in usuarios))

    def test_agregar_usuario(self):
        from core.usuarios import agregar_usuario, obtener_todos_los_usuarios
        ok, msg = agregar_usuario({'nombre': 'Test', 'apellido': 'User', 'username': 'test_pytest', 'email': 'pytest@test.com', 'password': 'Test1234', 'rol': 'cliente', 'telefono': '', 'direccion': ''}, creado_por='ADMIN001')
        assert ok, msg

    def test_username_duplicado(self):
        from core.usuarios import agregar_usuario
        ok, msg = agregar_usuario({'nombre': 'Admin2', 'apellido': 'Dup', 'username': 'admin', 'email': 'otro@test.com', 'password': 'Test1234', 'rol': 'admin'}, creado_por='ADMIN001')
        assert not ok
        assert 'usuario' in msg.lower() or 'uso' in msg.lower()

class TestCoreAutenticacion:

    def test_login_exitoso(self):
        from core.autenticacion import iniciar_sesion
        ok, msg, user = iniciar_sesion('admin', 'Admin1234')
        assert ok
        assert user is not None
        assert user['username'] == 'admin'

    def test_login_fallido(self):
        from core.autenticacion import iniciar_sesion
        ok, msg, user = iniciar_sesion('admin', 'MalaClave')
        assert not ok
        assert user is None

    def test_usuario_inexistente(self):
        from core.autenticacion import iniciar_sesion
        ok, msg, user = iniciar_sesion('noexiste', '1234')
        assert not ok

    def test_tiene_permiso(self):
        from core.autenticacion import tiene_permiso, iniciar_sesion
        iniciar_sesion('admin', 'Admin1234')
        assert tiene_permiso('todos')
        assert tiene_permiso('ver_libros')
        assert tiene_permiso('cualquier_cosa')

class TestCorePrestamosYMultas:

    def test_ciclo_completo(self):
        from core.prestamos import crear_prestamo, devolver_prestamo, obtener_prestamos_usuario
        from core.usuarios import agregar_usuario
        from core.libros import obtener_todos_los_libros
        ok, msg = agregar_usuario({'nombre': 'Ciclo', 'apellido': 'Test', 'username': 'ciclo_test_u', 'email': 'ciclo@test.com', 'password': 'Test1234', 'rol': 'cliente', 'telefono': '', 'direccion': ''}, creado_por='ADMIN001')
        assert ok, msg
        from services.archivos import leer_json
        from services.config import ARCHIVOS
        usuarios = leer_json(ARCHIVOS['usuarios'])
        cliente = next((u for u in usuarios if u['username'] == 'ciclo_test_u'))
        libros = obtener_todos_los_libros()
        libro = libros[0]
        disp_inicial = libro['cantidad_disponible']
        ok, msg = crear_prestamo(libro['id'], cliente['id'], 'ADMIN001')
        assert ok, msg
        libros2 = obtener_todos_los_libros()
        libro2 = next((l for l in libros2 if l['id'] == libro['id']))
        assert libro2['cantidad_disponible'] == disp_inicial - 1
        prestamos = obtener_prestamos_usuario(cliente['id'])
        prestamo = prestamos[-1]
        ok, msg, multa = devolver_prestamo(prestamo['id'], 'ADMIN001')
        assert ok, msg
        assert multa is None
        libros3 = obtener_todos_los_libros()
        libro3 = next((l for l in libros3 if l['id'] == libro['id']))
        assert libro3['cantidad_disponible'] == disp_inicial

    def test_no_prestar_con_multa(self):
        from core.prestamos import crear_prestamo
        from core.usuarios import agregar_usuario
        from core.libros import obtener_todos_los_libros
        from services.archivos import leer_json, escribir_json
        from services.config import ARCHIVOS
        agregar_usuario({'nombre': 'Multado', 'apellido': 'Test', 'username': 'multado_test', 'email': 'multado@test.com', 'password': 'Test1234', 'rol': 'cliente', 'telefono': '', 'direccion': ''}, creado_por='ADMIN001')
        usuarios = leer_json(ARCHIVOS['usuarios'])
        cliente = next((u for u in usuarios if u['username'] == 'multado_test'))
        cliente['multas_pendientes'] = 5.0
        escribir_json(ARCHIVOS['usuarios'], usuarios)
        libros = obtener_todos_los_libros()
        ok, msg = crear_prestamo(libros[0]['id'], cliente['id'], 'ADMIN001')
        assert not ok
        assert 'multa' in msg.lower()
