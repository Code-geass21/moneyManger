from fastapi import APIRouter, HTTPException, status

router = APIRouter(prefix="/attachments", tags=["attachments"])


@router.get("")
def list_attachments_stub():
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="attachments endpoints are scheduled for Phase 2.",
    )
