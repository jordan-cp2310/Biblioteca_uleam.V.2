def obtener_opciones_docente() -> list:
    return [{'id': 'libros', 'label': '📚 Buscar en Catálogo', 'permiso': 'ver_libros'}, {'id': 'mis_prestamos', 'label': '📋 Mis Préstamos', 'permiso': 'ver_mis_prestamos'}, {'id': 'mis_multas', 'label': '💰 Mis Multas', 'permiso': 'ver_mis_multas'}, {'id': 'reservas', 'label': '📌 Mis Reservas', 'permiso': 'gestionar_reservas'}]

def puede_solicitar_prestamo_docente(usuario: dict) -> tuple:
    if not usuario.get('activo', True):
        return (False, 'Cuenta inactiva. Contacte a la DISSEB.')
    if usuario.get('multas_pendientes', 0) > 0:
        return (False, f'Tienes multas pendientes de ${usuario['multas_pendientes']:.2f}.')
    if usuario.get('prestamos_activos', 0) >= 8:
        return (False, 'Alcanzaste el límite de 8 préstamos activos (Política ULEAM Docentes).')
    return (True, 'Puedes solicitar un préstamo.')
