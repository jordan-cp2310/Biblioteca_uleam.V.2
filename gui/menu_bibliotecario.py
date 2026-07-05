def obtener_opciones_bibliotecario() -> list:
    return [{'id': 'libros', 'label': '📚 Catálogo de Libros', 'permiso': 'ver_libros'}, {'id': 'prestamos', 'label': '🔄 Préstamos', 'permiso': 'crear_prestamo'}, {'id': 'usuarios', 'label': '👤 Usuarios', 'permiso': 'ver_usuarios'}, {'id': 'multas', 'label': '⚠️ Multas', 'permiso': 'ver_multas'}, {'id': 'reportes', 'label': '📊 Reportes', 'permiso': 'ver_reportes'}, {'id': 'estadisticas', 'label': '📈 Estadísticas', 'permiso': 'ver_estadisticas'}]

def acciones_rapidas_bibliotecario() -> list:
    return [{'id': 'nuevo_prestamo', 'label': '➕ Nuevo Préstamo', 'permiso': 'crear_prestamo'}, {'id': 'devolucion', 'label': '↩️ Registrar Devolución', 'permiso': 'devolver_prestamo'}, {'id': 'registrar_pago', 'label': '💳 Registrar Pago', 'permiso': 'registrar_pago'}, {'id': 'buscar_libro', 'label': '🔍 Buscar Libro', 'permiso': 'ver_libros'}]
