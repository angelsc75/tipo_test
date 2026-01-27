# tipo_test
Proyecto que genera contenido a partir de títulos de temas y a partir del contenido genera preguntas tipo test para evaluar el aprendizaje de dichos temas. 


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
│   │   └── ...
│   │
│   ├── services/            # Lógica de negocio
│   │   ├── test_service.py
│   │   ├── user_service.py
│   │   └── llm_service.py
│   │
│   ├── routers/             # Endpoints API
│   │   ├── tests.py
│   │   ├── users.py
│   │   └── admin.py
│   │
│   └── utils/
│       └── prompts.py       # Templates de prompts
│
├── frontend/
│   └── streamlit_app.py     # UI completa
│
├── data/
│   ├── examenes_reales/     # JSONs con preguntas de años anteriores
│   └── seed.sql             # Datos iniciales
│
├── tests/
│   └── ...
│
├── requirements.txt
├── .env
└── README.md




┌─────────────────────────────────────────────────────────────┐
│                        USUARIOS                             │
│                    (móvil / ordenador)                      │
└─────────────────┬───────────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────────────┐
│                     FRONTEND                                │
│                    (Streamlit)                              │
└─────────────────┬───────────────────────────────────────────┘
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
└─────────────────┬───────────────────────────┬───────────────┘
                  │                           │
                  ▼                           ▼
┌─────────────────────────────┐    ┌─────────────────────────┐
│        BASE DE DATOS        │    │      APIs EXTERNAS      │
│        (PostgreSQL)         │    │   (Claude / OpenAI)     │
└─────────────────────────────┘    └─────────────────────────┘


