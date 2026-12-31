from fastapi import APIRouter, HTTPException, status

router = APIRouter(prefix="/backup", tags=["backup"])


@router.get("")
def list_backup_stub():
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="backup endpoints are scheduled for Phase 5.",
    )
