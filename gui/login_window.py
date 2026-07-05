"""
login_window.py — Login con identidad visual ULEAM
Colores institucionales: Azul ULEAM #003876 / #0057a8, Dorado #c8a951
"""
import tkinter as tk
from tkinter import ttk
from typing import Callable
from gui.estilos import c, fuente, cargar_tema, fa_text, TTKBOOTSTRAP_OK
from gui.animaciones import fadeIn, AnimacionCarga
from core.autenticacion import iniciar_sesion

# ── Identidad ULEAM ──────────────────────────────────────────────────────────
ULEAM_AZUL       = "#003876"   # azul marino institucional
ULEAM_AZUL_MED   = "#0057a8"   # azul medio
ULEAM_AZUL_CLARO = "#1a6fc4"   # azul claro / hover
ULEAM_DORADO     = "#c8a951"   # dorado institucional
ULEAM_DORADO_CLR = "#e0c06a"   # dorado claro
ULEAM_BLANCO     = "#ffffff"
ULEAM_GRIS_BG    = "#f4f6f9"   # fondo gris muy suave
ULEAM_GRIS_TXT   = "#4a5568"   # texto secundario
ULEAM_BORDE      = "#d1d9e6"


class LoginWindow(tk.Toplevel):

    def __init__(self, master: tk.Tk, on_login_exitoso: Callable):
        super().__init__(master)
        self._callback = on_login_exitoso
        cargar_tema()
        self.title("Biblioteca ULEAM — DISSEB")
        self.resizable(False, False)
        self.configure(bg=ULEAM_GRIS_BG)
        self.protocol("WM_DELETE_WINDOW", self._salir)
        self._centrar()
        self._construir_ui()
        fadeIn(self, duracion_ms=400)
        self.bind("<Return>", lambda e: self._login())

    def _centrar(self):
        w, h = 460, 660
        self.update_idletasks()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        self.geometry(f"{w}x{h}+{(sw - w) // 2}+{(sh - h) // 2}")

    def _construir_ui(self):
        # ╔══════════════════════════════════╗
        # ║      HEADER  ULEAM              ║  azul marino + franja dorada
        # ╚══════════════════════════════════╝
        header = tk.Frame(self, bg=ULEAM_AZUL)
        header.pack(fill="x")

        # Franja dorada superior
        tk.Frame(header, bg=ULEAM_DORADO, height=5).pack(fill="x")

        contenido_header = tk.Frame(header, bg=ULEAM_AZUL, pady=22)
        contenido_header.pack(fill="x")

        # Logo texto ULEAM
        tk.Label(
            contenido_header,
            text="ULEAM",
            font=("Segoe UI", 28, "bold"),
            bg=ULEAM_AZUL,
            fg=ULEAM_DORADO,
        ).pack()

        tk.Label(
            contenido_header,
            text="Sistema de Biblioteca",
            font=("Segoe UI", 13, "bold"),
            bg=ULEAM_AZUL,
            fg=ULEAM_BLANCO,
        ).pack(pady=(2, 0))

        tk.Label(
            contenido_header,
            text="DISSEB — Universidad Laica Eloy Alfaro de Manabí",
            font=("Segoe UI", 9),
            bg=ULEAM_AZUL,
            fg="#a8c4e0",
        ).pack(pady=(3, 4))

        # Franja dorada inferior del header
        tk.Frame(header, bg=ULEAM_DORADO, height=3).pack(fill="x")

        # ╔══════════════════════════════════╗
        # ║      CARD  FORMULARIO           ║
        # ╚══════════════════════════════════╝
        card = tk.Frame(self, bg=ULEAM_BLANCO, padx=36, pady=28)
        card.pack(fill="both", expand=True, padx=24, pady=18)

        # Título formulario con acento dorado
        titulo_frame = tk.Frame(card, bg=ULEAM_BLANCO)
        titulo_frame.pack(fill="x", pady=(0, 18))
        tk.Frame(titulo_frame, bg=ULEAM_DORADO, width=4).pack(side="left", fill="y", padx=(0, 10))
        tk.Label(
            titulo_frame,
            text="Iniciar Sesión",
            font=("Segoe UI", 14, "bold"),
            bg=ULEAM_BLANCO,
            fg=ULEAM_AZUL,
        ).pack(side="left", anchor="w")

        # ── Campo: Usuario ───────────────────────────────────────────────────
        tk.Label(
            card, text="Usuario o Email ULEAM",
            font=("Segoe UI", 9, "bold"),
            bg=ULEAM_BLANCO, fg=ULEAM_AZUL,
        ).pack(anchor="w")

        frame_usr = tk.Frame(card, bg=ULEAM_BLANCO, highlightthickness=1,
                              highlightbackground=ULEAM_BORDE)
        frame_usr.pack(fill="x", pady=(4, 12))
        tk.Label(
            frame_usr, text=fa_text("user"),
            font=("Segoe UI", 11), bg=ULEAM_AZUL_MED, fg=ULEAM_BLANCO,
            padx=10, pady=6,
        ).pack(side="left")
        self._usuario_var = tk.StringVar()
        self._entry_usuario = tk.Entry(
            frame_usr, textvariable=self._usuario_var,
            font=fuente("normal"), bg=ULEAM_BLANCO, fg="#1a202c",
            bd=0, relief="flat", insertbackground=ULEAM_AZUL,
        )
        self._entry_usuario.pack(side="left", fill="x", expand=True, padx=8)
        self._entry_usuario.focus_set()
        # Efecto focus
        frame_usr.bind("<FocusIn>",  lambda e: frame_usr.config(highlightbackground=ULEAM_AZUL_MED))
        self._entry_usuario.bind("<FocusIn>",  lambda e: frame_usr.config(highlightbackground=ULEAM_AZUL_MED))
        self._entry_usuario.bind("<FocusOut>", lambda e: frame_usr.config(highlightbackground=ULEAM_BORDE))

        tk.Label(
            card,
            text=f"{fa_text('info')}  Usa tu email: e1313062653@uleam.edu.ec",
            font=("Segoe UI", 8), bg=ULEAM_BLANCO, fg=ULEAM_AZUL_CLARO,
        ).pack(anchor="w", pady=(0, 10))

        # ── Campo: Contraseña ────────────────────────────────────────────────
        tk.Label(
            card, text="Contraseña",
            font=("Segoe UI", 9, "bold"),
            bg=ULEAM_BLANCO, fg=ULEAM_AZUL,
        ).pack(anchor="w")

        frame_pass = tk.Frame(card, bg=ULEAM_BLANCO, highlightthickness=1,
                               highlightbackground=ULEAM_BORDE)
        frame_pass.pack(fill="x", pady=(4, 6))
        tk.Label(
            frame_pass, text=fa_text("lock"),
            font=("Segoe UI", 11), bg=ULEAM_AZUL_MED, fg=ULEAM_BLANCO,
            padx=10, pady=6,
        ).pack(side="left")
        self._pass_var = tk.StringVar()
        self._entry_pass = tk.Entry(
            frame_pass, textvariable=self._pass_var,
            font=fuente("normal"), bg=ULEAM_BLANCO, fg="#1a202c",
            bd=0, relief="flat", show="*", insertbackground=ULEAM_AZUL,
        )
        self._entry_pass.pack(side="left", fill="x", expand=True, padx=8)
        self._entry_pass.bind("<FocusIn>",  lambda e: frame_pass.config(highlightbackground=ULEAM_AZUL_MED))
        self._entry_pass.bind("<FocusOut>", lambda e: frame_pass.config(highlightbackground=ULEAM_BORDE))
        self._mostrar_pass = False
        self._btn_ojo = tk.Button(
            frame_pass,
            text=fa_text("eye"),
            bg=ULEAM_BLANCO, fg=ULEAM_GRIS_TXT,
            activebackground=ULEAM_GRIS_BG,
            bd=0, padx=8, cursor="hand2",
            font=("Segoe UI", 11),
            command=self._toggle_password,
        )
        self._btn_ojo.pack(side="right")

        # Error label
        self._lbl_error = tk.Label(
            card, text="",
            font=("Segoe UI", 9), bg=ULEAM_BLANCO, fg="#dc3545",
            wraplength=370,
        )
        self._lbl_error.pack(pady=(4, 8))

        # ── Botón Ingresar ───────────────────────────────────────────────────
        btn_frame = tk.Frame(card, bg=ULEAM_BLANCO)
        btn_frame.pack(fill="x", pady=(0, 4))
        self._btn_login = tk.Button(
            btn_frame,
            text=f"{fa_text('sign_in')}   Ingresar al Sistema",
            font=("Segoe UI", 11, "bold"),
            bg=ULEAM_AZUL, fg=ULEAM_BLANCO,
            activebackground=ULEAM_AZUL_CLARO,
            activeforeground=ULEAM_BLANCO,
            bd=0, pady=10, cursor="hand2",
            relief="flat",
            command=self._login,
        )
        self._btn_login.pack(fill="x")
        self._btn_login.bind("<Enter>", lambda e: self._btn_login.config(bg=ULEAM_AZUL_CLARO))
        self._btn_login.bind("<Leave>", lambda e: self._btn_login.config(bg=ULEAM_AZUL))

        # ── Separador ────────────────────────────────────────────────────────
        sep = tk.Frame(card, bg=ULEAM_BORDE, height=1)
        sep.pack(fill="x", pady=(14, 10))

        # ── Info credenciales ────────────────────────────────────────────────
        info_frame = tk.Frame(card, bg=ULEAM_GRIS_BG, padx=12, pady=10,
                               highlightthickness=1, highlightbackground=ULEAM_BORDE)
        info_frame.pack(fill="x")

        tk.Label(
            info_frame, text="Accesos de prueba",
            font=("Segoe UI", 8, "bold"),
            bg=ULEAM_GRIS_BG, fg=ULEAM_AZUL,
        ).pack(anchor="w", pady=(0, 4))

        info_items = [
            (fa_text("graduation"), "Estudiante", "e1234567890@uleam.edu.ec"),
            (fa_text("user_tie"),   "Docente",    "apellido@uleam.edu.ec"),
            (fa_text("book"),       "Biblio.",    "email asignado (admin)"),
            (fa_text("crown"),      "Admin",      "admin / Admin1234"),
        ]
        for icono, rol, cred in info_items:
            fila = tk.Frame(info_frame, bg=ULEAM_GRIS_BG)
            fila.pack(fill="x", pady=1)
            tk.Label(fila, text=icono, font=("Segoe UI", 9),
                     bg=ULEAM_GRIS_BG, fg=ULEAM_AZUL_MED, width=2).pack(side="left")
            tk.Label(fila, text=rol, font=("Segoe UI", 8, "bold"),
                     bg=ULEAM_GRIS_BG, fg=ULEAM_AZUL, width=12, anchor="w").pack(side="left")
            tk.Label(fila, text=cred, font=("Segoe UI", 8),
                     bg=ULEAM_GRIS_BG, fg=ULEAM_GRIS_TXT).pack(side="left")

        # ── Footer ───────────────────────────────────────────────────────────
        tk.Frame(self, bg=ULEAM_DORADO, height=3).pack(fill="x", side="bottom")
        tk.Label(
            self,
            text="© DISSEB — Universidad Laica Eloy Alfaro de Manabí",
            font=("Segoe UI", 8), bg=ULEAM_GRIS_BG, fg=ULEAM_GRIS_TXT,
        ).pack(side="bottom", pady=(0, 4))

    def _toggle_password(self):
        self._mostrar_pass = not self._mostrar_pass
        self._entry_pass.config(show="" if self._mostrar_pass else "*")
        self._btn_ojo.config(text=fa_text("eye_slash" if self._mostrar_pass else "eye"))

    def _login(self):
        usuario  = self._usuario_var.get().strip()
        password = self._pass_var.get()
        self._lbl_error.config(text="")
        if not usuario or not password:
            self._lbl_error.config(
                text=f"{fa_text('warning')}  Ingresa tu usuario/email y contraseña."
            )
            return
        # Deshabilitar botón durante login
        self._btn_login.config(state="disabled", bg="#6c8ebf", text="Verificando...")
        self.update()
        carga = AnimacionCarga(self, "Verificando credenciales...")
        self.update()
        exito, mensaje, datos_usuario = iniciar_sesion(usuario, password)
        carga.detener()
        self._btn_login.config(
            state="normal", bg=ULEAM_AZUL,
            text=f"{fa_text('sign_in')}   Ingresar al Sistema"
        )
        if exito:
            self.withdraw()
            self._callback(datos_usuario)
        else:
            self._lbl_error.config(text=f"{fa_text('times')}  {mensaje}")
            self._entry_pass.delete(0, tk.END)
            from gui.animaciones import parpadeo
            parpadeo(self._entry_pass, veces=2, color_alt="#dc3545")

    def _salir(self):
        self.master.destroy()
