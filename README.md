# Template de aplicación Streamlit

Plantilla reutilizable de aplicación Streamlit con login, páginas (Temporadas, Scouting, Perfil, Admin) y estructura lista para conectar tu propia base de datos o APIs.

## Requisitos

- Python 3.10+
- Dependencias en `requirements.txt`

## Instalación

```bash
python -m venv .venv
.venv\Scripts\activate   # Windows
# source .venv/bin/activate  # Linux/macOS
pip install -r requirements.txt
```

Opcional: copia `.env.example` a `.env` y ajusta variables si vas a usar base de datos.

## Ejecución

```bash
streamlit run src/main.py
```

Desde la raíz del proyecto, o:

```bash
cd src && streamlit run main.py
```

## Login (template)

El login **no usa base de datos**. Solo se valida en memoria con credenciales de demo:

- **Email:** `admin@template.com`
- **Contraseña:** `template`

Se pueden cambiar estas credenciales en `src/services/user_service.py` (constantes `TEMPLATE_DEMO_EMAIL` y `TEMPLATE_DEMO_PASSWORD`) o sustituir la lógica por tu propio backend (DB, Servicio en la nube, etc.).

## Estructura del proyecto

- `src/core/` — Configuración y cliente stub (sin Supabase; reemplazable por tu API/DB).
- `src/models/` — Modelos de datos (p. ej. `User`).
- `src/repositories/` — Acceso a datos (PostgreSQL); opcional si no configuras DB.
- `src/services/` — Lógica de negocio (login en memoria en el template).
- `src/ui/` — Componentes y páginas de Streamlit.
- `src/utils/` — Utilidades (p. ej. `DatabaseManager` para PostgreSQL).

## Personalización

1. **Login / usuarios:** Edita `UserService.authenticate_user` y `get_user_by_email` en `src/services/user_service.py` para conectar tu DB o Supabase.
2. **Datos de Scouting / Temporadas:** Sustituye o amplía las funciones en `src/core/supabase_client.py` para leer de tu API o base de datos.
3. **Variables de entorno:** Usa `.env` para `DB_*` si quieres usar la gestión de usuarios con PostgreSQL (pestaña Admin).

## Licencia

Uso libre como plantilla para tus proyectos.
