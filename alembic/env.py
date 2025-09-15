import os
from alembic import context
from sqlalchemy import engine_from_config, pool
from backend.app.db import ModelBase
from backend.app import models

config = context.config
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:////data/local.db")
config.set_main_option("sqlalchemy.url", DATABASE_URL)

target_metadata = ModelBase.metadata

#common configuration options to not have repetition
COMMON_CFG = dict(
    target_metadata=target_metadata,
    compare_type=True,
    compare_server_default=True,
)

def run_migrations_offline():
    url = config.get_main_option("sqlalchemy.url")
    context.configure(url=url, literal_binds=True, **COMMON_CFG)
    with context.begin_transaction():
        context.run_migrations()

def run_migrations_online():
    connectable = engine_from_config(
        config.get_section(config.config_ini_section),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(connection=connection, **COMMON_CFG)
        with context.begin_transaction():
            context.run_migrations()

if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
