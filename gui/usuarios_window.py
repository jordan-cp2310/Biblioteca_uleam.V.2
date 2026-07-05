import tkinter as tk
from tkinter import ttk
from gui.estilos import c, fuente
from gui.componentes import TablaPersonalizada, BotonIcono, DialogoFormulario, confirmar, mostrar_toast, mostrar_error, centrar_sobre_padre
from gui.animaciones import AnimacionCarga
from core.autenticacion import tiene_permiso, obtener_usuario_actual
from core.usuarios import obtener_todos_los_usuarios, buscar_usuarios, agregar_usuario, actualizar_usuario, desactivar_usuario, obtener_usuario_por_id
from core.roles import obtener_todos_los_roles
COLUMNAS = [('id', 90), ('nombre', 140), ('apellido', 120), ('username', 170), ('email', 210), ('rol', 130), ('préstamos', 80), ('multas', 75)]
ROLES_DISPONIBLES = ['estudiante', 'docente', 'investigador', 'director', 'bibliotecario', 'tecnico_biblioteca', 'oficinista', 'auxiliar_servicios', 'admin']
ICONOS_ROL = {'admin': '👑', 'director': '🏛️', 'bibliotecario': '📚', 'tecnico_biblioteca': '🔧', 'oficinista': '🗂️', 'docente': '🎓', 'estudiante': '🎒', 'investigador': '🔬', 'auxiliar_servicios': '🤝'}
LABELS_ROL = {'admin': '👑 Administrador del Sistema', 'director': '🏛️ Director DISSEB', 'bibliotecario': '📚 Bibliotecólogo / Documentalista', 'tecnico_biblioteca': '🔧 Técnico de Biblioteca', 'oficinista': '🗂️ Oficinista / Secretaria', 'docente': '🎓 Docente ULEAM', 'estudiante': '🎒 Estudiante ULEAM', 'investigador': '🔬 Investigador / Posgrado', 'auxiliar_servicios': '🤝 Auxiliar de Servicios'}
CAMPOS_USUARIO = [{'nombre': 'nombre', 'etiqueta': 'Nombre *'}, {'nombre': 'apellido', 'etiqueta': 'Apellido *'}, {'nombre': 'rol', 'etiqueta': 'Rol *', 'tipo': 'seleccion', 'opciones': ROLES_DISPONIBLES}, {'nombre': 'email', 'etiqueta': 'Email institucional ULEAM *\n(ej: e1313062653@uleam.edu.ec)'}, {'nombre': 'username', 'etiqueta': 'Usuario (dejar vacío = usa el email ULEAM)'}, {'nombre': 'password', 'etiqueta': 'Contraseña (dejar vacío = se genera automáticamente)', 'tipo': 'password'}, {'nombre': 'telefono', 'etiqueta': 'Teléfono'}, {'nombre': 'direccion', 'etiqueta': 'Dirección'}, {'nombre': 'notas', 'etiqueta': 'Notas', 'tipo': 'texto_largo'}]
CAMPOS_EDITAR = [{'nombre': 'nombre', 'etiqueta': 'Nombre *'}, {'nombre': 'apellido', 'etiqueta': 'Apellido *'}, {'nombre': 'telefono', 'etiqueta': 'Teléfono'}, {'nombre': 'direccion', 'etiqueta': 'Dirección'}, {'nombre': 'notas', 'etiqueta': 'Notas', 'tipo': 'texto_largo'}, {'nombre': 'rol', 'etiqueta': 'Rol * (solo admin puede cambiar)', 'tipo': 'seleccion', 'opciones': ROLES_DISPONIBLES}]

class UsuariosFrame(tk.Frame):

    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=c('bg_principal'), **kwargs)
        self._construir_ui()
        self._cargar_datos()

    def _construir_ui(self):
        usuario_actual = obtener_usuario_actual()
        es_admin = usuario_actual and usuario_actual.get('rol') == 'admin'
        if es_admin:
            banner_color = '#1a5276'
            banner_texto = '👑 Administrador — Puedes crear, editar y gestionar todos los usuarios del sistema.'
        else:
            banner_color = '#7f8c8d'
            banner_texto = '🔒 Solo el Administrador puede crear nuevos usuarios. Contacta al admin de la DISSEB-ULEAM.'
        banner = tk.Frame(self, bg=banner_color, padx=12, pady=6)
        banner.pack(fill='x', pady=(0, 4))
        tk.Label(banner, text=banner_texto, font=fuente('pequeña'), bg=banner_color, fg='#ffffff', wraplength=900, justify='left').pack(anchor='w')
        toolbar = tk.Frame(self, bg=c('bg_card'), padx=12, pady=8, highlightthickness=1, highlightbackground=c('borde'))
        toolbar.pack(fill='x', pady=(0, 8))
        tk.Label(toolbar, text='Filtrar por rol:', font=fuente('pequeña'), bg=c('bg_card'), fg=c('fg_secundario')).pack(side='left')
        self._var_rol = tk.StringVar(value='Todos')
        opciones_filtro = ['Todos'] + ROLES_DISPONIBLES
        ttk.Combobox(toolbar, textvariable=self._var_rol, state='readonly', values=opciones_filtro, width=22, font=fuente('normal')).pack(side='left', padx=(4, 16))
        self._var_rol.trace('w', lambda *a: self._filtrar())
        tk.Label(toolbar, text='Buscar:', font=fuente('pequeña'), bg=c('bg_card'), fg=c('fg_secundario')).pack(side='left')
        self._var_buscar = tk.StringVar()
        tk.Entry(toolbar, textvariable=self._var_buscar, font=fuente('normal'), bg=c('entrada_bg'), fg=c('entrada_fg'), bd=1, relief='solid', width=20).pack(side='left', padx=(4, 12))
        self._var_buscar.trace('w', lambda *a: self._buscar())
        self._var_inactivos = tk.BooleanVar(value=False)
        tk.Checkbutton(toolbar, text='Mostrar inactivos', variable=self._var_inactivos, command=self._cargar_datos, bg=c('bg_card'), fg=c('fg_principal'), font=fuente('pequeña'), activebackground=c('bg_card')).pack(side='left', padx=8)
        if es_admin and tiene_permiso('agregar_usuario'):
            BotonIcono(toolbar, 'Nuevo Usuario', '➕', estilo='primario', comando=self._nuevo_usuario).pack(side='right', padx=4)
        if tiene_permiso('editar_usuario'):
            BotonIcono(toolbar, 'Editar', '✏️', estilo='secundario', comando=self._editar_usuario).pack(side='right', padx=4)
        if es_admin and tiene_permiso('eliminar_usuario'):
            BotonIcono(toolbar, 'Desactivar', '🚫', estilo='peligro', comando=self._desactivar_usuario).pack(side='right', padx=4)
        if es_admin:
            BotonIcono(toolbar, 'Reset Contraseña', '🔑', estilo='secundario', comando=self._reset_password).pack(side='right', padx=4)
        BotonIcono(toolbar, 'Actualizar', '🔄', estilo='secundario', comando=self._cargar_datos).pack(side='right', padx=4)
        self._tabla = TablaPersonalizada(self, COLUMNAS, doble_click=self._ver_detalle)
        self._tabla.pack(fill='both', expand=True)
        self._lbl_estado = tk.Label(self, text='', font=fuente('pequeña'), bg=c('bg_principal'), fg=c('fg_secundario'))
        self._lbl_estado.pack(anchor='w', padx=4, pady=2)

    def _cargar_datos(self, usuarios=None):
        try:
            solo_activos = not self._var_inactivos.get()
            if usuarios is None:
                usuarios = obtener_todos_los_usuarios(solo_activos=solo_activos)
            filas = [(u.get('id', ''), u.get('nombre', ''), u.get('apellido', ''), u.get('username', ''), u.get('email', ''), f'{ICONOS_ROL.get(u.get('rol', ''), '👤')} {u.get('rol', '')}', str(u.get('prestamos_activos', 0)), f'${u.get('multas_pendientes', 0):.2f}') for u in usuarios]
            self._tabla.cargar_datos(filas)
            self._lbl_estado.config(text=f'Total: {len(usuarios)} usuarios  |  Estudiantes: {sum((1 for u in usuarios if u.get('rol') == 'estudiante'))}  |  Docentes: {sum((1 for u in usuarios if u.get('rol') == 'docente'))}  |  Personal: {sum((1 for u in usuarios if u.get('rol') not in ['estudiante', 'docente', 'admin']))}')
        except Exception as e:
            mostrar_error('Error', str(e))

    def _filtrar(self):
        try:
            solo_activos = not self._var_inactivos.get()
            usuarios = obtener_todos_los_usuarios(solo_activos=solo_activos)
            rol = self._var_rol.get()
            if rol != 'Todos':
                usuarios = [u for u in usuarios if u.get('rol') == rol]
            self._cargar_datos(usuarios)
        except Exception as e:
            mostrar_error('Error', str(e))

    def _buscar(self):
        termino = self._var_buscar.get().strip()
        if not termino:
            self._filtrar()
            return
        try:
            usuarios = buscar_usuarios(termino)
            rol = self._var_rol.get()
            if rol != 'Todos':
                usuarios = [u for u in usuarios if u.get('rol') == rol]
            self._cargar_datos(usuarios)
        except Exception as e:
            mostrar_error('Error', str(e))

    def _nuevo_usuario(self):
        usuario_actual = obtener_usuario_actual()
        if not usuario_actual or usuario_actual.get('rol') != 'admin':
            mostrar_error('Acceso denegado', '❌ Solo el Administrador del Sistema puede crear usuarios.\n\nSi necesita una cuenta, contacte al administrador de la DISSEB-ULEAM.')
            return
        ventana = tk.Toplevel(self)
        ventana.title('Nuevo Usuario — Sistema ULEAM')
        ventana.geometry('520x680')
        centrar_sobre_padre(ventana, self)
        ventana.configure(bg=c('bg_principal'))
        ventana.transient(self)
        ventana.grab_set()
        header = tk.Frame(ventana, bg='#1a5276', pady=14)
        header.pack(fill='x')
        tk.Label(header, text='👤 Crear Nuevo Usuario', font=fuente('subtitulo'), bg='#1a5276', fg='#ffffff').pack()
        tk.Label(header, text='Sistema de Biblioteca — DISSEB ULEAM', font=fuente('pequeña'), bg='#1a5276', fg='#aed6f1').pack()
        aviso = tk.Frame(ventana, bg='#eaf4fb', padx=12, pady=8)
        aviso.pack(fill='x', padx=12, pady=(10, 4))
        tk.Label(aviso, text='📧 Usuarios ULEAM: use el email institucional como identificador\nFormato: e1313062653@uleam.edu.ec  |  docente@uleam.edu.ec', font=fuente('pequeña'), bg='#eaf4fb', fg='#1a5276', justify='left', wraplength=460).pack(anchor='w')
        scroll_frame = tk.Frame(ventana, bg=c('bg_principal'))
        scroll_frame.pack(fill='both', expand=True, padx=12, pady=4)
        self._form_vars = {}
        campos_info = [('nombre', 'Nombre *', 'entry', None), ('apellido', 'Apellido *', 'entry', None), ('rol', 'Rol *', 'combo', ROLES_DISPONIBLES), ('email', 'Email ULEAM * (e.g. e1313062653@uleam.edu.ec)', 'entry', None), ('username', 'Usuario (vacío = usa el email)', 'entry', None), ('password', 'Contraseña (vacío = automática)', 'password', None), ('telefono', 'Teléfono', 'entry', None), ('notas', 'Notas', 'textarea', None)]
        for campo, label, tipo, opciones in campos_info:
            fila = tk.Frame(scroll_frame, bg=c('bg_principal'))
            fila.pack(fill='x', pady=3)
            tk.Label(fila, text=label, font=fuente('pequeña'), bg=c('bg_principal'), fg=c('fg_secundario'), anchor='w').pack(fill='x')
            if tipo == 'combo':
                var = tk.StringVar(value=opciones[0] if opciones else '')
                self._form_vars[campo] = var
                cb = ttk.Combobox(fila, textvariable=var, values=opciones, state='readonly', font=fuente('normal'))
                cb.pack(fill='x')
                if campo == 'rol':
                    cb.bind('<<ComboboxSelected>>', self._actualizar_hint_email)
            elif tipo == 'password':
                var = tk.StringVar()
                self._form_vars[campo] = var
                tk.Entry(fila, textvariable=var, show='*', font=fuente('normal'), bg=c('entrada_bg'), fg=c('entrada_fg'), bd=1, relief='solid').pack(fill='x')
            elif tipo == 'textarea':
                var = tk.StringVar()
                self._form_vars[campo] = var
                tk.Entry(fila, textvariable=var, font=fuente('normal'), bg=c('entrada_bg'), fg=c('entrada_fg'), bd=1, relief='solid').pack(fill='x')
            else:
                var = tk.StringVar()
                self._form_vars[campo] = var
                tk.Entry(fila, textvariable=var, font=fuente('normal'), bg=c('entrada_bg'), fg=c('entrada_fg'), bd=1, relief='solid').pack(fill='x')
        self._lbl_hint_email = tk.Label(scroll_frame, text='💡 Estudiantes/Docentes/Personal: usar email @uleam.edu.ec', font=fuente('pequeña'), bg=c('bg_principal'), fg='#2980b9', wraplength=460, justify='left')
        self._lbl_hint_email.pack(anchor='w', pady=(0, 8))
        frame_btns = tk.Frame(ventana, bg=c('bg_card'), pady=10)
        frame_btns.pack(fill='x')
        BotonIcono(frame_btns, '✅ Crear Usuario', estilo='primario', comando=lambda: self._guardar_nuevo_manual(ventana)).pack(side='right', padx=12)
        BotonIcono(frame_btns, 'Cancelar', estilo='secundario', comando=ventana.destroy).pack(side='right', padx=4)

    def _actualizar_hint_email(self, event=None):
        rol = self._form_vars.get('rol', tk.StringVar()).get()
        hints = {'estudiante': '💡 Estudiante: usar email ULEAM — e1313062653@uleam.edu.ec', 'docente': '💡 Docente: usar email ULEAM — jperez@uleam.edu.ec', 'investigador': '💡 Investigador: usar email ULEAM — investigador@uleam.edu.ec', 'director': '💡 Director: usar email ULEAM — director@uleam.edu.ec', 'bibliotecario': '💡 Bibliotecólogo: usar email ULEAM — bibliotecario@uleam.edu.ec', 'tecnico_biblioteca': '💡 Técnico: usar email ULEAM — tecnico@uleam.edu.ec', 'oficinista': '💡 Oficinista: usar email ULEAM — oficinista@uleam.edu.ec', 'auxiliar_servicios': '💡 Auxiliar: usar email ULEAM — auxiliar@uleam.edu.ec', 'admin': '💡 Admin: puede usar cualquier email'}
        hint = hints.get(rol, '💡 Usuarios ULEAM deben usar email @uleam.edu.ec')
        if hasattr(self, '_lbl_hint_email'):
            self._lbl_hint_email.config(text=hint)

    def _guardar_nuevo_manual(self, ventana):
        datos = {campo: var.get().strip() for campo, var in self._form_vars.items()}
        usuario = obtener_usuario_actual()
        uid = usuario.get('id', 'sistema') if usuario else 'sistema'
        carga = AnimacionCarga(ventana, 'Creando usuario...')
        ventana.update()
        ok, msg = agregar_usuario(datos, creado_por=uid)
        carga.detener()
        if ok:
            ventana.destroy()
            mostrar_toast(self.winfo_toplevel(), '✅ Usuario creado exitosamente', 'success')
            self._mostrar_resultado_creacion(msg)
            self._cargar_datos()
        else:
            mostrar_error('Error al crear usuario', msg)

    def _mostrar_resultado_creacion(self, msg: str):
        v = tk.Toplevel(self)
        v.title('Usuario creado')
        v.geometry('480x300')
        centrar_sobre_padre(v, self)
        v.configure(bg=c('bg_card'))
        v.transient(self)
        v.grab_set()
        tk.Label(v, text='✅ Usuario Creado Exitosamente', font=fuente('subtitulo'), bg=c('bg_card'), fg='#27ae60').pack(pady=(20, 10))
        frame = tk.Frame(v, bg='#f0f9ff', bd=1, relief='solid', padx=16, pady=14)
        frame.pack(fill='both', expand=True, padx=20, pady=8)
        tk.Label(frame, text=msg, font=fuente('normal'), bg='#f0f9ff', fg=c('fg_principal'), wraplength=420, justify='left').pack(anchor='w')
        tk.Label(v, text='⚠️ Guarde esta información y entréguela al usuario.', font=fuente('pequeña'), bg=c('bg_card'), fg='#e67e22').pack(pady=6)
        BotonIcono(v, 'Cerrar', estilo='primario', comando=v.destroy).pack(pady=(4, 16))

    def _editar_usuario(self):
        sel = self._tabla.obtener_seleccion()
        if not sel:
            mostrar_toast(self.winfo_toplevel(), 'Selecciona un usuario primero.', 'warning')
            return
        usuario_id = sel[0]
        usuario = obtener_usuario_por_id(usuario_id)
        if not usuario:
            return
        usuario_actual = obtener_usuario_actual()
        es_admin = usuario_actual and usuario_actual.get('rol') == 'admin'
        campos = CAMPOS_EDITAR if es_admin else [c for c in CAMPOS_EDITAR if c['nombre'] != 'rol']

        def _guardar(datos):
            u_actual = obtener_usuario_actual()
            uid = u_actual.get('id', 'sistema') if u_actual else 'sistema'
            ok, msg = actualizar_usuario(usuario_id, datos, modificado_por=uid)
            if ok:
                mostrar_toast(self.winfo_toplevel(), msg, 'success')
                self._cargar_datos()
            else:
                mostrar_error('Error al actualizar', msg)
        DialogoFormulario(self, 'Editar Usuario', campos, _guardar, datos_iniciales={'nombre': usuario.get('nombre', ''), 'apellido': usuario.get('apellido', ''), 'telefono': usuario.get('telefono', ''), 'direccion': usuario.get('direccion', ''), 'rol': usuario.get('rol', 'estudiante'), 'notas': usuario.get('notas', '')})

    def _desactivar_usuario(self):
        sel = self._tabla.obtener_seleccion()
        if not sel:
            mostrar_toast(self.winfo_toplevel(), 'Selecciona un usuario primero.', 'warning')
            return
        usuario_id, nombre, apellido = (sel[0], sel[1], sel[2])
        if not confirmar('Desactivar Usuario', f"¿Desactivar a '{nombre} {apellido}'?\n\nEl usuario no podrá acceder al sistema."):
            return
        usuario = obtener_usuario_actual()
        uid = usuario.get('id', 'sistema') if usuario else 'sistema'
        ok, msg = desactivar_usuario(usuario_id, eliminado_por=uid)
        if ok:
            mostrar_toast(self.winfo_toplevel(), msg, 'success')
            self._cargar_datos()
        else:
            mostrar_error('Error', msg)

    def _reset_password(self):
        usuario_actual = obtener_usuario_actual()
        if not usuario_actual or usuario_actual.get('rol') != 'admin':
            mostrar_error('Acceso denegado', 'Solo el administrador puede resetear contraseñas.')
            return
        sel = self._tabla.obtener_seleccion()
        if not sel:
            mostrar_toast(self.winfo_toplevel(), 'Selecciona un usuario primero.', 'warning')
            return
        usuario_id, nombre, apellido = (sel[0], sel[1], sel[2])
        v = tk.Toplevel(self)
        v.title(f'Reset Contraseña — {nombre} {apellido}')
        v.geometry('400x220')
        centrar_sobre_padre(v, self)
        v.configure(bg=c('bg_card'))
        v.transient(self)
        v.grab_set()
        tk.Label(v, text=f'🔑 Reset contraseña para:\n{nombre} {apellido}', font=fuente('subtitulo'), bg=c('bg_card'), fg=c('fg_principal')).pack(pady=(20, 10))
        frame = tk.Frame(v, bg=c('bg_card'), padx=24)
        frame.pack(fill='x')
        tk.Label(frame, text='Nueva contraseña:', font=fuente('pequeña'), bg=c('bg_card'), fg=c('fg_secundario')).pack(anchor='w')
        var_pass = tk.StringVar()
        tk.Entry(frame, textvariable=var_pass, show='*', font=fuente('normal'), bg=c('entrada_bg'), fg=c('entrada_fg'), bd=1, relief='solid').pack(fill='x', pady=(3, 12))

        def _ejecutar_reset():
            nueva = var_pass.get().strip()
            if not nueva:
                mostrar_error('Error', 'Ingresa la nueva contraseña.')
                return
            from core.autenticacion import resetear_password_admin
            ok, msg = resetear_password_admin(usuario_id, nueva, usuario_actual.get('id'))
            if ok:
                v.destroy()
                mostrar_toast(self.winfo_toplevel(), f'✅ {msg}', 'success')
            else:
                mostrar_error('Error', msg)
        frame_btns = tk.Frame(v, bg=c('bg_card'))
        frame_btns.pack(fill='x', padx=24)
        BotonIcono(frame_btns, 'Resetear', estilo='peligro', comando=_ejecutar_reset).pack(side='right', padx=4)
        BotonIcono(frame_btns, 'Cancelar', estilo='secundario', comando=v.destroy).pack(side='right')

    def _ver_detalle(self, event):
        sel = self._tabla.obtener_seleccion()
        if not sel:
            return
        usuario_id = sel[0]
        usuario = obtener_usuario_por_id(usuario_id)
        if not usuario:
            return
        rol = usuario.get('rol', 'estudiante')
        icono = ICONOS_ROL.get(rol, '👤')
        label_rol = LABELS_ROL.get(rol, rol)
        ventana = tk.Toplevel(self)
        ventana.title(f'Perfil: {usuario.get('username', '')}')
        ventana.geometry('480x540')
        centrar_sobre_padre(ventana, self)
        ventana.configure(bg=c('bg_card'))
        ventana.transient(self)
        ventana.grab_set()
        header = tk.Frame(ventana, bg=c('bg_header'), pady=20)
        header.pack(fill='x')
        tk.Label(header, text=icono, font=('Segoe UI', 38), bg=c('bg_header'), fg='#ffffff').pack()
        tk.Label(header, text=f'{usuario.get('nombre', '')} {usuario.get('apellido', '')}', font=fuente('subtitulo'), bg=c('bg_header'), fg='#ffffff').pack()
        tk.Label(header, text=label_rol, font=fuente('pequeña'), bg=c('bg_header'), fg='#aed6f1').pack()
        tk.Label(header, text=f'📧 {usuario.get('email', '')}', font=fuente('pequeña'), bg=c('bg_header'), fg='#ecf0f1').pack(pady=(2, 0))
        frame = tk.Frame(ventana, bg=c('bg_card'))
        frame.pack(fill='both', expand=True, padx=24, pady=12)
        campos = [('Usuario', f'@{usuario.get('username', '')}'), ('ID', usuario.get('id', '')), ('Teléfono', usuario.get('telefono', '—')), ('Dirección', usuario.get('direccion', '—')), ('Registrado', usuario.get('fecha_registro', '')[:10]), ('Último acceso', usuario.get('ultimo_acceso', '—')[:19]), ('Préstamos activos', str(usuario.get('prestamos_activos', 0))), ('Total préstamos', str(usuario.get('total_prestamos', 0))), ('Multas pendientes', f'${usuario.get('multas_pendientes', 0):.2f}'), ('Estado', '✅ Activo' if usuario.get('activo') else '❌ Inactivo')]
        for etiqueta, valor in campos:
            fila = tk.Frame(frame, bg=c('bg_card'))
            fila.pack(fill='x', pady=2)
            tk.Label(fila, text=f'{etiqueta}:', font=fuente('encabezado'), bg=c('bg_card'), fg=c('fg_secundario'), width=18, anchor='w').pack(side='left')
            tk.Label(fila, text=valor, font=fuente('normal'), bg=c('bg_card'), fg=c('fg_principal'), wraplength=260, anchor='w').pack(side='left')
        if usuario.get('notas'):
            tk.Label(frame, text='Notas:', font=fuente('encabezado'), bg=c('bg_card'), fg=c('fg_secundario')).pack(anchor='w', pady=(8, 0))
            tk.Label(frame, text=usuario['notas'], font=fuente('pequeña'), bg=c('bg_card'), fg=c('fg_principal'), wraplength=400, justify='left').pack(anchor='w')
        BotonIcono(ventana, 'Cerrar', estilo='secundario', comando=ventana.destroy).pack(pady=(8, 16))
