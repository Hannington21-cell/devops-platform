from app.services.ssh import execute_command, SSHResult
from dataclasses import dataclass
from typing import List
import json

@dataclass
class ContainerInfo:
    id: str
    name: str
    image: str
    status: str 
    ports: str

def deploy_container(
        host: str, port: int, username: str, password: str,
        image: str, container_name: str, env_vars: dict = None,
        ports: dict = None, restart_policy: str = "unless-stopped"
) -> SSHResult:
    # Build docker run command programmatically
    cmd = F"docker run -d --name {container_name} --restart {restart_policy}"

    if env_vars:
        for key, value in env_vars.items():
            cmd += f" -e {key}={value}"

    if ports:
        for host_port, container_port in ports.items():
            cmd += f" -p {host_port}:{container_port}"

    cmd += f" {image}"
    return execute_command(host, port, username, password, cmd)

def list_container(
        host: str, port: int, username: str, password: str
) -> SSHResult:
    cmd = 'docker ps -a --format "{{.ID}}|{{.Names}}|{{.Image}}|{{.Status}}|{{.Ports}}"'
    return execute_command(host, port, username, password, cmd)

def stop_container(
        host: str, port: int, username: str, password: str, container_name: str
) -> SSHResult:
    return execute_command(host, port, username, password, f"docker stop {container_name}")

def restart_container(
        host: str, port: int, username: str, password: str, container_name: str
) -> SSHResult:
    return execute_command(host, port, username, password, f"docker restart {container_name}")

def remove_container(
        host: str, port: int, username: str, password: str, container_name: str
) -> SSHResult:
    return execute_command(host, port, username, password, f"docker rm -f {container_name}")

def get_container_logs(
        host: str, port: int, username: str, password: str, container_name: str,
        lines: int = 50
) -> SSHResult:
    return execute_command(host, port, username, password, f"docker logs --tail {lines} {container_name}")

def parse_containers(raw_output: str) -> List[ContainerInfo]:
    containers = []
    for line in raw_output.strip().split("\n"):
        if not line:
            continue
        parts = line.split("|")
        if len(parts) >= 5:
            containers.append(ContainerInfo(
                id=parts[0],
                name=parts[1],
                image=parts[2],
                status=parts[3],
                ports=parts[4]
            ))
    return containers