from pathlib import Path
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect, text
from app.database import postgres


def test_migration_can_run_twice_without_losing_accounts(tmp_path, monkeypatch):
    engine = create_engine(f'sqlite:///{tmp_path / "migration.db"}')
    monkeypatch.setattr(postgres, 'engine', engine)
    backend = Path(__file__).resolve().parents[1]
    config = Config(str(backend / 'alembic.ini'))
    config.set_main_option('script_location', str(backend / 'migrations'))
    command.upgrade(config, 'head')
    assert set(inspect(engine).get_table_names()) == {'users', 'alembic_version'}
    with engine.begin() as db:
        db.execute(text("INSERT INTO users (id, email, name, password_hash) VALUES ('id1', 'one@example.com', 'One', 'hash')"))
    command.upgrade(config, 'head')
    with engine.connect() as db:
        assert db.scalar(text('SELECT count(*) FROM users')) == 1
        assert db.scalar(text('SELECT version_num FROM alembic_version')) == '0001_users'
    engine.dispose()
