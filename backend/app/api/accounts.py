from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database import get_db
from app.models.accounts import Currency
from app.models.core import User
from app.schemas.accounts import AccountCreate, AccountOut, AccountUpdate, ReorderRequest
from app.services.account_service import (
    create_account,
    delete_account,
    list_accounts,
    reorder_accounts,
    update_account,
)
from app.services.balance_service import compute_net_worth_minor

router = APIRouter(prefix="/accounts", tags=["accounts"])


@router.get("", response_model=list[AccountOut])
def get_accounts(
    include_archived: bool = Query(default=False),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return list_accounts(db, user.id, include_archived=include_archived)


@router.get("/summary")
def get_accounts_summary(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    accounts = list_accounts(db, user.id, include_archived=False)
    main_cur = db.scalar(
        select(Currency).where(Currency.user_id == user.id, Currency.is_main.is_(True))
    )
    return {
        "account_count": len(accounts),
        "net_worth_main_minor": compute_net_worth_minor(db, user.id),
        "main_currency_code": main_cur.code if main_cur else None,
        "main_currency_symbol": main_cur.symbol if main_cur else "",
        "main_currency_decimals": main_cur.decimals if main_cur else 2,
    }


@router.post("", response_model=AccountOut, status_code=status.HTTP_201_CREATED)
def post_account(
    body: AccountCreate,
    request: Request,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        return create_account(
            db,
            user_id=user.id,
            payload=body,
            request_id=getattr(request.state, "request_id", None),
        )
    except LookupError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc


@router.put("/reorder", status_code=status.HTTP_204_NO_CONTENT)
def put_accounts_reorder(
    body: ReorderRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    reorder_accounts(db, user_id=user.id, ordered_ids=body.ordered_ids)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.patch("/{account_id}", response_model=AccountOut)
def patch_account(
    account_id: UUID,
    body: AccountUpdate,
    request: Request,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        return update_account(
            db,
            user_id=user.id,
            account_id=account_id,
            payload=body,
            request_id=getattr(request.state, "request_id", None),
        )
    except LookupError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc


@router.delete("/{account_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_account(
    account_id: UUID,
    request: Request,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        delete_account(
            db,
            user_id=user.id,
            account_id=account_id,
            request_id=getattr(request.state, "request_id", None),
        )
    except LookupError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)
