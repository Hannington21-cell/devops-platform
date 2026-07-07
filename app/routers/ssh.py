from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from app.schema import SSHCommandRequest, SSHConnectionRequest, CommandLogResponse
from app.database import get_db
from app.auth import get_current_user
from app import models
from app.services.ssh import execute_command, test_connection
from typing import List 

router = APIRouter(prefix="/servers", tags=["ssh"])

@router.post("/{server_id}/connect")
def connect_server(
    server_id: int,
    payload: SSHConnectionRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    db_server = db.query(models.Server).filter(models.Server.id == server_id).first()
    if not db_server: 
        raise HTTPException(status_code=404, detail="Server not found")
    
    result = test_connection(db_server.host, db_server.port, db_server.username, payload.password)
    # Update server status based on connection result
    db_server.status = "online" if result.success else "unreachable"
    db.commit()

    return {
        "server": db_server.name,
        "host": db_server.host,
        "status": db_server.status,
        "message": result.output if result.success else result.error
    }

@router.post("/{server_id}/execute", response_model=CommandLogResponse)
def execute_ssh_command(
    server_id: int,
    payload: SSHCommandRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    db_server = db.query(models.Server).filter(models.Server.id == server_id).first()
    if not db_server:
        raise HTTPException(status_code=404, detail="Server not found")
    
    result = execute_command(
        db_server.host, 
        db_server.port,
        db_server.username,
        payload.password,
        payload.command
    )

    # Store log regardless of success or failure 
    log = models.CommandLog(
        server_id=server_id,
        command=payload.command,
        output=result.output,
        error=result.error,
        exit_code=result.exit_code,
        executed_by=current_user.username
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    return log

@router.get("/{server_id}/logs", response_model=List[CommandLogResponse])
def get_server_logs(
    server_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    db_server = db.query(models.Server).filter(models.Server.id == server_id).first()
    if not db_server:
        raise HTTPException(status_code=404, detail="Server not found")
    
    logs = db.query(models.CommandLog)\
            .filter(models.CommandLog.server_id == server_id)\
            .order_by(models.CommandLog.executed_at.desc())\
            .all()
    return logs