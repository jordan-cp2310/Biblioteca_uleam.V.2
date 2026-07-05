import tkinter as tk

from gui.estilos import c, fuente
from gui.componentes import BotonIcono
from PIL import Image
from PIL import ImageTk


class CarruselLibros(tk.Frame):

    def __init__(self, parent, libros, comando_detalle=None, **kwargs):
        super().__init__(
            parent,
            bg=c("bg_principal"),
            **kwargs
        )

        self.libros = libros
        self.comando_detalle = comando_detalle

        self.indice = 0

        self._after = None

        self._crear_ui()

        if self.libros:
            self._mostrar_libro(0)
    
    
    def _crear_ui(self):

        self.config(height=340)

        self.pack_propagate(False)

        self.panel = tk.Frame(
            self,
            bg=c("bg_card"),
            bd=2,
            relief="ridge"
        )

        self.panel.pack(
            fill="both",
            expand=True
        )

        self.lbl_portada = tk.Label(
            self.panel,
            bg=c("bg_card")
        )

        self.lbl_portada.pack(
            pady=(20,10)
        )

       
        self.lbl_titulo = tk.Label(
            self.panel,
            font=fuente("titulo"),
            bg=c("bg_card"),
            fg=c("fg_principal")
        )

        self.lbl_titulo.pack()

        self.lbl_autor = tk.Label(
            self.panel,
            font=fuente("normal"),
            bg=c("bg_card"),
            fg=c("fg_secundario")
        )

        self.lbl_autor.pack()

        self.lbl_categoria = tk.Label(
            self.panel,
            font=fuente("normal"),
            bg=c("bg_card"),
            fg=c("fg_secundario")
        )

        self.lbl_categoria.pack()

        self.lbl_estado = tk.Label(
            self.panel,
            font=fuente("normal"),
            bg=c("bg_card"),
            fg="#4CAF50"
        )

        self.lbl_estado.pack(
            pady=10
        )

        self.btn_detalle = BotonIcono(
            self.panel,
            "Ver detalles",
            "📖",
            estilo="primario",
            comando=self._abrir_detalle
        )

        self.btn_detalle.pack(
            pady=10
        )

        self.frame_puntos = tk.Frame(
            self,
            bg=c("bg_principal")
        )

        self.frame_puntos.pack(
            pady=8
        )
    
    
    def _mostrar_libro(self, indice):

        if not self.libros:
            return

        self.indice = indice

        libro = self.libros[indice]

        self.libro_actual = libro
        
        ruta = libro.get("imagen_portada", "")

        try:

             imagen = Image.open(ruta)

             imagen = imagen.resize((180,260))

             self._foto = ImageTk.PhotoImage(imagen)

             self.lbl_portada.config(
                 image=self._foto,
                 text=""
            )

        except Exception:

            self.lbl_portada.config(
                 image="",
                 text="📚",
                 font=("Segoe UI",70)
            )

        self.lbl_titulo.config(
            text=libro.get("titulo", "")
        )

        self.lbl_autor.config(
            text=libro.get("autor", "")
        )

        self.lbl_categoria.config(
            text=libro.get("categoria", "")
        )

        disponibles = libro.get("cantidad_disponible", 0)

        total = libro.get("cantidad_total", 0)

        self.lbl_estado.config(
            text=f"{disponibles}/{total} disponibles"
        )

        self._crear_puntos()

        self._reiniciar_timer()        


    def _crear_puntos(self):

        for w in self.frame_puntos.winfo_children():
            w.destroy()

        for i in range(len(self.libros)):

            color = "#4A90E2" if i == self.indice else "#666666"

            punto = tk.Button(
                self.frame_puntos,
                text="●",
                fg=color,
                bg=c("bg_principal"),
                bd=0,
                cursor="hand2",
                command=lambda x=i: self._mostrar_libro(x)
            )

            punto.pack(
                side="left",
                padx=3
            )
            
    def _siguiente(self):

        if not self.libros:
            return

        siguiente = self.indice + 1

        if siguiente >= len(self.libros):
            siguiente = 0

        self._mostrar_libro(siguiente)            

    
    def _reiniciar_timer(self):

        if self._after:

            self.after_cancel(self._after)

        self._after = self.after(
            5000,
            self._siguiente
        )        

    def _abrir_detalle(self):

        if self.comando_detalle:

            self.comando_detalle(
                self.libro_actual
            )        