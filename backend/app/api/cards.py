from fastapi import APIRouter, HTTPException, status

router = APIRouter(prefix="/cards", tags=["cards"])


@router.get("")
def list_cards_stub():
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="cards endpoints are scheduled for Phase 5.",
    )
