# Tipo Test - Plataforma de Tests para Oposiciones

Aplicación web para la preparación de oposiciones mediante tests de tipo test. Genera preguntas automáticamente usando IA (OpenAI + Anthropic) y permite a los usuarios practicar con tests personalizados.

## 🚀 URLs de Producción

- **Frontend:** [https://tipo-test.streamlit.app](https://tipotestangelsc75.streamlit.app) *(actualiza con tu URL)*
- **Backend API:** [https://tipo-test.onrender.com](https://tipo-test.onrender.com)
- **Documentación API:** [https://tipo-test.onrender.com/docs](https://tipo-test.onrender.com/docs)

## 📋 Características

- **Multi-temario:** Soporta múltiples oposiciones (TAI, Auxiliar Administrativo, etc.)
- **Generación automática de preguntas:** Usa OpenAI para generar preguntas y Anthropic para validarlas
- **Modos de test:** Por tema, por bloque o simulacro completo
- **Seguimiento de progreso:** Estadísticas por tema, bloque y evolución temporal
- **Panel de administración:** Gestión de preguntas, reportes y estadísticas
- **Evita repetición:** El sistema evita mostrar preguntas respondidas recientemente

## 🏗️ Arquitectura
```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│    Frontend     │────▶│     Backend     │────▶│    Supabase     │
│   (Streamlit)   │     │    (FastAPI)    │     │  (PostgreSQL)   │
└─────────────────┘     └─────────────────┘     └─────────────────┘
                               │
                               ▼
                        ┌─────────────────┐
                        │   OpenAI API    │
                        │  Anthropic API  │
                        └─────────────────┘
```
## Descripción

Tipo Test es una aplicación que permite:



- **Generar preguntas tipo test** a partir de temarios de oposiciones usando LLMs (OpenAI)
- **Validar preguntas** automáticamente con IA (Anthropic) para detectar errores
- **Practicar tests** por tema o bloque, evitando repetir preguntas recientes
- **Revisar resultados** con explicaciones detalladas de cada pregunta fallada
- **Gestionar contenido** mediante un panel de administración con flujo de aprobación humana

## 📁 Estructura del Proyecto
```
tipo_test/
├── app/                          # Backend FastAPI
│   ├── main.py                   # Punto de entrada
│   ├── config.py                 # Configuración
│   ├── database.py               # Conexión a BD
│   ├── models/                   # Modelos SQLAlchemy
│   │   ├── usuario.py
│   │   ├── tema.py
│   │   ├── pregunta.py
│   │   └── respuesta.py
│   ├── schemas/                  # Schemas Pydantic
│   │   ├── usuario.py
│   │   ├── tema.py
│   │   ├── pregunta.py
│   │   └── respuesta.py
│   ├── routers/                  # Endpoints API
│   │   ├── users.py
│   │   ├── tests.py
│   │   └── admin.py
│   ├── services/                 # Lógica de negocio
│   │   ├── user_service.py
│   │   ├── llm/
│   │   │   ├── llm_service.py
│   │   │   ├── conceptos_service.py
│   │   │   ├── generador_service.py
│   │   │   └── validador_service.py
│   │   └── test/
│   │       ├── test_service.py
│   │       ├── preguntas_service.py
│   │       └── respuestas_service.py
│   └── scripts/                  # Scripts de utilidad
│       ├── seed_data.py
│       ├── seed_aux_administrativo.py
│       └── generar_preguntas_lote.py
├── frontend/                     # Frontend Streamlit
│   ├── app.py                    # Punto de entrada
│   ├── config.py                 # Configuración API_URL
│   ├── utils/
│   │   └── session.py
│   └── pages/
│       ├── inicio.py
│       ├── login.py
│       ├── registro.py
│       ├── menu.py
│       ├── seleccionar_test.py
│       ├── hacer_test.py
│       ├── confirmar_finalizar.py
│       ├── resultados.py
│       ├── progreso.py
│       ├── historial.py
│       ├── admin.py
│       ├── admin_generar.py
│       ├── admin_gestionar.py
│       ├── admin_reportes.py
│       └── admin_estadisticas.py
├── tests/                        # Tests unitarios
│   ├── conftest.py
│   ├── test_user_service.py
│   ├── test_test/
│   ├── test_llm/
│   └── test_routers/
├── requirements.txt
├── .env.example
└── README.md
```

## 🛠️ Instalación Local

### Requisitos

- Python 3.11+
- PostgreSQL (o usar Supabase)
- Claves API de OpenAI y Anthropic

### Pasos

1. **Clonar el repositorio:**
```bash
git clone https://github.com/angelsc75/tipo_test.git
cd tipo_test
```

2. **Crear entorno virtual:**
```bash
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac
```

3. **Instalar dependencias:**
```bash
pip install -r requirements.txt
```

4. **Configurar variables de entorno:**
```bash
cp .env.example .env
# Editar .env con tus credenciales
```
```env
DATABASE_URL=postgresql://usuario:password@host:puerto/database
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
```

5. **Cargar datos iniciales:**
```bash
python -m app.scripts.seed_data
python -m app.scripts.seed_data_bloques_tecnicos
python -m app.scripts.seed_aux_administrativo
```

6. **Ejecutar backend:**
```bash
uvicorn app.main:app --reload
```

7. **Ejecutar frontend (en otra terminal):**
```bash
streamlit run frontend/app.py
```

## 👤 Gestión de Usuarios

El registro está deshabilitado en producción. Para crear usuarios:

1. Ir a `https://tipo-test.onrender.com/docs`
2. Usar `POST /users/registro`:
```json
{
  "email": "usuario@email.com",
  "nombre": "Nombre Usuario",
  "password": "password123",
  "temario_id": 1
}
```

**Temarios disponibles:**
- `1`: Técnico Auxiliar de Informática (TAI)
- `2`: Auxiliar Administrativo del Estado

**Crear admin:**
```json
{
  "email": "admin@admin.com",
  "nombre": "Administrador",
  "password": "tu_password"
}
```

## 📝 Generación de Preguntas

### Desde el Panel de Admin (Frontend)

1. Login como admin
2. Ir a "Panel de Administración"
3. Pestaña "Generar Preguntas"
4. Seleccionar Temario → Bloque → Tema
5. Generar conceptos
6. Generar preguntas

### Desde Script (Lote)

Editar `app/scripts/generar_preguntas_lote.py`:
```python
CONFIGURACION = [
    {"temario": "Administrativo", "bloque": 1, "preguntas_por_tema": 25},
    {"temario": "Administrativo", "bloque": 2, "preguntas_por_tema": 25},
]
```

Ejecutar:
```bash
python -m app.scripts.generar_preguntas_lote
```

## 🧪 Tests

Ejecutar todos los tests:
```bash
pytest tests/ -v
```

## 🚀 Despliegue

### Backend (Render)

1. Crear cuenta en [render.com](https://render.com)
2. New → Web Service → Conectar repo GitHub
3. Configurar:
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
4. Añadir Environment Variables:
   - `DATABASE_URL`
   - `OPENAI_API_KEY`
   - `ANTHROPIC_API_KEY`

### Frontend (Streamlit Cloud)

1. Crear cuenta en [share.streamlit.io](https://share.streamlit.io)
2. New app → Conectar repo GitHub
3. Main file path: `frontend/app.py`
4. En Secrets añadir:
```toml
API_URL = "https://tu-backend.onrender.com"
```

## 📄 Licencia

MIT License
