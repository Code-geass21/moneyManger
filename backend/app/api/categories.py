from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database import get_db
from app.models.accounts import Category
from app.models.core import User
from app.schemas.accounts import CategoryCreate, CategoryOut, CategoryTxnType, CategoryUpdate
from app.services.account_service import (
    create_category,
    delete_category,
    list_categories_tree,
    update_category,
)

router = APIRouter(prefix="/categories", tags=["categories"])


def _to_out(cat: Category) -> CategoryOut:
    return CategoryOut(
        id=cat.id,
        parent_id=cat.parent_id,
        txn_type=cat.txn_type,
        name=cat.name,
        icon_key=cat.icon_key,
        accent_color=cat.accent_color,
        sort_order=cat.sort_order,
        children=[],
    )


@router.get("", response_model=list[CategoryOut])
def get_categories(
    txn_type: CategoryTxnType | None = Query(default=None),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return list_categories_tree(db, user.id, txn_type=txn_type)


@router.post("", response_model=CategoryOut, status_code=status.HTTP_201_CREATED)
def post_category(
    body: CategoryCreate,
    request: Request,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        cat = create_category(
            db,
            user_id=user.id,
            payload=body,
            request_id=getattr(request.state, "request_id", None),
        )
    except LookupError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    return _to_out(cat)


@router.patch("/{category_id}", response_model=CategoryOut)
def patch_category(
    category_id: UUID,
    body: CategoryUpdate,
    request: Request,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        cat = update_category(
            db,
            user_id=user.id,
            category_id=category_id,
            payload=body,
            request_id=getattr(request.state, "request_id", None),
        )
    except LookupError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    return _to_out(cat)


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_category(
    category_id: UUID,
    request: Request,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        delete_category(
            db,
            user_id=user.id,
            category_id=category_id,
            request_id=getattr(request.state, "request_id", None),
        )
    except LookupError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)
