from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.accounts import Account, AccountGroup, Category, Currency
from app.schemas.accounts import (
    AccountCreate,
    AccountGroupCreate,
    AccountGroupUpdate,
    AccountOut,
    AccountUpdate,
    CategoryCreate,
    CategoryOut,
    CategoryUpdate,
)
from app.services.balance_service import compute_account_balances, convert_minor_to_main
from app.services.log_service import record_activity

STARTER_GROUPS = [
    ("Cash", "cash"),
    ("Bank Accounts", "bank"),
    ("Credit Cards", "card"),
    ("Investments", "investment"),
]

STARTER_CATEGORIES: list[tuple[str, str, str, str, list[str]]] = [
    (
        "expense",
        "Food & Groceries",
        "utensils",
        "#ef5350",
        ["Groceries", "Vegetables", "Snacks & Beverages", "Fruits", "Dairy Products", "Meat Products"],
    ),
    ("expense", "Telecommunications", "smartphone", "#ab47bc", ["Mobile Recharge", "Internet"]),
    ("expense", "Transportation", "car", "#ffa726", ["Fuel", "Public Transit", "Cab / Ride"]),
    ("expense", "Utilities", "zap", "#26c6da", ["Electricity", "Water", "Gas"]),
    ("expense", "Debt", "credit-card", "#ec407a", ["EMI", "Loan Repayment"]),
    ("expense", "Household Products", "home", "#66bb6a", ["Cleaning", "Supplies"]),
    ("income", "Salary/Earnings", "briefcase", "#42a5f5", []),
    ("income", "Investments", "trending-up", "#26a69a", ["Dividends", "Interest"]),
    ("income", "Trading", "candlestick-chart", "#5c6bc0", ["Stocks", "F&O"]),
    ("income", "Business", "building-2", "#29b6f6", ["Consulting", "Sales"]),
    ("income", "Gift Received", "gift", "#7e57c2", []),
    ("income", "Cashback", "coins", "#66bb6a", []),
]


# ==============================================================================
# ACCOUNT GROUPS
# ==============================================================================
def list_groups(db: Session, user_id: UUID) -> list[AccountGroup]:
    return list(
        db.scalars(
            select(AccountGroup)
            .where(AccountGroup.user_id == user_id, AccountGroup.is_deleted.is_(False))
            .order_by(AccountGroup.sort_order.asc(), AccountGroup.name.asc())
        ).all()
    )


def get_group_or_raise(db: Session, user_id: UUID, group_id: UUID) -> AccountGroup:
    group = db.scalar(
        select(AccountGroup).where(
            AccountGroup.id == group_id,
            AccountGroup.user_id == user_id,
            AccountGroup.is_deleted.is_(False),
        )
    )
    if not group:
        raise LookupError("Account group not found.")
    return group


def create_group(
    db: Session,
    *,
    user_id: UUID,
    payload: AccountGroupCreate,
    request_id: str | None = None,
) -> AccountGroup:
    group = AccountGroup(
        user_id=user_id,
        name=payload.name.strip(),
        kind=payload.kind,
        sort_order=payload.sort_order,
    )
    db.add(group)
    db.flush()
    record_activity(
        db,
        user_id=user_id,
        entity_type="account_group",
        entity_id=str(group.id),
        action="created",
        summary_text=f"Created account group '{group.name}' ({group.kind}).",
        new_value={"name": group.name, "kind": group.kind},
        request_id=request_id,
    )
    db.commit()
    db.refresh(group)
    return group


def update_group(
    db: Session,
    *,
    user_id: UUID,
    group_id: UUID,
    payload: AccountGroupUpdate,
    request_id: str | None = None,
) -> AccountGroup:
    group = get_group_or_raise(db, user_id, group_id)
    old_val = {"name": group.name, "kind": group.kind, "sort_order": group.sort_order}

    if payload.name is not None:
        group.name = payload.name.strip()
    if payload.kind is not None:
        group.kind = payload.kind
    if payload.sort_order is not None:
        group.sort_order = payload.sort_order

    record_activity(
        db,
        user_id=user_id,
        entity_type="account_group",
        entity_id=str(group.id),
        action="updated",
        summary_text=f"Updated account group '{group.name}'.",
        old_value=old_val,
        new_value={"name": group.name, "kind": group.kind, "sort_order": group.sort_order},
        request_id=request_id,
    )
    db.commit()
    db.refresh(group)
    return group


def delete_group(
    db: Session,
    *,
    user_id: UUID,
    group_id: UUID,
    request_id: str | None = None,
) -> None:
    group = get_group_or_raise(db, user_id, group_id)
    active_accounts = db.scalar(
        select(func.count())
        .select_from(Account)
        .where(
            Account.user_id == user_id,
            Account.group_id == group.id,
            Account.is_deleted.is_(False),
        )
    )
    if active_accounts:
        raise ValueError("Move or delete all accounts inside this group before removing it.")

    group.is_deleted = True
    record_activity(
        db,
        user_id=user_id,
        entity_type="account_group",
        entity_id=str(group.id),
        action="deleted",
        summary_text=f"Removed account group '{group.name}'.",
        request_id=request_id,
    )
    db.commit()


# ==============================================================================
# ACCOUNTS
# ==============================================================================
def _serialize_account(
    account: Account,
    *,
    group: AccountGroup,
    currency: Currency,
    main_currency: Currency | None,
    balance_minor: int,
) -> AccountOut:
    return AccountOut(
        id=account.id,
        group_id=account.group_id,
        group_name=group.name,
        group_kind=group.kind,
        currency_id=account.currency_id,
        currency_code=currency.code,
        currency_symbol=currency.symbol,
        currency_decimals=currency.decimals,
        name=account.name,
        account_type=account.account_type,
        icon_key=account.icon_key,
        accent_color=account.accent_color,
        avatar_attachment_id=account.avatar_attachment_id,
        include_in_net_worth=account.include_in_net_worth,
        transfer_as_expense=account.transfer_as_expense,
        credit_limit_minor=account.credit_limit_minor,
        billing_cycle_day=account.billing_cycle_day,
        payment_due_day=account.payment_due_day,
        settlement_account_id=account.settlement_account_id,
        auto_pay_enabled=account.auto_pay_enabled,
        note=account.note,
        sort_order=account.sort_order,
        is_archived=account.is_archived,
        balance_minor=balance_minor,
        balance_main_minor=convert_minor_to_main(
            balance_minor, source_currency=currency, main_currency=main_currency
        ),
    )


def get_account_or_raise(db: Session, user_id: UUID, account_id: UUID) -> Account:
    account = db.scalar(
        select(Account).where(
            Account.id == account_id,
            Account.user_id == user_id,
            Account.is_deleted.is_(False),
        )
    )
    if not account:
        raise LookupError("Account not found.")
    return account


def list_accounts(
    db: Session, user_id: UUID, *, include_archived: bool = False
) -> list[AccountOut]:
    stmt = (
        select(Account)
        .where(Account.user_id == user_id, Account.is_deleted.is_(False))
        .order_by(Account.sort_order.asc(), Account.name.asc())
    )
    if not include_archived:
        stmt = stmt.where(Account.is_archived.is_(False))
    accounts = list(db.scalars(stmt).all())

    groups = {g.id: g for g in list_groups(db, user_id)}
    currencies = {
        c.id: c for c in db.scalars(select(Currency).where(Currency.user_id == user_id)).all()
    }
    main_currency = next((c for c in currencies.values() if c.is_main), None)
    balances = compute_account_balances(db, user_id)

    results: list[AccountOut] = []
    for acct in accounts:
        grp = groups.get(acct.group_id)
        cur = currencies.get(acct.currency_id)
        if grp and cur:
            results.append(
                _serialize_account(
                    acct,
                    group=grp,
                    currency=cur,
                    main_currency=main_currency,
                    balance_minor=balances.get(acct.id, 0),
                )
            )
    return results


def _validate_account_refs(
    db: Session,
    *,
    user_id: UUID,
    group_id: UUID,
    currency_id: UUID,
    settlement_account_id: UUID | None,
    self_id: UUID | None = None,
) -> tuple[AccountGroup, Currency]:
    group = get_group_or_raise(db, user_id, group_id)
    currency = db.scalar(
        select(Currency).where(
            Currency.id == currency_id,
            Currency.user_id == user_id,
            Currency.is_active.is_(True),
        )
    )
    if not currency:
        raise ValueError("Selected currency does not exist or is inactive.")
    if settlement_account_id is not None:
        if self_id and settlement_account_id == self_id:
            raise ValueError("An account cannot settle itself.")
        get_account_or_raise(db, user_id, settlement_account_id)
    return group, currency


def create_account(
    db: Session,
    *,
    user_id: UUID,
    payload: AccountCreate,
    request_id: str | None = None,
) -> AccountOut:
    group, currency = _validate_account_refs(
        db,
        user_id=user_id,
        group_id=payload.group_id,
        currency_id=payload.currency_id,
        settlement_account_id=payload.settlement_account_id,
    )
    account = Account(
        user_id=user_id,
        group_id=payload.group_id,
        currency_id=payload.currency_id,
        name=payload.name.strip(),
        account_type=payload.account_type.strip(),
        icon_key=payload.icon_key.strip(),
        accent_color=payload.accent_color.strip(),
        avatar_attachment_id=payload.avatar_attachment_id,
        include_in_net_worth=payload.include_in_net_worth,
        transfer_as_expense=payload.transfer_as_expense,
        credit_limit_minor=payload.credit_limit_minor,
        billing_cycle_day=payload.billing_cycle_day,
        payment_due_day=payload.payment_due_day,
        settlement_account_id=payload.settlement_account_id,
        auto_pay_enabled=payload.auto_pay_enabled,
        note=payload.note,
        sort_order=payload.sort_order,
    )
    db.add(account)
    db.flush()
    record_activity(
        db,
        user_id=user_id,
        entity_type="account",
        entity_id=str(account.id),
        action="created",
        summary_text=f"Created account '{account.name}' in '{group.name}' ({currency.code}).",
        new_value={"name": account.name, "group": group.name, "currency": currency.code},
        request_id=request_id,
    )
    db.commit()
    db.refresh(account)

    main_currency = db.scalar(
        select(Currency).where(Currency.user_id == user_id, Currency.is_main.is_(True))
    )
    return _serialize_account(
        account, group=group, currency=currency, main_currency=main_currency, balance_minor=0
    )


def update_account(
    db: Session,
    *,
    user_id: UUID,
    account_id: UUID,
    payload: AccountUpdate,
    request_id: str | None = None,
) -> AccountOut:
    account = get_account_or_raise(db, user_id, account_id)
    next_group_id = payload.group_id or account.group_id
    next_currency_id = payload.currency_id or account.currency_id
    next_settlement_id = (
        payload.settlement_account_id
        if payload.settlement_account_id is not None
        else account.settlement_account_id
    )
    group, currency = _validate_account_refs(
        db,
        user_id=user_id,
        group_id=next_group_id,
        currency_id=next_currency_id,
        settlement_account_id=next_settlement_id,
        self_id=account.id,
    )

    old_val = {"name": account.name, "icon_key": account.icon_key, "is_archived": account.is_archived}
    updates = payload.model_dump(exclude_unset=True)
    for field_name, val in updates.items():
        if isinstance(val, str):
            val = val.strip()
        setattr(account, field_name, val)

    record_activity(
        db,
        user_id=user_id,
        entity_type="account",
        entity_id=str(account.id),
        action="updated",
        summary_text=f"Updated account '{account.name}'.",
        old_value=old_val,
        new_value={"name": account.name, "icon_key": account.icon_key, "is_archived": account.is_archived},
        request_id=request_id,
    )
    db.commit()
    db.refresh(account)

    main_currency = db.scalar(
        select(Currency).where(Currency.user_id == user_id, Currency.is_main.is_(True))
    )
    balances = compute_account_balances(db, user_id)
    return _serialize_account(
        account,
        group=group,
        currency=currency,
        main_currency=main_currency,
        balance_minor=balances.get(account.id, 0),
    )


def delete_account(
    db: Session,
    *,
    user_id: UUID,
    account_id: UUID,
    request_id: str | None = None,
) -> None:
    account = get_account_or_raise(db, user_id, account_id)
    account.is_deleted = True
    record_activity(
        db,
        user_id=user_id,
        entity_type="account",
        entity_id=str(account.id),
        action="deleted",
        summary_text=f"Removed account '{account.name}'.",
        request_id=request_id,
    )
    db.commit()


def reorder_accounts(db: Session, *, user_id: UUID, ordered_ids: list[UUID]) -> None:
    accounts = {
        a.id: a
        for a in db.scalars(
            select(Account).where(Account.user_id == user_id, Account.is_deleted.is_(False))
        ).all()
    }
    for index, acct_id in enumerate(ordered_ids):
        if acct_id in accounts:
            accounts[acct_id].sort_order = index
    db.commit()


# ==============================================================================
# 2-LEVEL CATEGORIES
# ==============================================================================
def get_category_or_raise(db: Session, user_id: UUID, category_id: UUID) -> Category:
    cat = db.scalar(
        select(Category).where(
            Category.id == category_id,
            Category.user_id == user_id,
            Category.is_deleted.is_(False),
        )
    )
    if not cat:
        raise LookupError("Category not found.")
    return cat


def list_categories_tree(
    db: Session, user_id: UUID, *, txn_type: str | None = None
) -> list[CategoryOut]:
    stmt = (
        select(Category)
        .where(Category.user_id == user_id, Category.is_deleted.is_(False))
        .order_by(Category.sort_order.asc(), Category.name.asc())
    )
    if txn_type:
        stmt = stmt.where(Category.txn_type == txn_type)
    rows = list(db.scalars(stmt).all())

    nodes: dict[UUID, CategoryOut] = {}
    for row in rows:
        nodes[row.id] = CategoryOut(
            id=row.id,
            parent_id=row.parent_id,
            txn_type=row.txn_type,
            name=row.name,
            icon_key=row.icon_key,
            accent_color=row.accent_color,
            sort_order=row.sort_order,
            children=[],
        )

    roots: list[CategoryOut] = []
    for row in rows:
        node = nodes[row.id]
        if row.parent_id and row.parent_id in nodes:
            nodes[row.parent_id].children.append(node)
        else:
            roots.append(node)
    return roots


def create_category(
    db: Session,
    *,
    user_id: UUID,
    payload: CategoryCreate,
    request_id: str | None = None,
) -> Category:
    parent_name: str | None = None
    if payload.parent_id is not None:
        parent = get_category_or_raise(db, user_id, payload.parent_id)
        if parent.parent_id is not None:
            raise ValueError("Categories support at most 2 levels (Category -> Subcategory).")
        if parent.txn_type != payload.txn_type:
            raise ValueError("Subcategory must match its parent's transaction type.")
        parent_name = parent.name

    category = Category(
        user_id=user_id,
        parent_id=payload.parent_id,
        txn_type=payload.txn_type,
        name=payload.name.strip(),
        icon_key=payload.icon_key.strip(),
        accent_color=payload.accent_color.strip(),
        sort_order=payload.sort_order,
    )
    db.add(category)
    db.flush()
    label = f"{parent_name} → {category.name}" if parent_name else category.name
    record_activity(
        db,
        user_id=user_id,
        entity_type="category",
        entity_id=str(category.id),
        action="created",
        summary_text=f"Added {category.txn_type} category '{label}'.",
        new_value={"name": category.name, "txn_type": category.txn_type},
        request_id=request_id,
    )
    db.commit()
    db.refresh(category)
    return category


def update_category(
    db: Session,
    *,
    user_id: UUID,
    category_id: UUID,
    payload: CategoryUpdate,
    request_id: str | None = None,
) -> Category:
    category = get_category_or_raise(db, user_id, category_id)
    updates = payload.model_dump(exclude_unset=True)

    if "parent_id" in updates and updates["parent_id"] is not None:
        new_parent_id = updates["parent_id"]
        if new_parent_id == category.id:
            raise ValueError("A category cannot be its own parent.")
        parent = get_category_or_raise(db, user_id, new_parent_id)
        if parent.parent_id is not None:
            raise ValueError("Categories support at most 2 levels (Category -> Subcategory).")
        if parent.txn_type != category.txn_type:
            raise ValueError("Parent category must have the same transaction type.")
        has_children = db.scalar(
            select(func.count())
            .select_from(Category)
            .where(Category.parent_id == category.id, Category.is_deleted.is_(False))
        )
        if has_children:
            raise ValueError("Cannot nest a category that already has subcategories.")

    old_name = category.name
    for field_name, val in updates.items():
        if isinstance(val, str):
            val = val.strip()
        setattr(category, field_name, val)

    record_activity(
        db,
        user_id=user_id,
        entity_type="category",
        entity_id=str(category.id),
        action="updated",
        summary_text=f"Updated {category.txn_type} category '{old_name}' to '{category.name}'.",
        old_value={"name": old_name},
        new_value={"name": category.name},
        request_id=request_id,
    )
    db.commit()
    db.refresh(category)
    return category


def delete_category(
    db: Session,
    *,
    user_id: UUID,
    category_id: UUID,
    request_id: str | None = None,
) -> None:
    category = get_category_or_raise(db, user_id, category_id)
    category.is_deleted = True

    children = db.scalars(
        select(Category).where(
            Category.user_id == user_id,
            Category.parent_id == category.id,
            Category.is_deleted.is_(False),
        )
    ).all()
    for child in children:
        child.is_deleted = True

    record_activity(
        db,
        user_id=user_id,
        entity_type="category",
        entity_id=str(category.id),
        action="deleted",
        summary_text=f"Removed {category.txn_type} category '{category.name}'"
        + (f" and {len(children)} subcategories." if children else "."),
        request_id=request_id,
    )
    db.commit()


def seed_starter_structure(db: Session, *, user_id: UUID, request_id: str | None = None) -> dict:
    """Seed starter account groups and 2-level categories if the user has none yet."""
    created_groups = 0
    if not list_groups(db, user_id):
        for idx, (name, kind) in enumerate(STARTER_GROUPS):
            db.add(AccountGroup(user_id=user_id, name=name, kind=kind, sort_order=idx))
            created_groups += 1

    created_categories = 0
    existing_cats = db.scalar(
        select(func.count())
        .select_from(Category)
        .where(Category.user_id == user_id, Category.is_deleted.is_(False))
    )
    if not existing_cats:
        for p_idx, (txn_type, name, icon, color, children) in enumerate(STARTER_CATEGORIES):
            parent = Category(
                user_id=user_id,
                txn_type=txn_type,
                name=name,
                icon_key=icon,
                accent_color=color,
                sort_order=p_idx,
            )
            db.add(parent)
            db.flush()
            created_categories += 1
            for c_idx, child_name in enumerate(children):
                db.add(
                    Category(
                        user_id=user_id,
                        parent_id=parent.id,
                        txn_type=txn_type,
                        name=child_name,
                        icon_key=icon,
                        accent_color=color,
                        sort_order=c_idx,
                    )
                )
                created_categories += 1

    if created_groups or created_categories:
        record_activity(
            db,
            user_id=user_id,
            entity_type="category",
            action="created",
            summary_text=(
                f"Seeded {created_groups} starter account groups and "
                f"{created_categories} starter categories."
            ),
            request_id=request_id,
        )
        db.commit()

    return {"created_groups": created_groups, "created_categories": created_categories}
