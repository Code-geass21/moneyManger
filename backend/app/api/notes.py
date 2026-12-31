from fastapi import APIRouter, HTTPException, status

router = APIRouter(prefix="/notes", tags=["notes"])


@router.get("")
def list_notes_stub():
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="notes endpoints are scheduled for Phase 3.",
    )
