import tkinter as tk
from PIL import Image, ImageTk

from gui.estilos import c
from gui.componentes import BotonIcono


class PortadaCatalogo(tk.Frame):

    def __init__(self, parent, libro, callback_detalle=None):
        super().__init__(
            parent,
            width=220,
            height=320,
            bg=c("bg_card"),
            highlightthickness=1,
            highlightbackground=c("borde")
        )

        self.pack_propagate(False)

        self.libro = libro
        self.callback_detalle = callback_detalle

        self._crear_ui()

    def _crear_ui(self):

        ruta = self.libro.get("imagen_portada", "")

        try:
            imagen = Image.open(ruta)
            imagen = imagen.resize((218, 320))

            self.foto = ImageTk.PhotoImage(imagen)

            tk.Label(
                self,
                image=self.foto,
                bg=c("bg_card")
            ).place(
                x=0,
                y=0,
                relwidth=1,
                relheight=1
            )

        except Exception:

            tk.Label(
                self,
                text="📚",
                font=("Segoe UI", 70),
                bg=c("bg_card")
            ).place(
                relx=0.5,
                rely=0.42,
                anchor="center"
            )

        boton = BotonIcono(
            self,
            "Detalles",
            "📖",
            estilo="primario",
            comando=self._ver_detalle
        )

        boton.place(
            relx=0.5,
            rely=0.95,
            anchor="s",
            width=180,
            height=34
        )

    def _ver_detalle(self):

        if self.callback_detalle:
            self.callback_detalle(self.libro)