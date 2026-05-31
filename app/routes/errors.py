"""Handlers de errores HTTP."""
from flask import Blueprint, render_template

bp = Blueprint('errors', __name__)


def register_handlers(app):
    """Registra los handlers en la app principal."""

    @app.errorhandler(403)
    def forbidden(e):
        return render_template('errors/403.html'), 403

    @app.errorhandler(404)
    def not_found(e):
        return render_template('errors/404.html'), 404

    @app.errorhandler(500)
    def server_error(e):
        return render_template('errors/500.html'), 500
