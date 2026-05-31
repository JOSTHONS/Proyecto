"""
Catálogo de TAC codes Apple para serial lookup GRATIS.

Los primeros 8 dígitos del IMEI son el TAC (Type Allocation Code).
Mapean a un modelo específico de dispositivo.
Esta tabla se va alimentando manualmente o con CSV inicial.

NOTA: solo funciona para Apple PRE-2021 y dispositivos Android cuyo TAC
se conoce. Para iPhone 13+ no funciona porque Apple aleatorizó el serial
y los TAC son menos informativos.
"""
from ..extensions import db


class AppleTAC(db.Model):
    __tablename__ = 'apple_tac'

    tac = db.Column(db.String(8), primary_key=True)
    modelo = db.Column(db.String(100), nullable=False)
    tipo = db.Column(db.String(30))  # iPhone, iPad, Watch, etc.
    fabricante = db.Column(db.String(50), default='Apple')

    @classmethod
    def lookup(cls, imei_o_serial):
        """Devuelve el registro si encontramos el TAC, None si no."""
        if not imei_o_serial or len(imei_o_serial) < 8:
            return None
        tac = imei_o_serial[:8].upper()
        return cls.query.get(tac)


class CodigoPostalCache(db.Model):
    """
    Cache local de códigos postales mexicanos.
    Llenamos según se van consultando. Después de unas semanas en
    producción, la mayoría de CPs locales del cliente están cacheados
    y ya no dependemos de la API externa.
    """
    __tablename__ = 'codigos_postales_cache'

    cp = db.Column(db.String(5), primary_key=True)
    estado = db.Column(db.String(80))
    municipio = db.Column(db.String(80))
    ciudad = db.Column(db.String(80))
    colonias_json = db.Column(db.Text)  # JSON serializado de la lista
    fecha_actualizacion = db.Column(
        db.DateTime, default=db.func.current_timestamp(),
        onupdate=db.func.current_timestamp()
    )

    @property
    def colonias_list(self):
        """Devuelve las colonias como lista de Python."""
        import json
        if not self.colonias_json:
            return []
        try:
            return json.loads(self.colonias_json)
        except (ValueError, TypeError):
            return []

    @colonias_list.setter
    def colonias_list(self, lista):
        import json
        self.colonias_json = json.dumps(lista or [], ensure_ascii=False)
