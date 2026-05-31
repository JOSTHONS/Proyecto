"""Dashboards diferentes según el rol del usuario."""
from datetime import datetime
from decimal import Decimal

from flask import Blueprint, render_template
from flask_login import current_user, login_required

from ..models import EstadoOrden, OrdenServicio
from ..models.user import Role
from ..services.ordenes import (
    ordenes_activas, ordenes_del_dia, ordenes_listas_para_entrega,
)

bp = Blueprint('dashboard', __name__, url_prefix='/dashboard')


@bp.route('/')
@login_required
def home():
    """Redirige a la vista específica del rol del usuario."""
    if current_user.role == Role.DUENO:
        return dashboard_dueno()
    if current_user.role == Role.TECNICO:
        return dashboard_tecnico()
    return dashboard_cajero()


def dashboard_cajero():
    """
    Vista del cajero: enfoque en RECEPCIÓN y ENTREGAS.
    Conserva los 3 botones gigantes del prototipo original
    (Recibir / Entregar / Consultar) más un resumen del día.
    """
    listas_entrega = ordenes_listas_para_entrega()
    recibidas_hoy = ordenes_del_dia()
    activas_total = OrdenServicio.query.filter(
        OrdenServicio.estatus.in_(EstadoOrden.ACTIVOS)
    ).count()

    return render_template(
        'dashboard/cajero.html',
        listas_entrega=listas_entrega,
        recibidas_hoy=recibidas_hoy,
        activas_total=activas_total,
    )


def dashboard_tecnico():
    """
    Vista del técnico: enfoque en órdenes que tiene que reparar.
    Muestra cola de trabajo (activas) en orden de antigüedad.
    """
    activas = ordenes_activas()
    asignadas_a_mi = [o for o in activas
                     if o.tecnico_asignado_id == current_user.id]
    sin_asignar = [o for o in activas if o.tecnico_asignado_id is None]

    return render_template(
        'dashboard/tecnico.html',
        asignadas_a_mi=asignadas_a_mi,
        sin_asignar=sin_asignar,
        total_activas=len(activas),
    )


def dashboard_dueno():
    """
    Vista del dueño: enfoque en NÚMEROS y operación general.
    Resuelve la queja del cliente: "el dinero no queda contabilizado".
    """
    hoy = datetime.utcnow().date()
    ordenes_hoy = ordenes_del_dia(hoy)
    activas = ordenes_activas()
    listas = ordenes_listas_para_entrega()

    # Ingresos del día (suma de pagos confirmados de hoy)
    ingresos_hoy = Decimal('0')
    for o in ordenes_hoy:
        ingresos_hoy += o.total_pagado

    return render_template(
        'dashboard/dueno.html',
        ordenes_hoy=ordenes_hoy,
        activas=activas,
        listas=listas,
        ingresos_hoy=ingresos_hoy,
        total_activas=len(activas),
    )
