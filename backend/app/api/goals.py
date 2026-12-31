from fastapi import APIRouter, HTTPException, status

router = APIRouter(prefix="/goals", tags=["goals"])


@router.get("")
def list_goals_stub():
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="goals endpoints are scheduled for Phase 4.",
    )
