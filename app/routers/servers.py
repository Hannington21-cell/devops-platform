from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from app.schema import ServerCreate, ServerResponse, ServerUpdate
from app.database import get_db
from app.auth import get_current_user
from app import models
from typing import List

router = APIRouter(prefix="/servers", tags=["servers"])

#Temporary in-memory store - replace by PostgreSQL in phase 2
# servers_db: List[dict] = []
# counter: int = 1

@router.post("/", response_model = ServerResponse, status_code = 201)
async def register_server(server: ServerCreate, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    new_server = models.Server(**server.model_dump())
    db.add(new_server)
    db.commit()
    db.refresh(new_server)
    return new_server

@router.get("/", response_model = List[ServerResponse])
async def list_servers(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    return db.query(models.Server).all()

@router.get("/{server_id}", response_model = ServerResponse)
async def get_server(server_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    server = db.query(models.Server).filter(models.Server.id == server_id).first()
    if not server:
        raise HTTPException(status_code=404, detail="Server not found")
    return server

@router.patch("/{server_id}", response_model = ServerResponse)
async def update_server(server_id: int, updates: ServerUpdate, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    server = db.query(models.Server).filter(models.Server.id == server_id).first()
    if not server:
        raise HTTPException(status_code=404, detail="Server not found")
    for field, value in updates.model_dump(exclude_unset=True).items():
        setattr(server, field, value)
    db.commit()
    db.refresh(server)
    return server
    

@router.delete("/{server_id}", status_code = 204)
async def delete_server(server_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    server = db.query(models.Server).filter(models.Server.id == server_id).first()
    if not server:
        raise HTTPException(status_code=404, detail="Server not found")
    db.delete(server)
    db.commit()

