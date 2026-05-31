"""
Script para inicializar la base de datos.

Uso:
    python seed.py            # Crea las tablas y agrega datos iniciales
    python seed.py --reset    # BORRA la BD entera y la recrea
"""
import os
import sys

from app import create_app
from app.extensions import db
from app.models import User, Role, AppleTAC


def reset_db():
    print('⚠ Borrando todas las tablas...')
    db.drop_all()
    print('✓ Tablas borradas. Recreando...')
    db.create_all()
    print('✓ Tablas recreadas.')


def cargar_usuarios():
    if not User.query.filter_by(username='admin').first():
        admin = User(
            username='admin',
            nombre_completo='Administrador',
            email='admin@manzanitastore.local',
            role=Role.DUENO,
        )
        admin.set_password('admin123')
        db.session.add(admin)
        print('✓ Usuario admin creado (password: admin123)')

    if not User.query.filter_by(username='cajero').first():
        cajero = User(
            username='cajero',
            nombre_completo='Cajero Demo',
            role=Role.CAJERO,
        )
        cajero.set_password('cajero123')
        db.session.add(cajero)
        print('✓ Usuario cajero creado (password: cajero123)')


def cargar_tac():
    tac_seed = [
        ('35328211', 'iPhone 11', 'iPhone'),
        ('35332811', 'iPhone 11 Pro', 'iPhone'),
        ('35441711', 'iPhone 12', 'iPhone'),
        ('35450411', 'iPhone 12 Pro', 'iPhone'),
        ('35617611', 'iPhone 13', 'iPhone'),
        ('35620911', 'iPhone 13 Pro', 'iPhone'),
        ('35339810', 'iPhone SE 2020', 'iPhone'),
        ('35330111', 'iPhone XS', 'iPhone'),
        ('35335811', 'iPhone XR', 'iPhone'),
    ]
    added = 0
    for tac, modelo, tipo in tac_seed:
        if not db.session.get(AppleTAC, tac):
            db.session.add(AppleTAC(tac=tac, modelo=modelo, tipo=tipo))
            added += 1
    if added:
        print(f'✓ {added} TAC codes Apple agregados')


def main():
    reset = '--reset' in sys.argv or '-r' in sys.argv

    app = create_app()
    with app.app_context():
        if reset:
            confirmar = input('¿Seguro que quieres BORRAR toda la BD? (escribe "si"): ')
            if confirmar.strip().lower() != 'si':
                print('Cancelado.')
                return
            reset_db()
        else:
            db.create_all()
            print('✓ Tablas creadas o ya existían.')

        cargar_usuarios()
        cargar_tac()

        db.session.commit()
        print('\n✓ Seed completado.')


if __name__ == '__main__':
    main()
