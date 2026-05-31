"""
Endpoints JSON internos.

- /api/cp/<cp>                       → consulta SEPOMEX
- /api/buscar-cliente?q=...          → autocomplete búsqueda inteligente
- /api/equipo-por-identificador?q=   → detección de equipo recurrente
"""
import logging

from flask import Blueprint, jsonify, request
from flask_login import login_required

from ..models import OrdenServicio
from ..services import clientes as servicios_clientes

logger = logging.getLogger(__name__)

bp = Blueprint('api', __name__, url_prefix='/api')


# =====================================================
# SEPOMEX: CP → colonias, ciudad, estado
# =====================================================

SEPOMEX_PROVIDERS = [
    'https://sepomex.nitrostudio.com.mx/api/latest/cp/{cp}.json',
]


@bp.route('/cp/<string:cp>')
@login_required
def consultar_codigo_postal(cp):
    """
    Devuelve los datos de un CP. Intenta una API externa y cachea en BD
    para consultas subsecuentes.
    """
    if not (cp.isdigit() and len(cp) == 5):
        return jsonify({'found': False, 'error': 'cp_invalido'}), 400

    # --- Cache local primero ---
    cached = _consultar_cache_cp(cp)
    if cached:
        return jsonify(cached)

    # --- API externa ---
    import requests
    for url_template in SEPOMEX_PROVIDERS:
        url = url_template.format(cp=cp)
        try:
            resp = requests.get(url, timeout=8)
            if resp.status_code == 404:
                continue
            resp.raise_for_status()
            data = resp.json()
        except (requests.RequestException, ValueError) as e:
            logger.warning('Error consultando %s: %s', url, e)
            continue

        if data.get('error'):
            continue
        postcodes = (data.get('data') or {}).get('postcodes') or []
        if not postcodes:
            continue

        primero = postcodes[0]
        colonias = []
        seen = set()
        for p in postcodes:
            asenta = (p.get('d_asenta') or '').strip()
            if asenta and asenta not in seen:
                colonias.append(asenta)
                seen.add(asenta)

        respuesta = {
            'found': True,
            'cp': cp,
            'estado': primero.get('d_estado', '').strip(),
            'municipio': primero.get('d_mnpio', '').strip(),
            'ciudad': (primero.get('d_ciudad') or primero.get('d_mnpio') or '').strip(),
            'colonias': colonias,
            'fuente': 'nitrostudio',
        }

        # Guardar en cache local
        _guardar_cache_cp(cp, respuesta)

        return jsonify(respuesta)

    return jsonify({
        'found': False,
        'cp': cp,
        'mensaje': 'CP no encontrado. Verifica los dígitos o captura manual.',
    }), 404


def _consultar_cache_cp(cp: str):
    """Busca el CP en la BD local."""
    try:
        from ..models.catalogo import CodigoPostalCache
        cached = CodigoPostalCache.query.get(cp)
        if not cached:
            return None
        return {
            'found': True,
            'cp': cp,
            'estado': cached.estado,
            'municipio': cached.municipio,
            'ciudad': cached.ciudad or cached.municipio,
            'colonias': cached.colonias_list,
            'fuente': 'cache_local',
        }
    except Exception as e:
        logger.warning('Cache CP error: %s', e)
        return None


def _guardar_cache_cp(cp: str, datos: dict):
    """Guarda el resultado en cache para próximas consultas."""
    try:
        from ..extensions import db
        from ..models.catalogo import CodigoPostalCache
        # Si ya existe, actualizar; si no, crear
        cached = CodigoPostalCache.query.get(cp)
        if not cached:
            cached = CodigoPostalCache(cp=cp)
            db.session.add(cached)
        cached.estado = datos.get('estado', '')
        cached.municipio = datos.get('municipio', '')
        cached.ciudad = datos.get('ciudad', '')
        cached.colonias_list = datos.get('colonias', [])
        db.session.commit()
    except Exception as e:
        logger.warning('No se pudo cachear CP %s: %s', cp, e)


# =====================================================
# Búsqueda inteligente de clientes (autocomplete)
# =====================================================

@bp.route('/buscar-cliente')
@login_required
def buscar_cliente():
    """
    Devuelve hasta 10 clientes que coinciden con el término.
    Detecta automáticamente si es teléfono, IMEI, RFC o nombre.
    """
    termino = (request.args.get('q') or '').strip()
    if len(termino) < 2:
        return jsonify({'results': []})

    clientes = servicios_clientes.buscar_clientes(termino, limite=10)
    return jsonify({
        'results': [
            {
                'id': c.id,
                'nombre_completo': c.nombre_completo,
                'telefono': c.telefono,
                'email': c.email,
                'tiene_factura': c.tiene_datos_fiscales,
            }
            for c in clientes if c
        ]
    })


# =====================================================
# Equipo recurrente + alerta de garantía
# =====================================================

@bp.route('/equipo-por-identificador')
@login_required
def equipo_por_identificador():
    """
    Dado un serial/IMEI, devuelve si el equipo ya existe en nuestra BD
    y si hay alguna garantía vigente.
    """
    q = (request.args.get('q') or '').strip()
    if len(q) < 6:
        return jsonify({'found': False})

    equipo = servicios_clientes.buscar_equipo_por_identificador(q)
    if not equipo:
        return jsonify({'found': False, 'q': q})

    # Hay garantía vigente?
    orden_garantia = OrdenServicio.buscar_ultima_orden_garantia_vigente(q)

    respuesta = {
        'found': True,
        'q': q,
        'equipo': {
            'id': equipo.id,
            'tipo': equipo.tipo,
            'marca': equipo.marca,
            'modelo': equipo.modelo,
            'numero_modelo': equipo.numero_modelo,
            'capacidad': equipo.capacidad,
            'serie': equipo.serie,
            'imei': equipo.imei,
        },
        'cliente': {
            'id': equipo.propietario.id,
            'nombre_completo': equipo.propietario.nombre_completo,
            'telefono': equipo.propietario.telefono,
        } if equipo.propietario else None,
    }

    if orden_garantia:
        respuesta['garantia'] = {
            'orden_id': orden_garantia.id,
            'folio': orden_garantia.folio,
            'vence': orden_garantia.garantia_vence.isoformat(),
            'dias_restantes': orden_garantia.dias_garantia_restantes,
            'falla_anterior': orden_garantia.falla_descripcion,
            'solucion_anterior': orden_garantia.solucion,
        }

    return jsonify(respuesta)
