def test_setup_login_settings_and_human_logs(client):
    # Fresh database requires initial admin setup
    assert client.get("/api/auth/status").json() == {"needs_setup": True}

    setup_res = client.post(
        "/api/auth/setup",
        json={"username": "admin", "display_name": "Tony", "password": "strongpassword123"},
    )
    assert setup_res.status_code == 201
    token = setup_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Setup cannot be repeated
    assert client.get("/api/auth/status").json() == {"needs_setup": False}
    dup_res = client.post(
        "/api/auth/setup",
        json={"username": "other", "display_name": "Other", "password": "strongpassword123"},
    )
    assert dup_res.status_code == 409

    # Login & /me
    login_res = client.post("/api/auth/login", json={"username": "admin", "password": "strongpassword123"})
    assert login_res.status_code == 200
    me_res = client.get("/api/auth/me", headers=headers)
    assert me_res.status_code == 200
    assert me_res.json()["username"] == "admin"

    # Settings update + validation check
    patch_res = client.patch(
        "/api/settings",
        json={"values": {"month_start_day": 10, "carry_over_enabled": True}},
        headers=headers,
    )
    assert patch_res.status_code == 200
    assert patch_res.json()["values"]["month_start_day"] == 10

    bad_res = client.patch("/api/settings", json={"values": {"unknown_key": 1}}, headers=headers)
    assert bad_res.status_code == 422

    # Human-readable activity logs captured both setup and setting edits
    logs_res = client.get("/api/logs", headers=headers)
    assert logs_res.status_code == 200
    summaries = [item["summary_text"] for item in logs_res.json()]
    assert any("Created primary administrator account" in s for s in summaries)
    assert any("Budget Month Start Day" in s for s in summaries)
