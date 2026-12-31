from fastapi import APIRouter, HTTPException, status

router = APIRouter(prefix="/categories", tags=["categories"])


@router.get("")
def list_categories_stub():
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="categories endpoints are scheduled for Phase 1.",
    )
