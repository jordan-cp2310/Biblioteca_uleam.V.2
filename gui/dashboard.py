import tkinter as tk
from tkinter import ttk
from typing import Callable
from gui.estilos import c, fuente, fa_text, TTKBOOTSTRAP_OK
from gui.componentes import TarjetaStat, BotonIcono, mostrar_toast, centrar_sobre_padre
from gui.animaciones import animar_contador, fadeIn
from core.autenticacion import obtener_usuario_actual, cerrar_sesion_actual, tiene_permiso
from core.estadisticas import obtener_dashboard
from core.notificaciones import contar_no_leidas, obtener_notificaciones, verificar_y_notificar_vencimientos, marcar_todas_leidas
ROLES_META = {'admin': {'label': 'Administrador del Sistema', 'icono': '👑', 'color_acento': '#c0392b', 'bienvenida': 'Panel de Administración del Sistema'}, 'director': {'label': 'Director DISSEB', 'icono': '🏛️', 'color_acento': '#1a5276', 'bienvenida': 'Dirección del Sistema de Servicios Bibliotecarios — ULEAM'}, 'bibliotecario': {'label': 'Bibliotecólogo / Documentalista', 'icono': '📚', 'color_acento': '#1e8bc3', 'bienvenida': 'Panel de Circulación y Catálogo'}, 'tecnico_biblioteca': {'label': 'Técnico de Biblioteca', 'icono': '🔧', 'color_acento': '#2980b9', 'bienvenida': 'Panel de Circulación'}, 'oficinista': {'label': 'Oficinista / Secretaria', 'icono': '🗂️', 'color_acento': '#7f8c8d', 'bienvenida': 'Panel Administrativo DISSEB'}, 'docente': {'label': 'Docente ULEAM', 'icono': '🎓', 'color_acento': '#8e44ad', 'bienvenida': 'Bienvenido al Portal Docente — Biblioteca ULEAM'}, 'estudiante': {'label': 'Estudiante ULEAM', 'icono': '🎒', 'color_acento': '#27ae60', 'bienvenida': 'Bienvenido al Portal Estudiantil — Biblioteca ULEAM'}, 'investigador': {'label': 'Investigador / Posgrado', 'icono': '🔬', 'color_acento': '#d35400', 'bienvenida': 'Portal de Investigación — Biblioteca ULEAM'}, 'auxiliar_servicios': {'label': 'Auxiliar de Servicios', 'icono': '🤝', 'color_acento': '#95a5a6', 'bienvenida': 'Consulta de Catálogo — Biblioteca ULEAM'}}

class Dashboard(tk.Toplevel):

    def __init__(self, master: tk.Tk, on_logout: Callable):
        super().__init__(master)
        self._on_logout = on_logout
        self._usuario = obtener_usuario_actual()
        self._rol = self._usuario.get('rol', 'estudiante') if self._usuario else 'estudiante'
        self._meta = ROLES_META.get(self._rol, ROLES_META['estudiante'])
        self._frame_actual = None
        self._botones_menu = {}
        self.title(f'Biblioteca ULEAM — {self._meta['label']}')
        self.minsize(900, 600)
        self.configure(bg=c('bg_principal'))
        self.protocol('WM_DELETE_WINDOW', self._logout)
        self._centrar()
        self._construir_ui()
        self._verificar_notificaciones()
        fadeIn(self, duracion_ms=400)
        self.after(60000, self._verificar_notificaciones)

    def _centrar(self):
        w, h = (1200, 700)
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        self.geometry(f'{w}x{h}+{(sw - w) // 2}+{(sh - h) // 2}')

    def _construir_ui(self):
        self._frame_main = tk.Frame(self, bg=c('bg_principal'))
        self._frame_main.pack(fill='both', expand=True)
        self._construir_sidebar()
        self._construir_area_contenido()
        self._mostrar_inicio()

    def _construir_sidebar(self):
        self._sidebar = tk.Frame(self._frame_main, bg=c('bg_sidebar'), width=220)
        self._sidebar.pack(side='left', fill='y')
        self._sidebar.pack_propagate(False)
        header = tk.Frame(self._sidebar, bg=self._meta['color_acento'], pady=14)
        header.pack(fill='x')
        tk.Label(header, text=self._meta['icono'], font=('Segoe UI', 26), bg=self._meta['color_acento'], fg='#ffffff').pack()
        tk.Label(header, text='Biblioteca ULEAM', font=fuente('subtitulo'), bg=self._meta['color_acento'], fg='#ffffff').pack()
        info_usr = tk.Frame(self._sidebar, bg=c('bg_sidebar'), pady=10)
        info_usr.pack(fill='x', padx=12)
        nombre = self._usuario.get('nombre', 'Usuario') if self._usuario else 'Usuario'
        tk.Label(info_usr, text=f'{self._meta['icono']} {nombre}', font=fuente('encabezado'), bg=c('bg_sidebar'), fg=c('fg_sidebar_activo'), wraplength=180).pack(anchor='w')
        tk.Label(info_usr, text=self._meta['label'], font=fuente('pequeña'), bg=c('bg_sidebar'), fg=c('fg_sidebar'), wraplength=180).pack(anchor='w')
        ttk.Separator(self._sidebar, orient='horizontal').pack(fill='x', padx=8, pady=6)
        self._frame_menu = tk.Frame(self._sidebar, bg=c('bg_sidebar'))
        self._frame_menu.pack(fill='both', expand=True, padx=6)
        self._crear_items_menu()
        pie = tk.Frame(self._sidebar, bg=c('bg_sidebar'), pady=10)
        pie.pack(side='bottom', fill='x')
        ttk.Separator(self._sidebar, orient='horizontal').pack(side='bottom', fill='x', padx=8, pady=(0, 4))
        self._btn_notif = tk.Button(pie, text=f'{fa_text("bell")}  Notificaciones', bg=c('bg_sidebar'), fg=c('fg_sidebar'), bd=0, font=fuente('pequeña'), activebackground=c('bg_sidebar_hover'), activeforeground='#ffffff', cursor='hand2', anchor='w', command=self._abrir_notificaciones)
        self._btn_notif.pack(fill='x', padx=6, pady=2)
        tk.Button(pie, text=f'{fa_text("moon")}  Cambiar Tema', bg=c('bg_sidebar'), fg=c('fg_sidebar'), bd=0, font=fuente('pequeña'), activebackground=c('bg_sidebar_hover'), cursor='hand2', anchor='w', command=self._cambiar_tema).pack(fill='x', padx=6, pady=2)
        tk.Button(pie, text=f'{fa_text("sign_out")}  Cerrar Sesión', bg=c('bg_sidebar'), fg=c('danger'), bd=0, font=fuente('pequeña'), activebackground=c('bg_sidebar_hover'), cursor='hand2', anchor='w', command=self._logout).pack(fill='x', padx=6, pady=2)

    def _crear_items_menu(self):
        from core.permisos import obtener_menu_por_rol
        items = obtener_menu_por_rol()
        mapa = {'libros': self._abrir_libros, 'mis_prestamos': lambda: self._abrir_prestamos(solo_propios=True), 'mis_multas': lambda: self._abrir_multas(solo_propias=True), 'prestamos': self._abrir_prestamos, 'usuarios': self._abrir_usuarios, 'multas': self._abrir_multas, 'reportes': self._abrir_reportes, 'estadisticas': self._abrir_estadisticas, 'configuracion': self._abrir_configuracion, 'auditoria': self._abrir_auditoria, 'backups': self._abrir_backups, 'roles': self._abrir_roles}
        for item in items:
            cmd = mapa.get(item['id'], lambda: None)
            btn = tk.Button(self._frame_menu, text=item['label'], bg=c('bg_sidebar'), fg=c('fg_sidebar'), bd=0, font=fuente('sidebar'), activebackground=c('bg_sidebar_hover'), activeforeground='#ffffff', cursor='hand2', anchor='w', padx=12, pady=8, command=lambda _c=cmd, _i=item['id']: self._navegar(_c, _i))
            btn.pack(fill='x', pady=1)
            btn.bind('<Enter>', lambda e, b=btn: b.config(bg=c('bg_sidebar_hover')))
            btn.bind('<Leave>', lambda e, b=btn: b.config(bg=c('bg_sidebar')))
            self._botones_menu[item['id']] = btn

    def _navegar(self, comando: Callable, item_id: str):
        for bid, btn in self._botones_menu.items():
            btn.config(bg=self._meta['color_acento'] if bid == item_id else c('bg_sidebar'))
        comando()

    def _construir_area_contenido(self):
        self._area = tk.Frame(self._frame_main, bg=c('bg_principal'))
        self._area.pack(side='right', fill='both', expand=True)
        self._header = tk.Frame(self._area, bg=self._meta['color_acento'], height=48)
        self._header.pack(fill='x')
        self._header.pack_propagate(False)
        self._lbl_titulo_seccion = tk.Label(self._header, text='Inicio', font=fuente('encabezado'), bg=self._meta['color_acento'], fg='#ffffff')
        self._lbl_titulo_seccion.pack(side='left', padx=20, pady=10)
        self._contenedor = tk.Frame(self._area, bg=c('bg_principal'))
        self._contenedor.pack(fill='both', expand=True, padx=16, pady=16)

    def _limpiar_contenedor(self):
        for w in self._contenedor.winfo_children():
            w.destroy()

    def _set_titulo(self, titulo: str):
        self._lbl_titulo_seccion.config(text=titulo)

    def _mostrar_inicio(self):
        self._limpiar_contenedor()
        self._set_titulo('Inicio')
        despachador = {'admin': self._inicio_admin, 'director': self._inicio_director, 'bibliotecario': self._inicio_bibliotecario, 'tecnico_biblioteca': self._inicio_tecnico, 'oficinista': self._inicio_oficinista, 'docente': self._inicio_docente, 'estudiante': self._inicio_estudiante, 'investigador': self._inicio_investigador, 'auxiliar_servicios': self._inicio_auxiliar}
        despachador.get(self._rol, self._inicio_estudiante)()

    def _fila_tarjetas(self, parent, tarjetas: list):
        frame = tk.Frame(parent, bg=c('bg_principal'))
        frame.pack(fill='x', pady=(0, 14))
        for i, (titulo, valor, icono) in enumerate(tarjetas):
            card = TarjetaStat(frame, titulo, str(valor), icono)
            card.grid(row=0, column=i, padx=8, pady=4, sticky='ew')
            frame.columnconfigure(i, weight=1)
        return frame

    def _seccion_titulo(self, parent, texto: str):
        tk.Label(parent, text=texto, font=fuente('subtitulo'), bg=c('bg_principal'), fg=c('fg_principal')).pack(anchor='w', pady=(10, 4))

    def _boton_accion(self, parent, texto: str, comando: Callable):
        BotonIcono(parent, texto, estilo='primario', comando=comando).pack(side='left', padx=4, pady=6)

    def _safe_stats(self):
        try:
            return obtener_dashboard()
        except Exception:
            return {'libros': {}, 'usuarios': {}, 'prestamos': {}, 'multas': {}}

    def _bienvenida(self, parent):
        nombre = self._usuario.get('nombre', '') if self._usuario else ''
        tk.Label(parent, text=f'{self._meta['icono']}  {self._meta['bienvenida']}', font=fuente('titulo'), bg=c('bg_principal'), fg=self._meta['color_acento']).pack(anchor='w', pady=(0, 4))
        tk.Label(parent, text=f'Hola, {nombre}. Bienvenido.', font=fuente('normal'), bg=c('bg_principal'), fg=c('fg_secundario')).pack(anchor='w', pady=(0, 14))

    def _inicio_admin(self):
        s = self._safe_stats()
        self._bienvenida(self._contenedor)
        self._fila_tarjetas(self._contenedor, [('Total Libros', s.get('libros', {}).get('total', 0), '📚'), ('Usuarios Registrados', s.get('usuarios', {}).get('total', 0), '👥'), ('Préstamos Activos', s.get('prestamos', {}).get('activos', 0), '🔄'), ('Multas Pendientes', s.get('multas', {}).get('pendientes', 0), '⚠️')])
        self._seccion_titulo(self._contenedor, '⚡ Acciones rápidas de sistema')
        frame_btn = tk.Frame(self._contenedor, bg=c('bg_principal'))
        frame_btn.pack(anchor='w')
        self._boton_accion(frame_btn, '⚙️ Configuración', self._abrir_configuracion)
        self._boton_accion(frame_btn, '🎭 Roles', self._abrir_roles)
        self._boton_accion(frame_btn, '🔍 Auditoría', self._abrir_auditoria)
        self._boton_accion(frame_btn, '💾 Backups', self._abrir_backups)
        self._mostrar_alerta_vencidos(self._contenedor)

    def _inicio_director(self):
        s = self._safe_stats()
        self._bienvenida(self._contenedor)
        self._fila_tarjetas(self._contenedor, [('Libros en Catálogo', s.get('libros', {}).get('total', 0), '📚'), ('Préstamos Activos', s.get('prestamos', {}).get('activos', 0), '🔄'), ('Multas Pendientes', s.get('multas', {}).get('pendientes', 0), '⚠️'), ('Usuarios ULEAM', s.get('usuarios', {}).get('total', 0), '👥')])
        self._seccion_titulo(self._contenedor, '📊 Panel Directivo — Acciones clave')
        frame_btn = tk.Frame(self._contenedor, bg=c('bg_principal'))
        frame_btn.pack(anchor='w')
        self._boton_accion(frame_btn, '📊 Reportes', self._abrir_reportes)
        self._boton_accion(frame_btn, '📈 Estadísticas', self._abrir_estadisticas)
        self._boton_accion(frame_btn, '🔍 Auditoría', self._abrir_auditoria)
        self._boton_accion(frame_btn, '🎭 Gestión de Roles', self._abrir_roles)
        self._mostrar_alerta_vencidos(self._contenedor)

    def _inicio_bibliotecario(self):
        s = self._safe_stats()
        self._bienvenida(self._contenedor)
        self._fila_tarjetas(self._contenedor, [('Libros Disponibles', s.get('libros', {}).get('disponibles', 0), '📗'), ('Préstamos Activos', s.get('prestamos', {}).get('activos', 0), '🔄'), ('Devoluciones Hoy', s.get('prestamos', {}).get('vencidos', 0), '↩️'), ('Multas Pendientes', s.get('multas', {}).get('pendientes', 0), '⚠️')])
        self._seccion_titulo(self._contenedor, '⚡ Acciones de circulación y catálogo')
        frame_btn = tk.Frame(self._contenedor, bg=c('bg_principal'))
        frame_btn.pack(anchor='w')
        self._boton_accion(frame_btn, '➕ Nuevo Préstamo', self._abrir_prestamos)
        self._boton_accion(frame_btn, '↩️ Devolución', self._abrir_prestamos)
        self._boton_accion(frame_btn, '📚 Agregar Libro', self._abrir_libros)
        self._boton_accion(frame_btn, '👤 Registrar Usuario', self._abrir_usuarios)
        self._mostrar_alerta_vencidos(self._contenedor)

    def _inicio_tecnico(self):
        s = self._safe_stats()
        self._bienvenida(self._contenedor)
        self._fila_tarjetas(self._contenedor, [('Préstamos Activos', s.get('prestamos', {}).get('activos', 0), '🔄'), ('Vencidos', s.get('prestamos', {}).get('vencidos', 0), '⏰'), ('Multas Pendientes', s.get('multas', {}).get('pendientes', 0), '⚠️')])
        self._seccion_titulo(self._contenedor, '⚡ Acciones de circulación')
        frame_btn = tk.Frame(self._contenedor, bg=c('bg_principal'))
        frame_btn.pack(anchor='w')
        self._boton_accion(frame_btn, '↩️ Registrar Devolución', self._abrir_prestamos)
        self._boton_accion(frame_btn, '🔁 Renovar Préstamo', self._abrir_prestamos)
        self._boton_accion(frame_btn, '💳 Registrar Pago', self._abrir_multas)
        self._mostrar_alerta_vencidos(self._contenedor)

    def _inicio_oficinista(self):
        s = self._safe_stats()
        self._bienvenida(self._contenedor)
        self._fila_tarjetas(self._contenedor, [('Usuarios Registrados', s.get('usuarios', {}).get('total', 0), '👥'), ('Préstamos en Curso', s.get('prestamos', {}).get('activos', 0), '🔄'), ('Multas Abiertas', s.get('multas', {}).get('pendientes', 0), '⚠️')])
        self._seccion_titulo(self._contenedor, '📋 Gestión administrativa')
        frame_btn = tk.Frame(self._contenedor, bg=c('bg_principal'))
        frame_btn.pack(anchor='w')
        self._boton_accion(frame_btn, '➕ Nuevo Usuario', self._abrir_usuarios)
        self._boton_accion(frame_btn, '🔍 Buscar Usuario', self._abrir_usuarios)
        self._boton_accion(frame_btn, '📊 Ver Reportes', self._abrir_reportes)

    def _inicio_docente(self):
        usuario = self._usuario or {}
        self._bienvenida(self._contenedor)
        self._fila_tarjetas(self._contenedor, [('Mis Préstamos Activos', usuario.get('prestamos_activos', 0), '📖'), ('Multas Pendientes', usuario.get('multas_pendientes', 0), '💰'), ('Límite de Préstamos', 8, '📚'), ('Días de Plazo', 30, '📅')])
        self._seccion_titulo(self._contenedor, '📌 Mis acciones')
        frame_btn = tk.Frame(self._contenedor, bg=c('bg_principal'))
        frame_btn.pack(anchor='w')
        self._boton_accion(frame_btn, '📚 Buscar Libros', self._abrir_libros)
        self._boton_accion(frame_btn, '📋 Mis Préstamos', lambda: self._abrir_prestamos(solo_propios=True))
        self._boton_accion(frame_btn, '💰 Mis Multas', lambda: self._abrir_multas(solo_propias=True))
        self._panel_info(self._contenedor, '📌 Política de préstamo — Docentes ULEAM', '• Hasta 8 libros simultáneos\n• Plazo de 30 días por préstamo\n• Hasta 3 renovaciones por título\n• Puede realizar reservas anticipadas')

    def _inicio_estudiante(self):
        usuario = self._usuario or {}
        self._bienvenida(self._contenedor)
        self._fila_tarjetas(self._contenedor, [('Mis Préstamos Activos', usuario.get('prestamos_activos', 0), '📖'), ('Multas Pendientes', usuario.get('multas_pendientes', 0), '💰'), ('Límite de Préstamos', 3, '📚'), ('Días de Plazo', 14, '📅')])
        self._seccion_titulo(self._contenedor, '📌 Mis acciones')
        frame_btn = tk.Frame(self._contenedor, bg=c('bg_principal'))
        frame_btn.pack(anchor='w')
        self._boton_accion(frame_btn, '📚 Buscar Libros', self._abrir_libros)
        self._boton_accion(frame_btn, '📋 Mis Préstamos', lambda: self._abrir_prestamos(solo_propios=True))
        self._boton_accion(frame_btn, '💰 Mis Multas', lambda: self._abrir_multas(solo_propias=True))
        self._panel_info(self._contenedor, '📌 Política de préstamo — Estudiantes ULEAM', '• Hasta 3 libros simultáneos\n• Plazo de 14 días por préstamo\n• Hasta 1 renovación por título\n• Para renovar, no debes tener multas pendientes')

    def _inicio_investigador(self):
        usuario = self._usuario or {}
        self._bienvenida(self._contenedor)
        self._fila_tarjetas(self._contenedor, [('Mis Préstamos Activos', usuario.get('prestamos_activos', 0), '📖'), ('Multas Pendientes', usuario.get('multas_pendientes', 0), '💰'), ('Límite de Préstamos', 6, '📚'), ('Días de Plazo', 21, '📅')])
        self._seccion_titulo(self._contenedor, '🔬 Mis acciones de investigación')
        frame_btn = tk.Frame(self._contenedor, bg=c('bg_principal'))
        frame_btn.pack(anchor='w')
        self._boton_accion(frame_btn, '📚 Catálogo Especializado', self._abrir_libros)
        self._boton_accion(frame_btn, '📋 Mis Préstamos', lambda: self._abrir_prestamos(solo_propios=True))
        self._boton_accion(frame_btn, '📈 Estadísticas', self._abrir_estadisticas)
        self._panel_info(self._contenedor, '📌 Política de préstamo — Investigadores / Posgrado', '• Hasta 6 libros simultáneos\n• Plazo de 21 días por préstamo\n• Hasta 2 renovaciones por título\n• Acceso a sala de investigación y reservas')

    def _inicio_auxiliar(self):
        self._bienvenida(self._contenedor)
        self._panel_info(self._contenedor, '📚 Consulta de Catálogo', 'Puedes consultar los libros disponibles en el catálogo\nde la Biblioteca ULEAM.\n\nPara solicitar préstamos, comunícate con el personal\nde la DISSEB en el mostrador de atención.')
        frame_btn = tk.Frame(self._contenedor, bg=c('bg_principal'))
        frame_btn.pack(anchor='w', pady=8)
        self._boton_accion(frame_btn, '📚 Ver Catálogo', self._abrir_libros)

    def _panel_info(self, parent, titulo: str, texto: str):
        color = self._meta['color_acento']
        frame = tk.Frame(parent, bg=c('bg_card'), highlightthickness=2, highlightbackground=color, padx=14, pady=10)
        frame.pack(fill='x', pady=(10, 0))
        tk.Label(frame, text=titulo, font=fuente('encabezado'), bg=c('bg_card'), fg=color).pack(anchor='w')
        tk.Label(frame, text=texto, font=fuente('normal'), bg=c('bg_card'), fg=c('fg_principal'), justify='left').pack(anchor='w', pady=(4, 0))

    def _mostrar_alerta_vencidos(self, parent):
        try:
            from core.prestamos import obtener_prestamos_vencidos
            from services.archivos import buscar_por_campo, leer_json
            from services.config import ARCHIVOS
            vencidos = obtener_prestamos_vencidos()
            if not vencidos:
                return
            libros = leer_json(ARCHIVOS['libros'])
            usuarios = leer_json(ARCHIVOS['usuarios'])
            frame = tk.Frame(parent, bg=c('warning') + '30', highlightthickness=1, highlightbackground=c('warning'), padx=12, pady=10)
            frame.pack(fill='x', pady=(10, 0))
            tk.Label(frame, text=f'⚠️  {len(vencidos)} préstamo(s) vencido(s)', font=fuente('encabezado'), bg=c('warning') + '30', fg=c('warning')).pack(anchor='w')
            for p in vencidos[:5]:
                libro = buscar_por_campo(libros, 'id', p.get('libro_id', ''))
                usuario = buscar_por_campo(usuarios, 'id', p.get('usuario_id', ''))
                tit = libro.get('titulo', 'N/D') if libro else 'N/D'
                usr = usuario.get('username', 'N/D') if usuario else 'N/D'
                dias = p.get('dias_retraso', 0)
                tk.Label(frame, text=f'  • {tit} — {usr} ({dias} días)', font=fuente('pequeña'), bg=c('warning') + '30', fg=c('fg_principal')).pack(anchor='w')
        except Exception:
            pass

    def _abrir_libros(self):
        self._limpiar_contenedor()
        self._set_titulo('📚 Catálogo de Libros')
        from gui.libros_window import LibrosFrame
        LibrosFrame(self._contenedor).pack(fill='both', expand=True)

    def _abrir_usuarios(self):
        self._limpiar_contenedor()
        self._set_titulo('👤 Gestión de Usuarios')
        from gui.usuarios_window import UsuariosFrame
        UsuariosFrame(self._contenedor).pack(fill='both', expand=True)

    def _abrir_prestamos(self, solo_propios: bool=False):
        self._limpiar_contenedor()
        self._set_titulo('📋 Mis Préstamos' if solo_propios else '🔄 Circulación — Préstamos')
        from gui.prestamos_window import PrestamosFrame
        PrestamosFrame(self._contenedor, solo_propios=solo_propios).pack(fill='both', expand=True)

    def _abrir_multas(self, solo_propias: bool=False):
        self._limpiar_contenedor()
        self._set_titulo('💰 Mis Multas' if solo_propias else '⚠️ Gestión de Multas')
        from gui.multas_window import MultasFrame
        MultasFrame(self._contenedor, solo_propias=solo_propias).pack(fill='both', expand=True)

    def _abrir_reportes(self):
        self._limpiar_contenedor()
        self._set_titulo('📊 Reportes Institucionales')
        from gui.reportes_window import ReportesFrame
        ReportesFrame(self._contenedor).pack(fill='both', expand=True)

    def _abrir_estadisticas(self):
        self._limpiar_contenedor()
        self._set_titulo('📈 Estadísticas')
        self._mostrar_inicio()

    def _abrir_configuracion(self):
        self._limpiar_contenedor()
        self._set_titulo('⚙️ Configuración del Sistema')
        from gui.configuracion_window import ConfiguracionFrame
        ConfiguracionFrame(self._contenedor).pack(fill='both', expand=True)

    def _abrir_auditoria(self):
        self._limpiar_contenedor()
        self._set_titulo('🔍 Auditoría del Sistema')
        from gui.componentes import TablaPersonalizada
        tabla = TablaPersonalizada(self._contenedor, [('fecha', 160), ('nivel', 80), ('accion', 280), ('usuario_id', 120), ('modulo', 100)])
        tabla.pack(fill='both', expand=True)
        try:
            from core.auditoria import obtener_auditoria
            logs = obtener_auditoria(limite=200)
            filas = [(l.get('fecha', '')[:19], l.get('nivel', ''), l.get('accion', ''), l.get('usuario_id', ''), l.get('modulo', '')) for l in logs]
            tabla.cargar_datos(filas)
        except Exception as e:
            mostrar_toast(self, f'Error cargando auditoría: {e}', 'error')

    def _abrir_backups(self):
        self._limpiar_contenedor()
        self._set_titulo('💾 Gestión de Backups')
        from gui.configuracion_window import BackupsFrame
        BackupsFrame(self._contenedor).pack(fill='both', expand=True)

    def _abrir_roles(self):
        self._limpiar_contenedor()
        self._set_titulo('🎭 Gestión de Roles ULEAM')
        from gui.roles_window import RolesFrame
        RolesFrame(self._contenedor).pack(fill='both', expand=True)

    def _abrir_notificaciones(self):
        usuario = obtener_usuario_actual()
        if not usuario:
            return
        uid = usuario.get('id', '')
        notifs = obtener_notificaciones(uid)
        ventana = tk.Toplevel(self)
        ventana.title('🔔 Notificaciones')
        ventana.geometry('420x480')
        centrar_sobre_padre(ventana, self)
        ventana.configure(bg=c('bg_card'))
        ventana.transient(self)
        ventana.grab_set()
        tk.Label(ventana, text='🔔 Notificaciones', font=fuente('subtitulo'), bg=c('bg_card'), fg=c('fg_principal')).pack(padx=16, pady=(16, 4), anchor='w')
        BotonIcono(ventana, 'Marcar todas leídas', '✅', estilo='secundario', comando=lambda: [marcar_todas_leidas(uid), ventana.destroy()]).pack(padx=16, anchor='w')
        ttk.Separator(ventana).pack(fill='x', padx=16, pady=8)
        frame_scroll = tk.Frame(ventana, bg=c('bg_card'))
        frame_scroll.pack(fill='both', expand=True, padx=16)
        canvas = tk.Canvas(frame_scroll, bg=c('bg_card'), highlightthickness=0)
        scrollbar = ttk.Scrollbar(frame_scroll, orient='vertical', command=canvas.yview)
        frame_inner = tk.Frame(canvas, bg=c('bg_card'))
        canvas.create_window((0, 0), window=frame_inner, anchor='nw')
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        if not notifs:
            tk.Label(frame_inner, text='No hay notificaciones', font=fuente('normal'), bg=c('bg_card'), fg=c('fg_secundario')).pack(pady=20)
        else:
            colores_tipo = {'success': c('success'), 'warning': c('warning'), 'error': c('danger'), 'info': c('info')}
            for n in notifs:
                color = colores_tipo.get(n.get('tipo', 'info'), c('info'))
                card = tk.Frame(frame_inner, bg=c('bg_card'), highlightthickness=1, highlightbackground=color, padx=10, pady=8)
                card.pack(fill='x', pady=4)
                tk.Label(card, text=n.get('titulo', ''), font=fuente('encabezado'), bg=c('bg_card'), fg=color).pack(anchor='w')
                tk.Label(card, text=n.get('mensaje', ''), font=fuente('pequeña'), bg=c('bg_card'), fg=c('fg_principal'), wraplength=360).pack(anchor='w')
                tk.Label(card, text=n.get('fecha', '')[:16], font=('Segoe UI', 8), bg=c('bg_card'), fg=c('fg_secundario')).pack(anchor='e')
        frame_inner.update_idletasks()
        canvas.configure(scrollregion=canvas.bbox('all'))

    def _verificar_notificaciones(self):
        try:
            if not self.winfo_exists():
                return
        except Exception:
            return
        try:
            verificar_y_notificar_vencimientos()
            usuario = obtener_usuario_actual()
            if usuario:
                no_leidas = contar_no_leidas(usuario.get('id', ''))
                if no_leidas > 0:
                    self._btn_notif.config(text=f'{fa_text("bell")}  Notificaciones ({no_leidas})', fg=c('warning'))
                else:
                    self._btn_notif.config(text=f'{fa_text("bell")}  Notificaciones', fg=c('fg_sidebar'))
        except Exception:
            pass
        self.after(60000, self._verificar_notificaciones)

    def _cambiar_tema(self):
        from gui.estilos import cambiar_tema
        nuevo_tema = cambiar_tema()
        mostrar_toast(self, f'Tema cambiado a: {nuevo_tema}', 'info')
        self.after(500, self._recargar_ui)

    def _recargar_ui(self):
        for widget in self.winfo_children():
            widget.destroy()
        self._botones_menu = {}
        self._construir_ui()

    def _logout(self):
        from gui.componentes import confirmar
        if confirmar('Cerrar Sesión', '¿Deseas cerrar la sesión actual?'):
            cerrar_sesion_actual()
            self.withdraw()
            self._on_logout()
