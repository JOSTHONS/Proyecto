"""
Búsqueda inteligente de clientes.

Estrategia: detecta automáticamente el tipo de búsqueda según el formato:
- Solo dígitos, 10 chars → teléfono (búsqueda exacta)
- Solo dígitos, 14-17 chars → IMEI (busca por equipos)
- Alfanumérico mayúsculas 10-12 → serial Apple (busca por equipos)
- Formato RFC (3-4 letras + 6 dígitos + 3 alfanum) → RFC exacto
- Cualquier otra cosa → nombre/apellido LIKE
"""
import re
from typing import List

from ..extensions import db
from ..models import Cliente, Equipo


RE_TELEFONO = re.compile(r'^\d{10}$')
RE_IMEI = re.compile(r'^\d{14,17}$')
RE_SERIE = re.compile(r'^[A-Z0-9]{10,12}$')
RE_RFC = re.compile(r'^[A-ZÑ&]{3,4}\d{6}[A-Z0-9]{3}$')


def buscar_clientes(termino: str, limite: int = 15) -> List[Cliente]:
    """
    Búsqueda inteligente. Devuelve clientes ordenados por relevancia.
    """
    if not termino or len(termino.strip()) < 2:
        return []

    termino = termino.strip()
    termino_upper = termino.upper()

    # 1. Coincidencia exacta de teléfono
    if RE_TELEFONO.match(termino):
        cliente = Cliente.query.filter_by(telefono=termino).first()
        return [cliente] if cliente else []

    # 2. IMEI o serial → buscar por equipos
    if RE_IMEI.match(termino) or RE_SERIE.match(termino_upper):
        identificador = termino_upper
        equipos = (
            Equipo.query
            .filter(db.or_(
                Equipo.serie == identificador,
                Equipo.imei == identificador,
            ))
            .limit(limite)
            .all()
        )
        return list({e.propietario for e in equipos if e.propietario})

    # 3. RFC exacto
    if RE_RFC.match(termino_upper):
        cliente = Cliente.query.filter_by(rfc=termino_upper).first()
        return [cliente] if cliente else []

    # 4. Búsqueda por nombre / apellidos (LIKE)
    patron = f'%{termino}%'
    return (
        Cliente.query
        .filter(db.or_(
            Cliente.nombre.ilike(patron),
            Cliente.apellido_paterno.ilike(patron),
            Cliente.apellido_materno.ilike(patron),
        ))
        .order_by(Cliente.apellido_paterno, Cliente.nombre)
        .limit(limite)
        .all()
    )


def buscar_equipo_por_identificador(identificador: str):
    """
    Busca un equipo registrado previamente por serie o IMEI.
    Útil para detectar equipos recurrentes.
    Devuelve el equipo más reciente que coincida (puede haber duplicados
    si el cliente cambió el equipo de propietario).
    """
    if not identificador or len(identificador.strip()) < 6:
        return None
    identificador = identificador.strip().upper()
    return (
        Equipo.query
        .filter(db.or_(
            Equipo.serie == identificador,
            Equipo.imei == identificador,
        ))
        .order_by(Equipo.id.desc())
        .first()
    )
