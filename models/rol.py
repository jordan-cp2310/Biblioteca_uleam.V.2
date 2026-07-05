from dataclasses import dataclass, field
from typing import List

@dataclass
class Rol:
    id: str
    nombre: str
    descripcion: str
    permisos: List[str] = field(default_factory=list)
    activo: bool = True
    color: str = '#3498db'
    icono: str = ''

    def to_dict(self) -> dict:
        return {'id': self.id, 'nombre': self.nombre, 'descripcion': self.descripcion, 'permisos': self.permisos, 'activo': self.activo, 'color': self.color, 'icono': self.icono}

    @classmethod
    def from_dict(cls, data: dict) -> 'Rol':
        return cls(id=data.get('id', ''), nombre=data.get('nombre', ''), descripcion=data.get('descripcion', ''), permisos=data.get('permisos', []), activo=data.get('activo', True), color=data.get('color', '#3498db'), icono=data.get('icono', ''))

    def tiene_permiso(self, permiso: str) -> bool:
        return permiso in self.permisos or 'todos' in self.permisos

    def agregar_permiso(self, permiso: str):
        if permiso not in self.permisos:
            self.permisos.append(permiso)

    def quitar_permiso(self, permiso: str):
        if permiso in self.permisos:
            self.permisos.remove(permiso)

    def __str__(self) -> str:
        return f'[{self.id}] {self.nombre} - {len(self.permisos)} permisos'
ROLES_DEFAULT = [Rol(id='admin', nombre='Administrador del Sistema', descripcion='Acceso total al sistema. Gestiona configuración, backups, roles y auditoría.', permisos=['todos'], color='#c0392b', icono='👑'), Rol(id='director', nombre='Director DISSEB', descripcion='Director de la Dirección del Sistema de Servicios Bibliotecarios ULEAM. Supervisión general, reportes institucionales, auditoría y decisiones estratégicas.', permisos=['ver_libros', 'ver_usuarios', 'ver_prestamos', 'ver_multas', 'condonar_multa', 'ver_reportes', 'exportar_reportes', 'ver_estadisticas', 'ver_auditoria', 'ver_configuracion', 'gestionar_roles'], color='#1a5276', icono='🏛️'), Rol(id='bibliotecario', nombre='Bibliotecólogo / Documentalista', descripcion='Técnico especializado en bibliotecología y documentación. Gestiona catálogo, préstamos, devoluciones, catalogación y atención a usuarios.', permisos=['ver_libros', 'agregar_libro', 'editar_libro', 'gestionar_catalogacion', 'ver_usuarios', 'agregar_usuario', 'editar_usuario', 'ver_prestamos', 'crear_prestamo', 'devolver_prestamo', 'renovar_prestamo', 'ver_multas', 'registrar_pago', 'ver_reportes', 'exportar_reportes', 'ver_estadisticas', 'gestionar_reservas'], color='#1e8bc3', icono='📚'), Rol(id='tecnico_biblioteca', nombre='Técnico de Biblioteca', descripcion='Personal técnico de apoyo en circulación. Registra devoluciones, procesa pagos, atiende consultas. Sin acceso al catálogo.', permisos=['ver_libros', 'ver_usuarios', 'ver_prestamos', 'devolver_prestamo', 'renovar_prestamo', 'ver_multas', 'registrar_pago', 'ver_estadisticas'], color='#2980b9', icono='🔧'), Rol(id='oficinista', nombre='Oficinista / Secretaria', descripcion='Personal administrativo de la DISSEB. Gestiona registros de usuarios, apoya en trámites y genera reportes básicos.', permisos=['ver_libros', 'ver_usuarios', 'agregar_usuario', 'editar_usuario', 'ver_prestamos', 'ver_multas', 'ver_reportes'], color='#7f8c8d', icono='🗂️'), Rol(id='docente', nombre='Docente ULEAM', descripcion='Profesor universitario de la ULEAM. Hasta 8 libros, plazo 30 días, renovación hasta 3 veces y gestión de reservas.', permisos=['ver_libros', 'ver_mis_prestamos', 'solicitar_prestamo', 'renovar_prestamo', 'ver_mis_multas', 'gestionar_reservas'], color='#8e44ad', icono='🎓'), Rol(id='estudiante', nombre='Estudiante ULEAM', descripcion='Estudiante matriculado en cualquier carrera de la ULEAM. Hasta 3 libros, plazo 14 días. Puede ver sus préstamos y multas.', permisos=['ver_libros', 'ver_mis_prestamos', 'solicitar_prestamo', 'ver_mis_multas'], color='#27ae60', icono='🎒'), Rol(id='investigador', nombre='Investigador / Posgrado', descripcion='Docente investigador o estudiante de posgrado. Acceso a sala de investigación, recursos digitales y reserva de material especializado.', permisos=['ver_libros', 'ver_mis_prestamos', 'solicitar_prestamo', 'renovar_prestamo', 'ver_mis_multas', 'gestionar_reservas', 'ver_estadisticas'], color='#d35400', icono='🔬'), Rol(id='auxiliar_servicios', nombre='Auxiliar de Servicios', descripcion='Personal de apoyo general (limpieza, mensajería, etc.). Solo puede consultar el catálogo de libros disponibles.', permisos=['ver_libros'], color='#95a5a6', icono='🤝')]
