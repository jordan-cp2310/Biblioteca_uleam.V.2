def obtener_opciones_tecnico() -> list:
    return [{'id': 'libros', 'label': '📚 Consultar Catálogo', 'permiso': 'ver_libros'}, {'id': 'prestamos', 'label': '🔄 Circulación', 'permiso': 'ver_prestamos'}, {'id': 'usuarios', 'label': '👤 Consultar Usuarios', 'permiso': 'ver_usuarios'}, {'id': 'multas', 'label': '⚠️ Multas', 'permiso': 'ver_multas'}, {'id': 'estadisticas', 'label': '📈 Estadísticas', 'permiso': 'ver_estadisticas'}]

def acciones_rapidas_tecnico() -> list:
    return [{'id': 'devolucion', 'label': '↩️ Registrar Devolución', 'permiso': 'devolver_prestamo'}, {'id': 'renovacion', 'label': '🔁 Renovar Préstamo', 'permiso': 'renovar_prestamo'}, {'id': 'registrar_pago', 'label': '💳 Registrar Pago', 'permiso': 'registrar_pago'}, {'id': 'buscar_libro', 'label': '🔍 Buscar en Catálogo', 'permiso': 'ver_libros'}]
