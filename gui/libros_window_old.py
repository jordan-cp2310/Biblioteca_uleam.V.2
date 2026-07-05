import tkinter as tk
from PIL import Image, ImageTk
from tkinter import ttk
from gui.estilos import c, fuente
from gui.componentes import TablaPersonalizada, BotonIcono, DialogoFormulario, confirmar, mostrar_toast, mostrar_error, centrar_sobre_padre
from gui.animaciones import AnimacionCarga
from core.autenticacion import tiene_permiso
from core.libros import obtener_todos_los_libros, buscar_libros, agregar_libro, actualizar_libro, eliminar_libro, obtener_categorias, ordenar_libros
from core.autenticacion import obtener_usuario_actual
CAMPOS_LIBRO = [{'nombre': 'imagen_portada', 'etiqueta': 'Ruta de la portada'},{'nombre': 'titulo', 'etiqueta': 'Título *'}, {'nombre': 'autor', 'etiqueta': 'Autor *'}, {'nombre': 'isbn', 'etiqueta': 'ISBN *'}, {'nombre': 'categoria', 'etiqueta': 'Categoría *'}, {'nombre': 'editorial', 'etiqueta': 'Editorial'}, {'nombre': 'anio_publicacion', 'etiqueta': 'Año de publicación'}, {'nombre': 'cantidad_total', 'etiqueta': 'Cantidad de ejemplares'}, {'nombre': 'ubicacion_estanteria', 'etiqueta': 'Ubicación (ej: A-01-03)'}, {'nombre': 'idioma', 'etiqueta': 'Idioma', 'tipo': 'seleccion', 'opciones': ['Español', 'Inglés', 'Francés', 'Portugués', 'Alemán', 'Otro']}, {'nombre': 'paginas', 'etiqueta': 'Número de páginas'}, {'nombre': 'descripcion', 'etiqueta': 'Descripción', 'tipo': 'texto_largo'}]
COLUMNAS = [('id', 100), ('titulo', 220), ('autor', 160), ('isbn', 120), ('categoria', 110), ('editorial', 120), ('disponibles', 90), ('ubicacion', 90)]

class LibrosFrame(tk.Frame):

    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=c('bg_principal'), **kwargs)
        self._libro_seleccionado = None
        self._construir_ui()
        self._cargar_datos()

    def _construir_ui(self):
        toolbar = tk.Frame(self, bg=c('bg_card'), padx=12, pady=8, highlightthickness=1, highlightbackground=c('borde'))
        toolbar.pack(fill='x', pady=(0, 8))
        tk.Label(toolbar, text='Categoría:', font=fuente('pequeña'), bg=c('bg_card'), fg=c('fg_secundario')).pack(side='left')
        self._var_categoria = tk.StringVar(value='Todas')
        self._combo_cat = ttk.Combobox(toolbar, textvariable=self._var_categoria, state='readonly', width=16, font=fuente('normal'))
        self._combo_cat.pack(side='left', padx=(4, 16))
        self._combo_cat.bind('<<ComboboxSelected>>', lambda e: self._filtrar())
        self._var_disponible = tk.BooleanVar(value=False)
        tk.Checkbutton(toolbar, text='Solo disponibles', variable=self._var_disponible, command=self._filtrar, bg=c('bg_card'), fg=c('fg_principal'), font=fuente('pequeña'), activebackground=c('bg_card')).pack(side='left', padx=8)
        if tiene_permiso('agregar_libro'):
            BotonIcono(toolbar, 'Nuevo Libro', '➕', estilo='primario', comando=self._nuevo_libro).pack(side='right', padx=4)
        if tiene_permiso('editar_libro'):
            BotonIcono(toolbar, 'Editar', '✏️', estilo='secundario', comando=self._editar_libro).pack(side='right', padx=4)
        if tiene_permiso('eliminar_libro'):
            BotonIcono(toolbar, 'Eliminar', '🗑️', estilo='peligro', comando=self._eliminar_libro).pack(side='right', padx=4)
        BotonIcono(toolbar, 'Actualizar', '🔄', estilo='secundario', comando=self._cargar_datos).pack(side='right', padx=4)
        self._tabla = TablaPersonalizada(self, COLUMNAS, doble_click=self._ver_detalle)
        self._tabla.pack(fill='both', expand=True)
        self._lbl_estado = tk.Label(self, text='', font=fuente('pequeña'), bg=c('bg_principal'), fg=c('fg_secundario'))
        self._lbl_estado.pack(anchor='w', padx=4, pady=2)

    def _cargar_datos(self, libros=None):
        try:
            if libros is None:
                libros = obtener_todos_los_libros()
            libros = ordenar_libros(libros, 'titulo')
            cats = ['Todas'] + obtener_categorias()
            self._combo_cat['values'] = cats
            filas = [(l.get('id', ''), l.get('titulo', ''), l.get('autor', ''), l.get('isbn', ''), l.get('categoria', ''), l.get('editorial', ''), f'{l.get('cantidad_disponible', 0)}/{l.get('cantidad_total', 0)}', l.get('ubicacion_estanteria', '—')) for l in libros]
            self._tabla.cargar_datos(filas)
            self._lbl_estado.config(text=f'Total: {len(libros)} libros')
        except Exception as e:
            mostrar_error('Error', f'No se pudo cargar los libros:\n{e}')

    def _filtrar(self):
        try:
            libros = obtener_todos_los_libros()
            cat = self._var_categoria.get()
            if cat != 'Todas':
                libros = [l for l in libros if l.get('categoria', '') == cat]
            if self._var_disponible.get():
                libros = [l for l in libros if l.get('cantidad_disponible', 0) > 0]
            self._cargar_datos(libros)
        except Exception as e:
            mostrar_error('Error', str(e))

    def _nuevo_libro(self):
        DialogoFormulario(self, 'Nuevo Libro', CAMPOS_LIBRO, self._guardar_nuevo)

    def _guardar_nuevo(self, datos: dict):
        usuario = obtener_usuario_actual()
        uid = usuario.get('id', 'sistema') if usuario else 'sistema'
        carga = AnimacionCarga(self, 'Guardando libro...')
        self.update()
        ok, msg = agregar_libro(datos, usuario_id=uid)
        carga.detener()
        if ok:
            mostrar_toast(self.winfo_toplevel(), msg, 'success')
            self._cargar_datos()
        else:
            mostrar_error('Error al agregar', msg)

    def _editar_libro(self):
        sel = self._tabla.obtener_seleccion()
        if not sel:
            mostrar_toast(self.winfo_toplevel(), 'Selecciona un libro primero.', 'warning')
            return
        libro_id = sel[0]
        libros = obtener_todos_los_libros()
        libro = next((l for l in libros if l.get('id') == libro_id), None)
        if not libro:
            return

        def _guardar(datos):
            usuario = obtener_usuario_actual()
            uid = usuario.get('id', 'sistema') if usuario else 'sistema'
            ok, msg = actualizar_libro(libro_id, datos, usuario_id=uid)
            if ok:
                mostrar_toast(self.winfo_toplevel(), msg, 'success')
                self._cargar_datos()
            else:
                mostrar_error('Error al actualizar', msg)
        DialogoFormulario(self, 'Editar Libro', CAMPOS_LIBRO, _guardar, datos_iniciales={'titulo': libro.get('titulo', ''), 'autor': libro.get('autor', ''), 'isbn': libro.get('isbn', ''), 'categoria': libro.get('categoria', ''), 'editorial': libro.get('editorial', ''), 'anio_publicacion': str(libro.get('anio_publicacion', '')), 'cantidad_total': str(libro.get('cantidad_total', '')), 'ubicacion_estanteria': libro.get('ubicacion_estanteria', ''), 'idioma': libro.get('idioma', 'Español'), 'paginas': str(libro.get('paginas', '')), 'descripcion': libro.get('descripcion', '')})

    def _eliminar_libro(self):
        sel = self._tabla.obtener_seleccion()
        if not sel:
            mostrar_toast(self.winfo_toplevel(), 'Selecciona un libro primero.', 'warning')
            return
        libro_id, titulo = (sel[0], sel[1])
        if not confirmar('Eliminar Libro', f"¿Eliminar '{titulo}'?\nEsta acción no se puede deshacer."):
            return
        usuario = obtener_usuario_actual()
        uid = usuario.get('id', 'sistema') if usuario else 'sistema'
        ok, msg = eliminar_libro(libro_id, usuario_id=uid)
        if ok:
            mostrar_toast(self.winfo_toplevel(), msg, 'success')
            self._cargar_datos()
        else:
            mostrar_error('Error', msg)

    def _ver_detalle(self, event):
        sel = self._tabla.obtener_seleccion()
        if not sel:
            return
        libro_id = sel[0]
        libros = obtener_todos_los_libros()
        libro = next((l for l in libros if l.get('id') == libro_id), None)
        if not libro:
            return
        ventana = tk.Toplevel(self)
        ventana.title(f'Detalle: {libro.get('titulo', '')}')
        ventana.geometry('480x520')
        centrar_sobre_padre(ventana, self)
        ventana.configure(bg=c('bg_card'))
        ventana.transient(self)
        ventana.grab_set()
        tk.Label(ventana, text='📖 Detalle del Libro', font=fuente('subtitulo'), bg=c('bg_card'), fg=c('fg_principal')).pack(padx=20, pady=(16, 8))
        ttk.Separator(ventana).pack(fill='x', padx=20, pady=4)
        ruta_imagen = libro.get('imagen_portada', '')

        if ruta_imagen:
            try:
                imagen = Image.open(ruta_imagen)

                imagen = imagen.resize((120, 180))

                foto = ImageTk.PhotoImage(imagen)

                lbl_imagen = tk.Label(
                   ventana,
                   image=foto,
                   bg=c('bg_card')
                )

                lbl_imagen.image = foto
                lbl_imagen.pack(pady=10)

            except Exception:
              pass
            
        frame = tk.Frame(ventana, bg=c('bg_card'))
        frame.pack(fill='both', expand=True, padx=24, pady=8)
        campos = [('Título', libro.get('titulo', '')), ('Autor', libro.get('autor', '')), ('ISBN', libro.get('isbn', '')), ('Categoría', libro.get('categoria', '')), ('Editorial', libro.get('editorial', '')), ('Año', str(libro.get('anio_publicacion', ''))), ('Páginas', str(libro.get('paginas', ''))), ('Idioma', libro.get('idioma', '')), ('Disponibles', f'{libro.get('cantidad_disponible', 0)} de {libro.get('cantidad_total', 0)}'), ('Ubicación', libro.get('ubicacion_estanteria', '—')), ('Descripción', libro.get('descripcion', '—'))]
        for etiqueta, valor in campos:
            fila = tk.Frame(frame, bg=c('bg_card'))
            fila.pack(fill='x', pady=3)
            tk.Label(fila, text=f'{etiqueta}:', font=fuente('encabezado'), bg=c('bg_card'), fg=c('fg_secundario'), width=12, anchor='w').pack(side='left')
            tk.Label(fila, text=valor, font=fuente('normal'), bg=c('bg_card'), fg=c('fg_principal'), wraplength=300, anchor='w').pack(side='left')
        BotonIcono(ventana, 'Cerrar', estilo='secundario', comando=ventana.destroy).pack(pady=(8, 16))
