from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database import get_db
from app.models.core import User
from app.schemas.logs import AuditLogItem
from app.services.log_service import list_activity

router = APIRouter(prefix="/logs", tags=["logs"])


@router.get("", response_model=list[AuditLogItem])
def get_activity_logs(
    entity_type: str | None = Query(default=None),
    action: str | None = Query(default=None),
    search: str | None = Query(default=None),
    limit: int = Query(default=100, ge=1, le=500),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = list_activity(
        db,
        user_id=user.id,
        entity_type=entity_type,
        action=action,
        search=search,
        limit=limit,
    )
    return [
        AuditLogItem(
            id=r.id,
            entity_type=r.entity_type,
            entity_id=r.entity_id,
            action=r.action,
            summary_text=r.summary_text,
            old_value=r.old_value_json,
            new_value=r.new_value_json,
            created_at=r.created_at,
        )
        for r in rows
    ]
