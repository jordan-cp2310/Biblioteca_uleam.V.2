def obtener_opciones_oficinista() -> list:
    return [{'id': 'libros', 'label': '📚 Consultar Catálogo', 'permiso': 'ver_libros'}, {'id': 'usuarios', 'label': '👤 Gestión de Usuarios', 'permiso': 'ver_usuarios'}, {'id': 'prestamos', 'label': '🔄 Consultar Préstamos', 'permiso': 'ver_prestamos'}, {'id': 'multas', 'label': '⚠️ Consultar Multas', 'permiso': 'ver_multas'}, {'id': 'reportes', 'label': '📊 Reportes Básicos', 'permiso': 'ver_reportes'}]

def acciones_rapidas_oficinista() -> list:
    return [{'id': 'agregar_usuario', 'label': '➕ Registrar Usuario', 'permiso': 'agregar_usuario'}, {'id': 'editar_usuario', 'label': '✏️ Editar Usuario', 'permiso': 'editar_usuario'}, {'id': 'buscar_usuario', 'label': '🔍 Buscar Usuario', 'permiso': 'ver_usuarios'}]
