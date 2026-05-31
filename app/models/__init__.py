"""Modelos de datos."""
from .user import User, Role
from .cliente import Cliente
from .equipo import Equipo
from .orden import (
    OrdenServicio,
    EstadoOrden,
    HistorialEstado,
    FotoEquipo,
    Pago,
)
from .catalogo import AppleTAC, CodigoPostalCache

__all__ = [
    'User', 'Role',
    'Cliente',
    'Equipo',
    'OrdenServicio', 'EstadoOrden', 'HistorialEstado', 'FotoEquipo', 'Pago',
    'AppleTAC', 'CodigoPostalCache',
]
