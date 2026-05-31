"""Modelo Equipo (dispositivo del cliente)."""
from datetime import datetime

from ..extensions import db


class Equipo(db.Model):
    """
    Representa un dispositivo del cliente. Un cliente puede tener varios
    equipos y cada equipo puede tener varias órdenes a lo largo del tiempo
    (historial completo del dispositivo).
    """
    __tablename__ = 'equipos'

    id = db.Column(db.Integer, primary_key=True)
    cliente_id = db.Column(
        db.Integer, db.ForeignKey('clientes.id'), nullable=False, index=True
    )

    # Identificación general
    tipo = db.Column(db.String(30))    # iPhone, iPad, Mac, Watch, AirPods, Android, Otro
    marca = db.Column(db.String(50), nullable=False)
    modelo = db.Column(db.String(100), nullable=False)  # Modelo comercial: "iPhone 13 Pro"
    numero_modelo = db.Column(db.String(30))  # Número impreso en el equipo: "A2483"
    capacidad = db.Column(db.String(20))  # 64GB, 128GB, etc.

    # Identificadores únicos
    serie = db.Column(db.String(50), index=True)
    imei = db.Column(db.String(20), index=True)

    # --- Info enriquecida por API de tercero (solo Apple) ---
    es_apple = db.Column(db.Boolean, default=False)
    apple_warranty_status = db.Column(db.String(50))   # "In Warranty", "Out Of Warranty"
    apple_care_activo = db.Column(db.Boolean)
    apple_purchase_date = db.Column(db.Date)
    apple_data_fetched_at = db.Column(db.DateTime)
    # Guardamos la respuesta cruda completa: los servicios de tercero
    # cambian su esquema, y así no perdemos campos nuevos.
    apple_data_raw = db.Column(db.JSON)

    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)

    ordenes = db.relationship('OrdenServicio', backref='equipo', lazy=True)

    @property
    def descripcion_corta(self):
        partes = [self.marca, self.modelo]
        if self.capacidad:
            partes.append(self.capacidad)
        return ' '.join(partes)

    @property
    def descripcion_completa(self):
        """Incluye número de modelo si existe."""
        base = self.descripcion_corta
        if self.numero_modelo:
            return f'{base} ({self.numero_modelo})'
        return base

    @property
    def identificador_principal(self):
        """Para mostrar al recepcionista."""
        return self.imei or self.serie or f'Equipo #{self.id}'

    def __repr__(self):
        return f'<Equipo {self.descripcion_corta} #{self.id}>'
