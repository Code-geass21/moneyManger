from decimal import Decimal
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.accounts import Account, Currency
from app.models.transactions import Transaction
from app.schemas.accounts import CurrencyCreate, CurrencyUpdate
from app.services.log_service import record_activity

STARTER_CURRENCIES = [
    {"code": "INR", "symbol": "₹", "name": "Indian Rupee", "decimals": 2, "is_main": True},
    {"code": "AED", "symbol": "DH", "name": "UAE Dirham", "decimals": 2, "is_main": False},
    {"code": "USD", "symbol": "$", "name": "US Dollar", "decimals": 2, "is_main": False},
]


def has_any_transactions(db: Session, user_id: UUID) -> bool:
    count = db.scalar(
        select(func.count())
        .select_from(Transaction)
        .where(Transaction.user_id == user_id, Transaction.deleted_at.is_(None))
    )
    return (count or 0) > 0


def list_currencies(db: Session, user_id: UUID, *, include_inactive: bool = False) -> list[Currency]:
    stmt = (
        select(Currency)
        .where(Currency.user_id == user_id)
        .order_by(Currency.is_main.desc(), Currency.sort_order.asc(), Currency.code.asc())
    )
    if not include_inactive:
        stmt = stmt.where(Currency.is_active.is_(True))
    return list(db.scalars(stmt).all())


def get_currency_or_raise(db: Session, user_id: UUID, currency_id: UUID) -> Currency:
    currency = db.scalar(
        select(Currency).where(Currency.id == currency_id, Currency.user_id == user_id)
    )
    if not currency:
        raise LookupError("Currency not found.")
    return currency


def create_currency(
    db: Session,
    *,
    user_id: UUID,
    payload: CurrencyCreate,
    request_id: str | None = None,
) -> Currency:
    code = payload.code.strip().upper()
    existing = db.scalar(select(Currency).where(Currency.user_id == user_id, Currency.code == code))
    if existing:
        raise ValueError(f"Currency '{code}' already exists.")

    existing_count = db.scalar(
        select(func.count()).select_from(Currency).where(Currency.user_id == user_id)
    )
    make_main = payload.is_main or (existing_count or 0) == 0

    if make_main and (existing_count or 0) > 0:
        if has_any_transactions(db, user_id):
            raise ValueError("Main currency is locked after the first transaction is recorded.")
        for cur in db.scalars(
            select(Currency).where(Currency.user_id == user_id, Currency.is_main.is_(True))
        ).all():
            cur.is_main = False
        db.flush()

    currency = Currency(
        user_id=user_id,
        code=code,
        symbol=payload.symbol.strip(),
        name=payload.name.strip(),
        decimals=payload.decimals,
        rate_to_main=Decimal("1.0") if make_main else payload.rate_to_main,
        rate_source="main" if make_main else payload.rate_source.strip(),
        is_main=make_main,
        sort_order=payload.sort_order,
    )
    db.add(currency)
    db.flush()
    record_activity(
        db,
        user_id=user_id,
        entity_type="currency",
        entity_id=str(currency.id),
        action="created",
        summary_text=f"Added currency {currency.code} ({currency.symbol})"
        + (" as main currency." if make_main else f" at rate {currency.rate_to_main}."),
        new_value={"code": currency.code, "symbol": currency.symbol, "is_main": make_main},
        request_id=request_id,
    )
    db.commit()
    db.refresh(currency)
    return currency


def update_currency(
    db: Session,
    *,
    user_id: UUID,
    currency_id: UUID,
    payload: CurrencyUpdate,
    request_id: str | None = None,
) -> Currency:
    currency = get_currency_or_raise(db, user_id, currency_id)
    locked = has_any_transactions(db, user_id)

    if payload.is_main is True and not currency.is_main:
        if locked:
            raise ValueError("Main currency is locked after the first transaction is recorded.")
        for cur in db.scalars(
            select(Currency).where(Currency.user_id == user_id, Currency.is_main.is_(True))
        ).all():
            cur.is_main = False
        db.flush()
        currency.is_main = True
        currency.rate_to_main = Decimal("1.0")
        currency.rate_source = "main"
    elif payload.is_main is False and currency.is_main:
        raise ValueError("Choose another currency as main instead of unsetting the main currency.")

    if payload.decimals is not None and payload.decimals != currency.decimals and locked:
        raise ValueError("Currency decimals cannot be changed after transactions exist.")

    if payload.is_active is False and currency.is_main:
        raise ValueError("The main currency cannot be deactivated.")

    old_snapshot = {
        "symbol": currency.symbol,
        "name": currency.name,
        "rate_to_main": str(currency.rate_to_main),
        "is_main": currency.is_main,
        "is_active": currency.is_active,
    }

    if payload.symbol is not None:
        currency.symbol = payload.symbol.strip()
    if payload.name is not None:
        currency.name = payload.name.strip()
    if payload.decimals is not None:
        currency.decimals = payload.decimals
    if payload.rate_to_main is not None and not currency.is_main:
        currency.rate_to_main = payload.rate_to_main
    if payload.rate_source is not None and not currency.is_main:
        currency.rate_source = payload.rate_source.strip()
    if payload.is_active is not None:
        currency.is_active = payload.is_active
    if payload.sort_order is not None:
        currency.sort_order = payload.sort_order

    record_activity(
        db,
        user_id=user_id,
        entity_type="currency",
        entity_id=str(currency.id),
        action="updated",
        summary_text=f"Updated currency {currency.code} ({currency.symbol}).",
        old_value=old_snapshot,
        new_value={
            "symbol": currency.symbol,
            "name": currency.name,
            "rate_to_main": str(currency.rate_to_main),
            "is_main": currency.is_main,
            "is_active": currency.is_active,
        },
        request_id=request_id,
    )
    db.commit()
    db.refresh(currency)
    return currency


def delete_currency(
    db: Session,
    *,
    user_id: UUID,
    currency_id: UUID,
    request_id: str | None = None,
) -> None:
    currency = get_currency_or_raise(db, user_id, currency_id)
    if currency.is_main:
        raise ValueError("Cannot delete the main currency.")

    in_use = db.scalar(
        select(func.count())
        .select_from(Account)
        .where(
            Account.user_id == user_id,
            Account.currency_id == currency.id,
            Account.is_deleted.is_(False),
        )
    )
    if in_use:
        raise ValueError("Cannot remove a currency that is still assigned to active accounts.")

    currency.is_active = False
    record_activity(
        db,
        user_id=user_id,
        entity_type="currency",
        entity_id=str(currency.id),
        action="deleted",
        summary_text=f"Deactivated currency {currency.code} ({currency.symbol}).",
        request_id=request_id,
    )
    db.commit()


def seed_starter_currencies(
    db: Session, *, user_id: UUID, request_id: str | None = None
) -> list[Currency]:
    existing = list_currencies(db, user_id, include_inactive=True)
    if existing:
        return existing
    created: list[Currency] = []
    for idx, item in enumerate(STARTER_CURRENCIES):
        cur = Currency(
            user_id=user_id,
            code=item["code"],
            symbol=item["symbol"],
            name=item["name"],
            decimals=item["decimals"],
            rate_to_main=Decimal("1.0"),
            rate_source="main" if item["is_main"] else "manual",
            is_main=item["is_main"],
            sort_order=idx,
        )
        db.add(cur)
        created.append(cur)
    db.flush()
    record_activity(
        db,
        user_id=user_id,
        entity_type="currency",
        action="created",
        summary_text="Initialized starter currencies (INR ₹, AED DH, USD $).",
        request_id=request_id,
    )
    db.commit()
    return list_currencies(db, user_id)
