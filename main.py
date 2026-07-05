import sys
import os

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)


def verificar_dependencias():
    dependencias = {'tkinter': 'Interfaz gráfica (incluido con Python estándar)'}
    opcionales = {
        'ttkbootstrap': 'UI moderna Bootstrap (pip install ttkbootstrap)',
        'reportlab': 'Generación de PDFs (pip install reportlab)',
    }
    faltantes = []
    for modulo, descripcion in dependencias.items():
        try:
            __import__(modulo)
        except ImportError:
            faltantes.append(f'  ✗ {modulo}: {descripcion}')
    if faltantes:
        print('❌ Dependencias críticas faltantes:')
        for f in faltantes:
            print(f)
        sys.exit(1)
    print('✅ Dependencias críticas OK')
    for modulo, descripcion in opcionales.items():
        try:
            __import__(modulo)
            print(f'  ✓ {modulo} disponible')
        except ImportError:
            print(f'  ⚠ {modulo} no instalado (opcional): {descripcion}')


def inicializar_sistema():
    print('\n🚀 Iniciando Sistema de Biblioteca...')
    from pathlib import Path
    directorios = [
        Path(ROOT_DIR) / 'datos',
        Path(ROOT_DIR) / 'reportes',
        Path(ROOT_DIR) / 'backups',
        Path(ROOT_DIR) / 'assets' / 'iconos',
        Path(ROOT_DIR) / 'assets' / 'temas',
        Path(ROOT_DIR) / 'assets' / 'sonidos',
        Path(ROOT_DIR) / 'assets' / 'fonts',
    ]
    for d in directorios:
        d.mkdir(parents=True, exist_ok=True)
    from core.roles import inicializar_roles
    inicializar_roles()
    print('  ✓ Roles inicializados')
    from core.usuarios import inicializar_admin
    creado = inicializar_admin()
    if creado:
        print('  ✓ Usuario admin creado (admin / Admin1234)')
    else:
        print('  ✓ Usuario admin existente')
    from services.backup import backup_automatico_si_necesario
    if backup_automatico_si_necesario():
        print('  ✓ Backup automático creado')
    from gui.estilos import cargar_tema
    cargar_tema()
    print('  ✓ Tema visual cargado')
    print('✅ Sistema inicializado correctamente\n')


def iniciar_aplicacion():
    # ── Intentar ttkbootstrap primero ────────────────────────────────────────
    try:
        import ttkbootstrap as ttkb
        from gui.estilos import (
            TEMAS_BOOTSTRAP, obtener_tema_actual,
            aplicar_estilos_ttk, registrar_style, cargar_fa_font,
        )
        tema_nombre   = obtener_tema_actual()
        tema_bootstrap = TEMAS_BOOTSTRAP.get(tema_nombre, 'litera')
        root  = ttkb.Window(themename=tema_bootstrap)
        style = root.style
        registrar_style(style)
        aplicar_estilos_ttk(style)
        cargar_fa_font(root)
        print(f'  ✓ ttkbootstrap activo — tema: {tema_bootstrap}')
    except Exception as e:
        # Fallback a tkinter puro
        import tkinter as tk
        from tkinter import ttk
        print(f'  ⚠ ttkbootstrap no disponible ({e}), usando tkinter puro')
        root = tk.Tk()
        style = ttk.Style(root)
        from gui.estilos import aplicar_estilos_ttk, registrar_style
        registrar_style(style)
        aplicar_estilos_ttk(style)

    root.withdraw()
    root.title('Biblioteca — Root')
    estado = {'login': None, 'dashboard': None}

    def mostrar_login():
        if estado['dashboard'] and estado['dashboard'].winfo_exists():
            estado['dashboard'].destroy()
            estado['dashboard'] = None
        from gui.login_window import LoginWindow
        login = LoginWindow(root, on_login_exitoso=on_login_exitoso)
        estado['login'] = login
        login.deiconify()
        login.focus_set()

    def on_login_exitoso(usuario_data: dict):
        if estado['login'] and estado['login'].winfo_exists():
            estado['login'].withdraw()
        from gui.dashboard import Dashboard

        def on_logout():
            mostrar_login()

        dash = Dashboard(root, on_logout=on_logout)
        estado['dashboard'] = dash
        dash.deiconify()
        dash.focus_set()

    mostrar_login()
    root.mainloop()


def main():
    print('=' * 60)
    print('   📚 SISTEMA DE GESTIÓN DE BIBLIOTECA v1.0')
    print('=' * 60)
    verificar_dependencias()
    inicializar_sistema()
    try:
        iniciar_aplicacion()
    except KeyboardInterrupt:
        print('\n\n👋 Sistema cerrado por el usuario.')
    except Exception as e:
        import traceback
        print(f'\n❌ Error crítico: {e}')
        traceback.print_exc()
        sys.exit(1)
    print('\n✅ Sistema cerrado correctamente.')


if __name__ == '__main__':
    main()