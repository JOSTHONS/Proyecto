"""
Lógica de negocio sobre órdenes de servicio.

Estos helpers concentran reglas que NO deben vivir en las vistas:
- Cambio de estado con auditoría automática
- Side effects al cerrar (cálculo de garantía, etc.)
- Registro de pagos

Las vistas (rutas) llaman a estos servicios, nunca tocan el modelo
directamente para cambios de estado.
"""
from datetime import datetime, timedelta

from flask import current_app

from ..extensions import db
from ..models.orden import EstadoOrden, HistorialEstado, OrdenServicio, Pago


def cambiar_estado_orden(orden, nuevo_estado, usuario=None, nota=None,
                        commit=True):
    """
    Cambia el estado de una orden y deja registro en HistorialEstado.

    Args:
        orden: instancia de OrdenServicio.
        nuevo_estado: una constante de EstadoOrden.
        usuario: el User que hizo el cambio (para auditoría).
        nota: texto opcional, por ejemplo "cliente autorizó por WhatsApp".
        commit: si False, no hace commit (útil para batch).

    Returns:
        El HistorialEstado creado, o None si el estado no cambió.

    Raises:
        ValueError si el estado nuevo no es válido.
    """
    if not EstadoOrden.es_valido(nuevo_estado):
        raise ValueError(f'Estado inválido: {nuevo_estado}')

    estado_anterior = orden.estatus

    # Si es el mismo estado, no hacemos nada
    if estado_anterior == nuevo_estado:
        return None

    orden.estatus = nuevo_estado

    # --- Side effects automáticos por estado ---
    if nuevo_estado == EstadoOrden.ENTREGADO:
        orden.fecha_entrega = datetime.utcnow()
        # Garantía: cuenta desde la entrega
        dias_garantia = current_app.config.get('DIAS_GARANTIA_REPARACION', 90)
        orden.garantia_vence = (
            datetime.utcnow() + timedelta(days=dias_garantia)
        ).date()

    # --- Registro de auditoría ---
    historial = HistorialEstado(
        orden_id=orden.id,
        estado_anterior=estado_anterior,
        estado_nuevo=nuevo_estado,
        cambiado_por_id=(usuario.id if usuario else None),
        nota=nota,
    )
    db.session.add(historial)

    if commit:
        db.session.commit()

    return historial


def registrar_pago(orden, monto, metodo, tipo=None, usuario=None,
                  referencia_externa=None, notas=None, commit=True):
    """
    Registra un pago contra una orden.

    Resuelve el problema operativo actual del cliente: "se agarra dinero
    y nadie lo nota". Cada cobro queda con: monto, método, quién recibió,
    cuándo, y referencia si aplica.

    Args:
        orden: OrdenServicio a la que se aplica.
        monto: Decimal o número.
        metodo: 'efectivo', 'tarjeta', 'transferencia'.
        tipo: 'anticipo', 'saldo' o 'contado'. Se infiere si no se da.
        usuario: User que recibió el pago.
        referencia_externa: ID de Stripe/Conekta/transferencia.
        notas: texto libre.
    """
    if metodo not in Pago.METODOS_VALIDOS:
        raise ValueError(f'Método de pago inválido: {metodo}')

    # Inferir tipo si no se dio explícito
    if tipo is None:
        if orden.total_pagado == 0:
            tipo = (Pago.TIPO_CONTADO if orden.costo_total == monto
                    else Pago.TIPO_ANTICIPO)
        else:
            tipo = Pago.TIPO_SALDO

    pago = Pago(
        orden_id=orden.id,
        monto=monto,
        metodo=metodo,
        tipo=tipo,
        referencia_externa=referencia_externa,
        recibido_por_id=(usuario.id if usuario else None),
        notas=notas,
        confirmado=True,
    )
    db.session.add(pago)

    if commit:
        db.session.commit()

    return pago


# --- Queries útiles para los dashboards ---

def ordenes_activas():
    """Todas las órdenes en estados activos, recientes primero."""
    return (
        OrdenServicio.query
        .filter(OrdenServicio.estatus.in_(EstadoOrden.ACTIVOS))
        .order_by(OrdenServicio.fecha_recibido.desc())
        .all()
    )


def ordenes_listas_para_entrega():
    """Órdenes que el cajero debe llamar al cliente para que pase a recoger."""
    return (
        OrdenServicio.query
        .filter(OrdenServicio.estatus == EstadoOrden.LISTO_ENTREGA)
        .order_by(OrdenServicio.fecha_recibido.asc())
        .all()
    )


def ordenes_del_dia(fecha=None):
    """Órdenes recibidas en una fecha (default: hoy)."""
    if fecha is None:
        fecha = datetime.utcnow().date()
    inicio = datetime.combine(fecha, datetime.min.time())
    fin = datetime.combine(fecha, datetime.max.time())
    return (
        OrdenServicio.query
        .filter(OrdenServicio.fecha_recibido.between(inicio, fin))
        .order_by(OrdenServicio.fecha_recibido.desc())
        .all()
    )
