from fastapi import APIRouter, HTTPException, status

router = APIRouter(prefix="/custom-fields", tags=["custom_fields"])


@router.get("")
def list_custom_fields_stub():
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="custom_fields endpoints are scheduled for Phase 2.",
    )
