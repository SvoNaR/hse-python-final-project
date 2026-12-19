def test_faculties_after_seed(client, auth_headers):
    r = client.get("/diary/faculties/", headers=auth_headers)
    assert r.status_code == 200
    names = {x["name"] for x in r.json()}
    assert "АВТФ" in names


def test_forecast(client, auth_headers):
    students = client.get("/diary/students/", headers=auth_headers)
    sid = students.json()[0]["id"]
    r = client.get(f"/diary/analytics/forecast/{sid}/", headers=auth_headers)
    assert r.status_code == 200
    assert "risk_subjects" in r.json()


def test_at_risk(client, auth_headers):
    r = client.get("/diary/analytics/at-risk/", headers=auth_headers)
    assert r.status_code == 200
    assert isinstance(r.json(), list)