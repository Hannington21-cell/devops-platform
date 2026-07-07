from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth import get_current_user
from app import models
from app.schema import (
    DeployContainerRequest,
    ContainerActionRequest,
    ContainerInfo,
    DockerActionResponse,
    DeploymentResponse
)
from app.services.docker import (
    deploy_container,
    list_container,
    stop_container,
    restart_container,
    remove_container,
    get_container_logs,
    parse_containers
)
from typing import List

router = APIRouter(prefix="/servers", tags=["docker"])

def get_server_or_404(server_id: int, db: Session):
    db_server = db.query(models.Server).filter(models.Server.id == server_id).first()
    if not db_server:
        raise HTTPException(status_code=404, detail="Server not found")
    return db_server

def log_command(db: Session, server_id: int, command: str, result, executed_by: str):
    log = models.CommandLog(
        server_id=server_id,
        command=command,
        output=result.output,
        error=result.error,
        exit_code=result.exit_code,
        executed_by=executed_by
    )
    db.add(log)
    db.commit()

@router.post("/{server_id}/docker/deploy", response_model=DeploymentResponse)
def deploy(
    server_id: int,
    payload: DeployContainerRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    db_server = get_server_or_404(server_id, db)

    result = deploy_container(
        host=db_server.host,
        port=db_server.port,
        username=db_server.username,
        password=payload.password,
        image=payload.image,
        container_name=payload.container_name,
        env_vars=payload.env_vars,
        ports=payload.ports,
        restart_policy=payload.restart_policy
    )

    # Create structured deploment record
    deployment = models.Deployment(
        server_id=server_id,
        container_name=payload.container_name,
        image=payload.image,
        status="success" if result.success else "failed",
        output=result.output,
        error=result.error,
        exit_code=result.exit_code,
        deployed_by=current_user.username
    )
    db.add(deployment)

    log_command(
        db, server_id,
        f"docker run {payload.image} as {payload.container_name}",
        result, current_user.username
    )
    db.commit()
    db.refresh(deployment)
    return deployment

@router.get("/{server_id}/docker/containers", response_model=List[ContainerInfo])
def list_server_containers(
    server_id: int,
    password: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    db_server = get_server_or_404(server_id, db)

    result = list_container(
        db_server.host, db_server.port,
        db_server.username, password
    )

    if not result.success:
        raise HTTPException(status_code=500, detail=result.error)
    
    containers = parse_containers(result.output)
    return [
        ContainerInfo(
            id=c.id, name=c.name,
            image=c.image, status=c.status, ports=c.ports
        )
        for c in containers
    ]

@router.post("/{server_id}/docker/containers/{container_name}/stop", response_model=DockerActionResponse)
def stop(
    server_id: int,
    container_name: str,
    payload: ContainerActionRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    db_server = get_server_or_404(server_id, db)
    result = stop_container(
        db_server.host, db_server.port, db_server.username, payload.password,
        container_name
    )
    log_command(db, server_id, f"docker stop {container_name}", result, current_user.username)
    return DockerActionResponse(
        success=result.success,
        output=result.output,
        error=result.error, 
        exit_code=result.exit_code
    )

@router.post("/{server_id}/docker/containers/{container_name}/restart", response_model=DockerActionResponse)
def restart(
    server_id: int,
    container_name: str,
    payload: ContainerActionRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    db_server = get_server_or_404(server_id, db)
    result = restart_container(
        db_server.host, db_server.port, db_server.username, payload.password,
        container_name
    )
    log_command(db, server_id, f"docker restart {container_name}", result, current_user.username)
    return DockerActionResponse(
        success=result.success,
        output=result.output,
        error=result.error, 
        exit_code=result.exit_code
    )

@router.delete("/{server_id}/docker/containers/{container_name}", response_model=DockerActionResponse)
def remove(
    server_id: int,
    container_name: str,
    payload: ContainerActionRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    db_server = get_server_or_404(server_id, db)
    result = remove_container(
        db_server.host, db_server.port, db_server.username, payload.password,
        container_name
    )
    log_command(db, server_id, f"docker rm -f {container_name}", result, current_user.username)
    return DockerActionResponse(
        success=result.success,
        output=result.output,
        error=result.error, 
        exit_code=result.exit_code
    )

@router.get("/{server_id}/docker/containers/{container_name}/logs")
def container_logs(
    server_id: int,
    container_name: str,
    password: str, 
    lines: int = 50,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    db_server = get_server_or_404(server_id, db)
    result = get_container_logs(
        db_server.host, db_server.port,
        db_server.username, password,
        container_name, lines
    )
    return {
        "container": container_name,
        "logs": result.output,
        "error": result.error
    }
