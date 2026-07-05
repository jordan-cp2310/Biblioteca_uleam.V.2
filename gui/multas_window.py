import tkinter as tk
from tkinter import ttk
from gui.estilos import c, fuente
from gui.componentes import TablaPersonalizada, BotonIcono, DialogoFormulario, confirmar, mostrar_toast, mostrar_error, centrar_sobre_padre
from core.autenticacion import tiene_permiso, obtener_usuario_actual
from core.multas import obtener_todas_las_multas, obtener_multas_usuario, registrar_pago_multa, condonar_multa, obtener_resumen_multas
from core.usuarios import obtener_todos_los_usuarios
from core.libros import obtener_todos_los_libros
from services.archivos import buscar_por_campo
COLUMNAS = [('id', 110), ('usuario', 130), ('libro', 200), ('dias', 70), ('monto', 90), ('estado', 90), ('fecha', 100)]

class MultasFrame(tk.Frame):

    def __init__(self, parent, solo_propias: bool=False, **kwargs):
        super().__init__(parent, bg=c('bg_principal'), **kwargs)
        self._solo_propias = solo_propias
        self._libros_cache = []
        self._usuarios_cache = []
        self._construir_ui()
        self._cargar_datos()

    def _construir_ui(self):
        if not self._solo_propias:
            self._frame_resumen = tk.Frame(self, bg=c('bg_card'), highlightthickness=1, highlightbackground=c('borde'), padx=16, pady=10)
            self._frame_resumen.pack(fill='x', pady=(0, 8))
        toolbar = tk.Frame(self, bg=c('bg_card'), padx=12, pady=8, highlightthickness=1, highlightbackground=c('borde'))
        toolbar.pack(fill='x', pady=(0, 8))
        tk.Label(toolbar, text='Estado:', font=fuente('pequeña'), bg=c('bg_card'), fg=c('fg_secundario')).pack(side='left')
        self._var_estado = tk.StringVar(value='Todos')
        ttk.Combobox(toolbar, textvariable=self._var_estado, state='readonly', values=['Todos', 'pendiente', 'pagada', 'condonada'], width=12, font=fuente('normal')).pack(side='left', padx=(4, 16))
        self._var_estado.trace('w', lambda *a: self._filtrar())
        if tiene_permiso('registrar_pago') and (not self._solo_propias):
            BotonIcono(toolbar, 'Registrar Pago', '💳', estilo='exito', comando=self._registrar_pago).pack(side='right', padx=4)
        if tiene_permiso('condonar_multa'):
            BotonIcono(toolbar, 'Condonar', '✨', estilo='secundario', comando=self._condonar).pack(side='right', padx=4)
        BotonIcono(toolbar, 'Actualizar', '🔄', estilo='secundario', comando=self._cargar_datos).pack(side='right', padx=4)
        self._tabla = TablaPersonalizada(self, COLUMNAS, doble_click=self._ver_detalle)
        self._tabla.pack(fill='both', expand=True)
        self._lbl_estado = tk.Label(self, text='', font=fuente('pequeña'), bg=c('bg_principal'), fg=c('fg_secundario'))
        self._lbl_estado.pack(anchor='w', padx=4, pady=2)

    def _cargar_datos(self, multas=None):
        try:
            self._libros_cache = obtener_todos_los_libros()
            if not self._solo_propias:
                self._usuarios_cache = obtener_todos_los_usuarios()
                self._mostrar_resumen()
            if multas is None:
                if self._solo_propias:
                    usuario = obtener_usuario_actual()
                    uid = usuario.get('id', '') if usuario else ''
                    multas = obtener_multas_usuario(uid)
                else:
                    multas = obtener_todas_las_multas()
            filas = []
            for m in sorted(multas, key=lambda x: x.get('fecha_generacion', ''), reverse=True):
                libro = buscar_por_campo(self._libros_cache, 'id', m.get('libro_id', ''))
                titulo = libro.get('titulo', 'N/D')[:35] if libro else 'N/D'
                if self._solo_propias:
                    usuario_str = 'Yo'
                else:
                    usuario = buscar_por_campo(self._usuarios_cache, 'id', m.get('usuario_id', ''))
                    usuario_str = usuario.get('username', 'N/D') if usuario else 'N/D'
                estado = m.get('estado', '')
                iconos_estado = {'pendiente': '⏳', 'pagada': '✅', 'condonada': '✨'}
                estado_display = f'{iconos_estado.get(estado, '')} {estado}'
                filas.append((m.get('id', ''), usuario_str, titulo, str(m.get('dias_retraso', 0)), f'${m.get('monto_total', 0):.2f}', estado_display, m.get('fecha_generacion', '')[:10]))
            self._tabla.cargar_datos(filas)
            total_pendiente = sum((m.get('monto_total', 0) for m in multas if m.get('estado') == 'pendiente'))
            self._lbl_estado.config(text=f'Total: {len(multas)} multas | Pendiente: ${total_pendiente:.2f}')
        except Exception as e:
            mostrar_error('Error', str(e))

    def _mostrar_resumen(self):
        try:
            for w in self._frame_resumen.winfo_children():
                w.destroy()
            resumen = obtener_resumen_multas()
            datos = [('Total multas', str(resumen.get('total_multas', 0)), c('fg_principal')), ('Pendientes', str(resumen.get('pendientes', 0)), c('warning')), ('Monto pendiente', f'${resumen.get('monto_pendiente', 0):.2f}', c('danger')), ('Recaudado', f'${resumen.get('monto_recaudado', 0):.2f}', c('success')), ('Condonado', f'${resumen.get('monto_condonado', 0):.2f}', c('info'))]
            for i, (label, valor, color) in enumerate(datos):
                frame_stat = tk.Frame(self._frame_resumen, bg=c('bg_card'))
                frame_stat.grid(row=0, column=i, padx=16, sticky='w')
                self._frame_resumen.columnconfigure(i, weight=1)
                tk.Label(frame_stat, text=valor, font=fuente('encabezado'), bg=c('bg_card'), fg=color).pack()
                tk.Label(frame_stat, text=label, font=fuente('pequeña'), bg=c('bg_card'), fg=c('fg_secundario')).pack()
        except Exception:
            pass

    def _filtrar(self):
        try:
            estado = self._var_estado.get()
            if self._solo_propias:
                usuario = obtener_usuario_actual()
                uid = usuario.get('id', '') if usuario else ''
                multas = obtener_multas_usuario(uid)
            else:
                multas = obtener_todas_las_multas()
            if estado != 'Todos':
                multas = [m for m in multas if m.get('estado') == estado]
            self._cargar_datos(multas)
        except Exception as e:
            mostrar_error('Error', str(e))

    def _registrar_pago(self):
        sel = self._tabla.obtener_seleccion()
        if not sel:
            mostrar_toast(self.winfo_toplevel(), 'Selecciona una multa primero.', 'warning')
            return
        multa_id = sel[0]
        estado = sel[5]
        if 'pendiente' not in estado.lower():
            mostrar_error('Error', 'Solo se pueden pagar multas pendientes.')
            return
        ventana = tk.Toplevel(self)
        ventana.title('Registrar Pago')
        ventana.geometry('340x220')
        centrar_sobre_padre(ventana, self)
        ventana.configure(bg=c('bg_card'))
        ventana.transient(self)
        ventana.grab_set()
        tk.Label(ventana, text='💳 Registrar Pago', font=fuente('subtitulo'), bg=c('bg_card'), fg=c('fg_principal')).pack(padx=20, pady=(16, 8))
        ttk.Separator(ventana).pack(fill='x', padx=20, pady=4)
        frame = tk.Frame(ventana, bg=c('bg_card'), padx=24)
        frame.pack(fill='x')
        tk.Label(frame, text='Método de pago:', font=fuente('pequeña'), bg=c('bg_card'), fg=c('fg_secundario')).pack(anchor='w', pady=(8, 2))
        var_metodo = tk.StringVar(value='efectivo')
        ttk.Combobox(frame, textvariable=var_metodo, state='readonly', values=['efectivo', 'tarjeta', 'transferencia', 'otro'], font=fuente('normal')).pack(fill='x')

        def _confirmar_pago():
            u_actual = obtener_usuario_actual()
            uid = u_actual.get('id', '') if u_actual else ''
            ok, msg = registrar_pago_multa(multa_id, var_metodo.get(), procesado_por=uid)
            if ok:
                mostrar_toast(self.winfo_toplevel(), msg, 'success')
                ventana.destroy()
                self._cargar_datos()
            else:
                mostrar_error('Error', msg)
        frame_btn = tk.Frame(ventana, bg=c('bg_card'), padx=24)
        frame_btn.pack(fill='x', pady=16)
        BotonIcono(frame_btn, 'Cancelar', estilo='secundario', comando=ventana.destroy).pack(side='right', padx=(8, 0))
        BotonIcono(frame_btn, 'Confirmar Pago', '✅', estilo='exito', comando=_confirmar_pago).pack(side='right')

    def _condonar(self):
        sel = self._tabla.obtener_seleccion()
        if not sel:
            mostrar_toast(self.winfo_toplevel(), 'Selecciona una multa primero.', 'warning')
            return
        multa_id = sel[0]
        if not confirmar('Condonar Multa', f'¿Condonar la multa {multa_id}?\nEl usuario quedará libre de esta deuda.'):
            return
        u_actual = obtener_usuario_actual()
        uid = u_actual.get('id', '') if u_actual else ''
        ok, msg = condonar_multa(multa_id, motivo='Condonado por administrador', condonado_por=uid)
        if ok:
            mostrar_toast(self.winfo_toplevel(), msg, 'success')
            self._cargar_datos()
        else:
            mostrar_error('Error', msg)

    def _ver_detalle(self, event):
        sel = self._tabla.obtener_seleccion()
        if not sel:
            return
        multa_id = sel[0]
        multas = obtener_todas_las_multas() if not self._solo_propias else obtener_multas_usuario(obtener_usuario_actual().get('id', '') if obtener_usuario_actual() else '')
        multa = buscar_por_campo(multas, 'id', multa_id)
        if not multa:
            return
        ventana = tk.Toplevel(self)
        ventana.title(f'Detalle multa: {multa_id}')
        ventana.geometry('420x380')
        centrar_sobre_padre(ventana, self)
        ventana.configure(bg=c('bg_card'))
        ventana.transient(self)
        ventana.grab_set()
        libro = buscar_por_campo(self._libros_cache, 'id', multa.get('libro_id', ''))
        campos = [('ID Multa', multa.get('id', '')), ('Libro', libro.get('titulo', 'N/D') if libro else 'N/D'), ('Días de retraso', str(multa.get('dias_retraso', 0))), ('Monto por día', f'${multa.get('monto_por_dia', 0):.2f}'), ('Monto total', f'${multa.get('monto_total', 0):.2f}'), ('Estado', multa.get('estado', '')), ('Fecha generación', multa.get('fecha_generacion', '')[:10]), ('Fecha pago', multa.get('fecha_pago', '—')[:10] if multa.get('fecha_pago') else '—'), ('Método de pago', multa.get('metodo_pago', '—')), ('Observaciones', multa.get('observaciones', '—'))]
        tk.Label(ventana, text='⚠️ Detalle de Multa', font=fuente('subtitulo'), bg=c('bg_card'), fg=c('fg_principal')).pack(padx=20, pady=(16, 8))
        ttk.Separator(ventana).pack(fill='x', padx=20, pady=4)
        frame = tk.Frame(ventana, bg=c('bg_card'))
        frame.pack(fill='both', expand=True, padx=24, pady=8)
        for etiqueta, valor in campos:
            fila = tk.Frame(frame, bg=c('bg_card'))
            fila.pack(fill='x', pady=3)
            tk.Label(fila, text=f'{etiqueta}:', font=fuente('encabezado'), bg=c('bg_card'), fg=c('fg_secundario'), width=16, anchor='w').pack(side='left')
            color = c('danger') if etiqueta == 'Monto total' else c('fg_principal')
            tk.Label(fila, text=valor, font=fuente('normal'), bg=c('bg_card'), fg=color, wraplength=240, anchor='w').pack(side='left')
        BotonIcono(ventana, 'Cerrar', estilo='secundario', comando=ventana.destroy).pack(pady=(8, 16))
