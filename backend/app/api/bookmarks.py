from fastapi import APIRouter, HTTPException, status

router = APIRouter(prefix="/bookmarks", tags=["bookmarks"])


@router.get("")
def list_bookmarks_stub():
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="bookmarks endpoints are scheduled for Phase 5.",
    )
