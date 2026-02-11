import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base
from app.routers import users_router, tests_router, admin_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gestiona el ciclo de vida de la aplicación."""
    # Startup: crear tablas solo si no estamos en modo test
    if os.getenv("TESTING") != "true":
        Base.metadata.create_all(bind=engine)
    yield
    # Shutdown: limpieza si fuera necesaria
    pass


app = FastAPI(
    title="Tipo Test API",
    description="API para generación y práctica de tests de oposiciones",
    version="0.1.0",
    lifespan=lifespan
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