from fastapi import APIRouter, HTTPException, status

router = APIRouter(prefix="/accounts", tags=["accounts"])


@router.get("")
def list_accounts_stub():
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="accounts endpoints are scheduled for Phase 1.",
    )
