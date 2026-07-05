# 📚 Sistema de Gestión de Biblioteca

Sistema completo de gestión de biblioteca desarrollado en **Python + Tkinter**, con persistencia en archivos JSON, roles y permisos, reportes PDF, backups automáticos y notificaciones.

---

## 🚀 Inicio Rápido

```bash
# 1. Clonar o descomprimir el proyecto
cd biblioteca

# 2. Instalar dependencias opcionales
pip install -r requirements.txt

# 3. Ejecutar
python main.py
```

**Credenciales por defecto:**
| Usuario | Contraseña | Rol |
|---------|-----------|-----|
| `admin` | `Admin1234` | Administrador |

---

## 📁 Estructura del Proyecto

```
biblioteca/
├── main.py                  # Punto de entrada
├── core/                    # Lógica de negocio
│   ├── libros.py            # CRUD de libros
│   ├── usuarios.py          # CRUD de usuarios
│   ├── prestamos.py         # Gestión de préstamos
│   ├── multas.py            # Gestión de multas
│   ├── reportes.py          # Generación de PDFs
│   ├── autenticacion.py     # Login / sesiones
│   ├── roles.py             # Gestión de roles
│   ├── permisos.py          # Control de acceso
│   ├── notificaciones.py    # Sistema de alertas
│   ├── estadisticas.py      # Métricas y KPIs
│   └── auditoria.py         # Registro de eventos
├── gui/                     # Interfaz gráfica (Tkinter)
│   ├── login_window.py      # Pantalla de login
│   ├── dashboard.py         # Ventana principal
│   ├── libros_window.py     # Módulo libros
│   ├── usuarios_window.py   # Módulo usuarios
│   ├── prestamos_window.py  # Módulo préstamos
│   ├── multas_window.py     # Módulo multas
│   ├── reportes_window.py   # Centro de reportes
│   ├── configuracion_window.py # Configuración + Backups
│   ├── componentes.py       # Widgets reutilizables
│   ├── estilos.py           # Temas y colores
│   └── animaciones.py       # Efectos visuales
├── models/                  # Modelos de datos
│   ├── libro.py
│   ├── usuario.py
│   ├── prestamo.py
│   ├── multa.py
│   └── rol.py
├── services/                # Servicios de soporte
│   ├── archivos.py          # Persistencia JSON
│   ├── validaciones.py      # Validaciones de datos
│   ├── seguridad.py         # Hash, tokens, sesiones
│   ├── recursividad.py      # Algoritmos recursivos
│   ├── estanterias.py       # Gestión de ubicaciones
│   ├── backup.py            # Backups ZIP
│   ├── logs.py              # Sistema de logs
│   ├── config.py            # Configuración global
│   └── correo.py            # Notificaciones SMTP
├── datos/                   # Persistencia JSON
│   ├── libros.json
│   ├── usuarios.json
│   ├── prestamos.json
│   ├── multas.json
│   ├── roles.json
│   ├── logs.json
│   └── configuracion.json
├── reportes/                # PDFs y CSVs generados
├── backups/                 # Backups automáticos ZIP
├── assets/                  # Recursos visuales
│   ├── temas/               # Temas JSON (light/dark)
│   ├── iconos/
│   └── sonidos/
├── requirements.txt
├── .gitignore
└── README.md
```

---

## 🔐 Roles y Permisos

| Rol | Descripción | Acceso |
|-----|------------|--------|
| **Administrador** | Control total del sistema | Todo |
| **Bibliotecario** | Operaciones del día a día | Libros, Préstamos, Multas, Usuarios, Reportes |
| **Cliente** | Consulta personal | Ver libros, sus préstamos y multas |

---

## ✨ Funcionalidades

### 📚 Libros
- Catálogo completo con búsqueda y filtros
- Gestión de estanterías (ej: `A-01-03`)
- Sugerencia automática de ubicación por categoría
- Ordenamiento con **Merge Sort recursivo**

### 🔄 Préstamos
- Creación, devolución y renovación
- Control de límites por usuario
- Detección automática de vencimientos
- Notificaciones de alerta

### ⚠️ Multas
- Cálculo automático al devolver tarde
- Días de gracia configurables
- Pago y condonación con registro de método
- Resumen financiero en tiempo real

### 📊 Reportes
- Exportación PDF con `reportlab` (o TXT si no está instalado)
- Exportación CSV de todos los módulos
- Estadísticas: top libros, tasa de devolución, distribución por categoría

### 💾 Backups
- Backup manual y automático (configurable)
- Restauración segura con backup previo automático
- Limpieza de backups antiguos

### 🎨 Interfaz
- Tema **claro y oscuro** intercambiable
- Notificaciones **toast** y **bandeja de entrada**
- Animaciones: fade-in, counters animados, spinners de carga
- Tablas con búsqueda integrada, ordenamiento y colores alternos

---

## ⚙️ Configuración

Toda la configuración se gestiona desde la GUI en **⚙️ Configuración**, incluyendo:

- Datos de la biblioteca
- Parámetros de préstamos y multas
- Seguridad (intentos de login, timeout de sesión)
- Configuración SMTP para notificaciones por email
- Backup automático

---

## 🛠️ Dependencias

| Paquete | Uso | Estado |
|---------|-----|--------|
| `tkinter` | Interfaz gráfica | ✅ Incluido en Python |
| `reportlab` | Generación de PDF | ⚠️ Opcional |
| `smtplib` | Envío de emails | ✅ Incluido en Python |
| `zipfile` | Backups | ✅ Incluido en Python |

```bash
pip install reportlab   # Para reportes PDF completos
```

---

## 🧪 Algoritmos Implementados

- **Merge Sort recursivo** — ordenamiento de libros y usuarios
- **Búsqueda binaria recursiva** — búsqueda eficiente en listas ordenadas
- **Filtrado recursivo** — aplicación en cascada de filtros
- **Árbol de categorías** — organización jerárquica del catálogo
- **Suma/máximo recursivo** — estadísticas sobre colecciones

---

## 📝 Licencia

Proyecto educativo de código abierto. Libre para uso y modificación.
