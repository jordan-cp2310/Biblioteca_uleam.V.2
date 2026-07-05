from dataclasses import dataclass, field
from typing import Optional
from datetime import datetime, timedelta

@dataclass
class Prestamo:
    id: str
    libro_id: str
    usuario_id: str
    fecha_prestamo: str
    fecha_vencimiento: str
    fecha_devolucion: str = ''
    estado: str = 'activo'
    renovaciones: int = 0
    max_renovaciones: int = 2
    notas: str = ''
    bibliotecario_id: str = ''
    multa_generada: bool = False
    multa_id: str = ''

    def to_dict(self) -> dict:
        return {'id': self.id, 'libro_id': self.libro_id, 'usuario_id': self.usuario_id, 'fecha_prestamo': self.fecha_prestamo, 'fecha_vencimiento': self.fecha_vencimiento, 'fecha_devolucion': self.fecha_devolucion, 'estado': self.estado, 'renovaciones': self.renovaciones, 'max_renovaciones': self.max_renovaciones, 'notas': self.notas, 'bibliotecario_id': self.bibliotecario_id, 'multa_generada': self.multa_generada, 'multa_id': self.multa_id}

    @classmethod
    def from_dict(cls, data: dict) -> 'Prestamo':
        return cls(id=data.get('id', ''), libro_id=data.get('libro_id', ''), usuario_id=data.get('usuario_id', ''), fecha_prestamo=data.get('fecha_prestamo', ''), fecha_vencimiento=data.get('fecha_vencimiento', ''), fecha_devolucion=data.get('fecha_devolucion', ''), estado=data.get('estado', 'activo'), renovaciones=data.get('renovaciones', 0), max_renovaciones=data.get('max_renovaciones', 2), notas=data.get('notas', ''), bibliotecario_id=data.get('bibliotecario_id', ''), multa_generada=data.get('multa_generada', False), multa_id=data.get('multa_id', ''))

    def esta_vencido(self) -> bool:
        if self.estado == 'devuelto':
            return False
        try:
            vencimiento = datetime.fromisoformat(self.fecha_vencimiento)
            return datetime.now() > vencimiento
        except ValueError:
            return False

    def dias_retraso(self) -> int:
        if not self.esta_vencido():
            return 0
        try:
            vencimiento = datetime.fromisoformat(self.fecha_vencimiento)
            fecha_ref = datetime.now() if not self.fecha_devolucion else datetime.fromisoformat(self.fecha_devolucion)
            delta = fecha_ref - vencimiento
            return max(0, delta.days)
        except ValueError:
            return 0

    def puede_renovar(self) -> bool:
        return self.renovaciones < self.max_renovaciones and self.estado == 'activo' and (not self.esta_vencido())

    def __str__(self) -> str:
        return f'[{self.id}] Libro: {self.libro_id} | Usuario: {self.usuario_id} | Estado: {self.estado}'
