"""Ruta home: redirige según el estado del usuario."""
from flask import Blueprint, redirect, url_for
from flask_login import current_user

bp = Blueprint('main', __name__)


@bp.route('/')
def index():
    """
    Home:
    - Sin login → al login.
    - Con login → al dashboard que corresponde al rol.
    """
    if not current_user.is_authenticated:
        return redirect(url_for('auth.login'))
    return redirect(url_for('dashboard.home'))
