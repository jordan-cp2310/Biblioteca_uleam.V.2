from core.autenticacion import tiene_permiso

def obtener_opciones_admin() -> list:
    return [{'id': 'libros', 'label': '📚 Gestión de Libros', 'permiso': 'agregar_libro'}, {'id': 'usuarios', 'label': '👤 Gestión de Usuarios', 'permiso': 'agregar_usuario'}, {'id': 'prestamos', 'label': '🔄 Gestión de Préstamos', 'permiso': 'crear_prestamo'}, {'id': 'multas', 'label': '⚠️ Gestión de Multas', 'permiso': 'registrar_pago'}, {'id': 'reportes', 'label': '📊 Reportes', 'permiso': 'exportar_reportes'}, {'id': 'estadisticas', 'label': '📈 Estadísticas', 'permiso': 'ver_estadisticas'}, {'id': 'configuracion', 'label': '⚙️ Configuración', 'permiso': 'editar_configuracion'}, {'id': 'roles', 'label': '🎭 Gestión de Roles', 'permiso': 'gestionar_roles'}, {'id': 'auditoria', 'label': '🔍 Auditoría', 'permiso': 'ver_auditoria'}, {'id': 'backups', 'label': '💾 Backups', 'permiso': 'gestionar_backups'}]

def es_superadmin(usuario: dict) -> bool:
    return usuario.get('id') == 'ADMIN001' or usuario.get('rol') == 'admin'
