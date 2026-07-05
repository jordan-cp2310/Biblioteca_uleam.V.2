import tkinter as tk

from gui.estilos import c, fuente
from gui.portada_catalogo import PortadaCatalogo

class SeccionCatalogo(tk.Frame):

    def __init__(self, parent, titulo, libros, callback_detalle=None):
        super().__init__(
            parent,
            bg=c("bg_principal")
        )

        self.libros = libros
        self.callback_detalle = callback_detalle

        self._crear_ui(titulo)

    def _crear_ui(self, titulo):

        # ==========================
        # Título
        # ==========================

        tk.Label(
            self,
            text=titulo,
            font=fuente("encabezado"),
            bg=c("bg_principal"),
            fg=c("fg_principal")
        ).pack(
            anchor="w",
            padx=15,
            pady=(5,10)
        )

        # ==========================
        # Contenedor
        # ==========================

        contenedor = tk.Frame(
            self,
            bg=c("bg_principal")
        )

        contenedor.pack(
            fill="x",
            expand=True
        )

        # ==========================
        # Canvas horizontal
        # ==========================

        self.canvas = tk.Canvas(
            contenedor,
            bg=c("bg_principal"),
            highlightthickness=0,
            height=380
        )

        self.canvas.pack(
            side="top",
            fill="x",
            expand=True
        )

        # ==========================
        # Scroll horizontal
        # ==========================

        scrollbar = tk.Scrollbar(
            contenedor,
            orient="horizontal",
            command=self.canvas.xview
        )

        scrollbar.pack(
            fill="x",
            padx=10,
            pady=(5,0)
        )

        self.canvas.configure(
            xscrollcommand=scrollbar.set
        )

        # ==========================
        # Frame interno
        # ==========================

        self.frame = tk.Frame(
            self.canvas,
            bg=c("bg_principal")
        )

        self.canvas.create_window(
            (0,0),
            window=self.frame,
            anchor="nw"
        )

        self.frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(
                scrollregion=self.canvas.bbox("all")
            )
        )

        # ==========================
        # Tarjetas
        # ==========================

        for libro in self.libros:

            card = PortadaCatalogo(
                self.frame,
                libro,
                self.callback_detalle
            )

            card.pack(
                side="left",
                padx=12,
                pady=5
            )

        # ==========================
        # Rueda del mouse
        # ==========================

        self.canvas.bind(
            "<Shift-MouseWheel>",
            self._scroll_horizontal
        )

    def _scroll_horizontal(self, event):

        self.canvas.xview_scroll(
            int(-event.delta / 120),
            "units"
        )