from fastapi import APIRouter, HTTPException, status

router = APIRouter(prefix="/repeats", tags=["repeats"])


@router.get("")
def list_repeats_stub():
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="repeats endpoints are scheduled for Phase 5.",
    )
