import tkinter as tk
from tkinter import filedialog
from tkinter import ttk, messagebox
from typing import Callable, List, Optional, Tuple
from gui.estilos import c, fuente, fa_text, TTKBOOTSTRAP_OK

# ttkbootstrap bootstyle helpers
if TTKBOOTSTRAP_OK:
    try:
        import ttkbootstrap as ttkb
        from ttkbootstrap.constants import *
        _HAS_TTKB = True
    except Exception:
        _HAS_TTKB = False
else:
    _HAS_TTKB = False


class TarjetaStat(tk.Frame):
    """Tarjeta de estadística con icono Font Awesome."""

    def __init__(self, parent, titulo: str, valor: str, icono: str,
                 color: str = None, **kwargs):
        bg = color or c('bg_card')
        super().__init__(parent, bg=bg, padx=16, pady=12,
                         highlightthickness=1, highlightbackground=c('borde'), **kwargs)
        # Icono: si empieza con \u (FA codepoint) se usa la fuente FA; si no, emoji
        tk.Label(self, text=icono, font=('Segoe UI', 24),
                 bg=bg, fg=c('acento')).pack(anchor='w')
        tk.Label(self, text=valor, font=('Segoe UI', 22, 'bold'),
                 bg=bg, fg=c('fg_principal')).pack(anchor='w')
        tk.Label(self, text=titulo, font=fuente('pequeña'),
                 bg=bg, fg=c('fg_secundario')).pack(anchor='w')


class BotonIcono(tk.Button):
    """Botón con icono (emoji o FA) y efectos hover."""

    def __init__(self, parent, texto: str, icono: str = '',
                 estilo: str = 'primario', comando=None, **kwargs):
        colores = {
            'primario':   (c('btn_primario'),   c('btn_primario_fg'),   c('acento_hover')),
            'peligro':    (c('btn_danger'),      '#ffffff',              '#c0392b'),
            'exito':      (c('btn_success'),     '#ffffff',              '#219a52'),
            'secundario': (c('btn_secundario'),  '#ffffff',              '#545b62'),
        }
        bg, fg, hover = colores.get(estilo, colores['primario'])
        label = f'{icono}  {texto}'.strip() if icono else texto
        super().__init__(
            parent, text=label, bg=bg, fg=fg,
            activebackground=hover, activeforeground=fg,
            font=fuente('boton'), bd=0, padx=12, pady=6,
            cursor='hand2', command=comando, relief='flat', **kwargs)
        self.bind('<Enter>', lambda e: self.config(bg=hover))
        self.bind('<Leave>', lambda e: self.config(bg=bg))


class BotonFA(tk.Frame):
    """
    Botón moderno con icono Font Awesome a la izquierda del texto.
    Usa ttkbootstrap.Button si está disponible, sino tk.Button con estilo.
    """

    def __init__(self, parent, texto: str, icono_fa: str = '',
                 bootstyle: str = 'primary', estilo_legacy: str = 'primario',
                 comando=None, **kwargs):
        super().__init__(parent, bg=c('bg_principal'))
        icon_char = fa_text(icono_fa) if icono_fa else ''
        label = f'{icon_char}  {texto}'.strip() if icon_char else texto

        if _HAS_TTKB:
            try:
                self._btn = ttkb.Button(
                    self, text=label, bootstyle=bootstyle,
                    command=comando, **kwargs)
                self._btn.pack(fill='both', expand=True)
                return
            except Exception:
                pass
        # Fallback
        colores = {
            'primary':   (c('btn_primario'),  c('btn_primario_fg'),  c('acento_hover')),
            'danger':    (c('btn_danger'),     '#ffffff',             '#c0392b'),
            'success':   (c('btn_success'),    '#ffffff',             '#219a52'),
            'secondary': (c('btn_secundario'), '#ffffff',             '#545b62'),
        }
        bg, fg, hover = colores.get(bootstyle, colores['primary'])
        self._btn = tk.Button(
            self, text=label, bg=bg, fg=fg,
            activebackground=hover, activeforeground=fg,
            font=fuente('boton'), bd=0, padx=12, pady=6,
            cursor='hand2', command=comando, relief='flat', **kwargs)
        self._btn.pack(fill='both', expand=True)
        self._btn.bind('<Enter>', lambda e: self._btn.config(bg=hover))
        self._btn.bind('<Leave>', lambda e: self._btn.config(bg=bg))


class EntradaConEtiqueta(tk.Frame):

    def __init__(self, parent, etiqueta: str, placeholder: str = '',
                 es_password: bool = False, icono_fa: str = '', **kwargs):
        super().__init__(parent, bg=c('bg_card'), **kwargs)
        tk.Label(self, text=etiqueta, font=fuente('pequeña'),
                 bg=c('bg_card'), fg=c('fg_secundario')).pack(anchor='w')

        frame_inner = tk.Frame(self, bg=c('bg_card'))
        frame_inner.pack(fill='x', pady=(2, 0))

        if icono_fa:
            tk.Label(frame_inner, text=fa_text(icono_fa), font=('Segoe UI', 12),
                     bg=c('bg_card'), fg=c('acento')).pack(side='left', padx=(0, 4))

        self.var = tk.StringVar()
        show = '*' if es_password else ''
        self.entrada = tk.Entry(
            frame_inner, textvariable=self.var, font=fuente('normal'),
            bg=c('entrada_bg'), fg=c('entrada_fg'),
            insertbackground=c('fg_principal'), bd=1, relief='solid', show=show)
        self.entrada.pack(side='left', fill='x', expand=True)

        if placeholder:
            self._placeholder   = placeholder
            self._es_password   = es_password
            self.entrada.insert(0, placeholder)
            self.entrada.config(fg=c('fg_secundario'))
            self.entrada.bind('<FocusIn>',  self._on_focus_in)
            self.entrada.bind('<FocusOut>', self._on_focus_out)

    def _on_focus_in(self, event):
        if self.var.get() == getattr(self, '_placeholder', ''):
            self.entrada.delete(0, tk.END)
            self.entrada.config(fg=c('fg_principal'))
            if self._es_password:
                self.entrada.config(show='*')

    def _on_focus_out(self, event):
        if not self.var.get():
            self.entrada.insert(0, self._placeholder)
            self.entrada.config(fg=c('fg_secundario'))
            if self._es_password:
                self.entrada.config(show='')

    def obtener(self) -> str:
        val = self.var.get()
        if val == getattr(self, '_placeholder', ''):
            return ''
        return val

    def establecer(self, valor: str):
        self.var.set(valor)
        self.entrada.config(fg=c('fg_principal'))

    def limpiar(self):
        self.var.set('')


class TablaPersonalizada(tk.Frame):

    def __init__(self, parent, columnas: List[Tuple[str, int]],
                 doble_click: Optional[Callable] = None, **kwargs):
        super().__init__(parent, bg=c('bg_card'), **kwargs)
        self._columnas   = columnas
        self._all_items  = []

        # Barra búsqueda con icono FA
        barra_busq = tk.Frame(self, bg=c('bg_card'))
        barra_busq.pack(fill='x', padx=4, pady=4)
        tk.Label(barra_busq, text=fa_text('search'), font=('Segoe UI', 12),
                 bg=c('bg_card'), fg=c('fg_secundario')).pack(side='left')
        self.var_busqueda = tk.StringVar()
        self.var_busqueda.trace('w', self._filtrar)
        tk.Entry(barra_busq, textvariable=self.var_busqueda, font=fuente('normal'),
                 bg=c('entrada_bg'), fg=c('entrada_fg'), bd=1, relief='solid',
                 insertbackground=c('fg_principal')).pack(
                     side='left', fill='x', expand=True, padx=4)

        # Treeview
        frame_tree = tk.Frame(self, bg=c('bg_card'))
        frame_tree.pack(fill='both', expand=True, padx=4, pady=4)
        ids_cols = [col[0] for col in columnas]
        self.tree = ttk.Treeview(frame_tree, columns=ids_cols,
                                 show='headings', selectmode='browse')
        for col_id, ancho in columnas:
            nombre = col_id.replace('_', ' ').title()
            self.tree.heading(col_id, text=nombre,
                              command=lambda c=col_id: self._ordenar(c))
            self.tree.column(col_id, width=ancho, minwidth=50)

        scroll_y = ttk.Scrollbar(frame_tree, orient='vertical',   command=self.tree.yview)
        scroll_x = ttk.Scrollbar(frame_tree, orient='horizontal', command=self.tree.xview)
        self.tree.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
        self.tree.grid(row=0, column=0, sticky='nsew')
        scroll_y.grid(row=0, column=1, sticky='ns')
        scroll_x.grid(row=1, column=0, sticky='ew')
        frame_tree.grid_rowconfigure(0, weight=1)
        frame_tree.grid_columnconfigure(0, weight=1)

        self.tree.tag_configure('par',   background=c('tabla_fila_par'))
        self.tree.tag_configure('impar', background=c('tabla_fila_impar'))
        if doble_click:
            self.tree.bind('<Double-1>', doble_click)
        self._orden_inverso = {}

    def cargar_datos(self, filas: List[tuple]):
        self._all_items = filas
        self._renderizar(filas)

    def _renderizar(self, filas: List[tuple]):
        self.tree.delete(*self.tree.get_children())
        for i, fila in enumerate(filas):
            tag = 'par' if i % 2 == 0 else 'impar'
            self.tree.insert('', 'end', values=fila, tags=(tag,))

    def _filtrar(self, *args):
        termino = self.var_busqueda.get().lower()
        if not termino:
            self._renderizar(self._all_items)
            return
        filtradas = [f for f in self._all_items
                     if any(termino in str(v).lower() for v in f)]
        self._renderizar(filtradas)

    def _ordenar(self, columna: str):
        ids_cols = [c[0] for c in self._columnas]
        if columna not in ids_cols:
            return
        idx     = ids_cols.index(columna)
        inverso = self._orden_inverso.get(columna, False)
        ordenadas = sorted(self._all_items,
                           key=lambda x: str(x[idx]).lower(), reverse=inverso)
        self._orden_inverso[columna] = not inverso
        self._all_items = ordenadas
        self._renderizar(ordenadas)

    def obtener_seleccion(self) -> Optional[tuple]:
        sel = self.tree.selection()
        if sel:
            return self.tree.item(sel[0], 'values')
        return None

    def limpiar(self):
        self.tree.delete(*self.tree.get_children())
        self._all_items = []


class DialogoFormulario(tk.Toplevel):

    def __init__(self, parent, titulo: str, campos: List[dict],
                 callback: Callable, datos_iniciales: dict = None):
        super().__init__(parent)
        self.title(titulo)
        self.configure(bg=c('bg_card'))
        self.resizable(False, False)
        self.grab_set()
        self.transient(parent)
        self._callback = callback
        self.after(10, lambda: centrar_sobre_padre(self, parent))
        self._entradas = {}

        tk.Label(self, text=titulo, font=fuente('subtitulo'),
                 bg=c('bg_card'), fg=c('fg_principal')).pack(padx=20, pady=(16, 8))
        ttk.Separator(self, orient='horizontal').pack(fill='x', padx=20)

        frame_campos = tk.Frame(self, bg=c('bg_card'))
        frame_campos.pack(padx=24, pady=12, fill='both', expand=True)

        for campo in campos:
            nombre   = campo.get('nombre', '')
            etiqueta = campo.get('etiqueta', nombre)
            tipo     = campo.get('tipo', 'texto')
            opciones = campo.get('opciones', [])
            tk.Label(frame_campos, text=etiqueta + ':',
                     font=fuente('pequeña'), bg=c('bg_card'),
                     fg=c('fg_secundario')).pack(anchor='w', pady=(6, 0))
            if tipo == 'seleccion' and opciones:
                var = tk.StringVar()
                combo = ttk.Combobox(frame_campos, textvariable=var,
                                     values=opciones, state='readonly',
                                     font=fuente('normal'))
                combo.pack(fill='x', pady=(2, 0))
                self._entradas[nombre] = var
            elif tipo == 'texto_largo':
                text = tk.Text(frame_campos, height=3, font=fuente('normal'),
                               bg=c('entrada_bg'), fg=c('entrada_fg'),
                               insertbackground=c('fg_principal'), bd=1, relief='solid')
                text.pack(fill='x', pady=(2, 0))
                self._entradas[nombre] = text
            else:
                 show = '*' if tipo == 'password' else ''
                 var = tk.StringVar()

                 if nombre == "imagen_portada":

                     frame_imagen = tk.Frame(
                         frame_campos,
                         bg=c('bg_card')
                    )

                     frame_imagen.pack(fill='x', pady=(2, 0))

                     entry = tk.Entry(
                         frame_imagen,
                         textvariable=var,
                         show=show,
                         font=fuente('normal'),
                         bg=c('entrada_bg'),
                         fg=c('entrada_fg'),
                         bd=1,
                         relief='solid',
                         insertbackground=c('fg_principal')
                    )

                     entry.pack(
                         side='left',
                         fill='x',
                         expand=True
                    )

                     def seleccionar_imagen():
                         ruta = filedialog.askopenfilename(
                             title="Seleccionar portada",
                             filetypes=[
                                  ("Imágenes", "*.png *.jpg *.jpeg *.webp")
                            ]
                        )

                         if ruta:
                             var.set(ruta)

                     tk.Button(
                         frame_imagen,
                         text="📂 Examinar",
                         command=seleccionar_imagen
                    ).pack(side='left', padx=5)

                 else:

                     entry = tk.Entry(
                         frame_campos,
                         textvariable=var,
                         show=show,
                         font=fuente('normal'),
                         bg=c('entrada_bg'),
                         fg=c('entrada_fg'),
                         bd=1,
                         relief='solid',
                         insertbackground=c('fg_principal')
                    )

                     entry.pack(fill='x', pady=(2, 0))

                 self._entradas[nombre] = var
                
        if datos_iniciales:
            for nombre, valor in datos_iniciales.items():
                if nombre in self._entradas:
                    widget = self._entradas[nombre]
                    if isinstance(widget, tk.StringVar):
                        widget.set(str(valor))
                    elif isinstance(widget, tk.Text):
                        widget.insert('1.0', str(valor))

        frame_btn = tk.Frame(self, bg=c('bg_card'))
        frame_btn.pack(padx=20, pady=(8, 16), fill='x')
        BotonIcono(frame_btn, 'Cancelar', fa_text('times'),
                   estilo='secundario', comando=self.destroy).pack(side='right', padx=(8, 0))
        BotonIcono(frame_btn, 'Guardar', fa_text('save'),
                   estilo='primario', comando=self._guardar).pack(side='right')

    def _guardar(self):
        datos = {}
        for nombre, widget in self._entradas.items():
            if isinstance(widget, tk.Text):
                datos[nombre] = widget.get('1.0', 'end-1c')
            else:
                datos[nombre] = widget.get()
        self._callback(datos)
        self.destroy()


class NotificacionToast(tk.Toplevel):

    def __init__(self, parent, mensaje: str, tipo: str = 'info',
                 duracion_ms: int = 3000):
        super().__init__(parent)
        self.overrideredirect(True)
        self.attributes('-topmost', True)
        colores_tipo = {
            'success': ('#198754', '#ffffff'),
            'error':   ('#dc3545', '#ffffff'),
            'warning': ('#ffc107', '#212529'),
            'info':    ('#0d6efd', '#ffffff'),
        }
        iconos_tipo = {
            'success': fa_text('check'),
            'error':   fa_text('times'),
            'warning': fa_text('warning'),
            'info':    fa_text('info'),
        }
        bg, fg  = colores_tipo.get(tipo, colores_tipo['info'])
        icono   = iconos_tipo.get(tipo, fa_text('info'))
        frame = tk.Frame(self, bg=bg, padx=16, pady=10)
        frame.pack()
        tk.Label(frame, text=f'{icono}  {mensaje}', bg=bg, fg=fg,
                 font=fuente('normal'), wraplength=300).pack()
        self.update_idletasks()
        ancho = self.winfo_reqwidth()
        alto  = self.winfo_reqheight()
        x = parent.winfo_rootx() + parent.winfo_width()  - ancho - 20
        y = parent.winfo_rooty() + parent.winfo_height() - alto  - 20
        self.geometry(f'+{x}+{y}')
        self.after(duracion_ms, self.destroy)


def mostrar_toast(parent, mensaje: str, tipo: str = 'info', duracion_ms: int = 3000):
    NotificacionToast(parent, mensaje, tipo, duracion_ms)


def confirmar(titulo: str, mensaje: str) -> bool:
    return messagebox.askyesno(titulo, mensaje)


def mostrar_error(titulo: str, mensaje: str):
    messagebox.showerror(titulo, mensaje)


def mostrar_info(titulo: str, mensaje: str):
    messagebox.showinfo(titulo, mensaje)


def mostrar_advertencia(titulo: str, mensaje: str):
    messagebox.showwarning(titulo, mensaje)


# ═══════════════════════════════════════════════════════════════════════════════
#  Utilidad: centrar ventana sobre su padre
# ═══════════════════════════════════════════════════════════════════════════════

def _obtener_toplevel(widget: tk.Widget):
    """Sube por la jerarquía hasta encontrar la ventana Toplevel/Tk raíz visible."""
    w = widget
    while w is not None:
        if isinstance(w, (tk.Toplevel, tk.Tk)):
            return w
        try:
            w = w.master
        except Exception:
            break
    return widget


def centrar_sobre_padre(ventana: tk.Toplevel, parent: tk.Widget = None,
                        w: int = None, h: int = None):
    """
    Centra `ventana` sobre la ventana Toplevel que contiene a `parent`.
    Si parent es un Frame embebido en el Dashboard, sube hasta el Toplevel real.
    """
    ventana.update_idletasks()

    vw = w or ventana.winfo_reqwidth()  or ventana.winfo_width()
    vh = h or ventana.winfo_reqheight() or ventana.winfo_height()

    # Subir hasta el Toplevel real si parent es un Frame interior
    ref = _obtener_toplevel(parent) if parent is not None else None

    if ref is not None:
        try:
            ref.update_idletasks()
            px = ref.winfo_rootx()
            py = ref.winfo_rooty()
            pw = ref.winfo_width()
            ph = ref.winfo_height()
            # Si la ventana de referencia todavía no tiene dimensiones reales, fallback
            if pw < 10 or ph < 10:
                ref = None
        except Exception:
            ref = None

    if ref is None:
        sw = ventana.winfo_screenwidth()
        sh = ventana.winfo_screenheight()
        x  = (sw - vw) // 2
        y  = (sh - vh) // 2
    else:
        x = px + (pw - vw) // 2
        y = py + (ph - vh) // 2
        sw = ventana.winfo_screenwidth()
        sh = ventana.winfo_screenheight()
        x  = max(20, min(x, sw - vw - 20))
        y  = max(20, min(y, sh - vh - 20))

    ventana.geometry(f'{vw}x{vh}+{x}+{y}')
