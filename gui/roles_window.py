import tkinter as tk
from tkinter import ttk, colorchooser
from gui.estilos import c, fuente
from gui.componentes import BotonIcono, confirmar, mostrar_toast, mostrar_error, centrar_sobre_padre
from gui.animaciones import AnimacionCarga
from core.autenticacion import obtener_usuario_actual
from core.roles import obtener_todos_los_roles, obtener_rol_por_id, actualizar_rol, crear_rol, eliminar_rol, obtener_permisos_disponibles, ROLES_SISTEMA
from core.usuarios import obtener_usuarios_por_rol
META_ROLES = {'admin': {'icono': '👑', 'color': '#c0392b'}, 'director': {'icono': '🏛️', 'color': '#1a5276'}, 'bibliotecario': {'icono': '📚', 'color': '#1e8bc3'}, 'tecnico_biblioteca': {'icono': '🔧', 'color': '#2980b9'}, 'oficinista': {'icono': '🗂️', 'color': '#7f8c8d'}, 'docente': {'icono': '🎓', 'color': '#8e44ad'}, 'estudiante': {'icono': '🎒', 'color': '#27ae60'}, 'investigador': {'icono': '🔬', 'color': '#d35400'}, 'auxiliar_servicios': {'icono': '🤝', 'color': '#95a5a6'}}
CATEGORIAS_ORDEN = ['Sistema', 'Catálogo', 'Usuarios', 'Circulación', 'Multas', 'Reportes']

class RolesFrame(tk.Frame):

    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=c('bg_principal'), **kwargs)
        self._rol_seleccionado = None
        self._construir_ui()
        self._cargar_roles()

    def _construir_ui(self):
        self._paned = tk.PanedWindow(self, orient='horizontal', bg=c('bg_principal'), sashwidth=6, sashrelief='flat')
        self._paned.pack(fill='both', expand=True)
        self._panel_lista = tk.Frame(self._paned, bg=c('bg_card'), highlightthickness=1, highlightbackground=c('borde'))
        self._paned.add(self._panel_lista, minsize=260, width=300)
        hdr = tk.Frame(self._panel_lista, bg='#1a3a5c', padx=12, pady=10)
        hdr.pack(fill='x')
        tk.Label(hdr, text='🎭  Roles del Sistema', font=fuente('subtitulo'), bg='#1a3a5c', fg='#ffffff').pack(anchor='w')
        tk.Label(hdr, text='DISSEB — ULEAM', font=fuente('pequeña'), bg='#1a3a5c', fg='#aed6f1').pack(anchor='w')
        tb = tk.Frame(self._panel_lista, bg=c('bg_card'), padx=8, pady=6)
        tb.pack(fill='x')
        usuario_actual = obtener_usuario_actual()
        es_admin = usuario_actual and usuario_actual.get('rol') == 'admin'
        if es_admin:
            BotonIcono(tb, 'Nuevo Rol', '➕', estilo='primario', comando=self._nuevo_rol).pack(side='left', padx=2)
        BotonIcono(tb, 'Actualizar', '🔄', estilo='secundario', comando=self._cargar_roles).pack(side='right', padx=2)
        frame_list = tk.Frame(self._panel_lista, bg=c('bg_card'))
        frame_list.pack(fill='both', expand=True, padx=6, pady=6)
        self._canvas_roles = tk.Canvas(frame_list, bg=c('bg_card'), highlightthickness=0)
        scroll_y = ttk.Scrollbar(frame_list, orient='vertical', command=self._canvas_roles.yview)
        self._frame_roles_inner = tk.Frame(self._canvas_roles, bg=c('bg_card'))
        self._canvas_roles.create_window((0, 0), window=self._frame_roles_inner, anchor='nw')
        self._canvas_roles.configure(yscrollcommand=scroll_y.set)
        self._canvas_roles.pack(side='left', fill='both', expand=True)
        scroll_y.pack(side='right', fill='y')
        self._frame_roles_inner.bind('<Configure>', lambda e: self._canvas_roles.configure(scrollregion=self._canvas_roles.bbox('all')))
        self._panel_detalle = tk.Frame(self._paned, bg=c('bg_principal'))
        self._paned.add(self._panel_detalle, minsize=500)
        self._mostrar_placeholder()

    def _mostrar_placeholder(self):
        for w in self._panel_detalle.winfo_children():
            w.destroy()
        frame = tk.Frame(self._panel_detalle, bg=c('bg_principal'))
        frame.pack(expand=True)
        tk.Label(frame, text='🎭', font=('Segoe UI', 52), bg=c('bg_principal'), fg=c('fg_secundario')).pack(pady=(60, 8))
        tk.Label(frame, text='Selecciona un rol para ver sus detalles y permisos', font=fuente('normal'), bg=c('bg_principal'), fg=c('fg_secundario')).pack()

    def _cargar_roles(self):
        for w in self._frame_roles_inner.winfo_children():
            w.destroy()
        roles = obtener_todos_los_roles()
        orden = list(META_ROLES.keys())
        roles_sistema = [r for r in roles if r.get('id') in orden]
        roles_sistema.sort(key=lambda r: orden.index(r.get('id')) if r.get('id') in orden else 99)
        roles_custom = [r for r in roles if r.get('id') not in orden]
        if roles_sistema:
            self._separador_lista('Roles Institucionales ULEAM')
        for rol in roles_sistema:
            self._crear_item_rol(rol)
        if roles_custom:
            self._separador_lista('Roles Personalizados')
        for rol in roles_custom:
            self._crear_item_rol(rol)
        self._frame_roles_inner.update_idletasks()
        self._canvas_roles.configure(scrollregion=self._canvas_roles.bbox('all'))

    def _separador_lista(self, texto: str):
        tk.Label(self._frame_roles_inner, text=texto.upper(), font=('Segoe UI', 8, 'bold'), bg=c('bg_card'), fg=c('fg_secundario'), anchor='w', padx=8, pady=4).pack(fill='x')

    def _crear_item_rol(self, rol: dict):
        rol_id = rol.get('id', '')
        meta = META_ROLES.get(rol_id, {'icono': '👤', 'color': rol.get('color', '#3498db')})
        icono = meta['icono']
        color = meta['color']
        frame = tk.Frame(self._frame_roles_inner, bg=c('bg_card'), cursor='hand2')
        frame.pack(fill='x', padx=4, pady=2)
        barra = tk.Frame(frame, bg=color, width=5)
        barra.pack(side='left', fill='y')
        contenido = tk.Frame(frame, bg=c('bg_card'), padx=10, pady=8)
        contenido.pack(side='left', fill='both', expand=True)
        fila1 = tk.Frame(contenido, bg=c('bg_card'))
        fila1.pack(fill='x')
        tk.Label(fila1, text=icono, font=('Segoe UI', 16), bg=c('bg_card'), fg=color).pack(side='left', padx=(0, 6))
        tk.Label(fila1, text=rol.get('nombre', ''), font=fuente('encabezado'), bg=c('bg_card'), fg=c('fg_principal')).pack(side='left')
        try:
            n_usuarios = len(obtener_usuarios_por_rol(rol_id))
        except Exception:
            n_usuarios = 0
        tk.Label(fila1, text=f'{n_usuarios} usuario(s)', font=fuente('pequeña'), bg=c('bg_card'), fg=c('fg_secundario')).pack(side='right')
        n_permisos = len(rol.get('permisos', []))
        permiso_txt = 'Acceso Total' if 'todos' in rol.get('permisos', []) else f'{n_permisos} permiso(s)'
        tk.Label(contenido, text=permiso_txt, font=fuente('pequeña'), bg=c('bg_card'), fg=color).pack(anchor='w')

        def _enter(e, f=frame, c_inner=contenido, b=barra):
            f.config(bg=c('bg_principal'))
            c_inner.config(bg=c('bg_principal'))
            for ch in c_inner.winfo_children():
                try:
                    ch.config(bg=c('bg_principal'))
                    for gch in ch.winfo_children():
                        try:
                            gch.config(bg=c('bg_principal'))
                        except:
                            pass
                except:
                    pass

        def _leave(e, f=frame, c_inner=contenido):
            f.config(bg=c('bg_card'))
            c_inner.config(bg=c('bg_card'))
            for ch in c_inner.winfo_children():
                try:
                    ch.config(bg=c('bg_card'))
                    for gch in ch.winfo_children():
                        try:
                            gch.config(bg=c('bg_card'))
                        except:
                            pass
                except:
                    pass
        cmd = lambda e, r=rol: self._mostrar_detalle(r)
        for widget in [frame, contenido, fila1] + list(frame.winfo_children()) + list(contenido.winfo_children()):
            try:
                widget.bind('<Button-1>', cmd)
                widget.bind('<Enter>', _enter)
                widget.bind('<Leave>', _leave)
            except Exception:
                pass

    def _mostrar_detalle(self, rol: dict):
        self._rol_seleccionado = rol
        for w in self._panel_detalle.winfo_children():
            w.destroy()
        rol_id = rol.get('id', '')
        meta = META_ROLES.get(rol_id, {'icono': '👤', 'color': rol.get('color', '#3498db')})
        icono = meta['icono']
        color = meta['color']
        es_sistema = rol_id in ROLES_SISTEMA
        permisos_rol = set(rol.get('permisos', []))
        usuario_actual = obtener_usuario_actual()
        es_admin = usuario_actual and usuario_actual.get('rol') == 'admin'
        hdr = tk.Frame(self._panel_detalle, bg=color, padx=20, pady=14)
        hdr.pack(fill='x')
        fila_hdr = tk.Frame(hdr, bg=color)
        fila_hdr.pack(fill='x')
        tk.Label(fila_hdr, text=icono, font=('Segoe UI', 34), bg=color, fg='#ffffff').pack(side='left', padx=(0, 12))
        info_hdr = tk.Frame(fila_hdr, bg=color)
        info_hdr.pack(side='left', fill='both', expand=True)
        tk.Label(info_hdr, text=rol.get('nombre', ''), font=fuente('titulo'), bg=color, fg='#ffffff').pack(anchor='w')
        tk.Label(info_hdr, text=f'ID: {rol_id}  {('🔒 Rol institucional' if es_sistema else '⚙️ Rol personalizado')}', font=fuente('pequeña'), bg=color, fg='#ffffff').pack(anchor='w')
        if es_admin:
            frame_acc = tk.Frame(fila_hdr, bg=color)
            frame_acc.pack(side='right')
            if not es_sistema or rol_id != 'admin':
                BotonIcono(frame_acc, 'Editar Permisos', '✏️', estilo='secundario', comando=lambda: self._editar_permisos(rol)).pack(pady=2)
            if not es_sistema:
                BotonIcono(frame_acc, 'Eliminar Rol', '🗑️', estilo='peligro', comando=lambda: self._eliminar_rol(rol_id)).pack(pady=2)
        desc_frame = tk.Frame(self._panel_detalle, bg=c('bg_card'), padx=16, pady=10)
        desc_frame.pack(fill='x', padx=12, pady=(10, 4))
        tk.Label(desc_frame, text='📋 Descripción del rol:', font=fuente('encabezado'), bg=c('bg_card'), fg=c('fg_secundario')).pack(anchor='w')
        tk.Label(desc_frame, text=rol.get('descripcion', 'Sin descripción.'), font=fuente('normal'), bg=c('bg_card'), fg=c('fg_principal'), wraplength=640, justify='left').pack(anchor='w', pady=(4, 0))
        stats_frame = tk.Frame(self._panel_detalle, bg=c('bg_principal'), padx=12)
        stats_frame.pack(fill='x', pady=4)
        try:
            usuarios_rol = obtener_usuarios_por_rol(rol_id)
            n_usuarios = len(usuarios_rol)
        except Exception:
            n_usuarios = 0
            usuarios_rol = []
        n_permisos = len(permisos_rol)
        acceso_total = 'todos' in permisos_rol
        for i, (lbl, val, col_stat) in enumerate([('Usuarios asignados', str(n_usuarios), color), ('Permisos activos', 'TOTAL' if acceso_total else str(n_permisos), color), ('Tipo de rol', 'Institucional' if es_sistema else 'Personalizado', color)]):
            card = tk.Frame(stats_frame, bg=c('bg_card'), highlightthickness=1, highlightbackground=col_stat, padx=14, pady=8)
            card.grid(row=0, column=i, padx=6, pady=4, sticky='ew')
            stats_frame.columnconfigure(i, weight=1)
            tk.Label(card, text=val, font=fuente('titulo'), bg=c('bg_card'), fg=col_stat).pack()
            tk.Label(card, text=lbl, font=fuente('pequeña'), bg=c('bg_card'), fg=c('fg_secundario')).pack()
        tk.Label(self._panel_detalle, text='🔐 Permisos del rol por categoría:', font=fuente('encabezado'), bg=c('bg_principal'), fg=c('fg_principal')).pack(anchor='w', padx=16, pady=(10, 4))
        frame_scroll_cont = tk.Frame(self._panel_detalle, bg=c('bg_principal'))
        frame_scroll_cont.pack(fill='both', expand=True, padx=12, pady=(0, 8))
        canvas = tk.Canvas(frame_scroll_cont, bg=c('bg_principal'), highlightthickness=0)
        scroll_y = ttk.Scrollbar(frame_scroll_cont, orient='vertical', command=canvas.yview)
        frame_inner = tk.Frame(canvas, bg=c('bg_principal'))
        canvas.create_window((0, 0), window=frame_inner, anchor='nw')
        canvas.configure(yscrollcommand=scroll_y.set)
        canvas.pack(side='left', fill='both', expand=True)
        scroll_y.pack(side='right', fill='y')
        todos_permisos = obtener_permisos_disponibles()
        permisos_por_cat = {}
        for p in todos_permisos:
            cat = p.get('categoria', 'Otros')
            permisos_por_cat.setdefault(cat, []).append(p)
        if acceso_total:
            frame_total = tk.Frame(frame_inner, bg='#fef9e7', padx=14, pady=10, highlightthickness=1, highlightbackground='#f39c12')
            frame_total.pack(fill='x', pady=4)
            tk.Label(frame_total, text='⚡ ACCESO TOTAL AL SISTEMA', font=fuente('subtitulo'), bg='#fef9e7', fg='#e67e22').pack(anchor='w')
            tk.Label(frame_total, text='Este rol tiene permisos ilimitados sobre todas las funciones del sistema.', font=fuente('normal'), bg='#fef9e7', fg='#7d6608').pack(anchor='w')
        else:
            for cat in CATEGORIAS_ORDEN:
                permisos_cat = permisos_por_cat.get(cat, [])
                if not permisos_cat:
                    continue
                cat_frame = tk.Frame(frame_inner, bg=c('bg_card'), highlightthickness=1, highlightbackground=c('borde'), padx=12, pady=8)
                cat_frame.pack(fill='x', pady=4)
                titulo_cat = tk.Frame(cat_frame, bg=c('bg_card'))
                titulo_cat.pack(fill='x', pady=(0, 6))
                activos_cat = sum((1 for p in permisos_cat if p['id'] in permisos_rol))
                tk.Label(titulo_cat, text=cat, font=fuente('encabezado'), bg=c('bg_card'), fg=color).pack(side='left')
                tk.Label(titulo_cat, text=f'  {activos_cat}/{len(permisos_cat)} activos', font=fuente('pequeña'), bg=c('bg_card'), fg=c('fg_secundario')).pack(side='left')
                grid_frame = tk.Frame(cat_frame, bg=c('bg_card'))
                grid_frame.pack(fill='x')
                col = 0
                for p in permisos_cat:
                    activo = p['id'] in permisos_rol
                    bg_p = '#eafaf1' if activo else '#fdfefe'
                    fg_p = '#1e8449' if activo else '#aab7b8'
                    borde_p = '#27ae60' if activo else '#d5dbdb'
                    icono_p = '✅' if activo else '⬜'
                    p_frame = tk.Frame(grid_frame, bg=bg_p, highlightthickness=1, highlightbackground=borde_p, padx=8, pady=4)
                    p_frame.grid(row=col // 2, column=col % 2, padx=4, pady=3, sticky='ew')
                    grid_frame.columnconfigure(col % 2, weight=1)
                    tk.Label(p_frame, text=f'{icono_p} {p['nombre']}', font=fuente('pequeña'), bg=bg_p, fg=fg_p).pack(anchor='w')
                    col += 1
        frame_inner.update_idletasks()
        canvas.configure(scrollregion=canvas.bbox('all'))
        if usuarios_rol:
            tk.Label(self._panel_detalle, text=f"👥 Usuarios con rol '{rol.get('nombre', '')}' ({n_usuarios}):", font=fuente('encabezado'), bg=c('bg_principal'), fg=c('fg_principal')).pack(anchor='w', padx=16, pady=(8, 2))
            frame_usr = tk.Frame(self._panel_detalle, bg=c('bg_card'), padx=12, pady=8, highlightthickness=1, highlightbackground=c('borde'))
            frame_usr.pack(fill='x', padx=12, pady=(0, 12))
            for u in usuarios_rol[:8]:
                tk.Label(frame_usr, text=f'  {icono} {u.get('nombre', '')} {u.get('apellido', '')}  ·  {u.get('email', '')}', font=fuente('pequeña'), bg=c('bg_card'), fg=c('fg_principal')).pack(anchor='w')
            if n_usuarios > 8:
                tk.Label(frame_usr, text=f'  … y {n_usuarios - 8} usuario(s) más', font=fuente('pequeña'), bg=c('bg_card'), fg=c('fg_secundario')).pack(anchor='w')

    def _editar_permisos(self, rol: dict):
        rol_id = rol.get('id', '')
        usuario_actual = obtener_usuario_actual()
        if not usuario_actual or usuario_actual.get('rol') != 'admin':
            mostrar_error('Acceso denegado', 'Solo el administrador puede editar roles.')
            return
        meta = META_ROLES.get(rol_id, {'icono': '👤', 'color': '#3498db'})
        color = meta['color']
        permisos_actuales = set(rol.get('permisos', []))
        ventana = tk.Toplevel(self)
        ventana.title(f'Editar Permisos — {rol.get('nombre', '')}')
        ventana.geometry('640x680')
        centrar_sobre_padre(ventana, self)
        ventana.configure(bg=c('bg_principal'))
        ventana.transient(self)
        ventana.grab_set()
        hdr = tk.Frame(ventana, bg=color, padx=16, pady=12)
        hdr.pack(fill='x')
        tk.Label(hdr, text=f'{meta['icono']}  Editar Permisos — {rol.get('nombre', '')}', font=fuente('subtitulo'), bg=color, fg='#ffffff').pack(anchor='w')
        tk.Label(hdr, text='Los cambios aplican de inmediato a todos los usuarios con este rol.', font=fuente('pequeña'), bg=color, fg='#d6eaf8').pack(anchor='w')
        var_total = tk.BooleanVar(value='todos' in permisos_actuales)
        frame_total = tk.Frame(ventana, bg=c('bg_card'), padx=14, pady=8)
        frame_total.pack(fill='x', padx=10, pady=(8, 4))
        tk.Checkbutton(frame_total, text='⚡ ACCESO TOTAL AL SISTEMA (todos los permisos)', variable=var_total, font=fuente('encabezado'), bg=c('bg_card'), fg='#e67e22', activebackground=c('bg_card'), selectcolor=c('bg_card')).pack(anchor='w')
        scroll_cont = tk.Frame(ventana, bg=c('bg_principal'))
        scroll_cont.pack(fill='both', expand=True, padx=10, pady=4)
        canvas = tk.Canvas(scroll_cont, bg=c('bg_principal'), highlightthickness=0)
        sb = ttk.Scrollbar(scroll_cont, orient='vertical', command=canvas.yview)
        inner = tk.Frame(canvas, bg=c('bg_principal'))
        canvas.create_window((0, 0), window=inner, anchor='nw')
        canvas.configure(yscrollcommand=sb.set)
        canvas.pack(side='left', fill='both', expand=True)
        sb.pack(side='right', fill='y')
        todos_permisos = obtener_permisos_disponibles()
        permisos_por_cat = {}
        for p in todos_permisos:
            cat = p.get('categoria', 'Otros')
            permisos_por_cat.setdefault(cat, []).append(p)
        vars_permisos = {}
        for cat in CATEGORIAS_ORDEN:
            perms = permisos_por_cat.get(cat, [])
            if not perms:
                continue
            cat_f = tk.Frame(inner, bg=c('bg_card'), highlightthickness=1, highlightbackground=c('borde'), padx=12, pady=8)
            cat_f.pack(fill='x', pady=4)
            titulo_f = tk.Frame(cat_f, bg=c('bg_card'))
            titulo_f.pack(fill='x')
            tk.Label(titulo_f, text=cat, font=fuente('encabezado'), bg=c('bg_card'), fg=color).pack(side='left')

            def _sel_todos(p_list=perms, vd=vars_permisos):
                all_on = all((vd[p['id']].get() for p in p_list if p['id'] in vd))
                for p in p_list:
                    if p['id'] in vd:
                        vd[p['id']].set(not all_on)
            tk.Button(titulo_f, text='Sel. todos', font=('Segoe UI', 8), bg=c('bg_card'), fg=color, bd=0, cursor='hand2', command=_sel_todos).pack(side='right')
            for p in perms:
                var = tk.BooleanVar(value=p['id'] in permisos_actuales)
                vars_permisos[p['id']] = var
                cb = tk.Checkbutton(cat_f, text=f'  {p['nombre']}', variable=var, font=fuente('pequeña'), bg=c('bg_card'), fg=c('fg_principal'), activebackground=c('bg_card'), selectcolor=c('bg_card'))
                cb.pack(anchor='w')
        inner.update_idletasks()
        canvas.configure(scrollregion=canvas.bbox('all'))
        frame_btns = tk.Frame(ventana, bg=c('bg_card'), pady=10)
        frame_btns.pack(fill='x')

        def _guardar():
            if var_total.get():
                nuevos_permisos = ['todos']
            else:
                nuevos_permisos = [pid for pid, var in vars_permisos.items() if var.get()]
            carga = AnimacionCarga(ventana, 'Guardando permisos...')
            ventana.update()
            uid = usuario_actual.get('id', 'sistema')
            ok, msg = actualizar_rol(rol_id, {'permisos': nuevos_permisos}, modificado_por=uid)
            carga.detener()
            if ok:
                ventana.destroy()
                mostrar_toast(self.winfo_toplevel(), f"✅ Permisos de '{rol.get('nombre', '')}' actualizados", 'success')
                self._cargar_roles()
                rol_actualizado = obtener_rol_por_id(rol_id)
                if rol_actualizado:
                    self._mostrar_detalle(rol_actualizado)
            else:
                mostrar_error('Error', msg)
        BotonIcono(frame_btns, '💾 Guardar Permisos', estilo='primario', comando=_guardar).pack(side='right', padx=12)
        BotonIcono(frame_btns, 'Cancelar', estilo='secundario', comando=ventana.destroy).pack(side='right', padx=4)

    def _nuevo_rol(self):
        usuario_actual = obtener_usuario_actual()
        if not usuario_actual or usuario_actual.get('rol') != 'admin':
            mostrar_error('Acceso denegado', 'Solo el administrador puede crear roles.')
            return
        ventana = tk.Toplevel(self)
        ventana.title('Crear Nuevo Rol Personalizado')
        ventana.geometry('480x420')
        centrar_sobre_padre(ventana, self)
        ventana.configure(bg=c('bg_card'))
        ventana.transient(self)
        ventana.grab_set()
        hdr = tk.Frame(ventana, bg='#1a5276', padx=16, pady=12)
        hdr.pack(fill='x')
        tk.Label(hdr, text='➕  Nuevo Rol Personalizado', font=fuente('subtitulo'), bg='#1a5276', fg='#ffffff').pack(anchor='w')
        frame = tk.Frame(ventana, bg=c('bg_card'), padx=24, pady=16)
        frame.pack(fill='both', expand=True)
        campos = [('nombre', 'Nombre del rol *'), ('descripcion', 'Descripción'), ('icono', 'Icono (emoji, ej: 🎯)')]
        vars_form = {}
        for campo, lbl in campos:
            tk.Label(frame, text=lbl, font=fuente('pequeña'), bg=c('bg_card'), fg=c('fg_secundario')).pack(anchor='w')
            var = tk.StringVar()
            vars_form[campo] = var
            tk.Entry(frame, textvariable=var, font=fuente('normal'), bg=c('entrada_bg'), fg=c('entrada_fg'), bd=1, relief='solid').pack(fill='x', pady=(3, 10))
        tk.Label(frame, text='Color del rol:', font=fuente('pequeña'), bg=c('bg_card'), fg=c('fg_secundario')).pack(anchor='w')
        var_color = tk.StringVar(value='#3498db')
        frame_color = tk.Frame(frame, bg=c('bg_card'))
        frame_color.pack(fill='x', pady=(3, 10))
        lbl_color_preview = tk.Label(frame_color, text='  ▮  ', bg=var_color.get(), fg='#ffffff', font=fuente('normal'))
        lbl_color_preview.pack(side='left')
        tk.Label(frame_color, textvariable=var_color, font=fuente('pequeña'), bg=c('bg_card'), fg=c('fg_principal')).pack(side='left', padx=8)

        def _pick_color():
            c_result = colorchooser.askcolor(color=var_color.get(), title='Elegir color del rol')
            if c_result and c_result[1]:
                var_color.set(c_result[1])
                lbl_color_preview.config(bg=c_result[1])
        tk.Button(frame_color, text='Elegir color', font=fuente('pequeña'), bg=c('bg_card'), fg=c('fg_secundario'), cursor='hand2', command=_pick_color).pack(side='left')

        def _crear():
            nombre = vars_form['nombre'].get().strip()
            if not nombre:
                mostrar_error('Error', 'El nombre del rol es obligatorio.')
                return
            datos = {'nombre': nombre, 'descripcion': vars_form['descripcion'].get().strip(), 'icono': vars_form['icono'].get().strip() or '👤', 'color': var_color.get(), 'permisos': ['ver_libros']}
            uid = usuario_actual.get('id', 'sistema')
            ok, msg = crear_rol(datos, creado_por=uid)
            if ok:
                ventana.destroy()
                mostrar_toast(self.winfo_toplevel(), f'✅ {msg}', 'success')
                self._cargar_roles()
            else:
                mostrar_error('Error', msg)
        frame_btns = tk.Frame(ventana, bg=c('bg_card'), pady=10, padx=24)
        frame_btns.pack(fill='x')
        BotonIcono(frame_btns, '✅ Crear Rol', estilo='primario', comando=_crear).pack(side='right', padx=4)
        BotonIcono(frame_btns, 'Cancelar', estilo='secundario', comando=ventana.destroy).pack(side='right')

    def _eliminar_rol(self, rol_id: str):
        usuario_actual = obtener_usuario_actual()
        if not usuario_actual or usuario_actual.get('rol') != 'admin':
            mostrar_error('Acceso denegado', 'Solo el administrador puede eliminar roles.')
            return
        if not confirmar('Eliminar Rol', f"¿Eliminar el rol '{rol_id}'?\n\nEsta acción no se puede deshacer."):
            return
        uid = usuario_actual.get('id', 'sistema')
        ok, msg = eliminar_rol(rol_id, eliminado_por=uid)
        if ok:
            mostrar_toast(self.winfo_toplevel(), f'✅ {msg}', 'success')
            self._cargar_roles()
            self._mostrar_placeholder()
        else:
            mostrar_error('Error', msg)
