"""Helpers varios para la app."""
import secrets


def generar_tracking_token(longitud: int = 16) -> str:
    """
    Genera un token aleatorio para el link público de seguimiento.
    Se usa en URLs tipo /seguimiento/<token> para que el cliente NO pueda
    adivinar folios de otros clientes simplemente incrementando un número.
    """
    return secrets.token_urlsafe(longitud)
