from fastapi import APIRouter, HTTPException, status

router = APIRouter(prefix="/transactions", tags=["transactions"])


@router.get("")
def list_transactions_stub():
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="transactions endpoints are scheduled for Phase 2.",
    )
