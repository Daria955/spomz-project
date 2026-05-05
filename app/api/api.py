from fastapi import APIRouter
from app.api.endpoints import auth, users, equipment, requests, tasks, reports, jobs, bff_mobile, bff_web, bff_desktop, metrics

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(equipment.router, prefix="/equipment", tags=["equipment"])
api_router.include_router(requests.router, prefix="/requests", tags=["requests"])
api_router.include_router(tasks.router, prefix="/tasks", tags=["tasks"])
api_router.include_router(reports.router, prefix="/reports", tags=["reports"])
api_router.include_router(jobs.router, prefix="/jobs", tags=["jobs"])
api_router.include_router(bff_mobile.router, prefix="/bff/mobile", tags=["bff-mobile"])
api_router.include_router(bff_web.router, prefix="/bff/web", tags=["bff-web"])
api_router.include_router(bff_desktop.router, prefix="/bff/desktop", tags=["bff-desktop"])
api_router.include_router(metrics.router, prefix="/metrics", tags=["metrics"])
