import tkinter as tk
from tkinter import ttk
from gui.estilos import c, fuente
from gui.componentes import BotonIcono, confirmar, mostrar_toast, mostrar_error
from gui.animaciones import AnimacionCarga
from core.autenticacion import tiene_permiso
from services.config import cargar_configuracion, guardar_configuracion
from services.backup import crear_backup, restaurar_backup, listar_backups, eliminar_backup, limpiar_backups_antiguos

class ConfiguracionFrame(tk.Frame):

    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=c('bg_principal'), **kwargs)
        self._config = cargar_configuracion()
        self._vars = {}
        self._construir_ui()

    def _construir_ui(self):
        tk.Label(self, text='⚙️ Configuración del Sistema', font=fuente('titulo'), bg=c('bg_principal'), fg=c('fg_principal')).pack(anchor='w', pady=(0, 16))
        notebook = ttk.Notebook(self)
        notebook.pack(fill='both', expand=True)
        self._tab_biblioteca(notebook)
        self._tab_prestamos(notebook)
        self._tab_multas(notebook)
        self._tab_sistema(notebook)
        self._tab_seguridad(notebook)
        self._tab_correo(notebook)
        frame_btn = tk.Frame(self, bg=c('bg_principal'))
        frame_btn.pack(fill='x', pady=(12, 0))
        BotonIcono(frame_btn, 'Guardar Configuración', '💾', estilo='primario', comando=self._guardar).pack(side='right', padx=4)
        BotonIcono(frame_btn, 'Restaurar Defaults', '↩️', estilo='secundario', comando=self._restaurar_defaults).pack(side='right', padx=4)

    def _crear_tab(self, notebook, titulo):
        frame = tk.Frame(notebook, bg=c('bg_card'), padx=24, pady=20)
        notebook.add(frame, text=titulo)
        return frame

    def _campo(self, parent, seccion: str, clave: str, etiqueta: str, tipo: str='texto', opciones=None, fila: int=0):
        tk.Label(parent, text=f'{etiqueta}:', font=fuente('pequeña'), bg=c('bg_card'), fg=c('fg_secundario')).grid(row=fila, column=0, sticky='w', pady=6, padx=(0, 16))
        valor_actual = self._config.get(seccion, {}).get(clave, '')
        key = f'{seccion}.{clave}'
        if tipo == 'bool':
            var = tk.BooleanVar(value=bool(valor_actual))
            tk.Checkbutton(parent, variable=var, bg=c('bg_card'), activebackground=c('bg_card')).grid(row=fila, column=1, sticky='w')
        elif tipo == 'seleccion' and opciones:
            var = tk.StringVar(value=str(valor_actual))
            ttk.Combobox(parent, textvariable=var, values=opciones, state='readonly', width=24, font=fuente('normal')).grid(row=fila, column=1, sticky='ew')
        else:
            var = tk.StringVar(value=str(valor_actual))
            tk.Entry(parent, textvariable=var, font=fuente('normal'), bg=c('entrada_bg'), fg=c('entrada_fg'), bd=1, relief='solid', insertbackground=c('fg_principal'), width=28).grid(row=fila, column=1, sticky='ew', pady=4)
        self._vars[key] = (var, tipo)
        parent.columnconfigure(1, weight=1)

    def _tab_biblioteca(self, notebook):
        frame = self._crear_tab(notebook, '🏛️ Biblioteca')
        campos = [('nombre', 'Nombre de la biblioteca', 'texto'), ('direccion', 'Dirección', 'texto'), ('telefono', 'Teléfono', 'texto'), ('email', 'Email', 'texto')]
        for i, (clave, etiqueta, tipo) in enumerate(campos):
            self._campo(frame, 'biblioteca', clave, etiqueta, tipo, fila=i)

    def _tab_prestamos(self, notebook):
        frame = self._crear_tab(notebook, '📋 Préstamos')
        campos = [('dias_prestamo', 'Días de préstamo', 'texto'), ('max_renovaciones', 'Máximo de renovaciones', 'texto'), ('max_prestamos_por_usuario', 'Máx. préstamos por usuario', 'texto'), ('dias_renovacion', 'Días por renovación', 'texto')]
        for i, (clave, etiqueta, tipo) in enumerate(campos):
            self._campo(frame, 'prestamos', clave, etiqueta, tipo, fila=i)

    def _tab_multas(self, notebook):
        frame = self._crear_tab(notebook, '⚠️ Multas')
        campos = [('monto_por_dia', 'Monto por día de retraso', 'texto'), ('gracia_dias', 'Días de gracia', 'texto'), ('moneda', 'Moneda', 'seleccion')]
        opciones_moneda = ['USD', 'EUR', 'MXN', 'COP', 'PEN', 'ARS', 'CLP', 'BOB', 'PYG']
        for i, (clave, etiqueta, tipo) in enumerate(campos):
            opc = opciones_moneda if clave == 'moneda' else None
            self._campo(frame, 'multas', clave, etiqueta, tipo, opciones=opc, fila=i)

    def _tab_sistema(self, notebook):
        frame = self._crear_tab(notebook, '🖥️ Sistema')
        campos = [('tema', 'Tema visual', 'seleccion', ['light', 'dark']), ('idioma', 'Idioma', 'seleccion', ['es', 'en']), ('backup_automatico', 'Backup automático', 'bool', None), ('frecuencia_backup', 'Frecuencia de backup', 'seleccion', ['diario', 'semanal', 'mensual']), ('notificaciones_email', 'Notificaciones por email', 'bool', None), ('dias_aviso_vencimiento', 'Días aviso antes de vencer', 'texto', None)]
        for i, datos in enumerate(campos):
            clave, etiqueta, tipo = (datos[0], datos[1], datos[2])
            opc = datos[3] if len(datos) > 3 else None
            self._campo(frame, 'sistema', clave, etiqueta, tipo, opciones=opc, fila=i)

    def _tab_seguridad(self, notebook):
        frame = self._crear_tab(notebook, '🔒 Seguridad')
        campos = [('intentos_login', 'Intentos de login antes de bloqueo', 'texto'), ('tiempo_bloqueo', 'Tiempo de bloqueo (minutos)', 'texto'), ('session_timeout', 'Tiempo de sesión (minutos)', 'texto'), ('require_password_complex', 'Requerir contraseña compleja', 'bool')]
        for i, (clave, etiqueta, tipo) in enumerate(campos):
            self._campo(frame, 'seguridad', clave, etiqueta, tipo, fila=i)

    def _tab_correo(self, notebook):
        frame = self._crear_tab(notebook, '📧 Correo')
        tk.Label(frame, text='Configuración SMTP para notificaciones por email', font=fuente('pequeña'), bg=c('bg_card'), fg=c('fg_secundario')).grid(row=0, column=0, columnspan=2, sticky='w', pady=(0, 12))
        campos = [('smtp_servidor', 'Servidor SMTP'), ('smtp_puerto', 'Puerto SMTP'), ('smtp_usuario', 'Usuario SMTP'), ('smtp_password', 'Contraseña SMTP'), ('remitente', 'Email remitente')]
        for i, (clave, etiqueta) in enumerate(campos, 1):
            tipo = 'password' if 'password' in clave else 'texto'
            self._campo(frame, 'correo', clave, etiqueta, tipo, fila=i)
        tk.Label(frame, text='💡 Para Gmail usa: smtp.gmail.com / Puerto 587', font=('Segoe UI', 8), bg=c('bg_card'), fg=c('fg_secundario')).grid(row=len(campos) + 2, column=0, columnspan=2, sticky='w', pady=(8, 0))

    def _guardar(self):
        config = cargar_configuracion()
        for key, (var, tipo) in self._vars.items():
            seccion, clave = key.split('.', 1)
            config.setdefault(seccion, {})
            valor_raw = var.get()
            if tipo == 'bool':
                config[seccion][clave] = bool(valor_raw)
            elif tipo == 'texto':
                try:
                    if '.' in str(valor_raw):
                        config[seccion][clave] = float(valor_raw)
                    else:
                        config[seccion][clave] = int(valor_raw)
                except (ValueError, TypeError):
                    config[seccion][clave] = valor_raw
            else:
                config[seccion][clave] = valor_raw
        ok = guardar_configuracion(config)
        if ok:
            self._config = config
            mostrar_toast(self.winfo_toplevel(), 'Configuración guardada exitosamente.', 'success')
        else:
            mostrar_error('Error', 'No se pudo guardar la configuración.')

    def _restaurar_defaults(self):
        if not confirmar('Restaurar Defaults', '¿Restaurar toda la configuración a los valores predeterminados?'):
            return
        from services.config import CONFIG_DEFAULT, guardar_configuracion
        guardar_configuracion(CONFIG_DEFAULT.copy())
        mostrar_toast(self.winfo_toplevel(), 'Configuración restaurada.', 'info')
        for w in self.winfo_children():
            w.destroy()
        self._config = cargar_configuracion()
        self._vars = {}
        self._construir_ui()

class BackupsFrame(tk.Frame):

    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=c('bg_principal'), **kwargs)
        self._construir_ui()
        self._cargar_backups()

    def _construir_ui(self):
        tk.Label(self, text='💾 Gestión de Backups', font=fuente('titulo'), bg=c('bg_principal'), fg=c('fg_principal')).pack(anchor='w', pady=(0, 12))
        toolbar = tk.Frame(self, bg=c('bg_card'), padx=12, pady=8, highlightthickness=1, highlightbackground=c('borde'))
        toolbar.pack(fill='x', pady=(0, 8))
        BotonIcono(toolbar, 'Crear Backup', '💾', estilo='primario', comando=self._crear_backup).pack(side='left', padx=4)
        BotonIcono(toolbar, 'Restaurar Seleccionado', '↩️', estilo='secundario', comando=self._restaurar).pack(side='left', padx=4)
        BotonIcono(toolbar, 'Eliminar', '🗑️', estilo='peligro', comando=self._eliminar).pack(side='left', padx=4)
        BotonIcono(toolbar, 'Limpiar Antiguos', '🧹', estilo='secundario', comando=self._limpiar).pack(side='left', padx=4)
        BotonIcono(toolbar, 'Actualizar', '🔄', estilo='secundario', comando=self._cargar_backups).pack(side='right', padx=4)
        from gui.componentes import TablaPersonalizada
        self._tabla = TablaPersonalizada(self, [('nombre', 240), ('tamanio', 90), ('fecha', 160)])
        self._tabla.pack(fill='both', expand=True)
        self._lbl_info = tk.Label(self, text='', font=fuente('pequeña'), bg=c('bg_principal'), fg=c('fg_secundario'))
        self._lbl_info.pack(anchor='w', padx=4, pady=2)

    def _cargar_backups(self):
        backups = listar_backups()
        filas = [(b['nombre'], b['tamanio'], b['fecha_display']) for b in backups]
        self._tabla.cargar_datos(filas)
        self._lbl_info.config(text=f'Total: {len(backups)} backups')

    def _crear_backup(self):
        carga = AnimacionCarga(self, 'Creando backup...')
        self.update()
        ok, msg = crear_backup()
        carga.detener()
        if ok:
            mostrar_toast(self.winfo_toplevel(), msg, 'success')
            self._cargar_backups()
        else:
            mostrar_error('Error', msg)

    def _restaurar(self):
        sel = self._tabla.obtener_seleccion()
        if not sel:
            mostrar_toast(self.winfo_toplevel(), 'Selecciona un backup primero.', 'warning')
            return
        nombre = sel[0]
        if not confirmar('Restaurar Backup', f"¿Restaurar '{nombre}'?\n⚠️ Los datos actuales serán reemplazados.\nSe creará un backup previo automáticamente."):
            return
        from services.config import BACKUPS_DIR
        ruta = str(BACKUPS_DIR / nombre)
        carga = AnimacionCarga(self, 'Restaurando datos...')
        self.update()
        ok, msg = restaurar_backup(ruta)
        carga.detener()
        if ok:
            mostrar_toast(self.winfo_toplevel(), msg, 'success')
        else:
            mostrar_error('Error', msg)

    def _eliminar(self):
        sel = self._tabla.obtener_seleccion()
        if not sel:
            mostrar_toast(self.winfo_toplevel(), 'Selecciona un backup primero.', 'warning')
            return
        nombre = sel[0]
        if not confirmar('Eliminar Backup', f"¿Eliminar '{nombre}'?"):
            return
        ok, msg = eliminar_backup(nombre)
        if ok:
            mostrar_toast(self.winfo_toplevel(), msg, 'success')
            self._cargar_backups()
        else:
            mostrar_error('Error', msg)

    def _limpiar(self):
        if not confirmar('Limpiar Backups', '¿Eliminar backups antiguos? Se mantendrán los 10 más recientes.'):
            return
        ok, msg = limpiar_backups_antiguos(mantener=10)
        if ok:
            mostrar_toast(self.winfo_toplevel(), msg, 'info')
            self._cargar_backups()
        else:
            mostrar_error('Error', msg)
