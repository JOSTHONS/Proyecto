"""
Vistas de órdenes: listar, ver detalle, cambiar estado, cobrar, ticket.

Las acciones que disparan reglas de negocio NO viven aquí: viven en
services/ordenes.py. Estas vistas solo orquestan: validan permisos,
recogen datos del form y delegan al servicio.
"""
from decimal import Decimal, InvalidOperation

from flask import (
    Blueprint, abort, flash, redirect, render_template, request, url_for,
)
from flask_login import current_user, login_required

from ..extensions import db
from ..models import EstadoOrden, OrdenServicio, Pago
from ..models.user import Role, User
from ..services.ordenes import (
    cambiar_estado_orden, ordenes_activas, registrar_pago,
)
from ..utils.decorators import requiere_rol

bp = Blueprint('ordenes', __name__, url_prefix='/ordenes')


@bp.route('/')
@login_required
def lista():
    """Lista de órdenes. Filtro por estatus vía query param ?estatus=..."""
    filtro = request.args.get('estatus', 'activas')

    query = OrdenServicio.query

    if filtro == 'activas':
        query = query.filter(OrdenServicio.estatus.in_(EstadoOrden.ACTIVOS))
    elif filtro == 'cerradas':
        query = query.filter(OrdenServicio.estatus.in_(EstadoOrden.CERRADOS))
    elif filtro != 'todas' and EstadoOrden.es_valido(filtro):
        query = query.filter(OrdenServicio.estatus == filtro)

    ordenes = query.order_by(OrdenServicio.fecha_recibido.desc()).all()

    return render_template('ordenes/lista.html',
                          ordenes=ordenes, filtro=filtro)


@bp.route('/<int:orden_id>')
@login_required
def detalle(orden_id):
    """Vista detalle con todos los datos + acciones según rol."""
    orden = OrdenServicio.query.get_or_404(orden_id)

    # Técnicos disponibles (para asignar) — solo el dueño los ve para asignar.
    tecnicos = User.query.filter(
        User.role.in_([Role.TECNICO, Role.DUENO]),
        User.activo == True,
    ).order_by(User.nombre_completo).all()

    return render_template('ordenes/detalle.html',
                          orden=orden, tecnicos=tecnicos)


@bp.route('/<int:orden_id>/cambiar-estado', methods=['POST'])
@login_required
def cambiar_estado(orden_id):
    """Cambia el estado de una orden (lo dispara el técnico o dueño)."""
    if not (current_user.es_tecnico() or current_user.es_dueno()):
        abort(403)

    orden = OrdenServicio.query.get_or_404(orden_id)
    nuevo_estado = (request.form.get('estado') or '').strip()
    nota = (request.form.get('nota') or '').strip() or None

    try:
        cambiar_estado_orden(orden, nuevo_estado, current_user, nota=nota)
        flash(f'Orden #{orden.folio}: {EstadoOrden.label(nuevo_estado)}.',
              'success')
    except ValueError as e:
        flash(str(e), 'error')

    return redirect(url_for('ordenes.detalle', orden_id=orden.id))


@bp.route('/<int:orden_id>/asignar-tecnico', methods=['POST'])
@login_required
def asignar_tecnico(orden_id):
    """Asigna un técnico a la orden."""
    if not current_user.es_dueno():
        abort(403)

    orden = OrdenServicio.query.get_or_404(orden_id)
    tecnico_id = request.form.get('tecnico_id')

    if tecnico_id == 'ninguno' or not tecnico_id:
        orden.tecnico_asignado_id = None
        flash('Técnico desasignado.', 'info')
    else:
        tecnico = User.query.get(int(tecnico_id))
        if not tecnico or not tecnico.es_tecnico():
            flash('Técnico inválido.', 'error')
            return redirect(url_for('ordenes.detalle', orden_id=orden.id))
        orden.tecnico_asignado_id = tecnico.id
        flash(f'Asignado a {tecnico.nombre_completo}.', 'success')

    db.session.commit()
    return redirect(url_for('ordenes.detalle', orden_id=orden.id))


@bp.route('/<int:orden_id>/cobrar', methods=['GET', 'POST'])
@requiere_rol(Role.CAJERO, Role.DUENO)
def cobrar(orden_id):
    """
    Registra el pago final y marca la orden como entregada.
    Solo cajero y dueño.
    """
    orden = OrdenServicio.query.get_or_404(orden_id)

    if orden.estatus == EstadoOrden.ENTREGADO:
        flash('Esta orden ya está entregada.', 'info')
        return redirect(url_for('ordenes.detalle', orden_id=orden.id))

    if request.method == 'POST':
        try:
            monto = Decimal(str(request.form.get('monto', '0'))
                           .replace(',', '').strip())
        except (InvalidOperation, ValueError):
            flash('Monto inválido.', 'error')
            return render_template('ordenes/cobrar.html', orden=orden)

        if monto < 0:
            flash('El monto no puede ser negativo.', 'error')
            return render_template('ordenes/cobrar.html', orden=orden)

        metodo = (request.form.get('metodo') or 'efectivo').strip()
        if metodo not in Pago.METODOS_VALIDOS:
            flash('Método de pago inválido.', 'error')
            return render_template('ordenes/cobrar.html', orden=orden)

        notas = (request.form.get('notas') or '').strip() or None

        # 1. Registrar el pago (si hay monto)
        if monto > 0:
            registrar_pago(
                orden, monto, metodo,
                usuario=current_user, notas=notas, commit=False,
            )

        # 2. Si ya está pagada, cambiar a entregado
        # Hacemos commit del pago primero para que `saldo` lo refleje
        db.session.flush()

        if orden.saldo <= 0:
            cambiar_estado_orden(
                orden, EstadoOrden.ENTREGADO, current_user,
                nota='Pago completo recibido. Equipo entregado.',
                commit=False,
            )
            db.session.commit()
            flash(f'Orden #{orden.folio} entregada y pagada.', 'success')
            return redirect(url_for('ordenes.ticket', orden_id=orden.id))

        db.session.commit()
        flash(f'Pago de {monto} registrado. Queda saldo de {orden.saldo}.',
              'warning')
        return redirect(url_for('ordenes.detalle', orden_id=orden.id))

    return render_template('ordenes/cobrar.html', orden=orden)


@bp.route('/<int:orden_id>/ticket')
@login_required
def ticket(orden_id):
    """Vista imprimible del ticket. Se abre con Ctrl+P."""
    orden = OrdenServicio.query.get_or_404(orden_id)
    return render_template('ordenes/ticket.html', orden=orden)
