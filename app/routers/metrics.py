from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from app.schema import MetricsResponse, MetricsRequest
from app.services.metrics import collect_metrics
from app.database import get_db
from app.auth import get_current_user
from app import models
from typing import List
from datetime import datetime, timezone

router = APIRouter(prefix="/servers", tags=["metrics"])

@router.post("/{server_id}/metrics", response_model=MetricsResponse)
def get_metrics(
    server_id: int,
    payload: MetricsRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    db_server = db.query(models.Server).filter(models.Server.id == server_id).first()
    if not db_server:
        raise HTTPException(status_code=404, detail="Server not found")
    
    metrics = collect_metrics(
        db_server.host,
        db_server.port,
        db_server.username,
        payload.password
    )

    if not metrics.success:
        raise HTTPException(status_code=500, detail=metrics.error)
    
    # Store metrics in database
    db_metric = models.ServerMetrics(
        server_id=server_id,
        cpu_percent=metrics.cpu_percent,
        memory_total=metrics.memory_total,
        memory_used=metrics.memory_used,
        memory_percent=metrics.memory_percent,
        disk_total=metrics.disk_total,
        disk_used=metrics.disk_used, 
        disk_percent=metrics.disk_percent, 
        uptime=metrics.uptime
    )
    db.add(db_metric)
    db.commit()
    db.refresh(db_metric)

    recorded_at = db_metric.recorded_at or datetime.now(timezone.utc)
    
    return MetricsResponse (
        server_id=server_id,
        server_name=db_server.name,
        cpu_percent=metrics.cpu_percent,
        memory_total=metrics.memory_total,
        memory_used=metrics.memory_used,
        memory_percent=metrics.memory_percent,
        disk_total=metrics.disk_total,
        disk_used=metrics.disk_used, 
        disk_percent=metrics.disk_percent, 
        uptime=metrics.uptime,
        recorded_at=recorded_at 
    )

@router.get("/{server_id}/metrics/history", response_model=List[MetricsResponse])
def get_metrics_history(
    server_id: int,
    limit: int = 10,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    db_server = db.query(models.Server).filter(models.Server.id == server_id).first()
    if not db_server:
        raise HTTPException(status_code=404, detail="Server not found")
    
    history = db.query(models.ServerMetrics)\
        .filter(models.ServerMetrics.server_id == server_id)\
        .order_by(models.ServerMetrics.recorded_at.desc())\
        .limit(limit)\
        .all()
    
    return [ MetricsResponse (
        server_id=m.server_id,
        server_name=db_server.name,
        cpu_percent=m.cpu_percent,
        memory_total=m.memory_total,
        memory_used=m.memory_used,
        memory_percent=m.memory_percent,
        disk_total=m.disk_total,
        disk_used=m.disk_used, 
        disk_percent=m.disk_percent, 
        uptime=m.uptime,
        recorded_at=m.recorded_at or datetime.now(timezone.utc)
    )
    for m in history
    ]