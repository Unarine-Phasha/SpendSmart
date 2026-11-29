from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.api import auth, routes
from app.core.config import settings
from app.database import engine
from app.models import entities  # register model metadata for Alembic

@asynccontextmanager
async def lifespan(app: FastAPI):
    yield

app = FastAPI(title="SpendSmart API", version="1.0.0", description="Personal finance tracker API", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=[x.strip() for x in settings.cors_origins.split(",")], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.include_router(auth.router, prefix="/api/auth", tags=["authentication"])
app.include_router(routes.router, prefix="/api", tags=["finance"])
@app.get("/api/health")
def health():
    return {"status": "ok"}


