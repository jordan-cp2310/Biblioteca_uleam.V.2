import tkinter as tk
from typing import Callable, Optional

def fadeIn(widget: tk.Widget, duracion_ms: int=400, pasos: int=20, al_terminar: Optional[Callable]=None):
    try:
        widget.attributes('-alpha', 0.0)
    except Exception:
        pass
    intervalo = duracion_ms // pasos
    paso_alpha = 1.0 / pasos

    def _paso(alpha: float):
        if alpha >= 1.0:
            try:
                widget.attributes('-alpha', 1.0)
            except Exception:
                pass
            if al_terminar:
                al_terminar()
            return
        try:
            widget.attributes('-alpha', alpha)
        except Exception:
            pass
        widget.after(intervalo, lambda: _paso(alpha + paso_alpha))
    _paso(0.0)

def fadeOut(widget: tk.Widget, duracion_ms: int=300, al_terminar: Optional[Callable]=None):
    pasos = 15
    intervalo = duracion_ms // pasos
    paso_alpha = 1.0 / pasos

    def _paso(alpha: float):
        if alpha <= 0.0:
            if al_terminar:
                al_terminar()
            return
        try:
            widget.attributes('-alpha', alpha)
        except Exception:
            pass
        widget.after(intervalo, lambda: _paso(alpha - paso_alpha))
    _paso(1.0)

def slideIn(widget: tk.Widget, desde: str='right', duracion_ms: int=300, pasos: int=15):
    widget.update_idletasks()
    ancho = widget.winfo_width()
    alto = widget.winfo_height()
    x_final = widget.winfo_x()
    y_final = widget.winfo_y()
    if desde == 'right':
        x_inicio = x_final + ancho
        y_inicio = y_final
    elif desde == 'left':
        x_inicio = x_final - ancho
        y_inicio = y_final
    elif desde == 'top':
        x_inicio = x_final
        y_inicio = y_final - alto
    else:
        x_inicio = x_final
        y_inicio = y_final + alto
    intervalo = duracion_ms // pasos
    dx = (x_final - x_inicio) / pasos
    dy = (y_final - y_inicio) / pasos

    def _paso(paso: int, x: float, y: float):
        if paso >= pasos:
            widget.geometry(f'+{x_final}+{y_final}')
            return
        widget.geometry(f'+{int(x)}+{int(y)}')
        widget.after(intervalo, lambda: _paso(paso + 1, x + dx, y + dy))
    _paso(0, float(x_inicio), float(y_inicio))

def parpadeo(widget: tk.Widget, veces: int=3, intervalo_ms: int=300, color_alt: str='#e74c3c', color_orig: str=None):
    if color_orig is None:
        try:
            color_orig = widget.cget('bg')
        except Exception:
            color_orig = '#ffffff'
    contador = [0]

    def _toggle():
        if contador[0] >= veces * 2:
            try:
                widget.config(bg=color_orig)
            except Exception:
                pass
            return
        color = color_alt if contador[0] % 2 == 0 else color_orig
        try:
            widget.config(bg=color)
        except Exception:
            pass
        contador[0] += 1
        widget.after(intervalo_ms, _toggle)
    _toggle()

def animar_progreso(barra: tk.Widget, valor_final: float, duracion_ms: int=800, pasos: int=40):
    intervalo = duracion_ms // pasos
    incremento = valor_final / pasos

    def _paso(valor: float):
        if valor >= valor_final:
            try:
                barra['value'] = valor_final
            except Exception:
                pass
            return
        try:
            barra['value'] = valor
        except Exception:
            pass
        barra.after(intervalo, lambda: _paso(valor + incremento))
    try:
        barra['value'] = 0
    except Exception:
        pass
    barra.after(intervalo, lambda: _paso(0.0))

def hover_color(widget: tk.Widget, color_hover: str, color_normal: str=None):
    if color_normal is None:
        try:
            color_normal = widget.cget('bg')
        except Exception:
            color_normal = '#ffffff'
    widget.bind('<Enter>', lambda e: widget.config(bg=color_hover))
    widget.bind('<Leave>', lambda e: widget.config(bg=color_normal))

def escalar_fuente(widget: tk.Widget, fuente_normal: tuple, fuente_grande: tuple):
    widget.bind('<Enter>', lambda e: widget.config(font=fuente_grande))
    widget.bind('<Leave>', lambda e: widget.config(font=fuente_normal))

def animar_contador(label: tk.Widget, valor_final: int, duracion_ms: int=1000, prefijo: str='', sufijo: str=''):
    pasos = min(50, valor_final) if valor_final > 0 else 1
    intervalo = duracion_ms // pasos if pasos > 0 else duracion_ms
    incremento = valor_final / max(pasos, 1)

    def _paso(valor: float):
        entero = int(valor)
        if entero >= valor_final:
            try:
                label.config(text=f'{prefijo}{valor_final}{sufijo}')
            except Exception:
                pass
            return
        try:
            label.config(text=f'{prefijo}{entero}{sufijo}')
        except Exception:
            pass
        label.after(intervalo, lambda: _paso(valor + incremento))
    label.after(10, lambda: _paso(0.0))

def pulso(widget: tk.Widget, color_pulso: str='#3498db', duracion_ms: int=600, repeticiones: int=2):
    color_orig = None
    try:
        color_orig = widget.cget('highlightbackground')
    except Exception:
        return
    contador = [0]
    intervalo = duracion_ms // (repeticiones * 2)

    def _toggle():
        if contador[0] >= repeticiones * 2:
            try:
                widget.config(highlightbackground=color_orig, highlightthickness=1)
            except Exception:
                pass
            return
        es_pulso = contador[0] % 2 == 0
        try:
            widget.config(highlightbackground=color_pulso if es_pulso else color_orig, highlightthickness=2 if es_pulso else 1)
        except Exception:
            pass
        contador[0] += 1
        widget.after(intervalo, _toggle)
    _toggle()

class AnimacionCarga(tk.Toplevel):
    FRAMES = ['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏']

    def __init__(self, parent, mensaje: str='Cargando...'):
        super().__init__(parent)
        self.overrideredirect(True)
        self.attributes('-topmost', True)
        from gui.estilos import c, fuente
        self.configure(bg=c('bg_card'))
        self._frame_idx = 0
        self._activa = True
        marco = tk.Frame(self, bg=c('bg_card'), padx=30, pady=20, highlightthickness=1, highlightbackground=c('borde'))
        marco.pack()
        self._lbl_spinner = tk.Label(marco, text=self.FRAMES[0], font=('Segoe UI', 20), bg=c('bg_card'), fg=c('acento'))
        self._lbl_spinner.pack()
        tk.Label(marco, text=mensaje, font=fuente('normal'), bg=c('bg_card'), fg=c('fg_principal')).pack(pady=(8, 0))
        self.update_idletasks()
        x = parent.winfo_rootx() + (parent.winfo_width() - self.winfo_reqwidth()) // 2
        y = parent.winfo_rooty() + (parent.winfo_height() - self.winfo_reqheight()) // 2
        self.geometry(f'+{x}+{y}')
        self._animar()

    def _animar(self):
        if not self._activa:
            return
        self._lbl_spinner.config(text=self.FRAMES[self._frame_idx % len(self.FRAMES)])
        self._frame_idx += 1
        self.after(100, self._animar)

    def detener(self):
        self._activa = False
        self.destroy()
