import sys
import os
import subprocess
from pathlib import Path
ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT))
BANNER = '\n╔══════════════════════════════════════════════════════════════╗\n║        SISTEMA DE GESTIÓN DE BIBLIOTECA — INSTALADOR        ║\n╚══════════════════════════════════════════════════════════════╝\n'

def verificar_python():
    v = sys.version_info
    if v < (3, 8):
        print(f'❌ Python {v.major}.{v.minor} no soportado. Se requiere Python 3.8+')
        sys.exit(1)
    print(f'✅ Python {v.major}.{v.minor}.{v.micro}')

def verificar_tkinter():
    try:
        import tkinter
        print('✅ tkinter disponible')
        return True
    except ImportError:
        print('❌ tkinter no disponible')
        if sys.platform.startswith('linux'):
            print('   Instala con: sudo apt-get install python3-tk')
        elif sys.platform == 'darwin':
            print('   Instala con: brew install python-tk')
        return False

def instalar_dependencias():
    req = ROOT / 'requirements.txt'
    if not req.exists():
        print('⚠ requirements.txt no encontrado')
        return
    print('\n📦 Instalando dependencias opcionales...')
    try:
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', str(req), '--quiet'], check=True)
        print('✅ Dependencias instaladas')
    except subprocess.CalledProcessError:
        print('⚠ Algunas dependencias no se pudieron instalar (no crítico)')

def crear_directorios():
    dirs = [ROOT / 'datos', ROOT / 'reportes', ROOT / 'backups', ROOT / 'assets' / 'iconos', ROOT / 'assets' / 'temas', ROOT / 'assets' / 'sonidos']
    print('\n📁 Creando directorios...')
    for d in dirs:
        d.mkdir(parents=True, exist_ok=True)
        print(f'  ✅ {d.relative_to(ROOT)}')

def inicializar_datos():
    print('\n🗄 Inicializando datos...')
    try:
        from core.roles import inicializar_roles
        from core.usuarios import inicializar_admin
        from services.config import guardar_configuracion, CONFIG_DEFAULT, ARCHIVOS
        from services.archivos import leer_json, escribir_json
        inicializar_roles()
        print('  ✅ Roles inicializados')
        creado = inicializar_admin()
        if creado:
            print('  ✅ Usuario admin creado (admin / Admin1234)')
        else:
            print('  ✅ Usuario admin ya existente')
        for nombre, ruta in ARCHIVOS.items():
            if not ruta.exists():
                if nombre == 'configuracion':
                    guardar_configuracion(CONFIG_DEFAULT)
                else:
                    escribir_json(ruta, [])
                print(f'  ✅ {ruta.name} creado')
    except Exception as e:
        print(f'  ❌ Error inicializando datos: {e}')
        import traceback
        traceback.print_exc()

def crear_acceso_directo():
    if sys.platform == 'win32':
        bat = ROOT / 'Biblioteca.bat'
        bat.write_text(f'@echo off\npython "{ROOT / 'main.py'}"\npause\n')
        print(f'\n✅ Acceso directo creado: {bat.name}')
    else:
        sh = ROOT / 'biblioteca.sh'
        sh.write_text(f'#!/bin/bash\ncd "{ROOT}"\npython3 main.py\n')
        sh.chmod(493)
        print(f'\n✅ Script de lanzamiento: {sh.name}')

def resumen_instalacion():
    print('\n' + '=' * 60)
    print('   INSTALACIÓN COMPLETADA')
    print('=' * 60)
    print(f'  Directorio: {ROOT}')
    print(f'  Python:     {sys.version.split()[0]}')
    print()
    print('  Para iniciar el sistema:')
    if sys.platform == 'win32':
        print('    python main.py')
        print('    — o doble clic en Biblioteca.bat')
    else:
        print('    python3 main.py')
        print('    — o ejecutar: ./biblioteca.sh')
    print()
    print('  Credenciales iniciales:')
    print('    Usuario:    admin')
    print('    Contraseña: Admin1234')
    print()
    print('  ⚠ Cambia la contraseña del admin después del primer login.')
    print('=' * 60)

def main():
    print(BANNER)
    print('1. Verificando Python...')
    verificar_python()
    print('\n2. Verificando tkinter...')
    tk_ok = verificar_tkinter()
    if not tk_ok:
        resp = input('\n¿Continuar de todas formas? (s/N): ').strip().lower()
        if resp != 's':
            sys.exit(0)
    print('\n3. Instalando dependencias...')
    instalar_dependencias()
    print('\n4. Preparando directorios...')
    crear_directorios()
    print('\n5. Inicializando datos...')
    inicializar_datos()
    print('\n6. Creando acceso directo...')
    crear_acceso_directo()
    resumen_instalacion()
if __name__ == '__main__':
    main()
