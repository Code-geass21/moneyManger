from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database import get_db
from app.models.accounts import Currency
from app.models.core import User
from app.schemas.accounts import CurrencyCreate, CurrencyOut, CurrencyUpdate
from app.services.currency_service import (
    create_currency,
    delete_currency,
    has_any_transactions,
    list_currencies,
    seed_starter_currencies,
    update_currency,
)

router = APIRouter(prefix="/currencies", tags=["currencies"])


def _to_out(cur: Currency, *, main_locked: bool) -> CurrencyOut:
    return CurrencyOut(
        id=cur.id,
        code=cur.code,
        symbol=cur.symbol,
        name=cur.name,
        decimals=cur.decimals,
        rate_to_main=cur.rate_to_main,
        rate_source=cur.rate_source,
        is_main=cur.is_main,
        is_active=cur.is_active,
        sort_order=cur.sort_order,
        main_locked=main_locked,
    )


@router.get("", response_model=list[CurrencyOut])
def get_currencies(
    include_inactive: bool = Query(default=False),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    locked = has_any_transactions(db, user.id)
    rows = list_currencies(db, user.id, include_inactive=include_inactive)
    return [_to_out(row, main_locked=locked) for row in rows]


@router.post("/seed", response_model=list[CurrencyOut], status_code=status.HTTP_201_CREATED)
def seed_currencies(
    request: Request,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    locked = has_any_transactions(db, user.id)
    rows = seed_starter_currencies(
        db,
        user_id=user.id,
        request_id=getattr(request.state, "request_id", None),
    )
    return [_to_out(row, main_locked=locked) for row in rows]


@router.post("", response_model=CurrencyOut, status_code=status.HTTP_201_CREATED)
def post_currency(
    body: CurrencyCreate,
    request: Request,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        cur = create_currency(
            db,
            user_id=user.id,
            payload=body,
            request_id=getattr(request.state, "request_id", None),
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    return _to_out(cur, main_locked=has_any_transactions(db, user.id))


@router.patch("/{currency_id}", response_model=CurrencyOut)
def patch_currency(
    currency_id: UUID,
    body: CurrencyUpdate,
    request: Request,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        cur = update_currency(
            db,
            user_id=user.id,
            currency_id=currency_id,
            payload=body,
            request_id=getattr(request.state, "request_id", None),
        )
    except LookupError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    return _to_out(cur, main_locked=has_any_transactions(db, user.id))


@router.delete("/{currency_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_currency(
    currency_id: UUID,
    request: Request,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        delete_currency(
            db,
            user_id=user.id,
            currency_id=currency_id,
            request_id=getattr(request.state, "request_id", None),
        )
    except LookupError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)
