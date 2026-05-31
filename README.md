# Manzanita Store — Sistema de gestión de taller

Sistema cloud para distribuidor Apple autorizado: recepción de equipos, control de órdenes, cobro, ticket imprimible, seguimiento de garantía.

**Stack:** Flask 3 + SQLAlchemy + Flask-Login · SQLite (dev) / PostgreSQL (prod) · Jinja2 + JS vanilla.

---

## 🚀 Instalación para nuevos compañeros

### Requisitos

- **Python 3.11+** ([descarga](https://www.python.org/downloads/)). Verifica con `python --version`
- **Git** ([descarga](https://git-scm.com/downloads))
- Editor: VS Code recomendado

### Paso a paso

```powershell
# 1. Clonar el repo
git clone https://github.com/JOSTHONS/Proyecto.git
cd Proyecto

# 2. Crear entorno virtual
python -m venv venv

# 3. Activar venv (Windows)
.\venv\Scripts\Activate.ps1

#    Si te bloquea PowerShell con error de seguridad, una sola vez:
#    Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser -Force

# 4. Instalar dependencias
pip install -r requirements.txt

# 5. Crear archivo .env desde el ejemplo
Copy-Item .env.example .env

# 6. Crear la base de datos local con usuarios de prueba
python seed.py

# 7. Arrancar el servidor
python run.py
```

Abre **`http://localhost:5000`** en el navegador.

**Credenciales por default:**
- Dueño: `admin` / `admin123`
- Cajero: `cajero` / `cajero123`

---

## 📁 Estructura del proyecto

```
manzanita/
├── app/
│   ├── __init__.py              # App factory de Flask
│   ├── config.py                # Configuración por entorno
│   ├── extensions.py            # SQLAlchemy, Login, Migrate
│   ├── models/                  # Modelos de datos
│   │   ├── cliente.py
│   │   ├── equipo.py
│   │   ├── orden.py
│   │   ├── user.py
│   │   └── catalogo.py
│   ├── routes/                  # Blueprints (vistas web)
│   │   ├── auth.py              # Login/logout
│   │   ├── dashboard.py         # Dashboards por rol
│   │   ├── recepcion.py         # Recibir equipos
│   │   ├── ordenes.py           # Ver/editar órdenes
│   │   ├── consulta.py          # Buscar órdenes
│   │   └── api.py               # Endpoints JSON (CP, autocomplete)
│   ├── services/                # Lógica de negocio
│   │   ├── ordenes.py           # Reglas de cambio de estado
│   │   ├── clientes.py          # Búsqueda inteligente
│   │   └── serial_lookup.py     # API IMEI (Reincubate/SICKW)
│   ├── utils/                   # Helpers
│   │   ├── decorators.py        # @requiere_rol
│   │   └── tokens.py            # Generación de tracking tokens
│   ├── static/
│   │   ├── css/app.css
│   │   └── js/                  # Validaciones, autocomplete, catálogo
│   └── templates/               # Vistas Jinja2
├── requirements.txt
├── .env.example                 # Plantilla de variables de entorno
├── seed.py                      # Crea BD + usuarios + catálogos
├── run.py                       # Entry point
└── README.md
```

---

## 🔧 Comandos útiles

### Resetear la base de datos local

Cuando el schema cambia o quieres empezar limpio:

```powershell
# Detener servidor (Ctrl+C)
Get-Process -Name "python*" | Stop-Process -Force
Remove-Item instance\manzanita.db -Force
python seed.py
```

### Si la BD está bloqueada

```powershell
Get-Process -Name "python*" | Stop-Process -Force
```

Esto pasa cuando Flask en modo debug deja un proceso zombi.

---

## 🌐 Integraciones externas configurables

Edita `.env` para activar/cambiar APIs:

### API SEPOMEX (CP → ciudad/colonia)
Activa por default. Usa `sepomex.nitrostudio.com.mx` (gratis). Los CPs consultados se **cachean en BD local**.

### API Reincubate (serial Apple → modelo/garantía)
**Modo anónimo gratis** con rate-limit. Para producción intensiva:
1. Crea cuenta en https://reincubate.com/deviceidentifier-api/
2. Compra créditos ($100 USD = 100 consultas)
3. Pon el token en `.env`:
   ```
   RI_DEVID_TOKEN=tu_token_aqui
   ```

### API SICKW (alternativa más barata)
$0.10 USD por consulta. En `.env`:
```
IMEI_API_PROVIDER=sickw
IMEI_API_KEY=tu_key_de_sickw
```

---

## 🐘 Migrar a PostgreSQL (producción)

Cuando vayan a desplegar:

```powershell
# 1. Instalar driver moderno (no psycopg2 si usas Python 3.14)
pip install "psycopg[binary]==3.2.3"

# 2. Cambiar DATABASE_URL en .env
DATABASE_URL=postgresql+psycopg://usuario:password@host:5432/manzanita

# 3. Crear las tablas en Postgres
python seed.py
```

Opciones para hosting:
- **AWS RDS PostgreSQL** (t4g.micro free 12 meses)
- **Supabase** (gratis hasta 500MB)
- **Neon** (gratis hasta 0.5GB, serverless)
- **Railway** (gratis para empezar)

---

## 📋 Fases del desarrollo

- ✅ **Fase 1** — Estructura base, modelos, config
- ✅ **Fase 2** — Auth con roles + dashboards
- ✅ **Fase 3** — Flujo completo: recepción, cobro, ticket
- ✅ **Fase 3.1** — Combos jerárquicos, validaciones, SEPOMEX
- ✅ **Fase 3.2** — Split de campos, autocomplete, garantía, Reincubate
- ⏳ **Fase 4** — Página pública de seguimiento (cliente final)
- ⏳ **Fase 5** — Fotos S3 + emails SES + WhatsApp
- ⏳ **Fase 6** — Integración Odoo POS
- ⏳ **Fase 7** — Facturación CFDI con PAC
- ⏳ **Fase 8** — Despliegue AWS

---

## ⚠ Notas para el equipo

- **NUNCA hagan commit** de:
  - El archivo `.env` (tiene secrets)
  - La carpeta `venv/` (la crea cada quien)
  - La BD local `instance/manzanita.db`
  
  El `.gitignore` ya los excluye, pero por si acaso.

- **Si añaden dependencias**: actualicen `requirements.txt` con `pip freeze > requirements.txt` (o agreguen manualmente la línea).

- **Si cambian el schema de la BD**: avisen al equipo para que corran `python seed.py --reset` en su máquina, o perderán sus datos locales.
