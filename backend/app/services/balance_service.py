from decimal import ROUND_HALF_UP, Decimal
from uuid import UUID

from sqlalchemy import case, func, select
from sqlalchemy.orm import Session

from app.models.accounts import Account, Currency
from app.models.transactions import Transaction


def compute_account_balances(db: Session, user_id: UUID) -> dict[UUID, int]:
    """Return {account_id: balance_minor} calculated live from non-deleted transactions."""
    balances: dict[UUID, int] = {}

    signed_expr = case(
        (Transaction.txn_type == "income", Transaction.amount_minor),
        (Transaction.txn_type == "expense", -Transaction.amount_minor),
        (Transaction.txn_type == "transfer", -Transaction.amount_minor),
        (Transaction.txn_type == "balance_correction", Transaction.amount_minor),
        else_=0,
    )

    primary_rows = db.execute(
        select(Transaction.account_id, func.coalesce(func.sum(signed_expr), 0))
        .where(Transaction.user_id == user_id, Transaction.deleted_at.is_(None))
        .group_by(Transaction.account_id)
    ).all()
    for acct_id, total in primary_rows:
        balances[acct_id] = int(total)

    incoming_rows = db.execute(
        select(Transaction.to_account_id, func.coalesce(func.sum(Transaction.amount_minor), 0))
        .where(
            Transaction.user_id == user_id,
            Transaction.txn_type == "transfer",
            Transaction.to_account_id.is_not(None),
            Transaction.deleted_at.is_(None),
        )
        .group_by(Transaction.to_account_id)
    ).all()
    for acct_id, total in incoming_rows:
        balances[acct_id] = balances.get(acct_id, 0) + int(total)

    return balances


def convert_minor_to_main(
    amount_minor: int,
    *,
    source_currency: Currency,
    main_currency: Currency | None,
) -> int:
    """Convert an account's minor-unit balance into the user's main currency minor units."""
    if not main_currency or source_currency.id == main_currency.id or source_currency.is_main:
        return amount_minor
    source_major = Decimal(amount_minor) / (Decimal(10) ** source_currency.decimals)
    main_major = source_major * Decimal(source_currency.rate_to_main)
    main_minor = main_major * (Decimal(10) ** main_currency.decimals)
    return int(main_minor.quantize(Decimal(1), rounding=ROUND_HALF_UP))


def compute_net_worth_minor(db: Session, user_id: UUID) -> int:
    """Sum calculated balances (in main currency minor units) across net-worth accounts."""
    balances = compute_account_balances(db, user_id)
    currencies = {
        c.id: c for c in db.scalars(select(Currency).where(Currency.user_id == user_id)).all()
    }
    main_currency = next((c for c in currencies.values() if c.is_main), None)

    accounts = db.scalars(
        select(Account).where(
            Account.user_id == user_id,
            Account.is_deleted.is_(False),
            Account.include_in_net_worth.is_(True),
        )
    ).all()

    total_main = 0
    for acct in accounts:
        bal = balances.get(acct.id, 0)
        cur = currencies.get(acct.currency_id)
        if cur:
            total_main += convert_minor_to_main(bal, source_currency=cur, main_currency=main_currency)
    return total_main
