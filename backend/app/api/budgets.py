from fastapi import APIRouter, HTTPException, status

router = APIRouter(prefix="/budgets", tags=["budgets"])


@router.get("")
def list_budgets_stub():
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="budgets endpoints are scheduled for Phase 3.",
    )
