from datetime import UTC, date, datetime
from decimal import Decimal
from uuid import UUID

from app.database import SessionLocal
from app.models.transactions import Transaction


def test_calculated_balances_net_worth_and_main_currency_lock(client):
    setup = client.post(
        "/api/auth/setup",
        json={"username": "admin", "display_name": "Tony", "password": "strongpassword123"},
    )
    token = setup.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    user_id = UUID(client.get("/api/auth/me", headers=headers).json()["id"])

    currencies = client.post("/api/currencies/seed", headers=headers).json()
    inr = next(c for c in currencies if c["code"] == "INR")
    aed = next(c for c in currencies if c["code"] == "AED")
    client.patch(f"/api/currencies/{aed['id']}", json={"rate_to_main": "20.0"}, headers=headers)

    client.post("/api/groups/seed", headers=headers)
    cash_group = next(g for g in client.get("/api/groups", headers=headers).json() if g["kind"] == "cash")

    inr_acct = client.post(
        "/api/accounts",
        json={"group_id": cash_group["id"], "currency_id": inr["id"], "name": "INR Bank"},
        headers=headers,
    ).json()
    aed_acct = client.post(
        "/api/accounts",
        json={"group_id": cash_group["id"], "currency_id": aed["id"], "name": "AED Cash"},
        headers=headers,
    ).json()

    now = datetime.now(UTC)
    today = date.today()
    with SessionLocal() as db:
        db.add_all(
            [
                # +1000.00 INR income
                Transaction(
                    user_id=user_id,
                    txn_type="income",
                    account_id=UUID(inr_acct["id"]),
                    currency_id=UUID(inr["id"]),
                    amount_minor=100_000,
                    main_amount_minor=100_000,
                    occurred_at=now,
                    local_date=today,
                ),
                # -250.00 INR expense
                Transaction(
                    user_id=user_id,
                    txn_type="expense",
                    account_id=UUID(inr_acct["id"]),
                    currency_id=UUID(inr["id"]),
                    amount_minor=25_000,
                    main_amount_minor=25_000,
                    occurred_at=now,
                    local_date=today,
                ),
                # -50.00 INR signed balance correction -> INR Bank = 700.00 INR (70_000 minor)
                Transaction(
                    user_id=user_id,
                    txn_type="balance_correction",
                    account_id=UUID(inr_acct["id"]),
                    currency_id=UUID(inr["id"]),
                    amount_minor=-5_000,
                    main_amount_minor=-5_000,
                    occurred_at=now,
                    local_date=today,
                ),
                # +10.00 AED income -> 10.00 AED * 20 = 200.00 INR (20_000 minor)
                Transaction(
                    user_id=user_id,
                    txn_type="income",
                    account_id=UUID(aed_acct["id"]),
                    currency_id=UUID(aed["id"]),
                    amount_minor=1_000,
                    main_amount_minor=20_000,
                    fx_rate=Decimal("20.0"),
                    occurred_at=now,
                    local_date=today,
                ),
                # Soft-deleted expense must be ignored
                Transaction(
                    user_id=user_id,
                    txn_type="expense",
                    account_id=UUID(inr_acct["id"]),
                    currency_id=UUID(inr["id"]),
                    amount_minor=999_999,
                    main_amount_minor=999_999,
                    occurred_at=now,
                    local_date=today,
                    deleted_at=now,
                ),
            ]
        )
        db.commit()

    accounts = {a["id"]: a for a in client.get("/api/accounts", headers=headers).json()}
    assert accounts[inr_acct["id"]]["balance_minor"] == 70_000
    assert accounts[aed_acct["id"]]["balance_minor"] == 1_000
    assert accounts[aed_acct["id"]]["balance_main_minor"] == 20_000

    summary = client.get("/api/accounts/summary", headers=headers).json()
    assert summary["net_worth_main_minor"] == 90_000

    # Main currency is now locked because a transaction exists
    lock_attempt = client.patch(
        f"/api/currencies/{aed['id']}",
        json={"is_main": True},
        headers=headers,
    )
    assert lock_attempt.status_code == 422
