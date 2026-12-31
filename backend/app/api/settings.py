from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database import get_db
from app.models.core import User
from app.schemas.settings import SettingsPatchRequest
from app.services.settings_service import get_effective_settings, update_settings

router = APIRouter(prefix="/settings", tags=["settings"])


@router.get("")
def read_settings(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return {"values": get_effective_settings(db, user.id)}


@router.patch("")
def patch_settings(
    body: SettingsPatchRequest,
    request: Request,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        updated = update_settings(
            db,
            user_id=user.id,
            updates=body.values,
            request_id=getattr(request.state, "request_id", None),
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    return {"values": updated}
