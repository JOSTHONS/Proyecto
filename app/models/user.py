"""Usuarios internos del sistema (cajero, técnico, dueño)."""
from datetime import datetime

from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

from ..extensions import db, login_manager


class Role:
    """
    Roles del sistema. Usamos constantes en lugar de tabla porque son fijos
    y pocos. Si en el futuro se necesita granularidad de permisos, se migra
    a tabla con relación many-to-many.
    """
    CAJERO = 'cajero'
    TECNICO = 'tecnico'
    DUENO = 'dueno'

    ALL = [CAJERO, TECNICO, DUENO]
    LABELS = {
        CAJERO: 'Cajero',
        TECNICO: 'Técnico',
        DUENO: 'Dueño',
    }

    @classmethod
    def es_valido(cls, role):
        return role in cls.ALL

    @classmethod
    def label(cls, role):
        return cls.LABELS.get(role, role)


class User(UserMixin, db.Model):
    """Usuario interno del sistema."""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False, index=True)
    nombre_completo = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default=Role.CAJERO)
    activo = db.Column(db.Boolean, default=True, nullable=False)

    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    ultimo_login = db.Column(db.DateTime)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    # --- Helpers de permisos ---
    # El cliente acordó que técnicos (que son los dueños y sus hijos)
    # pueden ver dinero. Si en el futuro se separa, basta cambiar
    # `puede_ver_dinero` para reflejarlo sin tocar las vistas.

    def es_dueno(self):
        return self.role == Role.DUENO

    def es_tecnico(self):
        return self.role in (Role.TECNICO, Role.DUENO)

    def es_cajero(self):
        return self.role in (Role.CAJERO, Role.DUENO)

    def puede_ver_dinero(self):
        return True  # Por acuerdo con el cliente. Cambiar si se restringe.

    def puede_administrar_usuarios(self):
        return self.es_dueno()

    def __repr__(self):
        return f'<User {self.username} ({self.role})>'


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))
