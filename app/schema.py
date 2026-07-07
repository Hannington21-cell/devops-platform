from pydantic import BaseModel, EmailStr
from typing import Optional
from enum import Enum
from datetime import datetime

class ServerStatus(str, Enum):
    online = "online"
    offline = "offline"
    unreachable = "unreachable"
    unknown = "unknown"

class ServerCreate(BaseModel):
    name: str 
    host: str 
    port: int = 22
    username: str 
    description: Optional[str] = None

class ServerUpdate(BaseModel):
    name: Optional[str] = None
    host: Optional[str] = None 
    port: Optional[int] = None 
    username: Optional[str] = None 
    description: Optional[str] = None
    status: Optional[ServerStatus] = None

class ServerResponse(BaseModel):
    id: int
    name: str 
    host: str 
    port: int 
    username: str 
    description: Optional[str] = None
    status: ServerStatus = ServerStatus.unknown
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}

#--- User schemas ---

class UserCreate(BaseModel):
    email: EmailStr
    username: str
    password: str

class UserResponse(BaseModel):
    id: int
    email: str
    username: str
    is_active: bool
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}

class TokenResponse(BaseModel):
    access_token: str
    token_type: str

# --- SSH schemas ---

class SSHCommandRequest(BaseModel):
    command: str
    password: str 

class SSHConnectionRequest(BaseModel):
    password: str

class CommandLogResponse(BaseModel):
    id: int
    server_id: int
    command: str
    output: Optional[str] = None
    error: Optional[str] = None
    exit_code: Optional[int] = None
    executed_by: str
    executed_at: Optional[datetime] = None

    model_config = {"from_attributes": True}

# --- Docker schemas ---

class DeployContainerRequest(BaseModel):
    image: str
    container_name: str 
    password: str 
    env_vars: Optional[dict] = None
    ports: Optional[dict] = None
    restart_policy: str = "unless-stopped" 

class ContainerActionRequest(BaseModel):
    password: str 

class ContainerInfo(BaseModel):
    id: str 
    name: str 
    image: str 
    status: str
    ports: str 

class DockerActionResponse(BaseModel):
    success: bool
    output: str
    error: str 
    exit_code: int

# ---Metrics schemas ---

class MetricsResponse(BaseModel):
    server_id: int
    server_name: str 
    cpu_percent: str
    memory_total: str 
    memory_used: str 
    memory_percent: str 
    disk_total: str 
    disk_used: str 
    disk_percent: str 
    uptime: str 
    recorded_at: Optional[datetime] = None

    model_config = {"from_attributes": True}

class MetricsRequest(BaseModel):
    password: str 


# --- Deployment schemas ---

class DeploymentStatus(str, Enum):
    pending = "pending"
    success = "success"
    failed = "failed"

class DeploymentResponse(BaseModel):
    id: int
    server_id: int 
    container_name: str 
    image: str 
    status: str 
    output: Optional[str] = None
    error: Optional[str] = None 
    exit_code: Optional[int] = None 
    deployed_by: str 
    deployed_at: Optional[datetime] = None 

    model_config = {"from_attributes": True}