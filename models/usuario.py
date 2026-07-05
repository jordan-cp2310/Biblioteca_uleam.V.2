from dataclasses import dataclass, field
from typing import Optional
from datetime import datetime

@dataclass
class Usuario:
    id: str
    nombre: str
    apellido: str
    email: str
    telefono: str
    direccion: str
    rol: str
    username: str
    password_hash: str
    activo: bool = True
    fecha_registro: str = field(default_factory=lambda: datetime.now().isoformat())
    ultimo_acceso: str = ''
    prestamos_activos: int = 0
    total_prestamos: int = 0
    multas_pendientes: float = 0.0
    avatar: str = ''
    notas: str = ''

    def to_dict(self) -> dict:
        return {'id': self.id, 'nombre': self.nombre, 'apellido': self.apellido, 'email': self.email, 'telefono': self.telefono, 'direccion': self.direccion, 'rol': self.rol, 'username': self.username, 'password_hash': self.password_hash, 'activo': self.activo, 'fecha_registro': self.fecha_registro, 'ultimo_acceso': self.ultimo_acceso, 'prestamos_activos': self.prestamos_activos, 'total_prestamos': self.total_prestamos, 'multas_pendientes': self.multas_pendientes, 'avatar': self.avatar, 'notas': self.notas}

    @classmethod
    def from_dict(cls, data: dict) -> 'Usuario':
        return cls(id=data.get('id', ''), nombre=data.get('nombre', ''), apellido=data.get('apellido', ''), email=data.get('email', ''), telefono=data.get('telefono', ''), direccion=data.get('direccion', ''), rol=data.get('rol', 'cliente'), username=data.get('username', ''), password_hash=data.get('password_hash', ''), activo=data.get('activo', True), fecha_registro=data.get('fecha_registro', datetime.now().isoformat()), ultimo_acceso=data.get('ultimo_acceso', ''), prestamos_activos=data.get('prestamos_activos', 0), total_prestamos=data.get('total_prestamos', 0), multas_pendientes=data.get('multas_pendientes', 0.0), avatar=data.get('avatar', ''), notas=data.get('notas', ''))

    @property
    def nombre_completo(self) -> str:
        return f'{self.nombre} {self.apellido}'

    def tiene_multas(self) -> bool:
        return self.multas_pendientes > 0

    def puede_prestar(self) -> bool:
        return self.activo and (not self.tiene_multas()) and (self.prestamos_activos < 5)

    def __str__(self) -> str:
        return f'[{self.id}] {self.nombre_completo} ({self.username}) - {self.rol}'
