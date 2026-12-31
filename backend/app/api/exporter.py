from fastapi import APIRouter, HTTPException, status

router = APIRouter(prefix="/export", tags=["exporter"])


@router.get("")
def list_exporter_stub():
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="exporter endpoints are scheduled for Phase 5.",
    )
