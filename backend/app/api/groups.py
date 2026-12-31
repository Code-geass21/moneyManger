from fastapi import APIRouter, HTTPException, status

router = APIRouter(prefix="/groups", tags=["groups"])


@router.get("")
def list_groups_stub():
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="groups endpoints are scheduled for Phase 1.",
    )
