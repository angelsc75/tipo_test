# Tipo Test

Aplicación para generar y practicar tests de oposiciones con ayuda de IA.

## Descripción

Tipo Test es una aplicación que permite:

- **Generar preguntas tipo test** a partir de temarios de oposiciones usando LLMs (OpenAI)
- **Validar preguntas** automáticamente con IA (Anthropic) para detectar errores
- **Practicar tests** por tema o bloque, evitando repetir preguntas recientes
- **Revisar resultados** con explicaciones detalladas de cada pregunta fallada
- **Gestionar contenido** mediante un panel de administración con flujo de aprobación humana

## Arquitectura

```
┌─────────────────────────────────────────────────────────────┐
│                        USUARIOS                             │
│                    (móvil / ordenador)                      │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                     FRONTEND                                │
│                    (Streamlit)                              │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                      BACKEND                                │
│                 (Python / FastAPI)                          │
│                                                             │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │  Servicio   │  │  Servicio   │  │     Servicio        │  │
│  │   Tests     │  │  Usuarios   │  │  Generación (LLM)   │  │
│  └─────────────┘  └─────────────┘  └─────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                  │                           │
                  ▼                           ▼
┌─────────────────────────────┐    ┌─────────────────────────┐
│        BASE DE DATOS        │    │      APIs EXTERNAS      │
│   (PostgreSQL / Supabase)   │    │   (OpenAI / Anthropic)  │
└─────────────────────────────┘    └─────────────────────────┘
```

## Estructura del proyecto

```
tipo_test/
├── app/
│   ├── main.py              # FastAPI entrypoint
│   ├── config.py            # Variables de entorno
│   ├── database.py          # Conexión PostgreSQL
│   │
│   ├── models/              # SQLAlchemy models
│   │   ├── usuario.py
│   │   ├── tema.py
│   │   ├── pregunta.py
│   │   └── respuesta.py
│   │
│   ├── schemas/             # Pydantic schemas
│   │   ├── usuario.py
│   │   ├── tema.py
│   │   ├── pregunta.py
│   │   └── respuesta.py
│   │
│   ├── services/            # Lógica de negocio
│   │   ├── llm_service.py   # OpenAI + Anthropic
│   │   ├── user_service.py
│   │   └── test_service.py
│   │
│   ├── routers/             # Endpoints API
│   │   ├── users.py
│   │   ├── tests.py
│   │   └── admin.py
│   │
│   └── scripts/             # Scripts de utilidad
│       ├── seed_data.py     # Carga datos iniciales
│       └── seed_ejemplos.py # Carga preguntas de ejemplo
│
├── frontend/
│   └── streamlit_app.py     # Interfaz de usuario
│
├── .env                     # Variables de entorno (no commitear)
├── requirements.txt
└── README.md
```

## Tecnologías

| Componente | Tecnología |
|------------|------------|
| Backend | Python 3.12, FastAPI |
| Frontend | Streamlit |
| Base de datos | PostgreSQL (Supabase) |
| ORM | SQLAlchemy |
| Generación de preguntas | OpenAI GPT-4o |
| Validación de preguntas | Anthropic Claude Sonnet |
| Autenticación | Passlib + bcrypt |

## Modelo de datos

```
TEMARIOS
└── BLOQUES
    └── TEMAS
        └── PREGUNTAS (contenido en JSONB)
            └── REPORTES

USUARIOS
├── RESPUESTAS
└── SESIONES_TEST
```

### Estados de una pregunta

| Estado | Descripción |
|--------|-------------|
| `pendiente` | Recién generada, pendiente de revisión |
| `aprobada` | Revisada y aprobada por admin |
| `rechazada` | Revisada y rechazada por admin |

## Instalación

### 1. Clonar el repositorio

```bash
git clone https://github.com/tu-usuario/tipo_test.git
cd tipo_test
```

### 2. Crear entorno virtual

```bash
python -m venv venv
```

### 3. Activar entorno virtual

**Windows:**
```bash
venv\Scripts\activate
```

**Linux/Mac:**
```bash
source venv/bin/activate
```

### 4. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 5. Configurar variables de entorno

Crea un archivo `.env` en la raíz del proyecto:

```env
DATABASE_URL=postgresql://postgres:[PASSWORD]@db.[PROJECT].supabase.co:5432/postgres
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
```

### 6. Cargar datos iniciales

```bash
python -m app.scripts.seed_data
python -m app.scripts.seed_ejemplos
```

## Arrancar la aplicación

### Terminal 1: Backend (API)

```bash
uvicorn app.main:app --reload
```

La API estará disponible en: http://localhost:8000

Documentación interactiva: http://localhost:8000/docs

### Terminal 2: Frontend (Streamlit)

```bash
streamlit run frontend/streamlit_app.py
```

La aplicación estará disponible en: http://localhost:8501

## Uso

### Como usuario

1. Regístrate o inicia sesión
2. Selecciona un bloque o tema
3. Configura el número de preguntas
4. Realiza el test
5. Revisa tus resultados y las explicaciones
6. Reporta errores si encuentras alguno

### Como administrador

1. Inicia sesión con cuenta de admin (email: admin@admin.com)
2. Accede al panel de administración
3. Genera conceptos clave para un tema (API)
4. Genera preguntas para un tema (API)
5. Valida preguntas con LLM (API o panel)
6. Aprueba o rechaza preguntas en el panel
7. Revisa reportes de usuarios

## API Endpoints principales

### Usuarios
- `POST /users/registro` - Registro
- `POST /users/login` - Login
- `GET /users/{id}/estadisticas` - Estadísticas del usuario

### Tests
- `GET /tests/bloques` - Listar bloques
- `GET /tests/bloques/{id}/temas` - Listar temas de un bloque
- `POST /tests/iniciar` - Iniciar sesión de test
- `POST /tests/responder` - Registrar respuesta
- `POST /tests/finalizar` - Finalizar test
- `POST /tests/reportar` - Reportar error en pregunta

### Admin
- `POST /admin/temas/{id}/conceptos` - Generar conceptos con LLM
- `POST /admin/temas/{id}/preguntas` - Generar preguntas con LLM
- `POST /admin/temas/{id}/validar-todas` - Validar preguntas con LLM
- `GET /admin/preguntas/pendientes` - Listar pendientes
- `GET /admin/preguntas/con-problemas` - Listar con problemas LLM
- `PATCH /admin/preguntas/{id}/aprobar` - Aprobar pregunta
- `PATCH /admin/preguntas/{id}/rechazar` - Rechazar pregunta
- `GET /admin/reportes` - Listar reportes de usuarios

## Flujo de generación de contenido

```
1. Generar conceptos clave (OpenAI)
         │
         ▼
2. Revisar/ajustar conceptos (Admin)
         │
         ▼
3. Generar preguntas (OpenAI)
         │
         ▼
4. Validar preguntas (Anthropic)
         │
         ▼
5. Aprobar/rechazar (Admin)
         │
         ▼
6. Preguntas disponibles para usuarios
```

## Costes estimados

| Operación | Coste aproximado |
|-----------|------------------|
| Generar 10 preguntas | ~0.03€ |
| Validar 10 preguntas | ~0.02€ |
| Feedback personalizado | ~0.01€ (desactivado) |

## Licencia

Proyecto privado. Todos los derechos reservados.

