import tkinter as tk
from PIL import Image, ImageTk

from gui.estilos import c
from gui.componentes import BotonIcono


class LibroCard(tk.Frame):

    def __init__(self, parent, libro, callback_detalle=None):
        super().__init__(
            parent,
            bg=c("bg_card"),
            width=220,
            height=400,
            highlightthickness=1,
            highlightbackground=c("borde")
        )

        self.pack_propagate(False)

        self.libro = libro
        self.callback_detalle = callback_detalle

        self._crear_ui()

    def _crear_ui(self):

        # ============================
        # Contenedor de la portada
        # ============================

        frame_portada = tk.Frame(
            self,
            bg=c("bg_card"),
            height=310
        )

        frame_portada.pack(
            fill="x",
            padx=5,
            pady=5
        )

        frame_portada.pack_propagate(False)

        ruta = self.libro.get("imagen_portada", "")

        contenedor_imagen = tk.Frame(
            self,
            bg=c("bg_card"),
            width=220,
            height=340
        )

        contenedor_imagen.pack(fill="x")
        contenedor_imagen.pack_propagate(False)

        try:
            imagen = Image.open(ruta)
            imagen = imagen.resize((218, 320))
            self.foto = ImageTk.PhotoImage(imagen)

            tk.Label(
                contenedor_imagen,
                image=self.foto,
                bg=c("bg_card")
            ).pack(fill="both", expand=True)

        except Exception:

            tk.Label(
                contenedor_imagen,
                text="📚",
                font=("Segoe UI", 70),
                bg=c("bg_card")
            ).pack(expand=True)

        # ============================
        # Botón inferior
        # ============================

        # Contenedor para el botón
        contenedor_boton = tk.Frame(
            self,
            bg=c("bg_card"),
            height=40
        )

        contenedor_boton.pack(
            side="bottom",
            fill="x"
        )

        contenedor_boton.pack_propagate(False)

        BotonIcono(
            contenedor_boton,
            "Detalles",
            "📖",
            estilo="primario",
            comando=self._ver_detalle
        ).pack(
            fill="x",
            padx=8,
            pady=5
        )

        
    def _ver_detalle(self):

        if self.callback_detalle:
            self.callback_detalle(self.libro)