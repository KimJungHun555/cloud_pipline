from alembic import context
from app.database.postgres import Base, engine
from app.models.user import User  # Register the model in Base.metadata.

with engine.connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()
