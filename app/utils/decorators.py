"""Decoradores de autorización."""
from functools import wraps

from flask import abort, flash, redirect, url_for
from flask_login import current_user


def requiere_rol(*roles_permitidos):
    """
    Decorador para proteger vistas según el rol del usuario.

    Uso:
        @requiere_rol('tecnico', 'dueno')
        def vista_solo_para_tecnicos_y_dueno():
            ...

    Si el usuario no está autenticado → redirige al login.
    Si está autenticado pero su rol no es permitido → 403.
    """
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            if not current_user.is_authenticated:
                flash('Inicia sesión para continuar.', 'info')
                return redirect(url_for('auth.login'))

            if current_user.role not in roles_permitidos:
                abort(403)

            if not current_user.activo:
                flash('Tu cuenta está desactivada.', 'warning')
                return redirect(url_for('auth.logout'))

            return f(*args, **kwargs)

        return wrapper

    return decorator
