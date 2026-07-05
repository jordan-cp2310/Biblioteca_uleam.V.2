from dataclasses import dataclass, field
from datetime import datetime

@dataclass
class Multa:
    id: str
    prestamo_id: str
    usuario_id: str
    libro_id: str
    dias_retraso: int
    monto_por_dia: float
    monto_total: float
    estado: str = 'pendiente'
    fecha_generacion: str = field(default_factory=lambda: datetime.now().isoformat())
    fecha_pago: str = ''
    metodo_pago: str = ''
    observaciones: str = ''
    procesado_por: str = ''

    def to_dict(self) -> dict:
        return {'id': self.id, 'prestamo_id': self.prestamo_id, 'usuario_id': self.usuario_id, 'libro_id': self.libro_id, 'dias_retraso': self.dias_retraso, 'monto_por_dia': self.monto_por_dia, 'monto_total': self.monto_total, 'estado': self.estado, 'fecha_generacion': self.fecha_generacion, 'fecha_pago': self.fecha_pago, 'metodo_pago': self.metodo_pago, 'observaciones': self.observaciones, 'procesado_por': self.procesado_por}

    @classmethod
    def from_dict(cls, data: dict) -> 'Multa':
        return cls(id=data.get('id', ''), prestamo_id=data.get('prestamo_id', ''), usuario_id=data.get('usuario_id', ''), libro_id=data.get('libro_id', ''), dias_retraso=data.get('dias_retraso', 0), monto_por_dia=data.get('monto_por_dia', 0.5), monto_total=data.get('monto_total', 0.0), estado=data.get('estado', 'pendiente'), fecha_generacion=data.get('fecha_generacion', datetime.now().isoformat()), fecha_pago=data.get('fecha_pago', ''), metodo_pago=data.get('metodo_pago', ''), observaciones=data.get('observaciones', ''), procesado_por=data.get('procesado_por', ''))

    def esta_pagada(self) -> bool:
        return self.estado in ('pagada', 'condonada')

    def __str__(self) -> str:
        return f'[{self.id}] Usuario: {self.usuario_id} | Monto: ${self.monto_total:.2f} | Estado: {self.estado}'
