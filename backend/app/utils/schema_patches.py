"""
Lightweight schema patching helpers for developer environments.
Ensures newly added columns exist when running against SQLite files
created before the latest migrations were introduced.
"""
from __future__ import annotations

import logging
from typing import Iterable

from sqlalchemy import inspect, text
from sqlalchemy.engine import Engine


logger = logging.getLogger("uvicorn.error")


def apply_schema_patches(engine: Engine) -> None:
    """
    Apply pragmatic schema patches for developer SQLite databases.

    These patches are safe no-ops when the columns already exist and help
    older local databases stay compatible with the latest models without
    forcing a full rebuild.
    """

    inspector = inspect(engine)

    table_names: Iterable[str] = inspector.get_table_names()
    if "item" not in table_names:
        return

    item_columns = {column["name"] for column in inspector.get_columns("item")}
    statements = []
    post_statements = []

    if "pos_category" not in item_columns:
        statements.append(
            "ALTER TABLE item ADD COLUMN pos_category VARCHAR(50) DEFAULT 'general' NOT NULL"
        )
        post_statements.append(
            "UPDATE item SET pos_category = 'general' WHERE pos_category IS NULL"
        )

    if "barcode" not in item_columns:
        statements.append("ALTER TABLE item ADD COLUMN barcode VARCHAR(100)")

    if "is_pos_available" not in item_columns:
        statements.append(
            "ALTER TABLE item ADD COLUMN is_pos_available BOOLEAN DEFAULT 1 NOT NULL"
        )
        post_statements.append(
            "UPDATE item SET is_pos_available = 1 WHERE is_pos_available IS NULL"
        )

    if not statements:
        return

    logger.info("Applying item table schema patches: %s", statements)

    with engine.begin() as connection:
        for stmt in statements:
            connection.execute(text(stmt))
        for stmt in post_statements:
            connection.execute(text(stmt))

    logger.info("Item table schema patches applied successfully.")


