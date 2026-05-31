"""Orden de servicio + entidades relacionadas (historial, fotos, pagos)."""
from datetime import datetime
from decimal import Decimal

from ..extensions import db


# =====================================================
# ESTADOS DE UNA ORDEN
# =====================================================

class EstadoOrden:
    """Estados posibles. Constantes para evitar typos."""
    RECIBIDO = 'recibido'
    EN_DIAGNOSTICO = 'en_diagnostico'
    ESPERANDO_AUTORIZACION = 'esperando_autorizacion'
    EN_REPARACION = 'en_reparacion'
    ESPERANDO_REFACCION = 'esperando_refaccion'
    LISTO_ENTREGA = 'listo_entrega'
    ENTREGADO = 'entregado'
    NO_TIENE_REPARACION = 'no_tiene_reparacion'
    CANCELADO = 'cancelado'

    LABELS = {
        RECIBIDO: 'Recibido',
        EN_DIAGNOSTICO: 'En diagnóstico',
        ESPERANDO_AUTORIZACION: 'Esperando autorización del cliente',
        EN_REPARACION: 'En reparación',
        ESPERANDO_REFACCION: 'Esperando refacción',
        LISTO_ENTREGA: 'Listo para entrega',
        ENTREGADO: 'Entregado',
        NO_TIENE_REPARACION: 'No tiene reparación',
        CANCELADO: 'Cancelado',
    }

    # Pasos lineales que ve el cliente en la barra estilo Mercado Libre.
    # Los demás estados (esperando_*, cancelado) se muestran como mensajes
    # pero no avanzan la barra.
    PASOS_CLIENTE = [
        (RECIBIDO, 'Equipo recibido', 'Tu equipo ya está en el taller'),
        (EN_DIAGNOSTICO, 'En diagnóstico', 'Nuestro técnico está revisando'),
        (EN_REPARACION, 'En reparación', 'Estamos arreglando tu equipo'),
        (LISTO_ENTREGA, 'Listo para entrega', 'Puedes pasar a recogerlo'),
        (ENTREGADO, 'Entregado', '¡Listo! Recuerda tu garantía'),
    ]

    ACTIVOS = [
        RECIBIDO, EN_DIAGNOSTICO, ESPERANDO_AUTORIZACION,
        EN_REPARACION, ESPERANDO_REFACCION, LISTO_ENTREGA,
    ]
    CERRADOS = [ENTREGADO, NO_TIENE_REPARACION, CANCELADO]
    ALL = ACTIVOS + CERRADOS

    @classmethod
    def label(cls, estado):
        return cls.LABELS.get(estado, estado)

    @classmethod
    def es_valido(cls, estado):
        return estado in cls.ALL


# =====================================================
# ORDEN DE SERVICIO
# =====================================================

class OrdenServicio(db.Model):
    __tablename__ = 'ordenes'

    id = db.Column(db.Integer, primary_key=True)
    equipo_id = db.Column(
        db.Integer, db.ForeignKey('equipos.id'), nullable=False, index=True
    )

    # Personal involucrado
    tecnico_asignado_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    recibido_por_id = db.Column(db.Integer, db.ForeignKey('users.id'))

    # Fechas (ahora SÍ DateTime, no String como en el prototipo)
    fecha_recibido = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    fecha_promesa = db.Column(db.DateTime)
    fecha_entrega = db.Column(db.DateTime)

    # Diagnóstico
    falla_descripcion = db.Column(db.Text, nullable=False)  # lo que dice el cliente
    diagnostico_tecnico = db.Column(db.Text)                # lo que encontró el técnico
    solucion = db.Column(db.Text)                           # qué se hizo

    # Si el equipo está protegido, técnico necesita acceder
    password_equipo = db.Column(db.String(100))

    # Checklist al ingreso (blindaje legal)
    checklist = db.Column(db.JSON, default=lambda: {
        'enciende': False,
        'pantalla_ok': False,
        'bocinas_ok': False,
        'camaras_ok': False,
        'microfono_ok': False,
        'botones_ok': False,
        'puerto_carga_ok': False,
        'wifi_ok': False,
    })
    observaciones_estado = db.Column(db.Text)

    # Dinero (Decimal, no Float — evita errores de redondeo con pesos)
    costo_total = db.Column(db.Numeric(10, 2), default=Decimal('0'))
    anticipo = db.Column(db.Numeric(10, 2), default=Decimal('0'))

    # Estado actual (el historial completo está en HistorialEstado)
    estatus = db.Column(
        db.String(30), default=EstadoOrden.RECIBIDO,
        nullable=False, index=True
    )

    # Facturación
    quiere_factura = db.Column(db.Boolean, default=False)
    cfdi_uuid = db.Column(db.String(50))
    cfdi_xml_url = db.Column(db.String(500))
    cfdi_pdf_url = db.Column(db.String(500))

    # Garantía (se calcula al entregar)
    garantia_vence = db.Column(db.Date)

    # Token para link público de seguimiento (para no exponer el ID secuencial)
    tracking_token = db.Column(db.String(40), unique=True, index=True)

    # Relaciones
    historial = db.relationship(
        'HistorialEstado', backref='orden', lazy=True,
        order_by='HistorialEstado.fecha.desc()',
        cascade='all, delete-orphan',
    )
    fotos = db.relationship(
        'FotoEquipo', backref='orden', lazy=True,
        cascade='all, delete-orphan',
    )
    pagos = db.relationship(
        'Pago', backref='orden', lazy=True,
        cascade='all, delete-orphan',
    )

    # --- Properties calculadas ---

    @property
    def folio(self):
        return f'{self.id:05d}'

    @property
    def total_pagado(self):
        return sum(
            (p.monto for p in self.pagos if p.confirmado),
            Decimal('0'),
        )

    @property
    def saldo(self):
        total = self.costo_total or Decimal('0')
        return total - self.total_pagado

    @property
    def esta_pagada(self):
        return self.saldo <= Decimal('0')

    @property
    def esta_activa(self):
        return self.estatus in EstadoOrden.ACTIVOS

    @property
    def progreso_pct(self):
        """Porcentaje para la barra estilo Mercado Libre."""
        pasos_keys = [s[0] for s in EstadoOrden.PASOS_CLIENTE]
        if self.estatus in pasos_keys:
            idx = pasos_keys.index(self.estatus)
            return int(((idx + 1) / len(pasos_keys)) * 100)
        if self.estatus == EstadoOrden.NO_TIENE_REPARACION:
            return 100
        return 0

    @property
    def esta_en_garantia(self):
        """True si la garantía aún está vigente (90 días desde entrega)."""
        from datetime import date
        if not self.garantia_vence:
            return False
        return self.garantia_vence >= date.today()

    @property
    def dias_garantia_restantes(self):
        """Cuántos días de garantía quedan. None si no aplica."""
        from datetime import date
        if not self.garantia_vence:
            return None
        delta = self.garantia_vence - date.today()
        return max(delta.days, 0)

    @classmethod
    def buscar_ultima_orden_garantia_vigente(cls, identificador):
        """
        Busca la última orden ENTREGADA de un equipo (por serie o IMEI)
        cuya garantía esté vigente. Devuelve None si no hay.
        """
        from datetime import date
        from .equipo import Equipo
        if not identificador:
            return None
        identificador = identificador.strip().upper()
        return (
            cls.query
            .join(Equipo, cls.equipo_id == Equipo.id)
            .filter(
                db.or_(Equipo.serie == identificador, Equipo.imei == identificador),
                cls.estatus == EstadoOrden.ENTREGADO,
                cls.garantia_vence >= date.today(),
            )
            .order_by(cls.fecha_entrega.desc())
            .first()
        )

    @property
    def estatus_label(self):
        return EstadoOrden.label(self.estatus)

    def __repr__(self):
        return f'<Orden #{self.folio} estatus={self.estatus}>'


# =====================================================
# HISTORIAL DE ESTADOS (auditoría)
# =====================================================

class HistorialEstado(db.Model):
    """
    Cada cambio de estado de una orden queda registrado.
    Resuelve dos necesidades del cliente:
    1. Trazabilidad (quién hizo qué y cuándo)
    2. Construir la línea de tiempo para el cliente final
    """
    __tablename__ = 'historial_estados'

    id = db.Column(db.Integer, primary_key=True)
    orden_id = db.Column(
        db.Integer, db.ForeignKey('ordenes.id'),
        nullable=False, index=True,
    )

    estado_anterior = db.Column(db.String(30))
    estado_nuevo = db.Column(db.String(30), nullable=False)

    cambiado_por_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    nota = db.Column(db.Text)  # "se pidió la pantalla", "cliente autorizó", etc.

    fecha = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    notificado_cliente = db.Column(db.Boolean, default=False)


# =====================================================
# FOTOS DEL EQUIPO
# =====================================================

class FotoEquipo(db.Model):
    """
    Fotos del equipo: las sube el técnico (no el cliente, por acuerdo).
    El cliente solo las VE en la página de seguimiento.
    """
    __tablename__ = 'fotos_equipo'

    id = db.Column(db.Integer, primary_key=True)
    orden_id = db.Column(
        db.Integer, db.ForeignKey('ordenes.id'),
        nullable=False, index=True,
    )

    # Ruta en el storage. La interpretación depende del backend:
    # - local: ruta relativa en disco
    # - s3: key dentro del bucket
    storage_key = db.Column(db.String(500), nullable=False)
    thumbnail_key = db.Column(db.String(500))

    momento = db.Column(db.String(30))  # 'ingreso', 'avance', 'entrega'
    descripcion = db.Column(db.String(255))

    subida_por_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    visible_cliente = db.Column(db.Boolean, default=True)
    fecha = db.Column(db.DateTime, default=datetime.utcnow)


# =====================================================
# PAGOS
# =====================================================

class Pago(db.Model):
    """
    Cada movimiento de dinero asociado a una orden.
    El cliente acordó solo anticipo + saldo (no abonos parciales),
    pero modelar como tabla separada permite:
    - Múltiples métodos (anticipo efectivo + saldo tarjeta)
    - Soporte futuro de abonos sin migración
    - Solución al problema actual: tener todo cobro REGISTRADO
      (era la queja del cliente: "se agarra dinero y nadie lo nota")
    """
    __tablename__ = 'pagos'

    METODO_EFECTIVO = 'efectivo'
    METODO_TARJETA = 'tarjeta'
    METODO_TRANSFERENCIA = 'transferencia'
    METODOS_VALIDOS = [METODO_EFECTIVO, METODO_TARJETA, METODO_TRANSFERENCIA]

    TIPO_ANTICIPO = 'anticipo'
    TIPO_SALDO = 'saldo'
    TIPO_CONTADO = 'contado'

    id = db.Column(db.Integer, primary_key=True)
    orden_id = db.Column(
        db.Integer, db.ForeignKey('ordenes.id'),
        nullable=False, index=True,
    )

    monto = db.Column(db.Numeric(10, 2), nullable=False)
    metodo = db.Column(db.String(30), nullable=False)
    tipo = db.Column(db.String(20), default=TIPO_ANTICIPO)

    # Datos para pagos electrónicos
    referencia_externa = db.Column(db.String(100))  # ID de Stripe/Conekta/transferencia
    confirmado = db.Column(db.Boolean, default=True)

    recibido_por_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    fecha = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    notas = db.Column(db.String(255))
