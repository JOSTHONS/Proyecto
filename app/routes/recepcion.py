"""Flujo de recepción de equipos con campos separados + alertas garantía."""
import re
from datetime import datetime
from decimal import Decimal, InvalidOperation

from flask import (
    Blueprint, abort, flash, jsonify, redirect, render_template, request,
    url_for,
)
from flask_login import current_user

from ..extensions import db
from ..models import (
    Cliente, Equipo, EstadoOrden, HistorialEstado, OrdenServicio,
)
from ..models.user import Role
from ..services import serial_lookup
from ..services.clientes import buscar_clientes, buscar_equipo_por_identificador
from ..services.ordenes import registrar_pago
from ..utils.decorators import requiere_rol
from ..utils.tokens import generar_tracking_token

bp = Blueprint('recepcion', __name__, url_prefix='/recepcion')

solo_recepcion = requiere_rol(Role.CAJERO, Role.DUENO)


# =====================================================
# Validadores server-side
# =====================================================
RE_TELEFONO = re.compile(r'^\d{10}$')
RE_NOMBRE = re.compile(r'^[A-Za-zÁÉÍÓÚáéíóúÑñÜü ]{2,50}$')
RE_EMAIL = re.compile(r'^[^\s@]+@[^\s@]+\.[^\s@]{2,}$')
RE_CP = re.compile(r'^\d{5}$')
RE_RFC = re.compile(r'^[A-ZÑ&]{3,4}\d{6}[A-Z0-9]{3}$')
RE_IMEI = re.compile(r'^\d{14,17}$')
RE_SERIE_APPLE = re.compile(r'^[A-Z0-9]{10,12}$')


def _limpiar(valor):
    if valor is None:
        return None
    v = str(valor).strip()
    return v if v else None


# =====================================================
# Rutas
# =====================================================

@bp.route('/')
@solo_recepcion
def buscar():
    """Pantalla de búsqueda inteligente (autocomplete)."""
    return render_template('recepcion/buscar.html')


@bp.route('/buscar', methods=['POST'])
@solo_recepcion
def procesar_busqueda():
    """Procesa el form clásico (sin autocomplete) o el ID directo."""
    cliente_id = request.form.get('cliente_id')
    if cliente_id:
        return redirect(url_for('recepcion.nueva_orden', cliente_id=cliente_id))

    telefono = _limpiar(request.form.get('telefono')) or ''
    if not RE_TELEFONO.match(telefono):
        flash('Teléfono inválido: deben ser 10 dígitos.', 'error')
        return redirect(url_for('recepcion.buscar'))

    cliente = Cliente.query.filter_by(telefono=telefono).first()
    if cliente:
        return redirect(url_for('recepcion.nueva_orden', cliente_id=cliente.id))
    return redirect(url_for('recepcion.cliente_nuevo', telefono=telefono))


@bp.route('/cliente-nuevo', methods=['GET', 'POST'])
@solo_recepcion
def cliente_nuevo():
    """Alta con campos separados de nombre y dirección."""
    if request.method == 'POST':
        nombre = _limpiar(request.form.get('nombre'))
        apellido_paterno = _limpiar(request.form.get('apellido_paterno'))
        apellido_materno = _limpiar(request.form.get('apellido_materno'))
        telefono = _limpiar(request.form.get('telefono'))
        email = _limpiar(request.form.get('email'))

        errores = []
        if not nombre or not RE_NOMBRE.match(nombre):
            errores.append('Nombre inválido (solo letras, 2-50 caracteres).')
        if not apellido_paterno or not RE_NOMBRE.match(apellido_paterno):
            errores.append('Apellido paterno inválido.')
        if apellido_materno and not RE_NOMBRE.match(apellido_materno):
            errores.append('Apellido materno inválido.')
        if not telefono or not RE_TELEFONO.match(telefono):
            errores.append('Teléfono inválido (10 dígitos).')
        if email and not RE_EMAIL.match(email):
            errores.append('Email inválido.')

        cp = _limpiar(request.form.get('codigo_postal'))
        if cp and not RE_CP.match(cp):
            errores.append('CP inválido (5 dígitos).')

        if errores:
            for e in errores:
                flash(e, 'error')
            return render_template('recepcion/cliente_nuevo.html',
                                  datos=request.form)

        if Cliente.query.filter_by(telefono=telefono).first():
            flash('Ese teléfono ya está registrado.', 'warning')
            return redirect(url_for('recepcion.buscar'))

        cliente = Cliente(
            nombre=nombre,
            apellido_paterno=apellido_paterno,
            apellido_materno=apellido_materno,
            telefono=telefono,
            email=email,
            calle=_limpiar(request.form.get('calle')),
            numero_exterior=_limpiar(request.form.get('numero_exterior')),
            numero_interior=_limpiar(request.form.get('numero_interior')),
            colonia=_limpiar(request.form.get('colonia')),
            ciudad=_limpiar(request.form.get('ciudad')),
            estado=_limpiar(request.form.get('estado')),
            codigo_postal=cp,
        )
        db.session.add(cliente)
        db.session.commit()

        flash(f'Cliente {cliente.nombre_completo} registrado.', 'success')
        return redirect(url_for('recepcion.nueva_orden', cliente_id=cliente.id))

    return render_template(
        'recepcion/cliente_nuevo.html',
        datos={'telefono': request.args.get('telefono', '')},
    )


@bp.route('/cliente/<int:cliente_id>/nueva-orden', methods=['GET', 'POST'])
@solo_recepcion
def nueva_orden(cliente_id):
    cliente = Cliente.query.get_or_404(cliente_id)

    if request.method == 'POST':
        try:
            orden = _crear_orden_desde_form(cliente, request.form)
        except ValueError as e:
            flash(str(e), 'error')
            return render_template('recepcion/nueva_orden.html',
                                  cliente=cliente, datos=request.form)

        flash(f'Orden #{orden.folio} creada.', 'success')
        return redirect(url_for('ordenes.ticket', orden_id=orden.id))

    # Mostrar equipos previos del cliente (para detección recurrente)
    equipos_previos = cliente.equipos[-5:] if cliente.equipos else []

    return render_template(
        'recepcion/nueva_orden.html',
        cliente=cliente, datos={}, equipos_previos=equipos_previos,
    )


def _crear_orden_desde_form(cliente, form):
    """Crea Equipo + OrdenServicio (+ Pago si hay anticipo)."""

    tipo = _limpiar(form.get('tipo'))

    marca = _limpiar(form.get('marca'))
    if marca == 'Otro':
        marca = _limpiar(form.get('marca_libre'))

    modelo = _limpiar(form.get('modelo'))
    if modelo and modelo.lower().startswith('otro'):
        modelo = _limpiar(form.get('modelo_libre'))

    numero_modelo = (
        _limpiar(form.get('numero_modelo_libre'))
        or _limpiar(form.get('numero_modelo_input'))
        or _limpiar(form.get('numero_modelo_select'))
    )
    if numero_modelo:
        numero_modelo = numero_modelo.upper()
        if numero_modelo.lower().startswith('otro'):
            numero_modelo = None

    if not tipo:
        raise ValueError('Selecciona el tipo de equipo.')
    if not marca:
        raise ValueError('La marca es obligatoria.')
    if not modelo:
        raise ValueError('El modelo es obligatorio.')

    # --- Falla (combo + libre) ---
    falla_select = _limpiar(form.get('falla_comun'))
    falla_libre = _limpiar(form.get('falla_descripcion'))
    if falla_select and falla_select.lower() != 'otra':
        falla = falla_select
        if falla_libre:
            falla += '. ' + falla_libre
    else:
        falla = falla_libre

    if not falla or len(falla) < 5:
        raise ValueError('Describe la falla con al menos 5 caracteres.')

    serie = _limpiar(form.get('serie'))
    imei = _limpiar(form.get('imei'))

    if serie:
        serie = serie.upper()
        if not RE_SERIE_APPLE.match(serie):
            raise ValueError('Serie inválida (10-12 alfanuméricos).')
    if imei and not RE_IMEI.match(imei):
        raise ValueError('IMEI inválido (14-17 dígitos).')

    costo = _parse_decimal(form.get('costo_total'), default=Decimal('0'))
    anticipo = _parse_decimal(form.get('anticipo'), default=Decimal('0'))
    if costo < 0 or anticipo < 0:
        raise ValueError('Los montos no pueden ser negativos.')
    if anticipo > costo:
        raise ValueError('El anticipo no puede ser mayor al costo total.')

    fecha_promesa = None
    fp = _limpiar(form.get('fecha_promesa'))
    if fp:
        for fmt in ('%Y-%m-%dT%H:%M', '%Y-%m-%d'):
            try:
                fecha_promesa = datetime.strptime(fp, fmt)
                break
            except ValueError:
                continue
        if not fecha_promesa:
            raise ValueError('Fecha de promesa con formato inválido.')

    checklist = {
        'enciende': bool(form.get('chk_enciende')),
        'pantalla_ok': bool(form.get('chk_pantalla')),
        'bocinas_ok': bool(form.get('chk_bocinas')),
        'camaras_ok': bool(form.get('chk_camaras')),
        'microfono_ok': bool(form.get('chk_microfono')),
        'botones_ok': bool(form.get('chk_botones')),
        'puerto_carga_ok': bool(form.get('chk_puerto_carga')),
        'wifi_ok': bool(form.get('chk_wifi')),
    }

    quiere_factura = bool(form.get('quiere_factura'))
    if quiere_factura:
        rfc = _limpiar(form.get('rfc'))
        razon = _limpiar(form.get('razon_social'))
        if rfc:
            rfc = rfc.upper()
            if not RE_RFC.match(rfc):
                raise ValueError('RFC inválido. Formato: AAAA######AAA.')
            cliente.rfc = rfc
        if razon:
            cliente.razon_social = razon
        cliente.regimen_fiscal = _limpiar(form.get('regimen_fiscal')) or cliente.regimen_fiscal
        cliente.uso_cfdi = _limpiar(form.get('uso_cfdi')) or cliente.uso_cfdi

    # --- ¿El equipo es recurrente? ---
    # Si el cajero marcó "usar equipo previo" en el form, usamos ese.
    equipo_previo_id = _limpiar(form.get('equipo_previo_id'))
    if equipo_previo_id:
        equipo = Equipo.query.get(int(equipo_previo_id))
        if not equipo or equipo.cliente_id != cliente.id:
            raise ValueError('Equipo previo inválido.')
    else:
        equipo = Equipo(
            cliente_id=cliente.id,
            tipo=tipo,
            marca=marca,
            modelo=modelo,
            numero_modelo=numero_modelo,
            capacidad=_limpiar(form.get('capacidad')),
            serie=serie,
            imei=imei,
        )

        identificador = serie or imei
        if identificador:
            resultado = serial_lookup.lookup(identificador)
            if resultado:
                serial_lookup.aplicar_a_equipo(equipo, resultado)

        db.session.add(equipo)
        db.session.flush()

    orden = OrdenServicio(
        equipo_id=equipo.id,
        recibido_por_id=current_user.id,
        falla_descripcion=falla,
        password_equipo=_limpiar(form.get('password_equipo')),
        observaciones_estado=_limpiar(form.get('observaciones_estado')),
        checklist=checklist,
        costo_total=costo,
        anticipo=anticipo,
        estatus=EstadoOrden.RECIBIDO,
        fecha_promesa=fecha_promesa,
        quiere_factura=quiere_factura,
        tracking_token=generar_tracking_token(),
    )
    db.session.add(orden)
    db.session.flush()

    db.session.add(HistorialEstado(
        orden_id=orden.id,
        estado_anterior=None,
        estado_nuevo=EstadoOrden.RECIBIDO,
        cambiado_por_id=current_user.id,
        nota='Orden creada',
    ))

    if anticipo > 0:
        metodo = _limpiar(form.get('metodo_anticipo')) or 'efectivo'
        registrar_pago(
            orden, anticipo, metodo,
            tipo='anticipo',
            usuario=current_user,
            notas='Anticipo capturado en recepción',
            commit=False,
        )

    db.session.commit()
    return orden


# =====================================================
# API: auto-llenado por serial/IMEI
# =====================================================

@bp.route('/api/lookup-serial')
@solo_recepcion
def api_lookup_serial():
    identificador = _limpiar(request.args.get('q')) or ''
    if not identificador:
        return jsonify({'found': False, 'reason': 'sin_query'})

    resultado = serial_lookup.lookup(identificador)
    if not resultado:
        return jsonify({'found': False, 'reason': 'sin_match'})

    return jsonify({'found': True, 'data': resultado.to_dict()})


def _parse_decimal(value, default=Decimal('0')):
    if value is None or value == '':
        return default
    try:
        return Decimal(str(value).replace(',', '').strip())
    except (InvalidOperation, ValueError):
        raise ValueError(f'Monto inválido: "{value}"')
