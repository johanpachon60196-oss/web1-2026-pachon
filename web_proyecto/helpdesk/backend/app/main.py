import time
from contextlib import asynccontextmanager

from fastapi import APIRouter, FastAPI
from sqlalchemy import select
from sqlalchemy.exc import OperationalError

from .config import settings
from .database import Base, SessionLocal, engine
from .models import Role, User
from .routers import auth, tickets, users
from .security import hash_password


def init_db():
    for _ in range(10):  # La BD puede tardar unos segundos en aceptar conexiones
        try:
            Base.metadata.create_all(engine)
            break
        except OperationalError:
            time.sleep(2)
    else:
        raise RuntimeError("No se pudo conectar a la base de datos")

    # Crear administrador inicial si todavía no existe
    with SessionLocal() as db:
        email = settings.admin_email.lower()

        if not db.scalar(select(User).where(User.email == email)):
            db.add(
                User(
                    name="Admin",
                    email=email,
                    password_hash=hash_password(settings.admin_password),
                    role=Role.admin,
                )
            )
            db.commit()


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


# Crear aplicación FastAPI
app = FastAPI(
    title="HelpDesk API",
    lifespan=lifespan
)


# Ruta para comprobar que la API está funcionando
@app.get("/api/health")
def health():
    return {"status": "ok"}


# Crear router principal de la API
api = APIRouter(prefix="/api")

# Registrar los routers de cada módulo
api.include_router(auth.router)
api.include_router(tickets.router)
api.include_router(users.router)

# Incorporar todas las rutas a la aplicación
app.include_router(api)