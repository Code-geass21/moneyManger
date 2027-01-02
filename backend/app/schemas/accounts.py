from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field

AccountGroupKind = Literal["cash", "bank", "card", "investment", "loan", "other"]
CategoryTxnType = Literal["income", "expense"]


# --- Currencies ---
class CurrencyCreate(BaseModel):
    code: str = Field(min_length=2, max_length=10)
    symbol: str = Field(min_length=1, max_length=8)
    name: str = Field(min_length=1, max_length=80)
    decimals: int = Field(default=2, ge=0, le=6)
    rate_to_main: Decimal = Field(default=Decimal("1.0"), gt=0)
    rate_source: str = Field(default="manual", max_length=40)
    is_main: bool = False
    sort_order: int = 0


class CurrencyUpdate(BaseModel):
    symbol: str | None = Field(default=None, min_length=1, max_length=8)
    name: str | None = Field(default=None, min_length=1, max_length=80)
    decimals: int | None = Field(default=None, ge=0, le=6)
    rate_to_main: Decimal | None = Field(default=None, gt=0)
    rate_source: str | None = Field(default=None, max_length=40)
    is_main: bool | None = None
    is_active: bool | None = None
    sort_order: int | None = None


class CurrencyOut(BaseModel):
    id: UUID
    code: str
    symbol: str
    name: str
    decimals: int
    rate_to_main: Decimal
    rate_source: str
    is_main: bool
    is_active: bool
    sort_order: int
    main_locked: bool = False


# --- Account Groups ---
class AccountGroupCreate(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    kind: AccountGroupKind = "cash"
    sort_order: int = 0


class AccountGroupUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=80)
    kind: AccountGroupKind | None = None
    sort_order: int | None = None


class AccountGroupOut(BaseModel):
    id: UUID
    name: str
    kind: AccountGroupKind
    sort_order: int


# --- Accounts ---
class AccountCreate(BaseModel):
    group_id: UUID
    currency_id: UUID
    name: str = Field(min_length=1, max_length=100)
    account_type: str = Field(default="standard", max_length=40)
    icon_key: str = Field(default="wallet", max_length=40)
    accent_color: str = Field(default="#42a5f5", max_length=20)
    avatar_attachment_id: UUID | None = None
    include_in_net_worth: bool = True
    transfer_as_expense: bool = False
    credit_limit_minor: int | None = Field(default=None, ge=0)
    billing_cycle_day: int | None = Field(default=None, ge=1, le=31)
    payment_due_day: int | None = Field(default=None, ge=1, le=31)
    settlement_account_id: UUID | None = None
    auto_pay_enabled: bool = False
    note: str | None = Field(default=None, max_length=500)
    sort_order: int = 0


class AccountUpdate(BaseModel):
    group_id: UUID | None = None
    currency_id: UUID | None = None
    name: str | None = Field(default=None, min_length=1, max_length=100)
    account_type: str | None = Field(default=None, max_length=40)
    icon_key: str | None = Field(default=None, max_length=40)
    accent_color: str | None = Field(default=None, max_length=20)
    avatar_attachment_id: UUID | None = None
    include_in_net_worth: bool | None = None
    transfer_as_expense: bool | None = None
    credit_limit_minor: int | None = Field(default=None, ge=0)
    billing_cycle_day: int | None = Field(default=None, ge=1, le=31)
    payment_due_day: int | None = Field(default=None, ge=1, le=31)
    settlement_account_id: UUID | None = None
    auto_pay_enabled: bool | None = None
    note: str | None = Field(default=None, max_length=500)
    sort_order: int | None = None
    is_archived: bool | None = None


class AccountOut(BaseModel):
    id: UUID
    group_id: UUID
    group_name: str
    group_kind: str
    currency_id: UUID
    currency_code: str
    currency_symbol: str
    currency_decimals: int
    name: str
    account_type: str
    icon_key: str
    accent_color: str
    avatar_attachment_id: UUID | None
    include_in_net_worth: bool
    transfer_as_expense: bool
    credit_limit_minor: int | None
    billing_cycle_day: int | None
    payment_due_day: int | None
    settlement_account_id: UUID | None
    auto_pay_enabled: bool
    note: str | None
    sort_order: int
    is_archived: bool
    balance_minor: int
    balance_main_minor: int


class ReorderRequest(BaseModel):
    ordered_ids: list[UUID] = Field(min_length=1)


# --- 2-Level Categories ---
class CategoryCreate(BaseModel):
    txn_type: CategoryTxnType
    name: str = Field(min_length=1, max_length=80)
    parent_id: UUID | None = None
    icon_key: str = Field(default="tag", max_length=40)
    accent_color: str = Field(default="#ef5350", max_length=20)
    sort_order: int = 0


class CategoryUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=80)
    parent_id: UUID | None = None
    icon_key: str | None = Field(default=None, max_length=40)
    accent_color: str | None = Field(default=None, max_length=20)
    sort_order: int | None = None


class CategoryOut(BaseModel):
    id: UUID
    parent_id: UUID | None
    txn_type: CategoryTxnType
    name: str
    icon_key: str
    accent_color: str
    sort_order: int
    children: list["CategoryOut"] = Field(default_factory=list)
