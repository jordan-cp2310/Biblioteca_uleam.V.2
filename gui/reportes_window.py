import tkinter as tk
from tkinter import ttk
import os
from gui.estilos import c, fuente
from gui.componentes import BotonIcono, mostrar_toast, mostrar_error
from gui.animaciones import AnimacionCarga
from core.autenticacion import tiene_permiso
from core.reportes import generar_reporte_libros, generar_reporte_usuarios, generar_reporte_prestamos, generar_reporte_multas
from core.estadisticas import obtener_dashboard, libros_mas_prestados, libros_por_categoria, prestamos_por_mes, tasa_devolucion_a_tiempo

class ReportesFrame(tk.Frame):

    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=c('bg_principal'), **kwargs)
        self._construir_ui()

    def _construir_ui(self):
        tk.Label(self, text='📊 Centro de Reportes', font=fuente('titulo'), bg=c('bg_principal'), fg=c('fg_principal')).pack(anchor='w', pady=(0, 16))
        frame_cols = tk.Frame(self, bg=c('bg_principal'))
        frame_cols.pack(fill='both', expand=True)
        col_izq = tk.Frame(frame_cols, bg=c('bg_principal'))
        col_izq.pack(side='left', fill='both', expand=True, padx=(0, 8))
        col_der = tk.Frame(frame_cols, bg=c('bg_principal'))
        col_der.pack(side='right', fill='both', expand=True, padx=(8, 0))
        self._seccion(col_izq, '📄 Generar Reportes PDF', [('📚 Reporte de Libros', 'exito', self._generar_libros), ('👤 Reporte de Usuarios', 'primario', self._generar_usuarios), ('🔄 Reporte de Préstamos', 'secundario', self._generar_prestamos), ('⚠️ Reporte de Multas', 'peligro', self._generar_multas)])
        self._seccion(col_izq, '📁 Exportar a CSV', [('📚 Libros en CSV', 'secundario', lambda: self._exportar_csv('libros')), ('👤 Usuarios en CSV', 'secundario', lambda: self._exportar_csv('usuarios')), ('🔄 Préstamos en CSV', 'secundario', lambda: self._exportar_csv('prestamos')), ('⚠️ Multas en CSV', 'secundario', lambda: self._exportar_csv('multas'))])
        card_stats = tk.Frame(col_der, bg=c('bg_card'), highlightthickness=1, highlightbackground=c('borde'), padx=16, pady=16)
        card_stats.pack(fill='x', pady=(0, 12))
        tk.Label(card_stats, text='📈 Estadísticas Rápidas', font=fuente('subtitulo'), bg=c('bg_card'), fg=c('fg_principal')).pack(anchor='w', pady=(0, 12))
        self._cargar_estadisticas(card_stats)
        card_top = tk.Frame(col_der, bg=c('bg_card'), highlightthickness=1, highlightbackground=c('borde'), padx=16, pady=16)
        card_top.pack(fill='both', expand=True)
        tk.Label(card_top, text='🏆 Top 5 Libros más Prestados', font=fuente('subtitulo'), bg=c('bg_card'), fg=c('fg_principal')).pack(anchor='w', pady=(0, 8))
        self._cargar_top_libros(card_top)

    def _seccion(self, parent, titulo: str, botones: list):
        card = tk.Frame(parent, bg=c('bg_card'), highlightthickness=1, highlightbackground=c('borde'), padx=16, pady=16)
        card.pack(fill='x', pady=(0, 12))
        tk.Label(card, text=titulo, font=fuente('subtitulo'), bg=c('bg_card'), fg=c('fg_principal')).pack(anchor='w', pady=(0, 10))
        for texto, estilo, comando in botones:
            BotonIcono(card, texto, estilo=estilo, comando=comando).pack(fill='x', pady=3, ipady=3)

    def _cargar_estadisticas(self, parent):
        try:
            stats = obtener_dashboard()
            tasa = tasa_devolucion_a_tiempo()
            datos = [('📚 Total libros', stats.get('libros', {}).get('total', 0)), ('✅ Disponibles', stats.get('libros', {}).get('disponibles', 0)), ('🔄 Préstamos activos', stats.get('prestamos', {}).get('activos', 0)), ('⚠️ Vencidos', stats.get('prestamos', {}).get('vencidos', 0)), ('💰 Multas pendientes', stats.get('multas', {}).get('pendientes', 0)), ('🎯 Entrega a tiempo', f'{tasa.get('porcentaje_tiempo', 0)}%')]
            for i, (label, valor) in enumerate(datos):
                fila = tk.Frame(parent, bg=c('bg_card'))
                fila.pack(fill='x', pady=3)
                tk.Label(fila, text=label, font=fuente('pequeña'), bg=c('bg_card'), fg=c('fg_secundario')).pack(side='left')
                tk.Label(fila, text=str(valor), font=fuente('encabezado'), bg=c('bg_card'), fg=c('acento')).pack(side='right')
        except Exception as e:
            tk.Label(parent, text=f'Error: {e}', font=fuente('pequeña'), bg=c('bg_card'), fg=c('danger')).pack()

    def _cargar_top_libros(self, parent):
        try:
            top = libros_mas_prestados(5)
            if not top:
                tk.Label(parent, text='Sin datos aún', font=fuente('pequeña'), bg=c('bg_card'), fg=c('fg_secundario')).pack()
                return
            for i, libro in enumerate(top, 1):
                fila = tk.Frame(parent, bg=c('bg_card'), highlightthickness=1, highlightbackground=c('borde'))
                fila.pack(fill='x', pady=3, padx=4)
                tk.Label(fila, text=f'#{i}', font=fuente('encabezado'), bg=c('bg_card'), fg=c('acento'), width=3).pack(side='left', padx=6)
                frame_info = tk.Frame(fila, bg=c('bg_card'))
                frame_info.pack(side='left', fill='x', expand=True, pady=4)
                tk.Label(frame_info, text=libro.get('titulo', '')[:40], font=fuente('pequeña'), bg=c('bg_card'), fg=c('fg_principal'), anchor='w').pack(anchor='w')
                tk.Label(frame_info, text=libro.get('autor', ''), font=('Segoe UI', 8), bg=c('bg_card'), fg=c('fg_secundario'), anchor='w').pack(anchor='w')
                tk.Label(fila, text=f'{libro.get('veces_prestado', 0)} préstamos', font=fuente('pequeña'), bg=c('bg_card'), fg=c('success')).pack(side='right', padx=8)
        except Exception as e:
            tk.Label(parent, text=f'Error: {e}', font=fuente('pequeña'), bg=c('bg_card'), fg=c('danger')).pack()

    def _generar_libros(self):
        carga = AnimacionCarga(self, 'Generando PDF de libros...')
        self.update()
        ok, msg = generar_reporte_libros()
        carga.detener()
        if ok:
            mostrar_toast(self.winfo_toplevel(), 'PDF generado exitosamente.', 'success')
            self._abrir_archivo(msg)
        else:
            mostrar_error('Error', msg)

    def _generar_usuarios(self):
        carga = AnimacionCarga(self, 'Generando PDF de usuarios...')
        self.update()
        ok, msg = generar_reporte_usuarios()
        carga.detener()
        if ok:
            mostrar_toast(self.winfo_toplevel(), 'PDF generado exitosamente.', 'success')
            self._abrir_archivo(msg)
        else:
            mostrar_error('Error', msg)

    def _generar_prestamos(self):
        carga = AnimacionCarga(self, 'Generando PDF de préstamos...')
        self.update()
        ok, msg = generar_reporte_prestamos()
        carga.detener()
        if ok:
            mostrar_toast(self.winfo_toplevel(), 'PDF generado exitosamente.', 'success')
            self._abrir_archivo(msg)
        else:
            mostrar_error('Error', msg)

    def _generar_multas(self):
        carga = AnimacionCarga(self, 'Generando PDF de multas...')
        self.update()
        ok, msg = generar_reporte_multas()
        carga.detener()
        if ok:
            mostrar_toast(self.winfo_toplevel(), 'PDF generado exitosamente.', 'success')
            self._abrir_archivo(msg)
        else:
            mostrar_error('Error', msg)

    def _exportar_csv(self, modulo: str):
        from pathlib import Path
        from services.archivos import leer_json, exportar_csv
        from services.config import ARCHIVOS, REPORTES_DIR
        try:
            datos = leer_json(ARCHIVOS[modulo])
            ruta = REPORTES_DIR / f'{modulo}_{__import__('datetime').datetime.now().strftime('%Y%m%d_%H%M%S')}.csv'
            ok = exportar_csv(datos, ruta)
            if ok:
                mostrar_toast(self.winfo_toplevel(), f'CSV exportado: {ruta.name}', 'success')
            else:
                mostrar_error('Error', 'No se pudo exportar el archivo CSV.')
        except Exception as e:
            mostrar_error('Error', str(e))

    def _abrir_archivo(self, ruta: str):
        try:
            import subprocess, sys
            if sys.platform == 'win32':
                os.startfile(ruta)
            elif sys.platform == 'darwin':
                subprocess.run(['open', ruta])
            else:
                subprocess.run(['xdg-open', ruta])
        except Exception:
            mostrar_toast(self.winfo_toplevel(), f'Archivo guardado en: {ruta}', 'info')
