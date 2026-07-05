def obtener_opciones_investigador() -> list:
    return [{'id': 'libros', 'label': '📚 Catálogo Especializado', 'permiso': 'ver_libros'}, {'id': 'mis_prestamos', 'label': '📋 Mis Préstamos', 'permiso': 'ver_mis_prestamos'}, {'id': 'mis_multas', 'label': '💰 Mis Multas', 'permiso': 'ver_mis_multas'}, {'id': 'reservas', 'label': '📌 Reservas', 'permiso': 'gestionar_reservas'}, {'id': 'estadisticas', 'label': '📈 Estadísticas Bibliométricas', 'permiso': 'ver_estadisticas'}]

def puede_solicitar_prestamo_investigador(usuario: dict) -> tuple:
    if not usuario.get('activo', True):
        return (False, 'Cuenta inactiva. Contacte a la DISSEB.')
    if usuario.get('multas_pendientes', 0) > 0:
        return (False, f'Tienes multas pendientes de ${usuario['multas_pendientes']:.2f}.')
    if usuario.get('prestamos_activos', 0) >= 6:
        return (False, 'Alcanzaste el límite de 6 préstamos activos (Política ULEAM Investigación).')
    return (True, 'Puedes solicitar un préstamo.')
