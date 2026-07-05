import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from pathlib import Path
from typing import List, Optional, Tuple
from datetime import datetime
from services.config import obtener_valor

def _obtener_config_smtp() -> dict:
    return {'servidor': obtener_valor('correo', 'smtp_servidor', 'smtp.gmail.com'), 'puerto': obtener_valor('correo', 'smtp_puerto', 587), 'usuario': obtener_valor('correo', 'smtp_usuario', ''), 'password': obtener_valor('correo', 'smtp_password', ''), 'remitente': obtener_valor('correo', 'remitente', 'biblioteca@sistema.com'), 'nombre_remitente': obtener_valor('biblioteca', 'nombre', 'Biblioteca')}

def enviar_correo(destinatario: str, asunto: str, cuerpo_html: str, cuerpo_texto: str='', adjuntos: Optional[List[str]]=None) -> Tuple[bool, str]:
    if not obtener_valor('sistema', 'notificaciones_email', False):
        return (False, 'Las notificaciones por email están desactivadas.')
    config = _obtener_config_smtp()
    if not config['usuario'] or not config['password']:
        return (False, 'Configuración SMTP incompleta.')
    try:
        msg = MIMEMultipart('alternative')
        msg['Subject'] = asunto
        msg['From'] = f'{config['nombre_remitente']} <{config['remitente']}>'
        msg['To'] = destinatario
        if cuerpo_texto:
            msg.attach(MIMEText(cuerpo_texto, 'plain', 'utf-8'))
        msg.attach(MIMEText(cuerpo_html, 'html', 'utf-8'))
        if adjuntos:
            for ruta_adjunto in adjuntos:
                path = Path(ruta_adjunto)
                if path.exists():
                    with open(path, 'rb') as f:
                        parte = MIMEBase('application', 'octet-stream')
                        parte.set_payload(f.read())
                    encoders.encode_base64(parte)
                    parte.add_header('Content-Disposition', f'attachment; filename={path.name}')
                    msg.attach(parte)
        context = ssl.create_default_context()
        with smtplib.SMTP(config['servidor'], config['puerto']) as server:
            server.starttls(context=context)
            server.login(config['usuario'], config['password'])
            server.sendmail(config['remitente'], destinatario, msg.as_string())
        return (True, f'Correo enviado a {destinatario}')
    except smtplib.SMTPAuthenticationError:
        return (False, 'Error de autenticación SMTP. Verifique usuario y contraseña.')
    except smtplib.SMTPException as e:
        return (False, f'Error SMTP: {str(e)}')
    except Exception as e:
        return (False, f'Error al enviar correo: {str(e)}')

def _plantilla_base(titulo: str, contenido: str, nombre_biblioteca: str='Biblioteca') -> str:
    return f'\n    <!DOCTYPE html>\n    <html lang="es">\n    <head><meta charset="UTF-8"><style>\n        body {{ font-family: Arial, sans-serif; background: #f4f4f4; margin: 0; padding: 20px; }}\n        .container {{ max-width: 600px; margin: 0 auto; background: white;\n                      border-radius: 8px; overflow: hidden; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}\n        .header {{ background: #2c3e50; color: white; padding: 20px; text-align: center; }}\n        .header h1 {{ margin: 0; font-size: 22px; }}\n        .body {{ padding: 30px; color: #333; line-height: 1.6; }}\n        .footer {{ background: #ecf0f1; padding: 15px; text-align: center;\n                   font-size: 12px; color: #7f8c8d; }}\n        .btn {{ display: inline-block; background: #3498db; color: white; padding: 10px 20px;\n                border-radius: 5px; text-decoration: none; margin: 10px 0; }}\n        .alert {{ background: #fff3cd; border-left: 4px solid #ffc107;\n                  padding: 10px 15px; margin: 15px 0; border-radius: 4px; }}\n        .success {{ background: #d4edda; border-left: 4px solid #28a745;\n                    padding: 10px 15px; margin: 15px 0; border-radius: 4px; }}\n    </style></head>\n    <body>\n        <div class="container">\n            <div class="header"><h1>📚 {nombre_biblioteca}</h1></div>\n            <div class="body">\n                <h2>{titulo}</h2>\n                {contenido}\n            </div>\n            <div class="footer">\n                © {datetime.now().year} {nombre_biblioteca} · Este es un mensaje automático.\n            </div>\n        </div>\n    </body></html>\n    '

def correo_prestamo_creado(usuario: dict, libro: dict, prestamo: dict) -> Tuple[bool, str]:
    nombre_bib = obtener_valor('biblioteca', 'nombre', 'Biblioteca')
    contenido = f'\n    <p>Hola <strong>{usuario.get('nombre', '')}</strong>,</p>\n    <p>Tu préstamo ha sido registrado exitosamente:</p>\n    <div class="success">\n        <strong>📖 {libro.get('titulo', '')}</strong><br>\n        Autor: {libro.get('autor', '')}<br>\n        Fecha de vencimiento: <strong>{prestamo.get('fecha_vencimiento', '')[:10]}</strong>\n    </div>\n    <p>Por favor devuelve el libro antes de la fecha de vencimiento para evitar multas.</p>\n    '
    html = _plantilla_base('Préstamo Registrado', contenido, nombre_bib)
    return enviar_correo(usuario.get('email', ''), f'Préstamo registrado - {libro.get('titulo', '')}', html)

def correo_vencimiento_proximo(usuario: dict, libro: dict, dias_restantes: int) -> Tuple[bool, str]:
    nombre_bib = obtener_valor('biblioteca', 'nombre', 'Biblioteca')
    contenido = f'\n    <p>Hola <strong>{usuario.get('nombre', '')}</strong>,</p>\n    <div class="alert">\n        ⚠️ Tu préstamo del libro <strong>"{libro.get('titulo', '')}"</strong>\n        vence en <strong>{dias_restantes} día(s)</strong>.\n    </div>\n    <p>Por favor devuelve el libro a tiempo o solicita una renovación.</p>\n    '
    html = _plantilla_base('⚠️ Recordatorio de Vencimiento', contenido, nombre_bib)
    return enviar_correo(usuario.get('email', ''), f'⚠️ Préstamo próximo a vencer - {libro.get('titulo', '')}', html)

def correo_multa_generada(usuario: dict, multa: dict) -> Tuple[bool, str]:
    nombre_bib = obtener_valor('biblioteca', 'nombre', 'Biblioteca')
    monto = multa.get('monto_total', 0)
    contenido = f'\n    <p>Hola <strong>{usuario.get('nombre', '')}</strong>,</p>\n    <div class="alert">\n        ❌ Se ha generado una multa por devolución tardía:\n        <br>Días de retraso: <strong>{multa.get('dias_retraso', 0)}</strong>\n        <br>Monto: <strong>${monto:.2f}</strong>\n    </div>\n    <p>Por favor acércate a la biblioteca para regularizar tu situación.</p>\n    '
    html = _plantilla_base('Multa Generada', contenido, nombre_bib)
    return enviar_correo(usuario.get('email', ''), f'Multa pendiente - ${monto:.2f}', html)

def correo_bienvenida(usuario: dict, password_temporal: str='') -> Tuple[bool, str]:
    nombre_bib = obtener_valor('biblioteca', 'nombre', 'Biblioteca')
    contenido = f'\n    <p>Hola <strong>{usuario.get('nombre', '')} {usuario.get('apellido', '')}</strong>,</p>\n    <div class="success">\n        ✅ Tu cuenta ha sido creada exitosamente en {nombre_bib}.\n        <br>Usuario: <strong>{usuario.get('username', '')}</strong>\n        {(f'<br>Contraseña temporal: <strong>{password_temporal}</strong>' if password_temporal else '')}\n    </div>\n    <p>Ya puedes acceder al sistema con tus credenciales.</p>\n    '
    html = _plantilla_base('¡Bienvenido!', contenido, nombre_bib)
    return enviar_correo(usuario.get('email', ''), f'Bienvenido a {nombre_bib}', html)
