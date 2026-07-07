from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth import get_current_user
from app import models
from app.schema import DeploymentResponse
from typing import List, Optional

router = APIRouter(prefix="/deployments", tags=["deployments"])

@router.get("/", response_model=List[DeploymentResponse])
def list_deployments(
    limit: int = Query(default=20, ge=1, le=100),
    status: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    query = db.query(models.Deployment)
    if status:
        query = query.filter(models.Deployment.status == status)
    deployments = query.order_by(models.Deployment.deployed_at.desc()).limit(limit).all()
    return deployments

@router.get("/{deployment_id}", response_model=DeploymentResponse)
def get_deployment(
    deployment_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    deployment = db.query(models.Deployment).filter(models.Deployment.id == deployment_id).first()
    if not deployment:
        raise HTTPException(status_code=404, detail="Deployment not found")
    return deployment

router.get("/server/{server_id}", response_model=List[DeploymentResponse])
def get_server_deployments(
        server_id: int,
        limit: int = Query(default=20, ge=1, le=100),
        db: Session = Depends(get_db),
        current_user: models.User = Depends(get_current_user)
):
    db_server = db.query(models.Server).filter(models.Server.id == server_id).first()
    if not db_server:
        raise HTTPException(status_code=404, detail="Server not found")
    deployments = db.query(models.Deployment)\
        .filter(models.Deployment.server_id == server_id)\
        .order_by(models.Deployment.deployed_at.desc())\
        .limit(limit)\
        .all()
    return deployments