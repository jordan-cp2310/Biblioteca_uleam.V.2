from typing import List, Optional, Tuple
from datetime import datetime
from models.multa import Multa
from services.archivos import leer_json, escribir_json, buscar_por_campo, generar_id
from services.config import ARCHIVOS, obtener_valor
from services.logs import log_success, log_audit, log_warning
from core.permisos import requiere_permiso

def _crear_multa_interna(prestamo: dict, dias_retraso: int) -> dict:
    multas = leer_json(ARCHIVOS['multas'])
    monto_dia = obtener_valor('multas', 'monto_por_dia', 0.5)
    monto_total = round(dias_retraso * monto_dia, 2)
    nueva_multa = Multa(id=generar_id('MUL'), prestamo_id=prestamo.get('id', ''), usuario_id=prestamo.get('usuario_id', ''), libro_id=prestamo.get('libro_id', ''), dias_retraso=dias_retraso, monto_por_dia=monto_dia, monto_total=monto_total, estado='pendiente')
    multa_dict = nueva_multa.to_dict()
    multas.append(multa_dict)
    escribir_json(ARCHIVOS['multas'], multas)
    log_warning(f'Multa generada: {nueva_multa.id} | ${monto_total:.2f} | {dias_retraso} días', usuario_id=prestamo.get('usuario_id', ''), modulo='multas')
    return multa_dict

@requiere_permiso('ver_multas')
def obtener_todas_las_multas(estado: str=None) -> List[dict]:
    multas = leer_json(ARCHIVOS['multas'])
    if estado:
        return [m for m in multas if m.get('estado') == estado]
    return multas

def obtener_multas_usuario(usuario_id: str) -> List[dict]:
    multas = leer_json(ARCHIVOS['multas'])
    return [m for m in multas if m.get('usuario_id') == usuario_id]

@requiere_permiso('registrar_pago')
def registrar_pago_multa(multa_id: str, metodo_pago: str='efectivo', procesado_por: str='') -> Tuple[bool, str]:
    multas = leer_json(ARCHIVOS['multas'])
    usuarios = leer_json(ARCHIVOS['usuarios'])
    multa = buscar_por_campo(multas, 'id', multa_id)
    if not multa:
        return (False, 'Multa no encontrada.')
    if multa.get('estado') != 'pendiente':
        return (False, f"La multa ya está en estado '{multa.get('estado')}'.")
    monto = multa.get('monto_total', 0)
    for m in multas:
        if m.get('id') == multa_id:
            m['estado'] = 'pagada'
            m['fecha_pago'] = datetime.now().isoformat()
            m['metodo_pago'] = metodo_pago
            m['procesado_por'] = procesado_por
            break
    usuario_id = multa.get('usuario_id', '')
    for u in usuarios:
        if u.get('id') == usuario_id:
            u['multas_pendientes'] = max(0.0, round(u.get('multas_pendientes', 0.0) - monto, 2))
            break
    escribir_json(ARCHIVOS['multas'], multas)
    escribir_json(ARCHIVOS['usuarios'], usuarios)
    log_success(f'Pago de multa: {multa_id} | ${monto:.2f} | {metodo_pago}', usuario_id=procesado_por, modulo='multas')
    return (True, f'Pago registrado exitosamente. Monto: ${monto:.2f}')

@requiere_permiso('condonar_multa')
def condonar_multa(multa_id: str, motivo: str='', condonado_por: str='') -> Tuple[bool, str]:
    multas = leer_json(ARCHIVOS['multas'])
    usuarios = leer_json(ARCHIVOS['usuarios'])
    multa = buscar_por_campo(multas, 'id', multa_id)
    if not multa:
        return (False, 'Multa no encontrada.')
    if multa.get('estado') != 'pendiente':
        return (False, 'Solo se pueden condonar multas pendientes.')
    monto = multa.get('monto_total', 0)
    for m in multas:
        if m.get('id') == multa_id:
            m['estado'] = 'condonada'
            m['fecha_pago'] = datetime.now().isoformat()
            m['metodo_pago'] = 'condonación'
            m['observaciones'] = motivo
            m['procesado_por'] = condonado_por
            break
    usuario_id = multa.get('usuario_id', '')
    for u in usuarios:
        if u.get('id') == usuario_id:
            u['multas_pendientes'] = max(0.0, round(u.get('multas_pendientes', 0.0) - monto, 2))
            break
    escribir_json(ARCHIVOS['multas'], multas)
    escribir_json(ARCHIVOS['usuarios'], usuarios)
    log_audit(f'Multa condonada: {multa_id} | ${monto:.2f} | Motivo: {motivo}', usuario_id=condonado_por, modulo='multas')
    return (True, f'Multa condonada exitosamente. Monto: ${monto:.2f}')

def calcular_monto_multa(dias_retraso: int) -> float:
    gracia = obtener_valor('multas', 'gracia_dias', 1)
    monto_dia = obtener_valor('multas', 'monto_por_dia', 0.5)
    dias_efectivos = max(0, dias_retraso - gracia)
    return round(dias_efectivos * monto_dia, 2)

def obtener_total_multas_pendientes() -> float:
    multas = leer_json(ARCHIVOS['multas'])
    total = sum((m.get('monto_total', 0) for m in multas if m.get('estado') == 'pendiente'))
    return round(total, 2)

def obtener_resumen_multas() -> dict:
    multas = leer_json(ARCHIVOS['multas'])
    pendientes = [m for m in multas if m.get('estado') == 'pendiente']
    pagadas = [m for m in multas if m.get('estado') == 'pagada']
    condonadas = [m for m in multas if m.get('estado') == 'condonada']
    return {'total_multas': len(multas), 'pendientes': len(pendientes), 'pagadas': len(pagadas), 'condonadas': len(condonadas), 'monto_pendiente': round(sum((m.get('monto_total', 0) for m in pendientes)), 2), 'monto_recaudado': round(sum((m.get('monto_total', 0) for m in pagadas)), 2), 'monto_condonado': round(sum((m.get('monto_total', 0) for m in condonadas)), 2)}
