"""
Consulta interna de órdenes: por folio o por teléfono del cliente.
Esta es la consulta para el personal interno (cajero/técnico).
La consulta pública (cliente final) viene en Fase 4.
"""
from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import login_required

from ..models import Cliente, OrdenServicio
from ..models.user import Role
from ..utils.decorators import requiere_rol

bp = Blueprint('consulta', __name__, url_prefix='/consulta')


@bp.route('/', methods=['GET', 'POST'])
@requiere_rol(Role.CAJERO, Role.TECNICO, Role.DUENO)
def buscar():
    """Búsqueda por folio o teléfono."""
    resultados = None
    busqueda = ''

    if request.method == 'POST':
        busqueda = (request.form.get('busqueda') or '').strip()
        if not busqueda:
            flash('Captura un folio o teléfono.', 'warning')
            return render_template('consulta/buscar.html')

        # Si es solo dígitos:
        # - 5+ dígitos → puede ser teléfono
        # - menos → puede ser folio
        # Si es alfa → probablemente nombre, buscamos por nombre del cliente.
        resultados = _buscar(busqueda)

        # Si encontramos exactamente 1 orden, ir directo al detalle.
        if len(resultados) == 1:
            return redirect(url_for('ordenes.detalle',
                                   orden_id=resultados[0].id))

    return render_template('consulta/buscar.html',
                          resultados=resultados, busqueda=busqueda)


def _buscar(termino):
    """
    Estrategia de búsqueda en cascada.
    Regresa lista de OrdenServicio.
    """
    # 1. Si parece folio numérico → buscar por ID
    if termino.isdigit():
        folio_int = int(termino)
        # Pueden ser folios sin ceros a la izquierda
        orden = OrdenServicio.query.get(folio_int)
        if orden:
            return [orden]

        # 2. Si tiene 7+ dígitos también puede ser teléfono
        if len(termino) >= 7:
            return _buscar_por_telefono(termino)
        return []

    # 3. Alfanumérico → buscar por nombre del cliente (LIKE)
    return _buscar_por_nombre(termino)


def _buscar_por_telefono(telefono):
    cliente = Cliente.query.filter_by(telefono=telefono).first()
    if not cliente:
        return []
    # Devolver todas sus órdenes (más recientes primero)
    ordenes = []
    for equipo in cliente.equipos:
        ordenes.extend(equipo.ordenes)
    ordenes.sort(key=lambda o: o.fecha_recibido, reverse=True)
    return ordenes


def _buscar_por_nombre(termino):
    clientes = (
        Cliente.query
        .filter(Cliente.nombre.ilike(f'%{termino}%'))
        .limit(20)
        .all()
    )
    ordenes = []
    for c in clientes:
        for e in c.equipos:
            ordenes.extend(e.ordenes)
    ordenes.sort(key=lambda o: o.fecha_recibido, reverse=True)
    return ordenes[:30]
