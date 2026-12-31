from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from app.config import get_settings
from app.registry.settings import validate_setting_value
from app.utils.dates import budget_month_label
from app.utils.money import from_minor_units, split_installments, to_minor_units


def test_health_endpoint(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert "version" in body


def test_meta_endpoint_has_six_tabs(client):
    res = client.get("/api/meta")
    assert res.status_code == 200
    body = res.json()
    tab_keys = [t["key"] for t in body["navigation"]]
    assert tab_keys == ["dashboard", "transactions", "accounts", "settings", "logs", "help"]
    assert "settings_registry" in body
    assert "features" in body


def test_sql_migrations_ordered():
    mig_dir = Path(get_settings().migrations_dir)
    sql_files = sorted(p.name for p in mig_dir.glob("*.sql"))
    assert sql_files == [
        "001_core.sql",
        "002_accounts.sql",
        "003_transactions.sql",
        "004_planning.sql",
        "005_extensions.sql",
    ]


def test_core_utils_and_registry():
    assert to_minor_units("123.45", 2) == 12345
    assert from_minor_units(12345, 2) == Decimal("123.45")
    assert split_installments(1000, 3) == [334, 333, 333]
    assert budget_month_label(date(2026, 3, 15), date(2026, 4, 14), 15) == "2026-03"
    assert budget_month_label(date(2026, 3, 25), date(2026, 4, 24), 25) == "2026-04"
    assert validate_setting_value("month_start_day", 15) == 15
    with pytest.raises(ValueError):
        validate_setting_value("month_start_day", 31)
