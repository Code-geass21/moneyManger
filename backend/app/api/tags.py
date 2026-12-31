from fastapi import APIRouter, HTTPException, status

router = APIRouter(prefix="/tags", tags=["tags"])


@router.get("")
def list_tags_stub():
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="tags endpoints are scheduled for Phase 2.",
    )
