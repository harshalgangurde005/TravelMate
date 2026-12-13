
from logging.config import fileConfig

from alembic import context

from app.database import Base, engine
from app import models


# Alembic configuration
config = context.config


# Configure logging
if config.config_file_name is not None:
    fileConfig(config.config_file_name)


# Load SQLAlchemy models
target_metadata = Base.metadata


# Offline migration
def run_migrations_offline():

    context.configure(
        url=engine.url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"}
    )

    with context.begin_transaction():
        context.run_migrations()


# Online migration
def run_migrations_online():

    with engine.connect() as connection:

        context.configure(
            connection=connection,
            target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()


# Select migration mode
if context.is_offline_mode():
    run_migrations_offline()

else:
    run_migrations_online()
