from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import servers, auth, ssh, docker, metrics, deployments
from app.startup import run_migrations
from contextlib import asynccontextmanager
import logging
logging.basicConfig(level=logging.INFO)

@asynccontextmanager
async def lifespan(app: FastAPI):
    run_migrations()
    yield


app = FastAPI(
    title = "DevOps Automation Platform",
    description = "Manage servers, SSH, Docker, and deployments",
    version = "0.1.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins = ["*"],
    allow_methods = ["*"],
    allow_headers = ["*"],
)

app.include_router(auth.router)
app.include_router(servers.router)
app.include_router(ssh.router)
app.include_router(docker.router)
app.include_router(metrics.router)
app.include_router(deployments.router)


@app.get("/health")
async def health_check():
    return {"status": "ok", "version": "0.1.0"}