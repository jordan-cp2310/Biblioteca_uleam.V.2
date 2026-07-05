from typing import List, Dict, Tuple
from datetime import datetime
from services.archivos import leer_json, escribir_json, generar_id
from services.config import ARCHIVOS, obtener_valor
from services.logs import log_info
_notificaciones: List[Dict] = []

def crear_notificacion(usuario_id: str, titulo: str, mensaje: str, tipo: str='info', accion: str='') -> Dict:
    notif = {'id': generar_id('NOT'), 'usuario_id': usuario_id, 'titulo': titulo, 'mensaje': mensaje, 'tipo': tipo, 'accion': accion, 'fecha': datetime.now().isoformat(), 'leida': False, 'icono': {'info': 'ℹ️', 'warning': '⚠️', 'error': '❌', 'success': '✅'}.get(tipo, '📢')}
    _notificaciones.append(notif)
    return notif

def obtener_notificaciones(usuario_id: str, solo_no_leidas: bool=False) -> List[Dict]:
    notifs = [n for n in _notificaciones if n.get('usuario_id') == usuario_id]
    if solo_no_leidas:
        notifs = [n for n in notifs if not n.get('leida', False)]
    return sorted(notifs, key=lambda x: x.get('fecha', ''), reverse=True)

def marcar_como_leida(notif_id: str) -> bool:
    for n in _notificaciones:
        if n.get('id') == notif_id:
            n['leida'] = True
            return True
    return False

def marcar_todas_leidas(usuario_id: str) -> int:
    contador = 0
    for n in _notificaciones:
        if n.get('usuario_id') == usuario_id and (not n.get('leida', False)):
            n['leida'] = True
            contador += 1
    return contador

def contar_no_leidas(usuario_id: str) -> int:
    return sum((1 for n in _notificaciones if n.get('usuario_id') == usuario_id and (not n.get('leida', False))))

def eliminar_notificacion(notif_id: str) -> bool:
    global _notificaciones
    antes = len(_notificaciones)
    _notificaciones = [n for n in _notificaciones if n.get('id') != notif_id]
    return len(_notificaciones) < antes

def limpiar_notificaciones_antiguas(dias: int=7):
    from datetime import timedelta
    global _notificaciones
    limite = datetime.now() - timedelta(days=dias)
    _notificaciones = [n for n in _notificaciones if not n.get('leida') or datetime.fromisoformat(n.get('fecha', datetime.now().isoformat())) >= limite]

def notificar_prestamo_creado(usuario_id: str, titulo_libro: str, fecha_vencimiento: str):
    crear_notificacion(usuario_id=usuario_id, titulo='📚 Préstamo registrado', mensaje=f"Préstamo de '{titulo_libro}' registrado. Devuelve antes del {fecha_vencimiento[:10]}.", tipo='success', accion='ver_prestamos')

def notificar_devolucion(usuario_id: str, titulo_libro: str, multa: float=0):
    if multa > 0:
        crear_notificacion(usuario_id=usuario_id, titulo='⚠️ Devolución con multa', mensaje=f"'{titulo_libro}' devuelto con multa de ${multa:.2f}. Por favor regulariza tu cuenta.", tipo='warning', accion='ver_multas')
    else:
        crear_notificacion(usuario_id=usuario_id, titulo='✅ Devolución exitosa', mensaje=f"'{titulo_libro}' devuelto correctamente. ¡Gracias!", tipo='success')

def notificar_vencimiento_proximo(usuario_id: str, titulo_libro: str, dias_restantes: int):
    crear_notificacion(usuario_id=usuario_id, titulo='⏰ Préstamo próximo a vencer', mensaje=f"'{titulo_libro}' vence en {dias_restantes} día(s). Renueva o devuelve a tiempo.", tipo='warning', accion='ver_prestamos')

def notificar_multa_generada(usuario_id: str, monto: float):
    crear_notificacion(usuario_id=usuario_id, titulo='❌ Multa generada', mensaje=f'Se generó una multa de ${monto:.2f} por devolución tardía.', tipo='error', accion='ver_multas')

def notificar_multa_pagada(usuario_id: str, monto: float):
    crear_notificacion(usuario_id=usuario_id, titulo='✅ Multa pagada', mensaje=f'Tu multa de ${monto:.2f} ha sido registrada como pagada.', tipo='success')

def verificar_y_notificar_vencimientos():
    from core.prestamos import verificar_vencimientos_proximos
    from services.archivos import buscar_por_campo
    proximos = verificar_vencimientos_proximos()
    libros = leer_json(ARCHIVOS['libros'])
    for prestamo in proximos:
        usuario_id = prestamo.get('usuario_id', '')
        libro_id = prestamo.get('libro_id', '')
        libro = buscar_por_campo(libros, 'id', libro_id)
        titulo = libro.get('titulo', 'N/D') if libro else 'N/D'
        dias = prestamo.get('dias_restantes', 1)
        ya_notificado = any((n.get('usuario_id') == usuario_id and 'próximo a vencer' in n.get('titulo', '') and (n.get('accion') == 'ver_prestamos') and (n.get('fecha', '')[:10] == datetime.now().strftime('%Y-%m-%d')) for n in _notificaciones))
        if not ya_notificado:
            notificar_vencimiento_proximo(usuario_id, titulo, dias)
    return len(proximos)
