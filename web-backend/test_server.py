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
# Demo accounts are opt-in; the API tests below run against seeded demo data.
os.environ["KADR_SEED_DEMO"] = "1"
for _var in ("KADR_ADMIN_EMAIL", "KADR_ADMIN_PASSWORD", "KADR_DISABLE_DEMO_ACCOUNTS"):
    os.environ.pop(_var, None)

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


# --- Demo-account / env-admin security scenarios (fresh DB per test) ---

import pytest  # noqa: E402

_ENV_VARS = (
    "KADR_SEED_DEMO",
    "KADR_SEED_SHOWCASE",
    "KADR_SHOWCASE_PHONE",
    "KADR_ADMIN_EMAIL",
    "KADR_ADMIN_PASSWORD",
    "KADR_ADMIN_NAME",
    "KADR_DISABLE_DEMO_ACCOUNTS",
)


@pytest.fixture()
def fresh_db(tmp_path, monkeypatch):
    """Point the app at an empty DB with a clean environment; restore after."""
    monkeypatch.setattr(server, "DB_PATH", tmp_path / "kadr.db")
    for var in _ENV_VARS:
        monkeypatch.delenv(var, raising=False)
    return monkeypatch


def try_login(email, password):
    return client.post("/api/auth/login", json={"email": email, "password": password})


def test_no_demo_accounts_by_default(fresh_db):
    server.init_db()
    assert client.get("/api/photographers").json()["photographers"] == []
    assert client.get("/api/settings").json()["demo_mode"] is False
    assert try_login("admin@kadr.demo", "admin123").status_code == 401
    assert try_login("client@kadr.demo", "123456").status_code == 401


def test_demo_seed_is_opt_in(fresh_db):
    fresh_db.setenv("KADR_SEED_DEMO", "1")
    server.init_db()
    assert client.get("/api/settings").json()["demo_mode"] is True
    assert len(client.get("/api/photographers").json()["photographers"]) >= 6
    assert try_login("admin@kadr.demo", "admin123").status_code == 200
    assert try_login("client@kadr.demo", "123456").status_code == 200


def test_env_admin_created_and_password_rotates(fresh_db):
    fresh_db.setenv("KADR_ADMIN_EMAIL", "owner@example.com")
    fresh_db.setenv("KADR_ADMIN_PASSWORD", "first-strong-password")
    server.init_db()
    res = try_login("owner@example.com", "first-strong-password")
    assert res.status_code == 200
    assert res.json()["user"]["role"] == "admin"
    old_token = res.json()["token"]

    # Rotating the env password updates the account and revokes sessions.
    fresh_db.setenv("KADR_ADMIN_PASSWORD", "second-strong-password")
    server.init_db()
    assert try_login("owner@example.com", "first-strong-password").status_code == 401
    assert try_login("owner@example.com", "second-strong-password").status_code == 200
    assert client.get("/api/auth/me", headers=auth(old_token)).status_code == 401


def test_env_admin_partial_or_weak_config_fails_loudly(fresh_db):
    fresh_db.setenv("KADR_ADMIN_EMAIL", "owner@example.com")
    with pytest.raises(RuntimeError):
        server.init_db()
    fresh_db.setenv("KADR_ADMIN_PASSWORD", "short")
    with pytest.raises(RuntimeError):
        server.init_db()


def test_disable_demo_accounts_after_env_admin(fresh_db):
    # Existing production DB: demo data was seeded by an older version.
    fresh_db.setenv("KADR_SEED_DEMO", "1")
    server.init_db()
    assert try_login("admin@kadr.demo", "admin123").status_code == 200

    # Owner adds a real admin and flips the kill switch, then re-deploys.
    fresh_db.delenv("KADR_SEED_DEMO")
    fresh_db.setenv("KADR_ADMIN_EMAIL", "owner@example.com")
    fresh_db.setenv("KADR_ADMIN_PASSWORD", "a-very-strong-password")
    fresh_db.setenv("KADR_DISABLE_DEMO_ACCOUNTS", "1")
    server.init_db()

    assert try_login("admin@kadr.demo", "admin123").status_code == 401
    assert try_login("youssef@kadr.demo", "123456").status_code == 401
    assert try_login("client@kadr.demo", "123456").status_code == 401
    assert try_login("owner@example.com", "a-very-strong-password").status_code == 200
    # Content survives; only demo logins are disabled.
    assert len(client.get("/api/photographers").json()["photographers"]) >= 6
    assert client.get("/api/settings").json()["demo_mode"] is False


def test_disable_keeps_sole_demo_admin_to_avoid_lockout(fresh_db):
    fresh_db.setenv("KADR_SEED_DEMO", "1")
    server.init_db()
    fresh_db.delenv("KADR_SEED_DEMO")
    fresh_db.setenv("KADR_DISABLE_DEMO_ACCOUNTS", "1")
    server.init_db()
    # Non-admin demo logins die, but the only admin is kept until a real
    # env admin exists, so the owner is never locked out.
    assert try_login("client@kadr.demo", "123456").status_code == 401
    assert try_login("admin@kadr.demo", "admin123").status_code == 200


# --- Showcase profiles (KADR_SEED_SHOWCASE): content without logins ---

def test_showcase_seed_creates_profiles_without_logins(fresh_db):
    fresh_db.setenv("KADR_SEED_SHOWCASE", "1")
    server.init_db()
    photographers = client.get("/api/photographers").json()["photographers"]
    assert len(photographers) == 6
    for p in photographers:
        assert p["is_showcase"] is True
        assert p["verified"] is False
        assert p["user_id"] is None
        assert p["phone_raw"] == ""
        assert "عرض مبدئي" in p["bio"]
        assert p["review_count"] == 0
        assert p["rating"] == 0
    # No demo login accounts were created alongside the showcase.
    assert client.get("/api/settings").json()["demo_mode"] is False
    assert try_login("admin@kadr.demo", "admin123").status_code == 401
    assert try_login("youssef@kadr.demo", "123456").status_code == 401
    assert try_login("client@kadr.demo", "123456").status_code == 401
    # Packages and portfolio are seeded; booking/review are refused.
    detail = client.get("/api/photographers/youssef-mansoury").json()["photographer"]
    assert len(detail["packages"]) == 3
    assert len(detail["portfolio"]) == 4
    res = client.post(
        "/api/bookings",
        json={
            "photographer_id": "youssef-mansoury",
            "package_id": detail["packages"][0]["id"],
            "package_name": detail["packages"][0]["name"],
            "price_egp": detail["packages"][0]["price_egp"],
            "client_name": "زائر",
            "client_phone": "01055551234",
            "booking_date": future(),
        },
    )
    assert res.status_code == 400
    res = client.post(
        "/api/photographers/youssef-mansoury/reviews",
        json={"author": "زائر", "rating": 5, "comment": "رائع"},
    )
    assert res.status_code == 400


def test_showcase_seed_is_idempotent_and_preserves_edits(fresh_db):
    fresh_db.setenv("KADR_SEED_SHOWCASE", "1")
    server.init_db()
    # Simulate an admin edit, then re-run startup seeding.
    with server.get_db() as conn:
        conn.execute(
            "UPDATE photographers SET name = 'اسم معدل' WHERE id = 'youssef-mansoury'"
        )
    server.init_db()
    photographers = client.get("/api/photographers").json()["photographers"]
    assert len(photographers) == 6
    edited = client.get("/api/photographers/youssef-mansoury").json()["photographer"]
    assert edited["name"] == "اسم معدل"
    assert len(edited["packages"]) == 3
    assert len(edited["portfolio"]) == 4


def test_showcase_not_seeded_by_default(fresh_db):
    server.init_db()
    assert client.get("/api/photographers").json()["photographers"] == []


# Obviously-fake sequential number, used only to exercise the env plumbing.
FAKE_SHOWCASE_PHONE = "01012345678"


def test_showcase_phone_env_updates_existing_profiles(fresh_db):
    # Showcase was seeded earlier with no number (production state today).
    fresh_db.setenv("KADR_SEED_SHOWCASE", "1")
    server.init_db()
    assert all(
        p["phone_raw"] == ""
        for p in client.get("/api/photographers").json()["photographers"]
    )
    # Simulate an admin edit that must survive the phone sync.
    with server.get_db() as conn:
        conn.execute(
            "UPDATE photographers SET name = 'اسم معدل' WHERE id = 'youssef-mansoury'"
        )

    # Owner sets the contact number in the server env and redeploys.
    fresh_db.setenv("KADR_SHOWCASE_PHONE", FAKE_SHOWCASE_PHONE)
    server.init_db()
    photographers = client.get("/api/photographers").json()["photographers"]
    assert len(photographers) == 6  # updated in place, never duplicated
    for p in photographers:
        assert p["is_showcase"] is True
        assert p["phone_raw"] == "201012345678"
        assert p["phone_display"] == "010 1234 5678"
        assert "التواصل على الرقم الموضح" in p["bio"]
    edited = client.get("/api/photographers/youssef-mansoury").json()["photographer"]
    assert edited["name"] == "اسم معدل"
    assert len(edited["packages"]) == 3
    assert len(edited["portfolio"]) == 4
    # Booking stays refused even with a contact number configured.
    res = client.post(
        "/api/bookings",
        json={
            "photographer_id": "youssef-mansoury",
            "package_id": edited["packages"][0]["id"],
            "package_name": edited["packages"][0]["name"],
            "price_egp": edited["packages"][0]["price_egp"],
            "client_name": "زائر",
            "client_phone": "01055551234",
            "booking_date": future(),
        },
    )
    assert res.status_code == 400


def test_showcase_phone_unset_keeps_profiles_numberless(fresh_db):
    fresh_db.setenv("KADR_SEED_SHOWCASE", "1")
    fresh_db.setenv("KADR_SHOWCASE_PHONE", "+20 101 234 5678")
    server.init_db()
    assert all(
        p["phone_raw"] == "201012345678"
        for p in client.get("/api/photographers").json()["photographers"]
    )

    # Removing the env var and redeploying takes the number back off.
    fresh_db.delenv("KADR_SHOWCASE_PHONE")
    server.init_db()
    photographers = client.get("/api/photographers").json()["photographers"]
    assert len(photographers) == 6
    for p in photographers:
        assert p["phone_raw"] == ""
        assert p["phone_display"] == "التواصل عبر المنصة قريباً"
        assert "الحجز والتواصل غير متاحين بعد" in p["bio"]


def test_showcase_phone_invalid_value_fails_loudly(fresh_db):
    fresh_db.setenv("KADR_SEED_SHOWCASE", "1")
    fresh_db.setenv("KADR_SHOWCASE_PHONE", "12345")
    with pytest.raises(RuntimeError):
        server.init_db()


def test_apk_download_redirects_to_latest_release(monkeypatch):
    monkeypatch.delenv("KADR_APK_PATH", raising=False)
    res = client.get("/download/kadr-app-release.apk", follow_redirects=False)
    assert res.status_code in (302, 307)
    assert res.headers["location"] == (
        "https://github.com/Montaser84/kadr-photographers-platform"
        "/releases/download/v1.0.1/kadr-app-release.apk"
    )


def test_photographer_register_login_and_admin_verification_flow():
    # A new photographer registers and is logged in immediately.
    res = client.post(
        "/api/auth/register",
        json={
            "name": "مصور الاختبار",
            "email": "flow-photographer@example.com",
            "password": "secret123",
            "role": "photographer",
            "phone": "01012345678",
            "specialty": "weddings",
            "city": "القاهرة",
        },
    )
    assert res.status_code == 200, res.text
    photographer_id = res.json()["user"]["photographer_id"]
    assert photographer_id

    # Logging in again with the same credentials works.
    token = login("flow-photographer@example.com", "secret123")
    me = client.get("/api/auth/me", headers=auth(token))
    assert me.status_code == 200
    assert me.json()["user"]["role"] == "photographer"

    # The public profile starts unverified.
    profile = client.get(f"/api/photographers/{photographer_id}").json()["photographer"]
    assert profile["verified"] is False
    assert profile["is_showcase"] is False

    # Anonymous visitors and the photographer themself cannot verify.
    res = client.put(f"/api/admin/photographers/{photographer_id}/verify")
    assert res.status_code == 401
    res = client.put(
        f"/api/admin/photographers/{photographer_id}/verify", headers=auth(token)
    )
    assert res.status_code == 403
    profile = client.get(f"/api/photographers/{photographer_id}").json()["photographer"]
    assert profile["verified"] is False

    # The admin grants the verified badge; it shows in the public API.
    admin = login("admin@kadr.demo", "admin123")
    res = client.put(
        f"/api/admin/photographers/{photographer_id}/verify", headers=auth(admin)
    )
    assert res.status_code == 200, res.text
    assert res.json()["verified"] is True
    profile = client.get(f"/api/photographers/{photographer_id}").json()["photographer"]
    assert profile["verified"] is True
    listed = client.get("/api/photographers").json()["photographers"]
    assert next(p for p in listed if p["id"] == photographer_id)["verified"] is True

    # The admin can also revoke it.
    res = client.put(
        f"/api/admin/photographers/{photographer_id}/verify", headers=auth(admin)
    )
    assert res.json()["verified"] is False


def test_privacy_policy_page_is_public():
    for path in ("/privacy", "/privacy-policy"):
        res = client.get(path)
        assert res.status_code == 200, path
        assert "text/html" in res.headers["content-type"]
        assert "سياسة الخصوصية" in res.text
        # Honest core disclosures: data collected and how to delete it.
        assert "الحجوزات" in res.text
        assert "حذف حسابك" in res.text
