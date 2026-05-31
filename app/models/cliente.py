"""Modelo Cliente con nombre y dirección separados."""
from datetime import datetime

from ..extensions import db


class Cliente(db.Model):
    __tablename__ = 'clientes'

    id = db.Column(db.Integer, primary_key=True)

    # --- Nombre (separado en 3 campos como pidió el cliente) ---
    nombre = db.Column(db.String(50), nullable=False)
    apellido_paterno = db.Column(db.String(50), nullable=False)
    apellido_materno = db.Column(db.String(50))  # opcional (algunas personas no tienen)

    telefono = db.Column(db.String(20), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), index=True)

    # --- Dirección (calle, # exterior, # interior por separado) ---
    calle = db.Column(db.String(120))
    numero_exterior = db.Column(db.String(20))
    numero_interior = db.Column(db.String(20))
    colonia = db.Column(db.String(100))
    ciudad = db.Column(db.String(80))
    estado = db.Column(db.String(60))
    codigo_postal = db.Column(db.String(10))

    # --- Datos fiscales ---
    rfc = db.Column(db.String(20))
    razon_social = db.Column(db.String(150))
    regimen_fiscal = db.Column(db.String(10))
    uso_cfdi = db.Column(db.String(10))
    cp_fiscal = db.Column(db.String(10))

    # --- Preferencias ---
    quiere_factura_default = db.Column(db.Boolean, default=False)
    acepta_notificaciones = db.Column(db.Boolean, default=True)

    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    fecha_actualizacion = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    equipos = db.relationship(
        'Equipo', backref='propietario', lazy=True,
        cascade='all, delete-orphan'
    )

    # --- Propiedades calculadas ---

    @property
    def nombre_completo(self):
        """Junta nombre + apellidos para mostrar en pantallas y tickets."""
        partes = [self.nombre, self.apellido_paterno]
        if self.apellido_materno:
            partes.append(self.apellido_materno)
        return ' '.join(p for p in partes if p)

    @property
    def direccion_completa(self):
        """Construye la dirección leíble."""
        partes_calle = []
        if self.calle:
            partes_calle.append(self.calle)
        if self.numero_exterior:
            partes_calle.append(f'#{self.numero_exterior}')
        if self.numero_interior:
            partes_calle.append(f'int. {self.numero_interior}')

        linea1 = ' '.join(partes_calle) if partes_calle else None

        partes = [linea1, self.colonia, self.ciudad, self.estado]
        if self.codigo_postal:
            partes.append(f'C.P. {self.codigo_postal}')

        completa = ', '.join(p for p in partes if p)
        return completa or 'Sin dirección registrada'

    @property
    def tiene_datos_fiscales(self):
        return bool(self.rfc and self.razon_social)

    def __repr__(self):
        return f'<Cliente {self.nombre_completo} ({self.telefono})>'
