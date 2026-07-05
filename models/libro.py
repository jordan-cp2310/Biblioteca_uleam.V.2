from dataclasses import dataclass, field
from typing import Optional
from datetime import datetime

@dataclass
class Libro:
    id: str
    titulo: str
    autor: str
    isbn: str
    categoria: str
    editorial: str
    anio_publicacion: int
    cantidad_total: int
    cantidad_disponible: int
    ubicacion_estanteria: str = ''
    descripcion: str = ''
    idioma: str = 'Español'
    paginas: int = 0
    imagen_portada: str = ''
    fecha_registro: str = field(default_factory=lambda: datetime.now().isoformat())
    activo: bool = True

    def to_dict(self) -> dict:
        return {'id': self.id, 'titulo': self.titulo, 'autor': self.autor, 'isbn': self.isbn, 'categoria': self.categoria, 'editorial': self.editorial, 'anio_publicacion': self.anio_publicacion, 'cantidad_total': self.cantidad_total, 'cantidad_disponible': self.cantidad_disponible, 'ubicacion_estanteria': self.ubicacion_estanteria, 'descripcion': self.descripcion, 'idioma': self.idioma, 'paginas': self.paginas, 'imagen_portada': self.imagen_portada, 'fecha_registro': self.fecha_registro, 'activo': self.activo}

    @classmethod
    def from_dict(cls, data: dict) -> 'Libro':
        return cls(id=data.get('id', ''), titulo=data.get('titulo', ''), autor=data.get('autor', ''), isbn=data.get('isbn', ''), categoria=data.get('categoria', ''), editorial=data.get('editorial', ''), anio_publicacion=data.get('anio_publicacion', 0), cantidad_total=data.get('cantidad_total', 0), cantidad_disponible=data.get('cantidad_disponible', 0), ubicacion_estanteria=data.get('ubicacion_estanteria', ''), descripcion=data.get('descripcion', ''), idioma=data.get('idioma', 'Español'), paginas=data.get('paginas', 0), imagen_portada=data.get('imagen_portada', ''), fecha_registro=data.get('fecha_registro', datetime.now().isoformat()), activo=data.get('activo', True))

    def esta_disponible(self) -> bool:
        return self.cantidad_disponible > 0 and self.activo

    def __str__(self) -> str:
        return f'[{self.id}] {self.titulo} - {self.autor} (ISBN: {self.isbn})'
