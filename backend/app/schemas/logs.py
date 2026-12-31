from datetime import datetime
from typing import Any

from pydantic import BaseModel


class AuditLogItem(BaseModel):
    id: int
    entity_type: str
    entity_id: str | None
    action: str
    summary_text: str
    old_value: Any | None = None
    new_value: Any | None = None
    created_at: datetime
