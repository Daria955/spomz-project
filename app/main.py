from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.api import api_router
from app.core.config import settings
from app.db.session import engine
from app.db.base import Base
from app.db.seed import seed_roles, seed_demo_users, seed_demo_equipment
from app.db.hardening_migrations import run_security_ddl
from app.middleware.request_metrics import RequestMetricsMiddleware
from app.middleware.security_headers import SecurityHeadersMiddleware
from app.middleware.request_guard import RequestGuardMiddleware


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    run_security_ddl()
    seed_roles()
    seed_demo_users()
    seed_demo_equipment()
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version="1.1.0",
    openapi_url=f"{settings.API_V1_PREFIX}/openapi.json",
    docs_url="/docs" if settings.ENABLE_DOCS_IN_DEV else None,
    redoc_url="/redoc" if settings.ENABLE_DOCS_IN_DEV else None,
    lifespan=lifespan,
)

app.add_middleware(RequestMetricsMiddleware)
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(RequestGuardMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_origin_regex=settings.CORS_ORIGIN_REGEX,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "Accept", settings.CSRF_HEADER_NAME],
)

app.include_router(api_router, prefix=settings.API_V1_PREFIX)


@app.get("/")
def root():
    return {"message": "SPOMZ API is running", "version": app.version}
