def test_list_grades(client, auth_headers):
    r = client.get("/grades/", headers=auth_headers)
    assert r.status_code == 200
    assert len(r.json()) >= 1


def test_create_grade(client, auth_headers):
    payload = {
        "surname": "Тестов",
        "name": "Тест",
        "faculty": "ФПМИ",
        "course_name": "Алгебра",
        "score": 88,
    }
    r = client.post("/grades/", headers=auth_headers, json=payload)
    assert r.status_code == 201
    assert r.json()["score"] == 88


def test_readonly_cannot_create(client):
    client.post(
        "/auth/register/",
        json={
            "username": "reader",
            "password": "pass123",
            "read_only": True,
        },
    )
    login = client.post(
        "/auth/login/", json={"username": "reader", "password": "pass123"}
    )
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
    r = client.post(
        "/grades/",
        headers=headers,
        json={
            "surname": "X",
            "name": "Y",
            "faculty": "ФПМИ",
            "course_name": "X",
            "score": 1,
        },
    )
    assert r.status_code == 403