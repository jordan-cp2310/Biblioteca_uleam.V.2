import tkinter as tk
from tkinter import ttk
from datetime import datetime
from gui.estilos import c, fuente
from gui.componentes import TablaPersonalizada, BotonIcono, confirmar, mostrar_toast, mostrar_error, centrar_sobre_padre
from gui.animaciones import AnimacionCarga
from core.autenticacion import tiene_permiso, obtener_usuario_actual
from core.prestamos import obtener_todos_los_prestamos, obtener_prestamos_usuario, crear_prestamo, devolver_prestamo, renovar_prestamo, obtener_prestamos_vencidos
from core.libros import obtener_todos_los_libros, buscar_libros
from core.usuarios import obtener_todos_los_usuarios
from services.archivos import buscar_por_campo
COLUMNAS = [
    ('id', 110),
    ('libro', 200),
    ('usuario', 130),
    ('prestamo', 100),
    ('vencimiento', 100),
    ('dias_restantes', 110),
    ('estado', 90),
    ('renovaciones', 100)
]
class PrestamosFrame(tk.Frame):

    def __init__(self, parent, solo_propios: bool=False, **kwargs):
        super().__init__(parent, bg=c('bg_principal'), **kwargs)
        self._solo_propios = solo_propios
        self._libros_cache = []
        self._usuarios_cache = []
        self._construir_ui()
        self._cargar_datos()

    def _construir_ui(self):
        toolbar = tk.Frame(self, bg=c('bg_card'), padx=12, pady=8, highlightthickness=1, highlightbackground=c('borde'))
        toolbar.pack(fill='x', pady=(0, 8))
        tk.Label(toolbar, text='Estado:', font=fuente('pequeña'), bg=c('bg_card'), fg=c('fg_secundario')).pack(side='left')
        self._var_estado = tk.StringVar(value='Todos')
        ttk.Combobox(toolbar, textvariable=self._var_estado, state='readonly', values=['Todos', 'activo', 'renovado', 'devuelto', 'vencido'], width=12, font=fuente('normal')).pack(side='left', padx=(4, 16))
        self._var_estado.trace('w', lambda *a: self._filtrar())
        if tiene_permiso('crear_prestamo') and (not self._solo_propios):
            BotonIcono(toolbar, 'Nuevo Préstamo', '➕', estilo='primario', comando=self._nuevo_prestamo).pack(side='right', padx=4)
        if tiene_permiso('devolver_prestamo') and (not self._solo_propios):
            BotonIcono(toolbar, 'Devolver', '↩️', estilo='exito', comando=self._devolver).pack(side='right', padx=4)
        if tiene_permiso('renovar_prestamo'):
            BotonIcono(toolbar, 'Renovar', '🔄', estilo='secundario', comando=self._renovar).pack(side='right', padx=4)
        BotonIcono(toolbar, 'Vencidos', '⚠️', estilo='peligro', comando=self._ver_vencidos).pack(side='right', padx=4)
        BotonIcono(toolbar, 'Actualizar', '🔃', estilo='secundario', comando=self._cargar_datos).pack(side='right', padx=4)
        self._tabla = TablaPersonalizada(self, COLUMNAS, doble_click=self._ver_detalle)
        self._tabla.pack(fill='both', expand=True)
        self._lbl_estado = tk.Label(self, text='', font=fuente('pequeña'), bg=c('bg_principal'), fg=c('fg_secundario'))
        self._lbl_estado.pack(anchor='w', padx=4, pady=2)

    def _cargar_datos(self, prestamos=None):
        try:
            self._libros_cache = obtener_todos_los_libros()
            if not self._solo_propios:
                self._usuarios_cache = obtener_todos_los_usuarios()
            if prestamos is None:
                if self._solo_propios:
                    usuario = obtener_usuario_actual()
                    uid = usuario.get('id', '') if usuario else ''
                    prestamos = obtener_prestamos_usuario(uid)
                else:
                    prestamos = obtener_todos_los_prestamos()
            filas = []
            for p in sorted(prestamos, key=lambda x: x.get('fecha_prestamo', ''), reverse=True):
                libro = buscar_por_campo(self._libros_cache, 'id', p.get('libro_id', ''))
                titulo = libro.get('titulo', 'N/D')[:35] if libro else 'N/D'
                estado = p.get('estado', '')
                if estado in ('activo', 'renovado'):
                    from models.prestamo import Prestamo
                    obj = Prestamo.from_dict(p)
                    if obj.esta_vencido():
                        estado = '⚠️ VENCIDO'
                if self._solo_propios:
                    usuario_str = 'Yo'
                else:
                    usuario = buscar_por_campo(self._usuarios_cache, 'id', p.get('usuario_id', ''))
                    usuario_str = usuario.get('username', 'N/D') if usuario else 'N/D'
                from datetime import datetime
                try:
                     vencimiento = datetime.fromisoformat(
                         p.get('fecha_vencimiento', '')
                     )

                     dias_restantes = (
                         vencimiento - datetime.now()
                     ).days

                except:
                     dias_restantes = 0

                filas.append((
                     p.get('id', ''),
                     titulo,
                     usuario_str,
                     p.get('fecha_prestamo', '')[:10],
                     p.get('fecha_vencimiento', '')[:10],
                     str(dias_restantes),
                     estado,
                     str(p.get('renovaciones', 0))
                ))
            self._tabla.cargar_datos(filas)
            self._lbl_estado.config(text=f'Total: {len(filas)} préstamos')
        except Exception as e:
            mostrar_error('Error', str(e))

    def _filtrar(self):
        estado = self._var_estado.get()
        try:
            if self._solo_propios:
                usuario = obtener_usuario_actual()
                uid = usuario.get('id', '') if usuario else ''
                prestamos = obtener_prestamos_usuario(uid)
            else:
                prestamos = obtener_todos_los_prestamos()
            if estado != 'Todos':
                prestamos = [p for p in prestamos if p.get('estado') == estado]
            self._cargar_datos(prestamos)
        except Exception as e:
            mostrar_error('Error', str(e))

    def _nuevo_prestamo(self):
        ventana = tk.Toplevel(self)
        ventana.title('Nuevo Préstamo')
        ventana.geometry('520x520')
        centrar_sobre_padre(ventana, self)
        ventana.configure(bg=c('bg_card'))
        ventana.transient(self)
        ventana.grab_set()
        tk.Label(ventana, text='📋 Nuevo Préstamo', font=fuente('subtitulo'), bg=c('bg_card'), fg=c('fg_principal')).pack(padx=20, pady=(16, 8))
        ttk.Separator(ventana).pack(fill='x', padx=20, pady=4)
        frame = tk.Frame(ventana, bg=c('bg_card'))
        frame.pack(fill='both', expand=True, padx=24, pady=8)
        tk.Label(frame, text='Libro *:', font=fuente('pequeña'), bg=c('bg_card'), fg=c('fg_secundario')).pack(anchor='w')
        self._var_busq_libro = tk.StringVar()
        entry_libro = tk.Entry(frame, textvariable=self._var_busq_libro, font=fuente('normal'), bg=c('entrada_bg'), fg=c('entrada_fg'), bd=1, relief='solid', insertbackground=c('fg_principal'))
        entry_libro.pack(fill='x', pady=(2, 2))
        lista_libros = tk.Listbox(frame, font=fuente('pequeña'), height=6, bg=c('entrada_bg'), fg=c('fg_principal'), selectbackground=c('acento'), bd=1, relief='solid')
        lista_libros.pack(fill='x', pady=(0, 10))
        libros_disp = [l for l in self._libros_cache if l.get('cantidad_disponible', 0) > 0]

        def _actualizar_lista_libros(*args):
            termino = self._var_busq_libro.get()
            lista_libros.delete(0, tk.END)
            filtrados = [l for l in libros_disp if termino.lower() in l.get('titulo', '').lower() or termino.lower() in l.get('autor', '').lower()] if termino else libros_disp
            for l in filtrados[:50]:
                lista_libros.insert(tk.END, f'{l.get('titulo', '')} — {l.get('autor', '')} [{l.get('id', '')}]')
        self._var_busq_libro.trace('w', _actualizar_lista_libros)
        _actualizar_lista_libros()
        tk.Label(frame, text='Usuario *:', font=fuente('pequeña'), bg=c('bg_card'), fg=c('fg_secundario')).pack(anchor='w')
        self._var_busq_usuario = tk.StringVar()
        entry_usuario = tk.Entry(frame, textvariable=self._var_busq_usuario, font=fuente('normal'), bg=c('entrada_bg'), fg=c('entrada_fg'), bd=1, relief='solid', insertbackground=c('fg_principal'))
        entry_usuario.pack(fill='x', pady=(2, 2))
        lista_usuarios = tk.Listbox(frame, font=fuente('pequeña'), height=5, bg=c('entrada_bg'), fg=c('fg_principal'), selectbackground=c('acento'), bd=1, relief='solid')
        lista_usuarios.pack(fill='x', pady=(0, 10))
        usuarios_todos = self._usuarios_cache

        def _actualizar_lista_usuarios(*args):
            termino = self._var_busq_usuario.get()
            lista_usuarios.delete(0, tk.END)
            filtrados = [u for u in usuarios_todos if termino.lower() in u.get('username', '').lower() or termino.lower() in f'{u.get('nombre', '')} {u.get('apellido', '')}'.lower()] if termino else usuarios_todos
            for u in filtrados[:50]:
                lista_usuarios.insert(tk.END, f'@{u.get('username', '')} — {u.get('nombre', '')} {u.get('apellido', '')} [{u.get('id', '')}]')
        self._var_busq_usuario.trace('w', _actualizar_lista_usuarios)
        _actualizar_lista_usuarios()
        tk.Label(frame, text='Notas (opcional):', font=fuente('pequeña'), bg=c('bg_card'), fg=c('fg_secundario')).pack(anchor='w')
        text_notas = tk.Text(frame, height=2, font=fuente('normal'), bg=c('entrada_bg'), fg=c('entrada_fg'), bd=1, relief='solid')
        text_notas.pack(fill='x', pady=(2, 8))

        def _crear():
            sel_libro = lista_libros.curselection()
            sel_usuario = lista_usuarios.curselection()
            if not sel_libro:
                mostrar_error('Error', 'Selecciona un libro de la lista.')
                return
            if not sel_usuario:
                mostrar_error('Error', 'Selecciona un usuario de la lista.')
                return
            texto_libro = lista_libros.get(sel_libro[0])
            libro_id = texto_libro.split('[')[-1].rstrip(']')
            texto_usuario = lista_usuarios.get(sel_usuario[0])
            usuario_id = texto_usuario.split('[')[-1].rstrip(']')
            u_actual = obtener_usuario_actual()
            bib_id = u_actual.get('id', '') if u_actual else ''
            carga = AnimacionCarga(ventana, 'Creando préstamo...')
            ventana.update()
            ok, msg = crear_prestamo(libro_id, usuario_id, bibliotecario_id=bib_id)
            carga.detener()
            if ok:
                mostrar_toast(self.winfo_toplevel(), msg, 'success')
                ventana.destroy()
                self._cargar_datos()
            else:
                mostrar_error('Error al crear préstamo', msg)
        frame_btn = tk.Frame(ventana, bg=c('bg_card'))
        frame_btn.pack(fill='x', padx=20, pady=(0, 16))
        BotonIcono(frame_btn, 'Cancelar', estilo='secundario', comando=ventana.destroy).pack(side='right', padx=(8, 0))
        BotonIcono(frame_btn, 'Crear Préstamo', '✅', estilo='primario', comando=_crear).pack(side='right')

    def _devolver(self):
        sel = self._tabla.obtener_seleccion()
        if not sel:
            mostrar_toast(self.winfo_toplevel(), 'Selecciona un préstamo primero.', 'warning')
            return
        prestamo_id = sel[0]
        estado = sel[6]
        if 'devuelto' in estado.lower():
            mostrar_error('Error', 'Este préstamo ya fue devuelto.')
            return
        if not confirmar('Devolver Libro', f'¿Registrar devolución del préstamo {prestamo_id}?'):
            return
        u_actual = obtener_usuario_actual()
        uid = u_actual.get('id', '') if u_actual else ''
        carga = AnimacionCarga(self, 'Procesando devolución...')
        self.update()
        ok, msg, multa = devolver_prestamo(prestamo_id, procesado_por=uid)
        carga.detener()
        if ok:
            tipo = 'warning' if multa else 'success'
            mostrar_toast(self.winfo_toplevel(), msg, tipo)
            self._cargar_datos()
        else:
            mostrar_error('Error', msg)

    def _renovar(self):
        sel = self._tabla.obtener_seleccion()
        if not sel:
            mostrar_toast(self.winfo_toplevel(), 'Selecciona un préstamo primero.', 'warning')
            return
        prestamo_id = sel[0]
        u_actual = obtener_usuario_actual()
        uid = u_actual.get('id', '') if u_actual else ''
        ok, msg = renovar_prestamo(prestamo_id, renovado_por=uid)
        if ok:
            mostrar_toast(self.winfo_toplevel(), msg, 'success')
            self._cargar_datos()
        else:
            mostrar_error('Error al renovar', msg)

    def _ver_vencidos(self):
        try:
            vencidos = obtener_prestamos_vencidos()
            self._cargar_datos(vencidos)
            self._lbl_estado.config(text=f'⚠️ Mostrando {len(vencidos)} préstamos vencidos')
        except Exception as e:
            mostrar_error('Error', str(e))

    def _ver_detalle(self, event):
        sel = self._tabla.obtener_seleccion()
        if not sel:
            return
        prestamo_id = sel[0]
        prestamos = obtener_todos_los_prestamos()
        prestamo = buscar_por_campo(prestamos, 'id', prestamo_id)
        if not prestamo:
            return
        ventana = tk.Toplevel(self)
        ventana.title(f'Detalle préstamo: {prestamo_id}')
        ventana.geometry('440x420')
        centrar_sobre_padre(ventana, self)
        ventana.configure(bg=c('bg_card'))
        ventana.transient(self)
        ventana.grab_set()
        tk.Label(ventana, text='📋 Detalle del Préstamo', font=fuente('subtitulo'), bg=c('bg_card'), fg=c('fg_principal')).pack(padx=20, pady=(16, 8))
        ttk.Separator(ventana).pack(fill='x', padx=20, pady=4)
        frame = tk.Frame(ventana, bg=c('bg_card'))
        frame.pack(fill='both', expand=True, padx=24, pady=8)
        libro = buscar_por_campo(self._libros_cache, 'id', prestamo.get('libro_id', ''))
        usuario = buscar_por_campo(self._usuarios_cache, 'id', prestamo.get('usuario_id', ''))
        from models.prestamo import Prestamo as PObj
        pobj = PObj.from_dict(prestamo)
        if pobj.esta_vencido():
            tiempo_estado = f"⚠️ Vencido hace {pobj.dias_retraso()} días"
        else:
            vencimiento = datetime.fromisoformat(
                prestamo.get('fecha_vencimiento','')
            )
            dias_restantes = (vencimiento - datetime.now()).days
            tiempo_estado = f"⏳ Faltan {dias_restantes} días"
        campos = [('ID', prestamo.get('id', '')), ('Libro', libro.get('titulo', 'N/D') if libro else 'N/D'), ('Usuario', usuario.get('username', 'N/D') if usuario else 'N/D'), ('Fecha préstamo', prestamo.get('fecha_prestamo', '')[:10]), ('Vencimiento', prestamo.get('fecha_vencimiento', '')[:10]),('Tiempo restante',tiempo_estado), ('Devolución', prestamo.get('fecha_devolucion', '—')[:10] if prestamo.get('fecha_devolucion') else '—'), ('Estado', prestamo.get('estado', '')), ('Renovaciones', f'{prestamo.get('renovaciones', 0)}/{prestamo.get('max_renovaciones', 2)}'), ('Días retraso', str(pobj.dias_retraso()) if pobj.dias_retraso() > 0 else 'Sin retraso'), ('Multa generada', 'Sí' if prestamo.get('multa_generada') else 'No'), ('Notas', prestamo.get('notas', '—'))]
        for etiqueta, valor in campos:
            fila = tk.Frame(frame, bg=c('bg_card'))
            fila.pack(fill='x', pady=3)
            tk.Label(fila, text=f'{etiqueta}:', font=fuente('encabezado'), bg=c('bg_card'), fg=c('fg_secundario'), width=14, anchor='w').pack(side='left')
            color = c('danger') if etiqueta == 'Días retraso' and pobj.dias_retraso() > 0 else c('fg_principal')
            tk.Label(fila, text=valor, font=fuente('normal'), bg=c('bg_card'), fg=color, wraplength=270, anchor='w').pack(side='left')
        BotonIcono(ventana, 'Cerrar', estilo='secundario', comando=ventana.destroy).pack(pady=(8, 16))
