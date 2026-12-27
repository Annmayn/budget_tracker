import pytest
from alembic import command
from alembic.config import Config


@pytest.mark.usefixtures("engine")
def test_migrations_match_the_models(alembic_config: Config) -> None:
    # Raises if autogenerate would still find something to change.
    command.check(alembic_config)
