import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional
from services.config import ARCHIVOS
from services.archivos import leer_json, escribir_json, generar_id
NIVELES = {'INFO': 'ℹ️', 'WARNING': '⚠️', 'ERROR': '❌', 'SUCCESS': '✅', 'AUDIT': '🔍'}

def registrar_log(accion: str, usuario_id: str='sistema', nivel: str='INFO', detalles: str='', modulo: str=''):
    logs = leer_json(ARCHIVOS['logs'])
    entrada = {'id': generar_id('LOG'), 'fecha': datetime.now().isoformat(), 'nivel': nivel, 'accion': accion, 'usuario_id': usuario_id, 'modulo': modulo, 'detalles': detalles, 'icono': NIVELES.get(nivel, '📝')}
    logs.append(entrada)
    if len(logs) > 10000:
        logs = logs[-10000:]
    escribir_json(ARCHIVOS['logs'], logs)

def obtener_logs(nivel: Optional[str]=None, usuario_id: Optional[str]=None, modulo: Optional[str]=None, limite: int=100) -> List[Dict]:
    logs = leer_json(ARCHIVOS['logs'])
    if nivel:
        logs = [l for l in logs if l.get('nivel') == nivel]
    if usuario_id:
        logs = [l for l in logs if l.get('usuario_id') == usuario_id]
    if modulo:
        logs = [l for l in logs if l.get('modulo') == modulo]
    return sorted(logs, key=lambda x: x.get('fecha', ''), reverse=True)[:limite]

def limpiar_logs_antiguos(dias: int=30):
    from datetime import timedelta
    logs = leer_json(ARCHIVOS['logs'])
    limite = datetime.now() - timedelta(days=dias)
    logs_filtrados = []
    for log in logs:
        try:
            fecha = datetime.fromisoformat(log.get('fecha', ''))
            if fecha >= limite:
                logs_filtrados.append(log)
        except ValueError:
            pass
    escribir_json(ARCHIVOS['logs'], logs_filtrados)
    return len(logs) - len(logs_filtrados)

def log_info(accion: str, usuario_id: str='sistema', detalles: str='', modulo: str=''):
    registrar_log(accion, usuario_id, 'INFO', detalles, modulo)

def log_warning(accion: str, usuario_id: str='sistema', detalles: str='', modulo: str=''):
    registrar_log(accion, usuario_id, 'WARNING', detalles, modulo)

def log_error(accion: str, usuario_id: str='sistema', detalles: str='', modulo: str=''):
    registrar_log(accion, usuario_id, 'ERROR', detalles, modulo)

def log_success(accion: str, usuario_id: str='sistema', detalles: str='', modulo: str=''):
    registrar_log(accion, usuario_id, 'SUCCESS', detalles, modulo)

def log_audit(accion: str, usuario_id: str='sistema', detalles: str='', modulo: str=''):
    registrar_log(accion, usuario_id, 'AUDIT', detalles, modulo)
