from fastapi import APIRouter, Depends, Query
from app.api.deps import get_current_admin
from app.services.metrics_service import get_hotspots, get_recent_metrics

router = APIRouter()


@router.get('/hotspots')
def hotspots(top_n: int = Query(default=10, ge=1, le=50), current_user=Depends(get_current_admin)):
    return get_hotspots(top_n=top_n)


@router.get('/recent')
def recent(limit: int = Query(default=100, ge=1, le=500), current_user=Depends(get_current_admin)):
    return get_recent_metrics(limit=limit)
