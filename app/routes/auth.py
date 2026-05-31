"""Autenticación: login y logout."""
from datetime import datetime

from flask import (
    Blueprint, flash, redirect, render_template, request, url_for
)
from flask_login import current_user, login_required, login_user, logout_user

from ..extensions import db
from ..models import User

bp = Blueprint('auth', __name__, url_prefix='/auth')


@bp.route('/login', methods=['GET', 'POST'])
def login():
    """Login con usuario + password."""
    # Si ya está logueado, mandar al dashboard
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.home'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip().lower()
        password = request.form.get('password', '')

        user = User.query.filter_by(username=username).first()

        if user is None or not user.check_password(password):
            flash('Usuario o contraseña incorrectos.', 'error')
            return render_template('auth/login.html', username=username), 401

        if not user.activo:
            flash('Esta cuenta está desactivada. Contacta al administrador.',
                  'error')
            return render_template('auth/login.html'), 403

        # Login OK
        login_user(user, remember=True)
        user.ultimo_login = datetime.utcnow()
        db.session.commit()

        # Si venía de una página protegida, regresar ahí
        next_page = request.args.get('next')
        if next_page and next_page.startswith('/'):
            return redirect(next_page)

        return redirect(url_for('dashboard.home'))

    return render_template('auth/login.html')


@bp.route('/logout')
@login_required
def logout():
    """Cierra sesión."""
    logout_user()
    flash('Sesión cerrada. Hasta pronto.', 'info')
    return redirect(url_for('auth.login'))
