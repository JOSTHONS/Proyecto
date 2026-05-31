"""App factory para Manzanita Store."""
from flask import Flask

from .config import get_config
from .extensions import db, login_manager, migrate


def create_app(config_class=None):
    """Construye la aplicación Flask."""
    app = Flask(__name__)
    app.config.from_object(config_class or get_config())

    # Inicializar extensiones
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Inicia sesión para continuar.'
    login_manager.login_message_category = 'info'

    # Importar modelos para que SQLAlchemy los registre
    with app.app_context():
        from .models import (  # noqa: F401
            user, cliente, equipo, orden, catalogo
        )

        # En desarrollo, crear las tablas automáticamente.
        # En producción se usan migraciones (flask db upgrade).
        if app.config.get('DEBUG'):
            db.create_all()

    # Registrar blueprints
    from .routes import auth, dashboard, main, errors, recepcion, ordenes, consulta, api
    app.register_blueprint(main.bp)
    app.register_blueprint(auth.bp)
    app.register_blueprint(dashboard.bp)
    app.register_blueprint(recepcion.bp)
    app.register_blueprint(ordenes.bp)
    app.register_blueprint(consulta.bp)
    app.register_blueprint(api.bp)
    errors.register_handlers(app)

    # Filtros y context processors útiles en todas las plantillas
    @app.context_processor
    def inject_globals():
        from .models.orden import EstadoOrden
        from .models.user import Role
        return {
            'EstadoOrden': EstadoOrden,
            'Role': Role,
            'empresa_nombre': app.config['EMPRESA_NOMBRE'],
        }

    @app.template_filter('mxn')
    def formato_mxn(valor):
        """Formatea un Decimal/número como '$1,234.50'."""
        if valor is None:
            return '$0.00'
        try:
            return f'${float(valor):,.2f}'
        except (TypeError, ValueError):
            return str(valor)

    @app.template_filter('fecha')
    def formato_fecha(valor, formato='%d/%m/%Y %H:%M'):
        """Formatea un datetime."""
        if valor is None:
            return '—'
        return valor.strftime(formato)

    # Health check
    @app.route('/health')
    def health():
        return {'status': 'ok', 'service': 'manzanita-store'}

    return app
