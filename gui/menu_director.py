def obtener_opciones_director() -> list:
    return [{'id': 'libros', 'label': '📚 Catálogo de Libros', 'permiso': 'ver_libros'}, {'id': 'prestamos', 'label': '🔄 Circulación', 'permiso': 'ver_prestamos'}, {'id': 'usuarios', 'label': '👤 Usuarios', 'permiso': 'ver_usuarios'}, {'id': 'multas', 'label': '⚠️ Multas', 'permiso': 'ver_multas'}, {'id': 'reportes', 'label': '📊 Reportes Institucionales', 'permiso': 'ver_reportes'}, {'id': 'estadisticas', 'label': '📈 Estadísticas DISSEB', 'permiso': 'ver_estadisticas'}, {'id': 'auditoria', 'label': '🔍 Auditoría', 'permiso': 'ver_auditoria'}, {'id': 'roles', 'label': '🎭 Gestión de Roles', 'permiso': 'gestionar_roles'}]

def acciones_rapidas_director() -> list:
    return [{'id': 'condonar_multa', 'label': '🧾 Condonar Multa', 'permiso': 'condonar_multa'}, {'id': 'exportar', 'label': '📤 Exportar Reporte', 'permiso': 'exportar_reportes'}, {'id': 'auditoria', 'label': '🔍 Revisar Auditoría', 'permiso': 'ver_auditoria'}]
