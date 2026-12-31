from fastapi import APIRouter, HTTPException, status

router = APIRouter(prefix="/import", tags=["importer"])


@router.get("")
def list_importer_stub():
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="importer endpoints are scheduled for Phase 1.",
    )
