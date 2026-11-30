from .models import Auditoria


def registrar_auditoria(usuario, entidad, registro_id, accion, detalle):
    if usuario.is_authenticated:
        Auditoria.objects.create(
            usuario=usuario,
            entidad=entidad,
            accion=accion,
            detalle=f"Registro {registro_id}. {detalle}",
        )
