from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.core import Setting
from app.registry.settings import SETTINGS_REGISTRY, validate_setting_value
from app.services.log_service import record_activity


def get_effective_settings(db: Session, user_id: UUID) -> dict[str, Any]:
    effective = {key: spec["default"] for key, spec in SETTINGS_REGISTRY.items()}
    rows = db.scalars(select(Setting).where(Setting.user_id == user_id)).all()
    for row in rows:
        if row.key in SETTINGS_REGISTRY:
            effective[row.key] = row.value_json
    return effective


def update_settings(
    db: Session,
    *,
    user_id: UUID,
    updates: dict[str, Any],
    request_id: str | None = None,
) -> dict[str, Any]:
    current = get_effective_settings(db, user_id)
    for key, raw_value in updates.items():
        validated = validate_setting_value(key, raw_value)
        old_val = current.get(key)
        if old_val == validated:
            continue

        row = db.scalar(select(Setting).where(Setting.user_id == user_id, Setting.key == key))
        if row:
            row.value_json = validated
        else:
            db.add(Setting(user_id=user_id, key=key, value_json=validated))

        label = SETTINGS_REGISTRY[key]["label"]
        record_activity(
            db,
            user_id=user_id,
            entity_type="setting",
            entity_id=key,
            action="updated",
            summary_text=f"Changed '{label}' from '{old_val}' to '{validated}'.",
            old_value={key: old_val},
            new_value={key: validated},
            request_id=request_id,
        )
    db.commit()
    return get_effective_settings(db, user_id)
