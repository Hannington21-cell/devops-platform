import paramiko
from dataclasses import dataclass

@dataclass
class SSHResult:
    output: str
    error: str 
    exit_code: int 
    success: bool

def get_ssh_client(host: str, port: int, username: str, password: str) -> paramiko.SSHClient:
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    client.connect(
        hostname=host,
        port=port,
        username=username,
        password=password,
        timeout=30,
        banner_timeout=30,
        auth_timeout=30
    )
    return client

def execute_command(host: str, port: int, username: str, password: str, command: str) -> SSHResult:
    client = None
    try:
        client = get_ssh_client(host, port, username, password)
        stdin, stdout, stderr = client.exec_command(command)
        output = stdout.read().decode("utf-8").strip()
        error = stderr.read().decode("utf-8").strip()
        exit_code = stdout.channel.recv_exit_status()
        return SSHResult(
            output=output,
            error=error,
            exit_code=exit_code,
            success=exit_code == 0
        )
    except Exception as e:
        return SSHResult(
            output="",
            error=str(e),
            exit_code=-1,
            success=False
        )
    finally:
        if client:
            client.close()

def test_connection(host: str, port: int, username: str, password: str) -> SSHResult:
    return execute_command(host, port, username, password, "echo connected")