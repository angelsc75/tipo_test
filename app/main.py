from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import engine, Base
from app.routers import users_router, tests_router, admin_router

# Crear tablas en la base de datos
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Tipo Test API",
    description="API para generación y práctica de tests de oposiciones",
    version="0.1.0"
)

# CORS para permitir conexiones desde Streamlit
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registrar routers
app.include_router(users_router)
app.include_router(tests_router)
app.include_router(admin_router)


@app.get("/")
def root():
    return {"mensaje": "API Tipo Test funcionando", "version": "0.1.0"}


@app.get("/health")
def health_check():
    return {"status": "ok"}