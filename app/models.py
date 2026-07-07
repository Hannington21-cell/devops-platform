from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base

class Server(Base):
    __tablename__ = "servers"

    id = Column(Integer, primary_key = True, index = True)
    name = Column(String, nullable = False)
    host = Column(String, nullable = False)
    port = Column(Integer, default = 22)
    username = Column(String, nullable = False)
    description = Column(String, nullable = True)
    status = Column(String, default = "unknown")
    created_at = Column(DateTime(timezone = True), server_default = func.now())
    updated_at = Column(DateTime(timezone = True), onupdate = func.now())

    logs = relationship("CommandLog", back_populates="server")
    metrics = relationship("ServerMetrics", back_populates="server")
    deployments = relationship("Deployment", back_populates="server")

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class CommandLog(Base):
    __tablename__ = "command_logs"

    id = Column(Integer, primary_key=True, index=True)
    server_id = Column(Integer, ForeignKey("servers.id"), nullable=False)
    command = Column(String, nullable=False)
    output = Column(Text, nullable=True)
    error = Column(Text, nullable=True)
    exit_code = Column(Integer, nullable=True)
    executed_by = Column(String, nullable=False)
    executed_at = Column(DateTime(timezone=True), server_default=func.now())

    server = relationship("Server", back_populates="logs")

class ServerMetrics(Base):
    __tablename__ = "server_metrics"

    id = Column(Integer, primary_key=True, index=True)
    server_id = Column(Integer, ForeignKey("servers.id"), nullable=False)
    cpu_percent = Column(String, nullable=True)
    memory_total = Column(String, nullable=True)
    memory_used = Column(String, nullable=True)
    memory_percent = Column(String, nullable=True)
    disk_total = Column(String, nullable=True)
    disk_used = Column(String, nullable=True)
    disk_percent = Column(String, nullable=True)
    uptime = Column(String, nullable=True)
    recorded_at = Column(DateTime(timezone=True), server_default=func.now())

    server = relationship("Server", back_populates="metrics")

class Deployment(Base):
    __tablename__ = "deployments"

    id = Column(Integer, primary_key=True, index=True)
    server_id = Column(Integer, ForeignKey("servers.id"), nullable=False)
    container_name = Column(String, nullable=False) 
    image = Column(String, nullable=False) 
    status = Column(String, default="pending")
    output = Column(Text, nullable=True)
    error = Column(Text, nullable=True)
    exit_code = Column(Integer, nullable=True)
    deployed_by = Column(String, nullable=False)
    deployed_at = Column(DateTime(timezone=True), server_default=func.now())

    server = relationship("Server", back_populates="deployments")