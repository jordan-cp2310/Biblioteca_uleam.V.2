import tkinter as tk

from gui.estilos import c, fuente
from gui.libro_card import LibroCard


class SeccionHorizontal(tk.Frame):

    def __init__(
        self,
        parent,
        titulo,
        libros,
        callback_detalle=None,
        altura=340,
        **kwargs
    ):
        super().__init__(
            parent,
            bg=c("bg_principal"),
            **kwargs
        )

        self.libros = libros
        self.callback_detalle = callback_detalle

        self._crear_ui(titulo, altura)

    # ==========================================================
    # INTERFAZ
    # ==========================================================

    def _crear_ui(self, titulo, altura):

        encabezado = tk.Frame(
            self,
            bg=c("bg_principal")
        )
        encabezado.pack(
            fill="x",
            pady=(15, 8)
        )

        tk.Label(
            encabezado,
            text=titulo,
            font=fuente("subtitulo"),
            bg=c("bg_principal"),
            fg=c("fg_principal")
        ).pack(
            side="left"
        )

        # ---------- Canvas horizontal ----------

        canvas = tk.Canvas(
            self,
            bg=c("bg_principal"),
            highlightthickness=0,
            height=altura
        )

        scrollbar = tk.Scrollbar(
            self,
            orient="horizontal",
            command=canvas.xview
        )

        frame = tk.Frame(
            canvas,
            bg=c("bg_principal")
        )

        frame.bind(
            "<Configure>",
            lambda e: canvas.configure(
                scrollregion=canvas.bbox("all")
            )
        )

        canvas.create_window(
            (0, 0),
            window=frame,
            anchor="nw"
        )

        canvas.configure(
            xscrollcommand=scrollbar.set
        )

        canvas.pack(
            fill="x",
            expand=True
        )

        scrollbar.pack(
            fill="x"
        )

        # ---------- Tarjetas ----------

        for libro in self.libros:

            card = LibroCard(
                frame,
                libro,
                callback_detalle=self.callback_detalle
            )

            card.pack(
                side="left",
                padx=12,
                pady=8
            )