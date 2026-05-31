"""Configuración de la aplicación por entorno."""
import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Configuración base, compartida entre todos los entornos."""

    # Flask
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-cambia-esto-en-prod')

    # Base de datos
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DATABASE_URL', 'sqlite:///manzanita.db'
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Storage
    STORAGE_BACKEND = os.environ.get('STORAGE_BACKEND', 'local')
    LOCAL_STORAGE_PATH = os.environ.get('LOCAL_STORAGE_PATH', './uploads')
    S3_BUCKET_FOTOS = os.environ.get('S3_BUCKET_FOTOS')
    AWS_REGION = os.environ.get('AWS_REGION', 'us-east-1')

    # Email
    EMAIL_BACKEND = os.environ.get('EMAIL_BACKEND', 'console')
    SES_FROM_EMAIL = os.environ.get('SES_FROM_EMAIL', 'noreply@manzanitastore.local')

    # API de serial Apple (Reincubate o SICKW)
    IMEI_API_PROVIDER = os.environ.get('IMEI_API_PROVIDER', 'reincubate')
    IMEI_API_KEY = os.environ.get('IMEI_API_KEY', '')
    RI_DEVID_TOKEN = os.environ.get('RI_DEVID_TOKEN', '')

    # Empresa
    EMPRESA_NOMBRE = os.environ.get('EMPRESA_NOMBRE', 'Manzanita Store')
    EMPRESA_RFC = os.environ.get('EMPRESA_RFC', '')
    EMPRESA_DIRECCION = os.environ.get('EMPRESA_DIRECCION', '')
    EMPRESA_TELEFONO = os.environ.get('EMPRESA_TELEFONO', '')
    EMPRESA_EMAIL = os.environ.get('EMPRESA_EMAIL', '')

    # Reglas de negocio
    IVA_RATE = float(os.environ.get('IVA_RATE', 0.16))
    DIAS_GARANTIA_REPARACION = int(os.environ.get('DIAS_GARANTIA_REPARACION', 90))
    DIAS_ABANDONO_EQUIPO = int(os.environ.get('DIAS_ABANDONO_EQUIPO', 60))


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False

    # En prod forzamos que SECRET_KEY venga del entorno, no del default.
    @classmethod
    def validar(cls):
        if cls.SECRET_KEY == 'dev-cambia-esto-en-prod':
            raise RuntimeError('SECRET_KEY no configurada para producción')


def get_config():
    """Devuelve la clase de config correspondiente al entorno actual."""
    env = os.environ.get('FLASK_ENV', 'development').lower()
    if env == 'production':
        ProductionConfig.validar()
        return ProductionConfig
    return DevelopmentConfig
