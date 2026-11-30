"""
    SIPAD: services.py 
    Servicios para la gestión de la bitácora de auditoría (HU19, RF16). Responsable: Christian Cela.
"""
from .models import Auditoria

def registrar_auditoria(usuario, entidad, registro_id, accion, detalle):
    """Registra una acción en la bitácora si el usuario está autenticado."""
    if usuario.is_authenticated:
        Auditoria.objects.create(
            usuario=usuario,
            entidad=entidad,
            accion=accion,
            detalle=f"Registro {registro_id}. {detalle}",
        )
