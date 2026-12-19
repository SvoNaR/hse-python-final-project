def test_register_ok(client):
    r = client.post(
        "/auth/register/",
        json={
            "username": "user1",
            "password": "pass123",
            "first_name": "Иван",
            "last_name": "Смирнов",
        },
    )
    assert r.status_code == 201
    assert r.json()["username"] == "user1"


def test_register_duplicate(client):
    payload = {"username": "dup", "password": "pass123"}
    client.post("/auth/register/", json=payload)
    r = client.post("/auth/register/", json=payload)
    assert r.status_code == 400


def test_login_ok(client):
    client.post(
        "/auth/register/", json={"username": "loguser", "password": "qwe123"}
    )
    r = client.post(
        "/auth/login/", json={"username": "loguser", "password": "qwe123"}
    )
    assert r.status_code == 200
    body = r.json()
    assert body["access_token"]
    assert body["refresh_token"]


def test_login_wrong_password(client):
    client.post(
        "/auth/register/", json={"username": "bad", "password": "right"}
    )
    r = client.post(
        "/auth/login/", json={"username": "bad", "password": "wrong"}
    )
    assert r.status_code == 401


def test_logout(client, auth_headers):
    r = client.post("/auth/logout/", headers=auth_headers)
    assert r.status_code == 204
    r2 = client.get("/grades/", headers=auth_headers)
    assert r2.status_code == 401


def test_grades_need_auth(client):
    r = client.get("/grades/")
    assert r.status_code == 401


def test_refresh_tokens(client):
    client.post(
        "/auth/register/", json={"username": "ref", "password": "pass111"}
    )
    login = client.post(
        "/auth/login/", json={"username": "ref", "password": "pass111"}
    )
    refresh = login.json()["refresh_token"]
    r = client.post("/auth/refresh/", json={"refresh_token": refresh})
    assert r.status_code == 200
    assert r.json()["access_token"]


def test_refresh_invalid(client):
    r = client.post("/auth/refresh/", json={"refresh_token": "nope"})
    assert r.status_code == 401


def test_change_password(client):
    client.post(
        "/auth/register/", json={"username": "chg", "password": "oldpass"}
    )
    login = client.post(
        "/auth/login/", json={"username": "chg", "password": "oldpass"}
    )
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
    r = client.post(
        "/auth/change-password/",
        headers=headers,
        json={"old_password": "oldpass", "new_password": "newpass"},
    )
    assert r.status_code == 204
    bad = client.post(
        "/auth/login/", json={"username": "chg", "password": "oldpass"}
    )
    assert bad.status_code == 401


def test_change_password_wrong_old(client, auth_headers):
    r = client.post(
        "/auth/change-password/",
        headers=auth_headers,
        json={"old_password": "nope", "new_password": "newpass"},
    )
    assert r.status_code == 400