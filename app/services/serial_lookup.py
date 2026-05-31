"""
Búsqueda de info de dispositivos por serial/IMEI.

Estrategia (cascada):
1. Cache local (tabla AppleTAC) — gratis, instantáneo
2. API externa configurable:
   - Reincubate DeviceIdentifier API (modo anónimo gratis, paid $1/consulta)
   - SICKW (paid $0.10/consulta)
3. Si todo falla → captura manual

Configuración por env vars:
    IMEI_API_PROVIDER=reincubate|sickw   (default: reincubate)
    IMEI_API_KEY=...                      (opcional; sin key = modo anónimo
                                           para Reincubate, no funciona SICKW)
    RI_DEVID_TOKEN=...                    (alternativa específica Reincubate)
"""
import logging
import re
from datetime import datetime, date
from typing import Optional

from flask import current_app

from ..models.catalogo import AppleTAC

logger = logging.getLogger(__name__)


class SerialLookupResult:
    """Resultado normalizado independiente del proveedor."""

    def __init__(
        self,
        modelo: Optional[str] = None,
        tipo: Optional[str] = None,
        numero_modelo: Optional[str] = None,
        capacidad: Optional[str] = None,
        color: Optional[str] = None,
        warranty_status: Optional[str] = None,
        apple_care: Optional[bool] = None,
        purchase_date: Optional[date] = None,
        manufacture_date: Optional[date] = None,
        es_apple: bool = False,
        imagen_url: Optional[str] = None,
        raw: Optional[dict] = None,
        fuente: str = 'manual',
    ):
        self.modelo = modelo
        self.tipo = tipo
        self.numero_modelo = numero_modelo
        self.capacidad = capacidad
        self.color = color
        self.warranty_status = warranty_status
        self.apple_care = apple_care
        self.purchase_date = purchase_date
        self.manufacture_date = manufacture_date
        self.es_apple = es_apple
        self.imagen_url = imagen_url
        self.raw = raw or {}
        self.fuente = fuente

    def to_dict(self):
        return {
            'modelo': self.modelo,
            'tipo': self.tipo,
            'numero_modelo': self.numero_modelo,
            'capacidad': self.capacidad,
            'color': self.color,
            'warranty_status': self.warranty_status,
            'apple_care': self.apple_care,
            'purchase_date': self.purchase_date.isoformat() if self.purchase_date else None,
            'manufacture_date': self.manufacture_date.isoformat() if self.manufacture_date else None,
            'es_apple': self.es_apple,
            'imagen_url': self.imagen_url,
            'fuente': self.fuente,
        }


# =====================================================
# Identificación del tipo de identificador (Apple serial vs IMEI vs modelo)
# =====================================================

def _identificar_tipo(valor: str) -> str:
    """
    Decide qué tipo de identificador es un valor para saber qué endpoint usar.
    Returns: 'apple_serial' | 'imei' | 'apple_model' | 'unknown'
    """
    valor = (valor or '').strip().upper()
    if not valor:
        return 'unknown'

    # IMEI: solo dígitos, 14-17
    if valor.isdigit() and 14 <= len(valor) <= 17:
        return 'imei'

    # Apple model number: A#### (A seguido de 4-5 dígitos)
    if re.match(r'^A\d{4,5}$', valor):
        return 'apple_model'

    # Apple serial: 10-12 alfanuméricos
    if re.match(r'^[A-Z0-9]{10,12}$', valor):
        return 'apple_serial'

    return 'unknown'


# =====================================================
# Proveedor 1: TAC local
# =====================================================

def _lookup_local_tac(identificador: str) -> Optional[SerialLookupResult]:
    """Solo aplica para IMEIs (TAC = primeros 8 dígitos)."""
    tipo = _identificar_tipo(identificador)
    if tipo != 'imei':
        return None
    tac_record = AppleTAC.lookup(identificador)
    if not tac_record:
        return None
    return SerialLookupResult(
        modelo=tac_record.modelo,
        tipo=tac_record.tipo,
        es_apple=(tac_record.fabricante == 'Apple'),
        fuente='tac_local',
    )


# =====================================================
# Proveedor 2: Reincubate DeviceIdentifier API
# Endpoint: https://di-api.reincubate.com/v1/
# Modo anónimo: gratis con rate-limit
# Modo autenticado: $1 USD/consulta con token
# =====================================================

REINCUBATE_BASE = 'https://di-api.reincubate.com/v1'


def _lookup_reincubate(identificador: str) -> Optional[SerialLookupResult]:
    """
    Consulta Reincubate. Si no hay token, usa modo anónimo (gratis con rate-limit).
    """
    try:
        import requests
    except ImportError:
        logger.error('Librería requests no instalada')
        return None

    tipo = _identificar_tipo(identificador)
    if tipo == 'unknown':
        return None

    # Mapeo de tipo → endpoint
    endpoints = {
        'apple_serial': f'{REINCUBATE_BASE}/apple-serials/{identificador}/',
        'imei': f'{REINCUBATE_BASE}/gsma-imeis/{identificador}/',
        'apple_model': f'{REINCUBATE_BASE}/apple-models/{identificador}/',
    }
    url = endpoints.get(tipo)
    if not url:
        return None

    # Auth: token si está configurado, anónimo si no
    headers = {'Accept': 'application/json'}
    token = (
        current_app.config.get('RI_DEVID_TOKEN')
        or current_app.config.get('IMEI_API_KEY')
    )
    if token:
        headers['Authorization'] = f'Token {token}'

    try:
        resp = requests.get(url, headers=headers, timeout=10)
        if resp.status_code == 404:
            logger.info('Reincubate: no encontró %s', identificador)
            return None
        resp.raise_for_status()
        data = resp.json()
    except requests.RequestException as e:
        logger.warning('Error consultando Reincubate %s: %s', identificador, e)
        return None
    except ValueError:
        logger.warning('Reincubate devolvió no-JSON')
        return None

    # Parsear (formato varía por endpoint)
    return _parsear_reincubate(data, tipo, identificador)


def _parsear_reincubate(data: dict, tipo_id: str, identificador: str) -> SerialLookupResult:
    """Adapta la respuesta de Reincubate a SerialLookupResult."""

    # Inicializar valores
    result = SerialLookupResult(
        es_apple=False,
        raw=data,
        fuente=f'reincubate_{tipo_id}',
    )

    # --- Modelo y tipo de producto ---
    product = data.get('product') or {}
    if product:
        result.modelo = product.get('sku') or product.get('skuHint')
        line = product.get('line', '').lower()
        if 'iphone' in line:
            result.tipo = 'iPhone'
        elif 'ipad' in line:
            result.tipo = 'iPad'
        elif 'mac' in line:
            result.tipo = 'Mac'
        elif 'watch' in line:
            result.tipo = 'Watch'
        elif 'airpod' in line:
            result.tipo = 'AirPods'
        result.es_apple = True

    # --- Configuration code (capacidad, color) ---
    cfg = data.get('configurationCode') or {}
    if cfg.get('skuHint'):
        if not result.modelo:
            result.modelo = cfg['skuHint']
        # Heurística: extraer capacidad
        cap_match = re.search(r'(\d+\s?(?:GB|TB))', cfg['skuHint'], re.IGNORECASE)
        if cap_match:
            result.capacidad = cap_match.group(1).upper().replace(' ', ' ')

    # --- Hardware (model number) ---
    hardware = data.get('hardware') or {}
    if hardware.get('model'):
        result.numero_modelo = hardware['model']

    # --- Production / manufacturing ---
    production = data.get('production') or data.get('manufacturing') or {}
    if production.get('date'):
        try:
            result.manufacture_date = datetime.strptime(
                production['date'], '%Y-%m-%d'
            ).date()
        except (ValueError, TypeError):
            pass
    elif production.get('week'):
        try:
            result.manufacture_date = datetime.strptime(
                production['week'], '%Y-%m-%d'
            ).date()
        except (ValueError, TypeError):
            pass

    # --- Warranty / AppleCare ---
    warranty = data.get('warranty') or {}
    if warranty.get('apple_care_status'):
        result.warranty_status = warranty['apple_care_status']
        result.apple_care = 'COVERED' in warranty['apple_care_status'].upper()
    elif warranty.get('apple_care_plus_status'):
        result.warranty_status = warranty['apple_care_plus_status']

    # --- Marketing image ---
    marketing = data.get('marketing') or {}
    images = marketing.get('images') or []
    if images and isinstance(images, list):
        result.imagen_url = images[0].get('url')

    return result


# =====================================================
# Proveedor 3: SICKW (alternativa más barata, pago)
# =====================================================

def _lookup_sickw(identificador: str) -> Optional[SerialLookupResult]:
    api_key = current_app.config.get('IMEI_API_KEY')
    if not api_key:
        return None  # SICKW no tiene modo anónimo

    try:
        import requests
    except ImportError:
        return None

    url = 'https://api.sickw.com/api/check'
    params = {
        'key': api_key,
        'imei': identificador,
        'service': 30,  # Apple Basic Info $0.10
        'format': 'json',
    }
    try:
        resp = requests.get(url, params=params, timeout=15)
        resp.raise_for_status()
        data = resp.json()
    except (requests.RequestException, ValueError) as e:
        logger.warning('Error SICKW: %s', e)
        return None

    if data.get('status') != 'success':
        return None

    raw_text = data.get('response', '')
    return _parsear_sickw(raw_text, data)


def _parsear_sickw(texto: str, raw: dict) -> SerialLookupResult:
    result = SerialLookupResult(es_apple=True, raw=raw, fuente='sickw')
    for linea in texto.split('\n'):
        if ':' not in linea:
            continue
        clave, _, valor = linea.partition(':')
        clave = clave.strip().lower()
        valor = valor.strip()
        if 'model description' in clave:
            result.modelo = valor.split('-')[0].strip().title()
            cap_match = re.search(r'(\d+\s?(?:GB|TB))', valor, re.IGNORECASE)
            if cap_match:
                result.capacidad = cap_match.group(1).upper()
        elif 'warranty status' in clave:
            result.warranty_status = valor
        elif 'apple care' in clave or 'applecare' in clave:
            result.apple_care = 'active' in valor.lower() or 'covered' in valor.lower()
    return result


# =====================================================
# Punto de entrada público
# =====================================================

def lookup(identificador: str) -> Optional[SerialLookupResult]:
    """
    Estrategia: TAC local → API externa → None (manual).
    """
    if not identificador or len(identificador.strip()) < 6:
        return None
    identificador = identificador.strip().upper()

    # 1. TAC local (gratis, instantáneo, solo para IMEIs)
    resultado = _lookup_local_tac(identificador)
    if resultado:
        logger.info('Lookup %s resuelto por TAC local', identificador)
        return resultado

    # 2. API externa según proveedor configurado
    proveedor = (current_app.config.get('IMEI_API_PROVIDER') or 'reincubate').lower()

    if proveedor == 'reincubate':
        resultado = _lookup_reincubate(identificador)
    elif proveedor == 'sickw':
        resultado = _lookup_sickw(identificador)
    else:
        logger.warning('Proveedor desconocido: %s', proveedor)
        return None

    if resultado:
        logger.info('Lookup %s resuelto por %s', identificador, proveedor)
        return resultado

    logger.info('Lookup %s sin info: captura manual', identificador)
    return None


def aplicar_a_equipo(equipo, resultado: SerialLookupResult):
    """Aplica el resultado al modelo Equipo sin pisar lo que ya tenía."""
    if not resultado:
        return

    if not equipo.modelo and resultado.modelo:
        equipo.modelo = resultado.modelo
    if not equipo.tipo and resultado.tipo:
        equipo.tipo = resultado.tipo
    if not equipo.numero_modelo and resultado.numero_modelo:
        equipo.numero_modelo = resultado.numero_modelo
    if not equipo.capacidad and resultado.capacidad:
        equipo.capacidad = resultado.capacidad

    if resultado.es_apple:
        equipo.es_apple = True
        if resultado.warranty_status:
            equipo.apple_warranty_status = resultado.warranty_status
        if resultado.apple_care is not None:
            equipo.apple_care_activo = resultado.apple_care
        if resultado.purchase_date:
            equipo.apple_purchase_date = resultado.purchase_date

    equipo.apple_data_raw = resultado.raw
    equipo.apple_data_fetched_at = datetime.utcnow()
