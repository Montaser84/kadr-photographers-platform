"""API tests for the Kadr backend.

Run from this directory:
    pip install -r requirements-dev.txt
    python -m pytest test_server.py -q
"""
import os
import tempfile
from datetime import date, timedelta

# Point the app at a throwaway database before importing it.
_tmp = tempfile.mkdtemp(prefix="kadr-test-")
os.environ["KADR_DB_PATH"] = os.path.join(_tmp, "kadr.db")
os.environ["KADR_UPLOAD_DIR"] = os.path.join(_tmp, "uploads")

from fastapi.testclient import TestClient  # noqa: E402

import server  # noqa: E402

client = TestClient(server.app)


def login(email, password):
    res = client.post("/api/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200, res.text
    return res.json()["token"]


def auth(token):
    return {"Authorization": f"Bearer {token}"}


def future(days=30):
    return (date.today() + timedelta(days=days)).isoformat()


def youssef_package():
    res = client.get("/api/photographers/youssef-mansoury")
    assert res.status_code == 200
    return res.json()["photographer"]["packages"][1]


def test_health_and_photographers():
    assert client.get("/api/health").json()["status"] == "ok"
    res = client.get("/api/photographers")
    assert res.status_code == 200
    assert len(res.json()["photographers"]) >= 6


def test_demo_logins_and_wrong_password():
    for email, password, role in [
        ("admin@kadr.demo", "admin123", "admin"),
        ("youssef@kadr.demo", "123456", "photographer"),
        ("client@kadr.demo", "123456", "client"),
    ]:
        res = client.post("/api/auth/login", json={"email": email, "password": password})
        assert res.status_code == 200
        assert res.json()["user"]["role"] == role
    res = client.post("/api/auth/login", json={"email": "client@kadr.demo", "password": "wrong"})
    assert res.status_code == 401


def test_settings_update_is_admin_only():
    # Anonymous visitors must not deface the platform identity.
    res = client.put("/api/settings", json={"brand_name": "مخترق", "currency": "SAR"})
    assert res.status_code == 401
    # Logged-in non-admins are rejected too.
    token = login("client@kadr.demo", "123456")
    res = client.put("/api/settings", json={"brand_name": "مخترق"}, headers=auth(token))
    assert res.status_code == 403
    assert client.get("/api/settings").json()["brand_name"] == "كادر"
    # The admin can still update, and the change is visible to everyone.
    admin = login("admin@kadr.demo", "admin123")
    res = client.put("/api/settings", json={"currency": "SAR"}, headers=auth(admin))
    assert res.status_code == 200
    assert client.get("/api/settings").json()["currency"] == "SAR"
    client.put("/api/settings", json={"currency": "EGP"}, headers=auth(admin))


def test_booking_price_and_name_come_from_database():
    pkg = youssef_package()
    token = login("client@kadr.demo", "123456")
    res = client.post(
        "/api/bookings",
        json={
            "photographer_id": "youssef-mansoury",
            "package_id": pkg["id"],
            "package_name": "باقة وهمية",
            "price_egp": 1,
            "client_name": "أحمد العميل",
            "client_phone": "01055551234",
            "booking_date": future(),
        },
        headers=auth(token),
    )
    assert res.status_code == 200, res.text
    booking = res.json()["booking"]
    assert booking["package_name"] == pkg["name"]
    assert booking["price_egp"] == pkg["price_egp"]


def test_booking_rejects_past_date_and_foreign_package():
    pkg = youssef_package()
    token = login("client@kadr.demo", "123456")
    base = {
        "photographer_id": "youssef-mansoury",
        "package_id": pkg["id"],
        "package_name": pkg["name"],
        "price_egp": pkg["price_egp"],
        "client_name": "أحمد العميل",
        "client_phone": "01055551234",
        "booking_date": future(),
    }
    res = client.post("/api/bookings", json={**base, "booking_date": "2020-01-01"}, headers=auth(token))
    assert res.status_code == 400
    res = client.post("/api/bookings", json={**base, "booking_date": "not-a-date"}, headers=auth(token))
    assert res.status_code == 400
    # A package that belongs to another photographer cannot be booked here.
    other = client.get("/api/photographers/salma-abdelrahman").json()["photographer"]["packages"][0]
    res = client.post("/api/bookings", json={**base, "package_id": other["id"]}, headers=auth(token))
    assert res.status_code == 400
    res = client.post("/api/bookings", json={**base, "package_id": None}, headers=auth(token))
    assert res.status_code == 400


def test_busy_date_conflict_and_review_flow():
    detail = client.get("/api/photographers/youssef-mansoury").json()["photographer"]
    pkg = detail["packages"][1]
    busy = detail["availability"][0]["date"]
    token = login("client@kadr.demo", "123456")
    res = client.post(
        "/api/bookings",
        json={
            "photographer_id": "youssef-mansoury",
            "package_id": pkg["id"],
            "package_name": pkg["name"],
            "price_egp": pkg["price_egp"],
            "client_name": "أحمد العميل",
            "client_phone": "01055551234",
            "booking_date": busy,
        },
        headers=auth(token),
    )
    assert res.status_code == 409

    before = detail["review_count"]
    res = client.post(
        "/api/photographers/youssef-mansoury/reviews",
        json={"author": "أحمد العميل", "rating": 5, "comment": "تجربة ممتازة"},
        headers=auth(token),
    )
    assert res.status_code == 200
    assert res.json()["photographer"]["review_count"] == before + 1
