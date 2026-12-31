from fastapi import APIRouter, HTTPException, status

router = APIRouter(prefix="/stats", tags=["stats"])


@router.get("")
def list_stats_stub():
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="stats endpoints are scheduled for Phase 4.",
    )
