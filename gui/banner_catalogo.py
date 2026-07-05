# banner_catalogo.py
# Versión base corregida.

import tkinter as tk
from PIL import Image, ImageTk, ImageOps, ImageDraw
from gui.estilos import c, fuente


class BannerCatalogo(tk.Frame):

    def __init__(self, parent, libros, callback=None):
        super().__init__(parent, bg=c("bg_principal"), height=390)

        self.pack_propagate(False)

        self.libros = libros or []
        self.callback = callback
        self.indice = 0
        self._after_id = None

        self._crear_ui()

        if self.libros:
            self.after(150, self._mostrar_libro)
            self._after_id = self.after(5000, self._siguiente)

    def _crear_ui(self):
        cont=tk.Frame(self,bg=c("bg_principal"))
        cont.pack(fill="both",expand=True,padx=8,pady=5)

        cont.grid_columnconfigure(0,weight=5)
        cont.grid_columnconfigure(1,weight=3)
        cont.grid_rowconfigure(0,weight=1)

        self.lbl_imagen=tk.Label(cont,bg=c("bg_card"),bd=0,cursor="hand2")
        self.lbl_imagen.grid(row=0,column=0,sticky="nsew",padx=(0,6))
        self.lbl_imagen.bind("<Button-1>",lambda e:self._abrir_detalle())

        self.info=tk.Frame(self.lbl_imagen,bg="#181818",height=90)
        self.info.pack(side="bottom",fill="x")
        self.info.pack_propagate(False)

        izquierda=tk.Frame(self.info,bg="#181818")
        izquierda.pack(side="left",fill="both",expand=True,padx=28,pady=12)
        
        self.lbl_titulo=tk.Label(izquierda,text="",bg="#181818",fg="white",font=("Segoe UI",18,"bold"),anchor="w")
        self.lbl_titulo.pack(anchor="w")

        self.lbl_autor=tk.Label(izquierda,text="",bg="#181818",fg="#D8D8D8",font=("Segoe UI",11),anchor="w")
        self.lbl_autor.pack(anchor="w",pady=(4,0))

        self.lbl_categoria=tk.Label(izquierda,text="",bg="#181818",fg="#BFBFBF",font=("Segoe UI",9),anchor="w")
        self.lbl_categoria.pack(anchor="w",pady=(2,0))

        self.lbl_estado=tk.Label(izquierda,text="",bg="#181818",fg="#62D962",font=("Segoe UI",9,"bold"),anchor="w")
        self.lbl_estado.pack(anchor="w")

        self.btn_detalle=tk.Button(self.info,text="📖 Ver detalles",bg="#2B5D91",fg="white",activebackground="#3877B7",activeforeground="white",cursor="hand2",relief="flat",bd=0,padx=18,pady=8,command=self._abrir_detalle)
        self.btn_detalle.pack(side="right",padx=18)

        panel=tk.Frame(cont,bg=c("bg_principal"))
        panel.grid(row=0,column=1,sticky="nsew")
        panel.grid_columnconfigure(0,weight=1)
        panel.grid_rowconfigure(0,weight=1)
        panel.grid_rowconfigure(1,weight=1)

        self.lbl_derecha1=tk.Label(panel,bg=c("bg_card"),bd=0,cursor="hand2")
        self.lbl_derecha1.grid(row=0,column=0,sticky="nsew",pady=(0,4))
        self.lbl_derecha1.bind("<Button-1>",lambda e:self._abrir_detalle(1))

        self.lbl_derecha2=tk.Label(panel,bg=c("bg_card"),bd=0,cursor="hand2")
        self.lbl_derecha2.grid(row=1,column=0,sticky="nsew",pady=(4,0))
        self.lbl_derecha2.bind("<Button-1>",lambda e:self._abrir_detalle(2))
    
    def _mostrar_libro(self):
        if not self.libros:
            return

        self.update_idletasks()

        total = len(self.libros)

        libro_principal = self.libros[self.indice]
        libro2 = self.libros[(self.indice + 1) % total]
        libro3 = self.libros[(self.indice + 2) % total]

        # Cargar imágenes
        self._poner(self.lbl_imagen, libro_principal)
        self._poner(self.lbl_derecha1, libro2)
        self._poner(self.lbl_derecha2, libro3)

        # Información del banner principal
        self.lbl_titulo.config(
            text=f"📚 {libro_principal.get('titulo', '')}"
        )

        self.lbl_autor.config(
            text=f"👤 {libro_principal.get('autor', 'Autor desconocido')}"
        )

        categoria = libro_principal.get("categoria", "General")

        self.lbl_categoria.config(
            text=f"🏷 {categoria}"
        )

        if libro_principal.get("disponible", True):
            self.lbl_estado.config(
                text="🟢 Disponible",
                fg="#5FD35F"
            )
        else:
            self.lbl_estado.config(
                text="🔴 Prestado",
                fg="#FF5C5C"
            )
    
    def _poner(self, label, libro):
        ruta = libro.get("banner") or libro.get("imagen_portada", "")
        try:
            self.update_idletasks()

            w = label.winfo_width()
            h = label.winfo_height()

            if w < 50 or h < 50:
                return

            img = Image.open(ruta)
            img = ImageOps.fit(img, (w, h), Image.Resampling.LANCZOS)
            radio = 18
            mascara = Image.new("L", (w, h), 0)
            dibujar = ImageDraw.Draw(mascara)

            dibujar.rounded_rectangle((0, 0, w, h), radius=radio, fill=255)
            img.putalpha(mascara)

            foto = ImageTk.PhotoImage(img)
            label.configure(image=foto, text="")
            label.image = foto
        except Exception:
            label.configure(
                image="",
                text=libro.get("titulo", ""),
                font=fuente("titulo"),
                fg="white",
            )

    def _siguiente(self):
        if not self.winfo_exists() or not self.libros:
            return
        self.indice = (self.indice + 1) % len(self.libros)
        self._mostrar_libro()
        self._after_id = self.after(5000, self._siguiente)

    def _abrir_detalle(self, offset=0):
        if self.callback and self.libros:
            libro = self.libros[(self.indice + offset) % len(self.libros)]
            self.callback(libro)

    def destroy(self):
        if self._after_id:
            try:
                self.after_cancel(self._after_id)
            except Exception:
                pass
        super().destroy()
