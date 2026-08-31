"""Run `python create_user_table.py` to migrate an existing PostgreSQL database."""
import os
from pathlib import Path
from alembic import command
from alembic.config import Config
from sqlalchemy import inspect, text


def main():
    os.chdir(Path(__file__).resolve().parent)
    from app.database.postgres import engine
    if engine.dialect.name != 'postgresql':
        raise RuntimeError('This launcher expects a PostgreSQL DATABASE_URL.')
    with engine.connect() as connection:
        connection.execute(text('SELECT 1'))
    command.upgrade(Config('alembic.ini'), 'head')
    columns = {column['name'] for column in inspect(engine).get_columns('users')}
    required = {'id', 'email', 'name', 'password_hash', 'created_at'}
    if not required <= columns:
        raise RuntimeError('users table does not match the expected schema.')
    print('SUCCESS: users table is ready (id, email, name, password_hash, created_at).')
    print('Existing accounts were preserved. Re-running is safe.')


if __name__ == '__main__':
    try:
        main()
    except Exception as error:
        # Database errors can contain URLs/passwords; do not echo the full exception.
        print(f'FAILED ({type(error).__name__}). Check PostgreSQL, DATABASE_URL and .env; see README_AUTH.md.')
        if type(error).__name__ == 'OperationalError':
            print('For local AWS access, run: uv run --locked python start_ssh_tunnel.py')
            print('Keep that tunnel terminal open, then run this command in a second terminal.')
        raise SystemExit(1)
