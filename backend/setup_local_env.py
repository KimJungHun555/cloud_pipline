"""Add missing LOCAL auth settings without changing existing S3/OpenAI values."""
from pathlib import Path
import secrets
from urllib.parse import quote
from dotenv import dotenv_values


def setup():
    path = Path(__file__).resolve().parent.parent / '.env'
    existing = dotenv_values(path) if path.exists() else {}
    password = existing.get('POSTGRES_PASSWORD') or secrets.token_hex(24)
    user = existing.get('POSTGRES_USER') or 'food'
    database = existing.get('POSTGRES_DB') or 'food'
    defaults = {
        'APP_ENV': 'development',
        'JWT_SECRET': secrets.token_hex(32),
        'POSTGRES_USER': user,
        'POSTGRES_PASSWORD': password,
        'POSTGRES_DB': database,
        'DATABASE_URL': f'postgresql+psycopg://{quote(user, safe="")}:{quote(password, safe="")}@localhost:5432/{quote(database, safe="")}',
        'REDIS_URL': 'redis://localhost:6379/0',
        'COOKIE_SECURE': 'false',
        'ALLOWED_ORIGINS': 'http://localhost:5173,http://127.0.0.1:5173,http://localhost,http://127.0.0.1',
        'ACCESS_TOKEN_MINUTES': '15', 'REFRESH_TOKEN_DAYS': '7',
    }
    missing = {key: value for key, value in defaults.items() if key not in existing}
    if missing:
        with path.open('a', encoding='utf-8') as target:
            target.write('\n# Local authentication settings (generated; do not commit .env)\n')
            for key, value in missing.items():
                target.write(f'{key}={value}\n')
        print('Added missing local authentication settings. Existing values were preserved.')
    else:
        print('Environment already configured; no values changed.')


if __name__ == '__main__':
    setup()
