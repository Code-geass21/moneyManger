def _auth_headers(client) -> dict[str, str]:
    res = client.post(
        "/api/auth/setup",
        json={"username": "admin", "display_name": "Tony", "password": "strongpassword123"},
    )
    assert res.status_code == 201
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def test_currencies_groups_accounts_and_categories_flow(client):
    headers = _auth_headers(client)

    # 1. Seed starter currencies (INR main, AED, USD)
    cur_res = client.post("/api/currencies/seed", headers=headers)
    assert cur_res.status_code == 201
    currencies = cur_res.json()
    inr = next(c for c in currencies if c["code"] == "INR")
    aed = next(c for c in currencies if c["code"] == "AED")
    assert inr["is_main"] is True
    assert inr["main_locked"] is False

    # Update AED rate to main
    patch_aed = client.patch(
        f"/api/currencies/{aed['id']}",
        json={"rate_to_main": "23.00000000"},
        headers=headers,
    )
    assert patch_aed.status_code == 200
    assert float(patch_aed.json()["rate_to_main"]) == 23.0

    # 2. Seed starter groups & 2-level categories
    seed_res = client.post("/api/groups/seed", headers=headers)
    assert seed_res.status_code == 201
    assert seed_res.json()["created_groups"] >= 4
    assert seed_res.json()["created_categories"] >= 10

    groups = client.get("/api/groups", headers=headers).json()
    cash_group = next(g for g in groups if g["kind"] == "cash")

    # 3. Create two accounts with custom icons & colors
    acc1 = client.post(
        "/api/accounts",
        json={
            "group_id": cash_group["id"],
            "currency_id": inr["id"],
            "name": "Wallet Cash",
            "icon_key": "banknote",
            "accent_color": "#22c55e",
        },
        headers=headers,
    )
    assert acc1.status_code == 201
    acc1_id = acc1.json()["id"]

    acc2 = client.post(
        "/api/accounts",
        json={
            "group_id": cash_group["id"],
            "currency_id": aed["id"],
            "name": "Dubai Travel Cash",
            "icon_key": "plane",
            "accent_color": "#38bdf8",
        },
        headers=headers,
    )
    assert acc2.status_code == 201
    acc2_id = acc2.json()["id"]

    # Group with active accounts cannot be deleted
    del_grp = client.delete(f"/api/groups/{cash_group['id']}", headers=headers)
    assert del_grp.status_code == 422

    # Currency in use by an active account cannot be removed
    del_aed = client.delete(f"/api/currencies/{aed['id']}", headers=headers)
    assert del_aed.status_code == 422

    # Reorder accounts
    reorder_res = client.put(
        "/api/accounts/reorder",
        json={"ordered_ids": [acc2_id, acc1_id]},
        headers=headers,
    )
    assert reorder_res.status_code == 204
    listed = client.get("/api/accounts", headers=headers).json()
    assert [a["id"] for a in listed] == [acc2_id, acc1_id]

    # 4. Categories: enforce 2-level depth & matching txn_type
    parent_res = client.post(
        "/api/categories",
        json={"txn_type": "expense", "name": "Hobbies", "icon_key": "gamepad-2"},
        headers=headers,
    )
    assert parent_res.status_code == 201
    parent_id = parent_res.json()["id"]

    child_res = client.post(
        "/api/categories",
        json={"txn_type": "expense", "name": "Books", "parent_id": parent_id},
        headers=headers,
    )
    assert child_res.status_code == 201
    child_id = child_res.json()["id"]

    # 3rd level must be rejected
    grandchild_res = client.post(
        "/api/categories",
        json={"txn_type": "expense", "name": "Sci-Fi", "parent_id": child_id},
        headers=headers,
    )
    assert grandchild_res.status_code == 422

    # Mismatched txn_type must be rejected
    mismatch_res = client.post(
        "/api/categories",
        json={"txn_type": "income", "name": "Book Sale", "parent_id": parent_id},
        headers=headers,
    )
    assert mismatch_res.status_code == 422

    # Deleting parent soft-deletes children too
    assert client.delete(f"/api/categories/{parent_id}", headers=headers).status_code == 204
    expense_tree = client.get("/api/categories?txn_type=expense", headers=headers).json()
    assert all(c["id"] != parent_id for c in expense_tree)
