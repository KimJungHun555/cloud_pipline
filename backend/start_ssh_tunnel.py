"""Keep this terminal open while using the local API with AWS PostgreSQL/Redis."""
import os
from pathlib import Path
import shutil
import subprocess
from dotenv import dotenv_values
from sqlalchemy.engine import make_url


def command():
    values = dotenv_values(Path(__file__).resolve().parent.parent / '.env')
    ssh = shutil.which('ssh')
    if not ssh:
        raise ValueError('OpenSSH client is not installed or not on PATH.')
    host = values.get('SSH_HOST', '')
    user = values.get('SSH_USER', 'ubuntu')
    key = Path(values.get('SSH_KEY_PATH', '')).expanduser()
    if not host or not key.is_file():
        raise ValueError('Set SSH_HOST, SSH_USER and SSH_KEY_PATH in the project .env.')
    remote = make_url(values.get('COMPOSE_DATABASE_URL', ''))
    local = make_url(values.get('DATABASE_URL', ''))
    redis = make_url(values.get('REDIS_URL', ''))
    if local.host != '127.0.0.1' or redis.host != '127.0.0.1':
        raise ValueError('Local DATABASE_URL and REDIS_URL must use 127.0.0.1.')
    if not remote.host or remote.host in {'localhost', '127.0.0.1'}:
        raise ValueError('COMPOSE_DATABASE_URL must contain the actual RDS hostname.')
    args = [ssh, '-N', '-i', str(key), '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=10',
            '-o', 'ExitOnForwardFailure=yes', '-o', 'ServerAliveInterval=30',
            '-o', 'ServerAliveCountMax=3', '-o', 'StrictHostKeyChecking=accept-new']
    # Optional existing host-key file for managed development sessions.
    if os.environ.get('SSH_KNOWN_HOSTS_FILE'):
        args += ['-o', f"UserKnownHostsFile={os.environ['SSH_KNOWN_HOSTS_FILE']}"]
    args += ['-L', f'127.0.0.1:{local.port or 15432}:{remote.host}:{remote.port or 5432}',
             '-L', f'127.0.0.1:{redis.port or 16379}:127.0.0.1:6379', f'{user}@{host}']
    return args


if __name__ == '__main__':
    try:
        args = command()
    except (ValueError, TypeError):
        print('Check SSH_HOST, SSH_USER, SSH_KEY_PATH and database URLs in .env.')
        raise SystemExit(1)
    print('Starting SSH tunnels for RDS and Redis. Keep this terminal open; Ctrl+C stops the tunnels.', flush=True)
    process = subprocess.Popen(args)
    try:
        code = process.wait()
    except KeyboardInterrupt:
        process.terminate()
        code = process.wait()
    if code:
        print('Tunnel stopped. Check SSH settings and whether another tunnel already occupies the local ports.')
    raise SystemExit(code)
