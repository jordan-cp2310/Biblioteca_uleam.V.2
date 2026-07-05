from typing import List, Dict, Tuple
from datetime import datetime
from pathlib import Path
from services.archivos import leer_json
from services.config import ARCHIVOS, REPORTES_DIR, obtener_valor
from services.logs import log_success, log_error
from core.permisos import requiere_permiso

@requiere_permiso('ver_reportes')
def generar_reporte_libros() -> Tuple[bool, str]:
    try:
        REPORTES_DIR.mkdir(parents=True, exist_ok=True)
        libros = leer_json(ARCHIVOS['libros'])
        activos = [l for l in libros if l.get('activo', True)]
        ruta = REPORTES_DIR / 'reporte_libros.pdf'
        _generar_pdf_tabla(titulo='Catálogo de Libros', subtitulo=f'Total: {len(activos)} libros | Generado: {datetime.now().strftime('%d/%m/%Y %H:%M')}', encabezados=['ID', 'Título', 'Autor', 'ISBN', 'Categoría', 'Disponibles/Total', 'Ubicación'], filas=[[l.get('id', '')[:10], l.get('titulo', '')[:30], l.get('autor', '')[:20], l.get('isbn', ''), l.get('categoria', ''), f'{l.get('cantidad_disponible', 0)}/{l.get('cantidad_total', 0)}', l.get('ubicacion_estanteria', '')] for l in activos], ruta_salida=ruta)
        log_success(f'Reporte de libros generado: {ruta}', modulo='reportes')
        return (True, str(ruta))
    except Exception as e:
        log_error(f'Error generando reporte de libros: {e}', modulo='reportes')
        return (False, str(e))

@requiere_permiso('ver_reportes')
def generar_reporte_usuarios() -> Tuple[bool, str]:
    try:
        REPORTES_DIR.mkdir(parents=True, exist_ok=True)
        usuarios = leer_json(ARCHIVOS['usuarios'])
        activos = [u for u in usuarios if u.get('activo', True)]
        ruta = REPORTES_DIR / 'reporte_usuarios.pdf'
        _generar_pdf_tabla(titulo='Listado de Usuarios', subtitulo=f'Total: {len(activos)} usuarios | Generado: {datetime.now().strftime('%d/%m/%Y %H:%M')}', encabezados=['ID', 'Nombre', 'Username', 'Email', 'Rol', 'Préstamos', 'Multas'], filas=[[u.get('id', '')[:10], f'{u.get('nombre', '')} {u.get('apellido', '')}', u.get('username', ''), u.get('email', ''), u.get('rol', ''), str(u.get('total_prestamos', 0)), f'${u.get('multas_pendientes', 0):.2f}'] for u in activos], ruta_salida=ruta)
        log_success(f'Reporte de usuarios generado', modulo='reportes')
        return (True, str(ruta))
    except Exception as e:
        return (False, str(e))

@requiere_permiso('ver_reportes')
def generar_reporte_prestamos(estado: str=None) -> Tuple[bool, str]:
    try:
        REPORTES_DIR.mkdir(parents=True, exist_ok=True)
        prestamos = leer_json(ARCHIVOS['prestamos'])
        libros = leer_json(ARCHIVOS['libros'])
        usuarios = leer_json(ARCHIVOS['usuarios'])
        if estado:
            prestamos = [p for p in prestamos if p.get('estado') == estado]
        ruta = REPORTES_DIR / 'reporte_prestamos.pdf'

        def nombre_libro(lid):
            for l in libros:
                if l.get('id') == lid:
                    return l.get('titulo', 'N/D')[:25]
            return 'N/D'

        def nombre_usuario(uid):
            for u in usuarios:
                if u.get('id') == uid:
                    return u.get('username', 'N/D')
            return 'N/D'
        _generar_pdf_tabla(titulo='Reporte de Préstamos', subtitulo=f'Total: {len(prestamos)} | Estado: {estado or 'todos'} | {datetime.now().strftime('%d/%m/%Y')}', encabezados=['ID', 'Libro', 'Usuario', 'Fecha Préstamo', 'Vencimiento', 'Estado'], filas=[[p.get('id', '')[:10], nombre_libro(p.get('libro_id', '')), nombre_usuario(p.get('usuario_id', '')), p.get('fecha_prestamo', '')[:10], p.get('fecha_vencimiento', '')[:10], p.get('estado', '')] for p in prestamos], ruta_salida=ruta)
        log_success(f'Reporte de préstamos generado', modulo='reportes')
        return (True, str(ruta))
    except Exception as e:
        return (False, str(e))

@requiere_permiso('ver_reportes')
def generar_reporte_multas() -> Tuple[bool, str]:
    try:
        REPORTES_DIR.mkdir(parents=True, exist_ok=True)
        multas = leer_json(ARCHIVOS['multas'])
        usuarios = leer_json(ARCHIVOS['usuarios'])
        ruta = REPORTES_DIR / 'reporte_multas.pdf'

        def nombre_usuario(uid):
            for u in usuarios:
                if u.get('id') == uid:
                    return u.get('username', 'N/D')
            return 'N/D'
        total = sum((m.get('monto_total', 0) for m in multas))
        pendiente = sum((m.get('monto_total', 0) for m in multas if m.get('estado') == 'pendiente'))
        _generar_pdf_tabla(titulo='Reporte de Multas', subtitulo=f'Total: {len(multas)} | Monto total: ${total:.2f} | Pendiente: ${pendiente:.2f}', encabezados=['ID', 'Usuario', 'Días Retraso', 'Monto/Día', 'Total', 'Estado', 'Fecha'], filas=[[m.get('id', '')[:10], nombre_usuario(m.get('usuario_id', '')), str(m.get('dias_retraso', 0)), f'${m.get('monto_por_dia', 0):.2f}', f'${m.get('monto_total', 0):.2f}', m.get('estado', ''), m.get('fecha_generacion', '')[:10]] for m in multas], ruta_salida=ruta)
        log_success(f'Reporte de multas generado', modulo='reportes')
        return (True, str(ruta))
    except Exception as e:
        return (False, str(e))

def _generar_pdf_tabla(titulo: str, subtitulo: str, encabezados: List[str], filas: List[List], ruta_salida: Path):
    try:
        from reportlab.lib.pagesizes import A4, landscape
        from reportlab.lib import colors
        from reportlab.lib.units import cm
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.enums import TA_CENTER
        nombre_bib = obtener_valor('biblioteca', 'nombre', 'Biblioteca Municipal')
        doc = SimpleDocTemplate(str(ruta_salida), pagesize=landscape(A4), topMargin=1.5 * cm, bottomMargin=1.5 * cm, leftMargin=1.5 * cm, rightMargin=1.5 * cm)
        styles = getSampleStyleSheet()
        elementos = []
        estilo_titulo = ParagraphStyle('titulo', parent=styles['Heading1'], alignment=TA_CENTER, fontSize=16, spaceAfter=4)
        estilo_sub = ParagraphStyle('sub', parent=styles['Normal'], alignment=TA_CENTER, fontSize=9, textColor=colors.grey)
        elementos.append(Paragraph(f'📚 {nombre_bib}', estilo_titulo))
        elementos.append(Paragraph(titulo, estilo_titulo))
        elementos.append(Paragraph(subtitulo, estilo_sub))
        elementos.append(Spacer(1, 0.4 * cm))
        datos_tabla = [encabezados] + filas
        tabla = Table(datos_tabla, repeatRows=1)
        tabla.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c3e50')), ('TEXTCOLOR', (0, 0), (-1, 0), colors.white), ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'), ('FONTSIZE', (0, 0), (-1, 0), 9), ('ALIGN', (0, 0), (-1, -1), 'CENTER'), ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'), ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'), ('FONTSIZE', (0, 1), (-1, -1), 8), ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#ecf0f1')]), ('GRID', (0, 0), (-1, -1), 0.5, colors.grey), ('PADDING', (0, 0), (-1, -1), 4)]))
        elementos.append(tabla)
        elementos.append(Spacer(1, 0.5 * cm))
        pie = f'Generado el {datetime.now().strftime('%d/%m/%Y a las %H:%M')} | {nombre_bib}'
        elementos.append(Paragraph(pie, estilo_sub))
        doc.build(elementos)
    except ImportError:
        ruta_txt = ruta_salida.with_suffix('.txt')
        with open(ruta_txt, 'w', encoding='utf-8') as f:
            f.write(f'{'=' * 80}\n')
            f.write(f'{titulo.center(80)}\n')
            f.write(f'{subtitulo.center(80)}\n')
            f.write(f'{'=' * 80}\n\n')
            col_ancho = max(12, 80 // max(len(encabezados), 1))
            encabezado_str = ' | '.join((h[:col_ancho].ljust(col_ancho) for h in encabezados))
            f.write(encabezado_str + '\n')
            f.write('-' * len(encabezado_str) + '\n')
            for fila in filas:
                fila_str = ' | '.join((str(c)[:col_ancho].ljust(col_ancho) for c in fila))
                f.write(fila_str + '\n')
            f.write(f'\nGenerado: {datetime.now().strftime('%d/%m/%Y %H:%M')}\n')
