from fastapi import APIRouter, HTTPException, status

router = APIRouter(prefix="/currencies", tags=["currencies"])


@router.get("")
def list_currencies_stub():
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="currencies endpoints are scheduled for Phase 1.",
    )
