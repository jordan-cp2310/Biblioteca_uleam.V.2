from typing import List, Dict, Optional
from datetime import datetime, timedelta
from services.archivos import leer_json, escribir_json, generar_id
from services.config import ARCHIVOS
from core.permisos import requiere_permiso

@requiere_permiso('ver_auditoria')
def obtener_auditoria(usuario_id: Optional[str]=None, nivel: Optional[str]=None, modulo: Optional[str]=None, desde: Optional[str]=None, hasta: Optional[str]=None, limite: int=200) -> List[Dict]:
    logs = leer_json(ARCHIVOS['logs'])
    if usuario_id:
        logs = [l for l in logs if l.get('usuario_id') == usuario_id]
    if nivel:
        logs = [l for l in logs if l.get('nivel') == nivel]
    if modulo:
        logs = [l for l in logs if l.get('modulo') == modulo]
    if desde:
        logs = [l for l in logs if l.get('fecha', '') >= desde]
    if hasta:
        logs = [l for l in logs if l.get('fecha', '') <= hasta]
    logs_ordenados = sorted(logs, key=lambda x: x.get('fecha', ''), reverse=True)
    return logs_ordenados[:limite]

@requiere_permiso('ver_auditoria')
def obtener_actividad_usuario(usuario_id: str, dias: int=30) -> List[Dict]:
    logs = leer_json(ARCHIVOS['logs'])
    inicio = (datetime.now() - timedelta(days=dias)).isoformat()
    actividad = [l for l in logs if l.get('usuario_id') == usuario_id and l.get('fecha', '') >= inicio]
    return sorted(actividad, key=lambda x: x.get('fecha', ''), reverse=True)

@requiere_permiso('ver_auditoria')
def obtener_resumen_auditoria(dias: int=7) -> Dict:
    logs = leer_json(ARCHIVOS['logs'])
    inicio = (datetime.now() - timedelta(days=dias)).isoformat()
    logs_recientes = [l for l in logs if l.get('fecha', '') >= inicio]
    niveles = {}
    modulos = {}
    usuarios_activos = set()
    for log in logs_recientes:
        nivel = log.get('nivel', 'INFO')
        modulo = log.get('modulo', 'sistema')
        uid = log.get('usuario_id', '')
        niveles[nivel] = niveles.get(nivel, 0) + 1
        modulos[modulo] = modulos.get(modulo, 0) + 1
        if uid and uid != 'sistema':
            usuarios_activos.add(uid)
    return {'total_eventos': len(logs_recientes), 'por_nivel': niveles, 'por_modulo': modulos, 'usuarios_activos': len(usuarios_activos), 'periodo_dias': dias, 'errores': niveles.get('ERROR', 0), 'advertencias': niveles.get('WARNING', 0)}

@requiere_permiso('ver_auditoria')
def exportar_auditoria_csv(ruta_destino: str) -> tuple:
    from pathlib import Path
    from services.archivos import exportar_csv
    logs = leer_json(ARCHIVOS['logs'])
    ok = exportar_csv(logs, Path(ruta_destino))
    if ok:
        return (True, f'Auditoría exportada a: {ruta_destino}')
    return (False, 'Error al exportar la auditoría.')

@requiere_permiso('ver_auditoria')
def detectar_actividad_sospechosa() -> List[Dict]:
    logs = leer_json(ARCHIVOS['logs'])
    alertas = []
    desde = (datetime.now() - timedelta(hours=24)).isoformat()
    recientes = [l for l in logs if l.get('fecha', '') >= desde]
    conteo_usuario = {}
    for log in recientes:
        if log.get('nivel') in ('WARNING', 'ERROR'):
            uid = log.get('usuario_id', 'desconocido')
            conteo_usuario[uid] = conteo_usuario.get(uid, 0) + 1
    for uid, cantidad in conteo_usuario.items():
        if cantidad >= 5:
            alertas.append({'tipo': 'Actividad sospechosa', 'usuario_id': uid, 'descripcion': f'{cantidad} eventos de advertencia/error en las últimas 24h', 'nivel': 'WARNING', 'fecha': datetime.now().isoformat()})
    return alertas

def registrar_evento_auditoria(accion: str, usuario_id: str, modulo: str, detalles: str='', nivel: str='AUDIT'):
    from services.logs import registrar_log
    registrar_log(accion, usuario_id, nivel, detalles, modulo)
