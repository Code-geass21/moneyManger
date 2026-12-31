import logging
from pathlib import Path

from sqlalchemy import text

from app.config import get_settings
from app.database import Base, engine

logger = logging.getLogger("money.migrate")
MIGRATION_LOCK_ID = 54309001


def discover_migrations(migrations_dir: str) -> list[Path]:
    base = Path(migrations_dir)
    if not base.exists():
        logger.warning("Migrations directory does not exist: %s", base)
        return []
    return sorted(base.glob("*.sql"))


def run_migrations() -> list[str]:
    settings = get_settings()
    if settings.database_url.startswith("sqlite"):
        import app.models  # noqa: F401

        Base.metadata.create_all(bind=engine)
        logger.info("Initialized SQLite tables for test mode.")
        return []

    files = discover_migrations(settings.migrations_dir)
    applied_now: list[str] = []

    with engine.begin() as conn:
        conn.execute(text("SELECT pg_advisory_xact_lock(:lock_id)"), {"lock_id": MIGRATION_LOCK_ID})
        conn.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS schema_migrations (
                    filename    TEXT PRIMARY KEY,
                    applied_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
                )
                """
            )
        )
        rows = conn.execute(text("SELECT filename FROM schema_migrations")).fetchall()
        already_applied = {row[0] for row in rows}

        for sql_file in files:
            if sql_file.name in already_applied:
                continue
            logger.info("Applying migration %s", sql_file.name)
            sql = sql_file.read_text(encoding="utf-8")
            conn.exec_driver_sql(sql)
            conn.execute(
                text("INSERT INTO schema_migrations (filename) VALUES (:name)"),
                {"name": sql_file.name},
            )
            applied_now.append(sql_file.name)

    logger.info("Migrations complete. Newly applied: %d", len(applied_now))
    return applied_now


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    run_migrations()
