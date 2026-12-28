from logging.config import fileConfig

from alembic import context
from sqlmodel import SQLModel, create_engine

# Autogenerate only sees tables whose models are imported here.
import app.auth.models
import app.categories.models
import app.spaces.models
import app.transactions.models  # noqa: F401
from app.config import settings

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name, disable_existing_loggers=False)


def run_migrations() -> None:
    # The tests pass the URL of their own database.
    engine = create_engine(config.attributes.get("database_url", settings.database_url))
    with engine.connect() as connection:
        context.configure(connection=connection, target_metadata=SQLModel.metadata)
        with context.begin_transaction():
            context.run_migrations()
    engine.dispose()


if context.is_offline_mode():
    raise NotImplementedError("Offline mode (--sql) is not set up.")

run_migrations()
