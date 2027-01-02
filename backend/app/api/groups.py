from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database import get_db
from app.models.core import User
from app.schemas.accounts import AccountGroupCreate, AccountGroupOut, AccountGroupUpdate
from app.services.account_service import (
    create_group,
    delete_group,
    list_groups,
    seed_starter_structure,
    update_group,
)

router = APIRouter(prefix="/groups", tags=["groups"])


@router.get("", response_model=list[AccountGroupOut])
def get_groups(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = list_groups(db, user.id)
    return [
        AccountGroupOut(id=row.id, name=row.name, kind=row.kind, sort_order=row.sort_order)
        for row in rows
    ]


@router.post("/seed", status_code=status.HTTP_201_CREATED)
def seed_groups_and_categories(
    request: Request,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return seed_starter_structure(
        db,
        user_id=user.id,
        request_id=getattr(request.state, "request_id", None),
    )


@router.post("", response_model=AccountGroupOut, status_code=status.HTTP_201_CREATED)
def post_group(
    body: AccountGroupCreate,
    request: Request,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    group = create_group(
        db,
        user_id=user.id,
        payload=body,
        request_id=getattr(request.state, "request_id", None),
    )
    return AccountGroupOut(id=group.id, name=group.name, kind=group.kind, sort_order=group.sort_order)


@router.patch("/{group_id}", response_model=AccountGroupOut)
def patch_group(
    group_id: UUID,
    body: AccountGroupUpdate,
    request: Request,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        group = update_group(
            db,
            user_id=user.id,
            group_id=group_id,
            payload=body,
            request_id=getattr(request.state, "request_id", None),
        )
    except LookupError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return AccountGroupOut(id=group.id, name=group.name, kind=group.kind, sort_order=group.sort_order)


@router.delete("/{group_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_group(
    group_id: UUID,
    request: Request,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        delete_group(
            db,
            user_id=user.id,
            group_id=group_id,
            request_id=getattr(request.state, "request_id", None),
        )
    except LookupError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)
