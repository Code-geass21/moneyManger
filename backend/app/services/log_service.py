from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.core import AuditLog


def record_activity(
    db: Session,
    *,
    user_id: UUID | None,
    entity_type: str,
    action: str,
    summary_text: str,
    entity_id: str | None = None,
    old_value: Any | None = None,
    new_value: Any | None = None,
    request_id: str | None = None,
) -> AuditLog:
    entry = AuditLog(
        user_id=user_id,
        entity_type=entity_type,
        entity_id=entity_id,
        action=action,
        summary_text=summary_text,
        old_value_json=old_value,
        new_value_json=new_value,
        request_id=request_id,
    )
    db.add(entry)
    return entry


def list_activity(
    db: Session,
    *,
    user_id: UUID,
    entity_type: str | None = None,
    action: str | None = None,
    search: str | None = None,
    limit: int = 100,
) -> list[AuditLog]:
    stmt = (
        select(AuditLog)
        .where(AuditLog.user_id == user_id)
        .order_by(AuditLog.created_at.desc(), AuditLog.id.desc())
        .limit(limit)
    )
    if entity_type:
        stmt = stmt.where(AuditLog.entity_type == entity_type)
    if action:
        stmt = stmt.where(AuditLog.action == action)
    if search:
        stmt = stmt.where(AuditLog.summary_text.ilike(f"%{search}%"))
    return list(db.scalars(stmt).all())
