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


def test_settings_exposes_latest_published_app_version():
    import server as srv
    data = client.get("/api/settings").json()
    assert data["app_version"] == srv.APP_VERSION


def test_support_whatsapp_setting_admin_only_and_hidden_when_empty():
    # Empty by default: clients hide the WhatsApp button.
    assert client.get("/api/settings").json().get("support_whatsapp", "") == ""
    res = client.put("/api/settings", json={"support_whatsapp": "201000000000"})
    assert res.status_code == 401
    admin = login("admin@kadr.demo", "admin123")
    res = client.put("/api/settings", json={"support_whatsapp": "+20 100-000-0000"}, headers=auth(admin))
    assert res.status_code == 200, res.text
    assert client.get("/api/settings").json()["support_whatsapp"] == "201000000000"
    res = client.put("/api/settings", json={"support_whatsapp": "123"}, headers=auth(admin))
    assert res.status_code == 400
    client.put("/api/settings", json={"support_whatsapp": ""}, headers=auth(admin))
    assert client.get("/api/settings").json()["support_whatsapp"] == ""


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
    # Photographers cannot rate other photographers either: clients only.
    res = client.post("/api/photographers/salma-abdelrahman/reviews",
                      json={"author": "يوسف", "rating": 5, "comment": "زميل"},
                      headers=auth(own))
    assert res.status_code == 403, res.text
    # Staff/admin cannot rate either.
    admin = login("admin@kadr.demo", "admin123")
    res = client.post("/api/photographers/youssef-mansoury/reviews",
                      json={"author": "أدمن", "rating": 5, "comment": "إدارة"},
                      headers=auth(admin))
    assert res.status_code == 403, res.text
    res = client.post("/api/bookings", json={**base, "booking_date": "not-a-date"}, headers=auth(token))
    assert res.status_code == 400
    # A package that belongs to another photographer cannot be booked here.
    other = client.get("/api/photographers/salma-abdelrahman").json()["photographer"]["packages"][0]
    res = client.post("/api/bookings", json={**base, "package_id": other["id"]}, headers=auth(token))
    assert res.status_code == 400
    # No package = custom booking request, open to everyone; the price
    # is agreed with the photographer, never taken from the client.
    res = client.post(
        "/api/bookings",
        json={**base, "package_id": None, "package_name": "وهمية", "price_egp": 99999},
        headers=auth(token),
    )
    assert res.status_code == 200, res.text
    assert res.json()["booking"]["package_name"] == "طلب حجز مخصص"
    assert res.json()["booking"]["price_egp"] == 0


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


def test_admin_session_survives_server_restart_and_refresh(fresh_db):
    """Reported bug: refreshing logged the owner out. init_db() runs on
    every server start / deploy Reload, and it used to revoke the env
    admin's sessions unconditionally, so the next refresh hit a 401.
    Re-running startup with the SAME env password must keep the
    session; only a changed password revokes it (covered above)."""
    fresh_db.setenv("KADR_ADMIN_EMAIL", "owner@example.com")
    fresh_db.setenv("KADR_ADMIN_PASSWORD", "first-strong-password")
    server.init_db()
    token = try_login("owner@example.com", "first-strong-password").json()["token"]
    assert client.get("/api/auth/me", headers=auth(token)).status_code == 200
    # Simulate repeated deploys / Reloads / worker restarts.
    for _ in range(3):
        server.init_db()
        me = client.get("/api/auth/me", headers=auth(token))
        assert me.status_code == 200
        assert me.json()["user"]["email"] == "owner@example.com"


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
    expected = (
        "https://github.com/Montaser84/kadr-photographers-platform"
        f"/releases/download/v{server.APP_VERSION}/{server.APP_APK_FILENAME}"
    )
    # Old alias (already-installed apps), the versioned filename, and the
    # kadr-app-<version>.apk form installed apps build all redirect to the
    # current published release asset.
    for path in ("/download/kadr-app-release.apk",
                 f"/download/{server.APP_APK_FILENAME}",
                 f"/download/kadr-app-{server.APP_VERSION}.apk"):
        res = client.get(path, follow_redirects=False)
        assert res.status_code in (302, 307)
        assert res.headers["location"] == expected
    # Naming rule: up to 1.0.47 the asset is kadr-app-release.apk,
    # 1.0.48-1.0.50 are kadr-app-<version>.apk, and from 1.0.51 the
    # published asset is kadr-<version>.apk.
    assert server.apk_filename("1.0.47") == "kadr-app-release.apk"
    assert server.apk_filename("1.0.48") == "kadr-app-1.0.48.apk"
    assert server.apk_filename("1.0.50") == "kadr-app-1.0.50.apk"
    assert server.apk_filename("1.0.51") == "kadr-1.0.51.apk"
    assert server.apk_filename("1.0.52") == "kadr-1.0.52.apk"
    assert server.APP_VERSION == "1.0.52"
    assert server.APP_APK_FILENAME == "kadr-1.0.52.apk"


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
            "national_id": "29001011234001",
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


def test_terms_and_copyright_notice_are_public():
    for path in ("/terms", "/terms-of-use"):
        page = client.get(path)
        assert page.status_code == 200
        assert "شروط الاستخدام وحقوق الملكية" in page.text
        assert "© 2026 كادر — كل الحقوق محفوظة" in page.text
        assert "منتصر" in page.text
    index = client.get("/").text
    assert "© 2026 كادر — كل الحقوق محفوظة" in index
    assert 'href="./terms"' in index


def test_privacy_policy_page_is_public():
    for path in ("/privacy", "/privacy-policy"):
        res = client.get(path)
        assert res.status_code == 200, path
        assert "text/html" in res.headers["content-type"]
        assert "سياسة الخصوصية" in res.text
        # Honest core disclosures: data collected and how to delete it.
        assert "الحجوزات" in res.text
        assert "حذف حسابك" in res.text


# --- Arab world & Middle East expansion ---

def test_countries_list_covers_arab_league_and_middle_east():
    countries = client.get("/api/countries").json()["countries"]
    codes = {c["code"] for c in countries}
    assert len(countries) == 25
    # 22 Arab League states + Türkiye, Iran, Cyprus.
    assert codes == {
        "EG", "SA", "AE", "QA", "KW", "BH", "OM", "YE", "IQ", "SY", "LB",
        "JO", "PS", "LY", "TN", "DZ", "MA", "MR", "SD", "SO", "DJ", "KM",
        "TR", "IR", "CY",
    }
    for c in countries:
        assert c["name"] and c["dial_code"] and c["currency"] and c["cities"]
    settings = client.get("/api/settings").json()
    assert len(settings["countries"]) == 25
    assert "KWD" in settings["currencies"] and "MAD" in settings["currencies"]


def test_existing_photographers_default_to_egypt():
    photographers = client.get("/api/photographers").json()["photographers"]
    seeded = [p for p in photographers if p["id"] == "youssef-mansoury"]
    assert seeded and seeded[0]["country"] == "EG"
    assert seeded[0]["country_name"] == "مصر"
    assert seeded[0]["currency"] == "EGP"


def test_country_column_migration_on_legacy_database(fresh_db, tmp_path):
    # Simulate a pre-expansion live DB: photographers without country.
    import sqlite3

    legacy = tmp_path / "legacy.db"
    conn = sqlite3.connect(legacy)
    conn.execute(
        """CREATE TABLE photographers (
            id TEXT PRIMARY KEY, user_id INTEGER, name TEXT, specialty TEXT,
            specialty_label TEXT, city TEXT, area TEXT, phone_display TEXT,
            phone_raw TEXT, years_exp INTEGER, shoots_completed INTEGER,
            response_time TEXT, verified INTEGER, is_showcase INTEGER,
            bio TEXT, gear TEXT, cover_url TEXT, created_at TEXT)"""
    )
    conn.execute(
        "INSERT INTO photographers VALUES ('old-1', NULL, 'مصور قديم', 'weddings',"
        " 'أفراح ومناسبات', 'القاهرة', '', '010 0000 0000', '201000000000',"
        " 3, 0, 'خلال ساعة', 0, 1, '', '', './assets/wedding_hero.webp', '2026-01-01')"
    )
    conn.commit()
    conn.close()
    fresh_db.setattr(server, "DB_PATH", legacy)
    server.init_db()  # must add country safely, defaulting existing rows to EG
    profile = client.get("/api/photographers/old-1").json()["photographer"]
    assert profile["country"] == "EG"
    assert profile["country_name"] == "مصر"


def test_register_photographer_from_another_country_and_filter():
    res = client.post(
        "/api/auth/register",
        json={
            "name": "مصور الرياض",
            "email": "riyadh-photographer@example.com",
            "password": "secret123",
            "role": "photographer",
            "phone": "0551234567",  # Saudi local form
            "national_id": "1234567890",
            "specialty": "weddings",
            "country": "SA",
            "city": "الرياض",
        },
    )
    assert res.status_code == 200, res.text
    pid = res.json()["user"]["photographer_id"]
    profile = client.get(f"/api/photographers/{pid}").json()["photographer"]
    assert profile["country"] == "SA"
    assert profile["country_name"] == "السعودية"
    assert profile["city"] == "الرياض"
    assert profile["currency"] == "SAR"
    assert profile["phone_raw"] == "966551234567"  # wa.me/tel ready
    assert profile["phone_display"].startswith("+966")

    saudi = client.get("/api/photographers", params={"country": "SA"}).json()["photographers"]
    assert pid in {p["id"] for p in saudi}
    assert all(p["country"] == "SA" for p in saudi)
    egyptian = client.get("/api/photographers", params={"country": "EG"}).json()["photographers"]
    assert pid not in {p["id"] for p in egyptian}
    by_name = client.get("/api/photographers", params={"country": "السعودية"}).json()["photographers"]
    assert pid in {p["id"] for p in by_name}
    everyone = client.get("/api/photographers", params={"country": "all"}).json()["photographers"]
    assert pid in {p["id"] for p in everyone}


def test_international_phone_forms():
    # Egyptian legacy forms keep working exactly as before.
    assert server.normalize_phone("01012345678") == ("010 1234 5678", "201012345678")
    assert server.normalize_phone("+20 101 234 5678") == ("010 1234 5678", "201012345678")
    # International and local forms for other regional countries.
    assert server.normalize_phone("+966 55 123 4567", "SA")[1] == "966551234567"
    assert server.normalize_phone("00971501234567", "AE")[1] == "971501234567"
    assert server.normalize_phone("0501234567", "AE")[1] == "971501234567"
    assert server.normalize_phone("+212612345678", "MA")[1] == "212612345678"
    assert server.normalize_phone("0612345678", "MA")[1] == "212612345678"
    with pytest.raises(Exception):
        server.normalize_phone("123", "SA")


def test_booking_accepts_international_client_phone():
    # Book the Saudi photographer registered above with a UAE client number.
    saudi = client.get("/api/photographers", params={"country": "SA"}).json()["photographers"]
    target = next(p for p in saudi if p["name"] == "مصور الرياض")
    detail = client.get(f"/api/photographers/{target['id']}").json()["photographer"]
    pkg = detail["packages"][0]
    res = client.post(
        "/api/bookings",
        json={
            "photographer_id": target["id"],
            "package_id": pkg["id"],
            "package_name": pkg["name"],
            "price_egp": pkg["price_egp"],
            "client_name": "عميل من دبي",
            "client_phone": "+971501234567",
            "booking_date": future(),
        },
    )
    assert res.status_code == 200, res.text
    assert res.json()["booking"]["client_phone"].startswith("+971")


def test_english_language_switcher_and_download_compatibility():
    index = client.get("/").text
    # Language switcher in the header, Arabic default preserved.
    assert 'id="lang-toggle-btn"' in index
    assert ">English</button>" in index
    assert '<html lang="ar" dir="rtl">' in index
    # Download compatibility note sits next to the download button (Arabic).
    assert 'id="download-compat-note"' in index
    assert "Android 7.0" in index
    # App version label next to the download button, from the same
    # APP_VERSION source as the download redirect.
    assert 'id="app-version-label"' in index
    assert "نسخة التطبيق 1.0.23" in index
    # Floating download pill: reachable without scrolling to the footer,
    # shows the same published version, dismissible, hidden in the PWA.
    assert 'id="floating-download-btn"' in index
    assert "نزّل التطبيق" in index
    assert 'class="floating-download-version">1.0.23<' in index
    assert "kadr_hide_download" in index
    # Three-line menu top-left: home/about, currency moved there,
    # download, settings, logout last; currency no longer in header.
    assert 'id="hamburger-btn"' in index
    assert 'id="side-drawer"' in index
    assert "الصفحة الرئيسية" in index and "نوع العملة" in index
    assert 'id="drawer-logout-btn"' in index
    assert index.index('id="header-currency-btn"') > index.index('id="side-drawer"')
    assert index.index('id="drawer-logout-btn"') > index.index('id="open-settings-btn"')
    # Menu + footer layout (reported messy on mobile): every item on its
    # own line with unified alignment, version next to the download text,
    # footer stacked top to bottom. Menu title sits in a golden banner
    # with a banner strip under it, every choice has a gold dot beside
    # it, and the currency abbreviation sits opposite «نوع العملة».
    css = client.get("/style.css").text
    assert "justify-content: space-between" not in css.split(".drawer-item {")[1].split("}")[0]
    assert 'class="drawer-head drawer-banner"' in index
    assert 'class="drawer-title-banner"' in index
    assert ".drawer-banner {" in css and ".drawer-title-banner {" in css
    assert ".drawer-item::before {" in css and "border-radius: 50%" in css
    assert ".drawer-currency { cursor: default; flex-direction: row;" in css
    assert "margin-inline-start: auto" in css.split(".drawer-currency .currency-select {")[1].split("}")[0]
    assert 'class="drawer-download-version"' in index
    assert ".footer-inner { display: flex; flex-direction: column; align-items: center;" in css
    assert 'class="download-box"' not in index
    footer = index.split('<footer class="site-footer">')[1].split("</footer>")[0]
    assert footer.index("سياسة الخصوصية") < footer.index("شروط الاستخدام وحقوق الملكية")
    assert footer.index("شروط الاستخدام وحقوق الملكية") < footer.index("تحميل تطبيق Android")
    assert footer.index("تحميل تطبيق Android") < footer.index('id="app-version-label"')
    assert footer.index('id="app-version-label"') < footer.index('id="download-compat-note"')
    # Versioned assets so returning visitors get the styled menu at once,
    # not a stale cached stylesheet/script from before the drawer existed.
    assert 'href="./style.css?v=50"' in index
    assert 'src="./app.js?v=68"' in index
    assert "<!--APP_VERSION-->" not in index
    assert "Safari" in index
    # Footer is plain user-facing copy: no technical terms for visitors.
    assert "— منصة مجانية<br>" in index
    for term in ("FastAPI", "SQLite", "PWA", "Flutter", "قاعدة بيانات"):
        assert term not in index

    app_js = client.get("/app.js").text
    # Drawer: abbreviation opposite «نوع العملة» only; the opened list
    # shows full currency names (جنيه مصري، ريال سعودي…).
    assert 'id="header-currency-list"' in index
    assert "currencyBtn.textContent = currentLang()" in app_js
    assert "data-currency=" in app_js and "tr(c.label || c.code)" in app_js
    # Preference is persisted and flips document language/direction.
    assert "kadr_lang_v1" in app_js
    assert 'document.documentElement.dir = lang === "en" ? "ltr" : "rtl"' in app_js
    # English UI + compatibility copy in both languages.
    assert "Works on Android 7.0 or newer" in app_js
    assert "add this site to your Home Screen from Safari" in app_js
    assert "Download the Android app (APK)" in app_js
    assert "App version ${m[1]}" in app_js
    assert '"— منصة مجانية": "— a free platform"' in app_js
    for term in ("FastAPI", "SQLite", "قاعدة بيانات"):
        assert term not in app_js

    privacy = client.get("/privacy").text
    assert "English summary" in privacy
    assert "We never sell your data" in privacy


def test_brand_logo_and_localized_app_name():
    from pathlib import Path

    root = Path(__file__).resolve().parent.parent
    index = client.get("/").text
    # New original Kadr logo in header + SVG favicon.
    assert 'src="./assets/kadr-logo.svg"' in index
    assert 'href="./assets/kadr-logo.svg"' in index
    svg = (root / "web-backend/assets/kadr-logo.svg").read_text()
    assert "Viewfinder corners" in svg
    # Golden frame + big central lens on dark charcoal; no letter/stripes.
    assert "kadr-gold" in svg
    assert "kadr-lens-glass" in svg
    assert "#B87C32" in svg
    assert 'cx="256" cy="256"' in svg
    assert "kadr-blue" not in svg
    # Soft mark: rounded stroke caps, no sharp polygon points.
    assert 'stroke-linecap="round"' in svg
    assert "<polygon" not in svg
    # Android: app name follows device language, default Kadr.
    res = root / "mobile-flutter/android/app/src/main/res"
    assert ">Kadr<" in (res / "values/strings.xml").read_text()
    assert ">كادر<" in (res / "values-ar/strings.xml").read_text()
    assert ">Kadr<" in (res / "values-en/strings.xml").read_text()
    manifest = (root / "mobile-flutter/android/app/src/main/AndroidManifest.xml").read_text()
    assert 'android:label="@string/app_name"' in manifest
    # iOS: localized display name, default Kadr.
    runner = root / "mobile-flutter/ios/Runner"
    assert '"كادر"' in (runner / "ar.lproj/InfoPlist.strings").read_text()
    assert '"Kadr"' in (runner / "en.lproj/InfoPlist.strings").read_text()
    assert "<string>Kadr</string>" in (runner / "Info.plist").read_text()


def test_booking_open_for_new_users_and_guests():
    # A brand-new photographer (unverified) can receive bookings at once.
    res = client.post(
        "/api/auth/register",
        json={
            "name": "مصور جديد",
            "email": "new-photographer@example.com",
            "password": "secret123",
            "role": "photographer",
            "phone": "01012345678",
            "national_id": "29001011234002",
            "specialty": "portrait",
            "city": "القاهرة",
        },
    )
    assert res.status_code == 200, res.text
    pid = res.json()["user"]["photographer_id"]
    profile = client.get(f"/api/photographers/{pid}").json()["photographer"]
    assert profile["verified"] is False
    assert profile["booking_open"] is True
    pkg = profile["packages"][0]

    # A brand-new client books immediately after registering.
    res = client.post(
        "/api/auth/register",
        json={
            "name": "عميل جديد",
            "email": "new-client@example.com",
            "password": "secret123",
            "role": "client",
            "phone": "01055551234",
        },
    )
    assert res.status_code == 200, res.text
    client_token = res.json()["token"]
    res = client.post(
        "/api/bookings",
        json={
            "photographer_id": pid,
            "package_id": pkg["id"],
            "package_name": pkg["name"],
            "price_egp": pkg["price_egp"],
            "client_name": "عميل جديد",
            "client_phone": "01055551234",
            "booking_date": future(40),
        },
        headers=auth(client_token),
    )
    assert res.status_code == 200, res.text
    assert res.json()["booking"]["status"] == "pending"

    # A guest with no account at all can book with name + phone only.
    res = client.post(
        "/api/bookings",
        json={
            "photographer_id": pid,
            "package_id": pkg["id"],
            "package_name": pkg["name"],
            "price_egp": pkg["price_egp"],
            "client_name": "زائر",
            "client_phone": "01055559876",
            "booking_date": future(41),
        },
    )
    assert res.status_code == 200, res.text
    assert res.json()["booking"]["client_user_id"] is None

    # The new photographer sees both bookings in their dashboard list.
    photographer_token = login("new-photographer@example.com", "secret123")
    bookings = client.get("/api/bookings", headers=auth(photographer_token)).json()["bookings"]
    assert len([b for b in bookings if b["photographer_id"] == pid]) >= 2

    # Showcase profiles stay closed even though booking is open.
    listed = client.get("/api/photographers").json()["photographers"]
    assert all(p["booking_open"] is True for p in listed if not p["is_showcase"])


def test_client_registration_choice_login_booking_and_not_listed():
    # Registration explicitly chooses client vs photographer. A client
    # account books and tracks bookings without appearing as a photographer.
    res = client.post(
        "/api/auth/register",
        json={
            "name": "عميلة التسجيل",
            "email": "choice-client@example.com",
            "password": "secret123",
            "role": "client",
            "phone": "01077778888",
        },
    )
    assert res.status_code == 200, res.text
    user = res.json()["user"]
    assert user["role"] == "client"
    assert user["photographer_id"] is None
    listed = client.get("/api/photographers").json()["photographers"]
    assert all(p["name"] != "عميلة التسجيل" for p in listed)

    token = login("choice-client@example.com", "secret123")
    me = client.get("/api/auth/me", headers=auth(token)).json()["user"]
    assert me["role"] == "client" and me["photographer_id"] is None

    pkg = youssef_package()
    res = client.post(
        "/api/bookings",
        json={
            "photographer_id": "youssef-mansoury",
            "package_id": pkg["id"],
            "package_name": pkg["name"],
            "price_egp": pkg["price_egp"],
            "client_name": "عميلة التسجيل",
            "client_phone": "01077778888",
            "booking_date": future(55),
        },
        headers=auth(token),
    )
    assert res.status_code == 200, res.text
    booking_id = res.json()["booking"]["id"]
    mine = client.get("/api/bookings", headers=auth(token)).json()["bookings"]
    assert any(b["id"] == booking_id for b in mine)

    # The choice is required and validated; phone is required for both.
    bad_role = client.post(
        "/api/auth/register",
        json={"name": "بدون نوع", "email": "no-role@example.com", "password": "secret123",
              "role": "visitor", "phone": "01077778889"},
    )
    assert bad_role.status_code == 400
    no_phone = client.post(
        "/api/auth/register",
        json={"name": "بدون موبايل", "email": "no-phone@example.com", "password": "secret123",
              "role": "client", "phone": ""},
    )
    assert no_phone.status_code == 400

    # Clear client/photographer choice exists in web (AR/EN) and app UI.
    from pathlib import Path
    root = Path(__file__).resolve().parent.parent
    index = (root / "web-backend/index.html").read_text()
    app_js = (root / "web-backend/app.js").read_text()
    dart = (root / "mobile-flutter/lib/main.dart").read_text()
    for text in ("عميل / زائر", "مصور"):
        assert text in index and text in dart
    assert "Client / visitor" in app_js
    assert "Photographer" in app_js
    assert "'role': _role" in dart


def _register(email, name="مستخدم اختبار"):
    res = client.post("/api/auth/register", json={
        "name": name, "email": email, "password": "secret123",
        "role": "client", "phone": "01055551234",
    })
    assert res.status_code == 200, res.text
    return res.json()


def test_admin_team_roles_permissions_and_owner_protection():
    # The fixed owner email resolves to owner on registration.
    owner = _register("montosasa84@gmail.com", "منتصر المالك")
    assert owner["user"]["admin_role"] == "owner"
    assert "team" in owner["user"]["permissions"]
    owner_h = auth(owner["token"])

    # Invite a not-yet-registered moderator; add an existing editor.
    res = client.post("/api/admin/members", json={"email": "mod@kadr.test", "admin_role": "moderator"}, headers=owner_h)
    assert res.status_code == 200 and res.json()["pending"] is True
    editor = _register("editor@kadr.test", "محرر")
    assert editor["user"]["admin_role"] is None
    res = client.post("/api/admin/members", json={"email": "editor@kadr.test", "admin_role": "editor"}, headers=owner_h)
    assert res.status_code == 200 and res.json()["pending"] is False
    # Invite activates automatically when that email registers.
    client.post("/api/admin/members", json={"email": "admin2@kadr.test", "admin_role": "admin"}, headers=owner_h)
    admin2 = _register("admin2@kadr.test", "أدمن ثان")
    assert admin2["user"]["admin_role"] == "admin"
    mod = _register("mod@kadr.test", "مشرف")
    assert mod["user"]["admin_role"] == "moderator"
    mod_h, editor_h, admin2_h = auth(mod["token"]), auth(editor["token"]), auth(admin2["token"])

    # Moderator: content/bookings/verification yes; settings/team no.
    assert client.get("/api/admin/overview", headers=mod_h).status_code == 200
    assert client.put("/api/settings", json={"currency": "SAR"}, headers=mod_h).status_code == 403
    assert client.get("/api/admin/members", headers=mod_h).status_code == 403
    before = client.get("/api/photographers/youssef-mansoury").json()["photographer"]["verified"]
    res = client.put("/api/admin/photographers/youssef-mansoury/verify", headers=mod_h)
    assert res.status_code == 200 and res.json()["verified"] is (not before)
    client.put("/api/admin/photographers/youssef-mansoury/verify", headers=mod_h)  # restore

    # Editor: view + edit content only.
    assert client.get("/api/admin/overview", headers=editor_h).status_code == 200
    res = client.put("/api/admin/photographers/youssef-mansoury",
                     json={"bio": "سيرة محدثة من المحرر"}, headers=editor_h)
    assert res.status_code == 200, res.text
    assert client.put("/api/admin/photographers/youssef-mansoury/verify", headers=editor_h).status_code == 403
    assert client.delete("/api/admin/photographers/youssef-mansoury", headers=editor_h).status_code == 403
    assert client.delete("/api/admin/reviews/1", headers=editor_h).status_code == 403
    assert client.put("/api/settings", json={"currency": "SAR"}, headers=editor_h).status_code == 403
    assert client.put("/api/admin/bookings/1/status", json={"status": "confirmed"}, headers=editor_h).status_code == 403

    # Admin: settings + team, but can never touch the owner.
    assert client.put("/api/settings", json={"currency": "EGP"}, headers=admin2_h).status_code == 200
    members = client.get("/api/admin/members", headers=admin2_h).json()["members"]
    assert any(m["email"] == "montosasa84@gmail.com" and m["is_owner"] for m in members)
    assert client.delete("/api/admin/members/montosasa84@gmail.com", headers=admin2_h).status_code == 403
    assert client.put("/api/admin/members/montosasa84@gmail.com",
                      json={"email": "montosasa84@gmail.com", "admin_role": "editor"},
                      headers=admin2_h).status_code == 403
    assert client.post("/api/admin/members",
                       json={"email": "x@kadr.test", "admin_role": "owner"},
                       headers=owner_h).status_code == 400

    # Owner changes a role and removes a member; access ends immediately.
    res = client.put("/api/admin/members/mod@kadr.test",
                     json={"email": "mod@kadr.test", "admin_role": "editor"}, headers=owner_h)
    assert res.status_code == 200
    assert client.put("/api/admin/photographers/youssef-mansoury/verify", headers=mod_h).status_code == 403
    assert client.delete("/api/admin/members/editor@kadr.test", headers=owner_h).status_code == 200
    assert client.get("/api/admin/overview", headers=editor_h).status_code == 403
    # Owner still owner after all of it.
    me = client.get("/api/auth/me", headers=owner_h).json()["user"]
    assert me["admin_role"] == "owner"


def test_seo_robots_sitemap_and_crawlable_pages():
    robots = client.get("/robots.txt")
    assert robots.status_code == 200
    assert "Sitemap: https://kadrplatform.pythonanywhere.com/sitemap.xml" in robots.text
    assert "Disallow: /api/" in robots.text

    sitemap = client.get("/sitemap.xml")
    assert sitemap.status_code == 200
    assert "application/xml" in sitemap.headers["content-type"]
    assert "<loc>https://kadrplatform.pythonanywhere.com/</loc>" in sitemap.text
    assert "<loc>https://kadrplatform.pythonanywhere.com/privacy</loc>" in sitemap.text
    # Seeded demo photographers are real rows (not showcase) and get pages.
    assert "/photographer/youssef-mansoury" in sitemap.text

    home = client.get("/")
    assert home.status_code == 200
    assert 'rel="canonical"' in home.text
    assert 'property="og:title"' in home.text
    assert '"@type":"WebSite"' in home.text
    assert '"@type": "ItemList"' in home.text
    assert 'href="/photographer/youssef-mansoury"' in home.text  # noscript links

    home_en = client.get("/?lang=en")
    assert "Kadr | Photographers Platform" in home_en.text
    assert '<html lang="en" dir="ltr">' in home_en.text

    page = client.get("/photographer/youssef-mansoury")
    assert page.status_code == 200
    assert "يوسف المنصوري" in page.text
    assert 'rel="canonical" href="https://kadrplatform.pythonanywhere.com/photographer/youssef-mansoury"' in page.text
    assert '"@type": "ProfessionalService"' in page.text
    assert "/?photographer=youssef-mansoury" in page.text

    assert client.get("/photographer/does-not-exist").status_code == 404


def test_google_search_console_verification_file():
    resp = client.get("/googlea9c2ce7afdb6e9ab.html")
    assert resp.status_code == 200
    assert "text/html" in resp.headers["content-type"]
    assert resp.text.strip() == "google-site-verification: googlea9c2ce7afdb6e9ab.html"


def test_session_survives_tab_navigation_for_every_role():
    """Switching tabs (bookings/admin/dashboard data) must not end a session,
    and the frontend must not show a fresh-login prompt to a logged-in
    non-photographer (which looked like an automatic logout)."""
    for email, password in [
        ("admin@kadr.demo", "admin123"),
        ("youssef@kadr.demo", "123456"),
        ("client@kadr.demo", "123456"),
    ]:
        headers = auth(login(email, password))
        # Simulate moving between tabs/sections repeatedly.
        for _ in range(2):
            assert client.get("/api/auth/me", headers=headers).status_code == 200
            assert client.get("/api/bookings", headers=headers).status_code == 200
            assert client.get("/api/photographers", headers=headers).status_code == 200
        me = client.get("/api/auth/me", headers=headers)
        assert me.status_code == 200
        assert me.json()["user"]["email"] == email

    app_js = client.get("/app.js").text
    # Logged-in non-photographer gets a clear message, not a login prompt.
    assert "انت مسجل دخول بالفعل" in app_js
    assert "جلستك كما هي ولم يتم تسجيل خروجك" in app_js
    # Photographer dashboard stays for non-staff; staff get admin instead.
    assert 'getElementById("mob-dashboard-btn").hidden = isAdmin' in app_js
    assert 'getElementById("mob-admin-btn").hidden = !isAdmin' in app_js
    # Logout lives only at the end of the side menu: no «خروج» in the
    # bottom bar (hidden once signed in) nor beside the header name.
    assert 'getElementById("mob-auth-btn").hidden = !!state.user' in app_js
    assert 'state.user ? "خروج"' not in app_js
    assert "(خروج)`" not in app_js
    index_html = client.get("/").text
    assert 'id="drawer-logout-btn"' in index_html
    assert index_html.index('id="drawer-logout-btn"') > index_html.index('id="open-settings-btn"')
    from pathlib import Path
    main_dart = (Path(__file__).resolve().parent.parent / "mobile-flutter" / "lib" / "main.dart").read_text(encoding="utf-8")
    assert main_dart.count("تسجيل الخروج") == 1
    assert "تسجيل خروج" not in main_dart
    assert "إنشاء بروفايل مصور لحسابك" in app_js
    # Session token cleared only on explicit 401, not on network errors.
    assert "err.status === 401" in app_js
    # Service worker never caches API/session responses.
    sw = client.get("/sw.js").text
    assert 'pathname.startsWith("/api/")' in sw
    # Bumped cache name drops the pre-menu cache on activate, and the
    # precache list carries the same versioned assets as index.html.
    assert 'CACHE_NAME = "kadr-v80"' in sw
    assert '"./style.css?v=50"' in sw
    assert '"./app.js?v=68"' in sw


def test_client_creates_profile_and_staff_cannot():
    # Client: creates a linked profile without a second account/session.
    headers = auth(login("client@kadr.demo", "123456"))
    before = client.get("/api/auth/me", headers=headers).json()["user"]
    assert not before.get("photographer_id")
    created = client.post(
        "/api/me/photographer-profile",
        headers=headers,
        json={"specialty": "portrait", "country": "EG", "city": "القاهرة", "basic_price_egp": 2500},
    )
    assert created.status_code == 200, created.text
    assert created.json()["created"] is True
    assert created.json()["user"]["role"] == "client"
    assert created.json()["user"]["photographer_id"]
    # Same token/session still works and dashboard opens.
    me = client.get("/api/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["user"]["photographer_id"] == created.json()["user"]["photographer_id"]
    dash = client.get("/api/me/photographer", headers=headers)
    assert dash.status_code == 200
    assert len(dash.json()["photographer"]["packages"]) >= 1
    # Idempotent: second call returns the same profile, no duplicate.
    again = client.post("/api/me/photographer-profile", headers=headers, json={})
    assert again.status_code == 200
    assert again.json()["created"] is False
    assert again.json()["photographer"]["id"] == created.json()["photographer"]["id"]

    # Owner/admin: profile creation keeps owner permissions and session.
    admin_headers = auth(login("admin@kadr.demo", "admin123"))
    admin_before = client.get("/api/auth/me", headers=admin_headers).json()["user"]
    made = client.post(
        "/api/me/photographer-profile",
        headers=admin_headers,
        json={"specialty": "weddings", "country": "EG", "city": "الجيزة"},
    )
    # Staff accounts are separate from photographer profiles.
    assert made.status_code == 403, made.text
    assert client.get("/api/admin/overview", headers=admin_headers).status_code == 200
    assert client.get("/api/auth/me", headers=admin_headers).status_code == 200


def test_admin_dashboard_separate_from_photographer_profile():
    """Staff have no photographer profile/dashboard; their linked profile
    is hidden from the public list/count but kept in the database."""
    owner_h = auth(login("montosasa84@gmail.com", "secret123"))
    admin_h = auth(login("admin2@kadr.test", "secret123"))
    # Simulate the owner's existing linked profile.
    with server.get_db() as conn:
        owner_id = conn.execute(
            "SELECT id FROM users WHERE lower(email) = 'montosasa84@gmail.com'"
        ).fetchone()[0]
        conn.execute(
            """
            INSERT OR REPLACE INTO photographers
            (id, user_id, name, specialty, specialty_label, country, city, area,
             phone_display, phone_raw, years_exp, shoots_completed, response_time,
             verified, is_showcase, bio, gear, cover_url, created_at)
            VALUES ('owner-hidden-profile', ?, 'مدير المنصة', 'weddings', 'أفراح ومناسبات',
                    'EG', 'القاهرة', '', '0100 111 2233', '201001112233',
                    5, 40, 'خلال ساعة', 1, 0, '', '', '', '2026-12-30')
            """, (owner_id,))
    public = client.get("/api/photographers").json()["photographers"]
    assert all(p["id"] != "owner-hidden-profile" for p in public)
    assert client.get("/api/photographers/owner-hidden-profile").status_code == 404
    assert "owner-hidden-profile" not in client.get("/sitemap.xml").text
    with server.get_db() as conn:  # data kept, not deleted
        assert conn.execute("SELECT COUNT(*) FROM photographers WHERE id = 'owner-hidden-profile'").fetchone()[0] == 1
    # Staff cannot create or link a profile; linkable is empty for them.
    for h in (owner_h, admin_h):
        assert client.post("/api/me/photographer-profile", headers=h, json={}).status_code == 403
        assert client.post("/api/me/photographer-profile/link", headers=h,
                           json={"photographer_id": "youssef-mansoury"}).status_code == 403
        assert client.get("/api/me/photographer-profile/linkable", headers=h).json()["linkable"] == []
        # Admin dashboard + session survive repeated tab navigation.
        for _ in range(2):
            assert client.get("/api/admin/overview", headers=h).status_code == 200
            assert client.get("/api/bookings", headers=h).status_code == 200
            assert client.get("/api/auth/me", headers=h).status_code == 200
    # Web UI: fixed admin button in both navs, photographer dashboard
    # hidden for staff, visible for everyone else.
    html = client.get("/").text
    assert 'id="mob-admin-btn"' in html and "لوحة الإدارة" in html
    app_js = client.get("/app.js").text
    assert 'document.getElementById("mob-dashboard-btn").hidden = isAdmin' in app_js
    assert 'document.getElementById("mob-admin-btn").hidden = !isAdmin' in app_js
    assert 'state.view === "dashboard" && isStaff()' in app_js


def test_multiple_specialties_and_area_dropdown_data():
    # Register a photographer with several specialties and a listed area.
    res = client.post("/api/auth/register", json={
        "name": "مصور متعدد", "email": "multi@kadr.test", "password": "secret123",
        "role": "photographer", "phone": "01012345678",
        "national_id": "29001011234003", "specialties": ["weddings", "portrait", "events"], "specialty": "weddings",
        "country": "EG", "city": "القاهرة", "area": "مدينة نصر",
    })
    assert res.status_code == 200, res.text
    headers = auth(res.json()["token"])
    me = client.get("/api/me/photographer", headers=headers).json()["photographer"]
    assert me["specialties"] == ["weddings", "portrait", "events"]
    assert me["specialties_labels"] == ["أفراح ومناسبات", "بورتريه وفاشون", "فعاليات وحفلات"]
    assert me["specialty"] == "weddings"  # legacy field = first specialty
    assert me["area"] == "مدينة نصر"
    # Filter/search finds the photographer under every specialty and area.
    for cat in ("weddings", "portrait", "events"):
        ids = [p["id"] for p in client.get(f"/api/photographers?category={cat}").json()["photographers"]]
        assert me["id"] in ids
    ids = [p["id"] for p in client.get("/api/photographers", params={"q": "مدينة نصر"}).json()["photographers"]]
    assert me["id"] in ids
    # Editing replaces the set; empty set is rejected.
    upd = client.put("/api/me/photographer", headers=headers,
                     json={"specialties": ["products", "family"], "area": "التجمع الخامس"})
    assert upd.status_code == 200, upd.text
    assert upd.json()["photographer"]["specialties"] == ["products", "family"]
    assert upd.json()["photographer"]["area"] == "التجمع الخامس"
    assert client.put("/api/me/photographer", headers=headers,
                      json={"specialties": []}).status_code == 400
    # Legacy single-specialty profiles still serialize as a one-item list.
    legacy = client.get("/api/photographers/youssef-mansoury").json()["photographer"]
    assert legacy["specialties"] and legacy["specialty"] == legacy["specialties"][0]
    # Areas data ships with countries for the dependent dropdowns.
    countries = {c["code"]: c for c in client.get("/api/countries").json()["countries"]}
    assert "مدينة نصر" in countries["EG"]["areas_by_city"]["القاهرة"]
    assert "التجمع الخامس" in countries["EG"]["areas_by_city"]["القاهرة"]
    assert countries["SA"]["areas_by_city"]["الرياض"]
    # Web + app pickers exist.
    app_js = client.get("/app.js").text
    assert "specialtyPicker" in app_js and "منطقة أخرى" in app_js and "fillAreaSelect" in app_js
    dart = open(os.path.join(os.path.dirname(__file__), "..", "mobile-flutter", "lib", "main.dart"),
                encoding="utf-8").read()
    assert "FilterChip" in dart and "kAreasByCity" in dart and "منطقة أخرى" in dart


def test_greater_cairo_city_has_no_area():
    countries = {c["code"]: c for c in client.get("/api/countries").json()["countries"]}
    assert "القاهرة الكبرى" in countries["EG"]["cities"]
    assert "القاهرة الكبرى" not in countries["EG"]["areas_by_city"]
    res = client.post("/api/auth/register", json={
        "name": "مصور القاهرة الكبرى", "email": "greater-cairo@kadr.test",
        "password": "secret123", "role": "photographer", "phone": "01012345679", "national_id": "29001011234004",
        "specialty": "weddings", "country": "EG", "city": "القاهرة الكبرى",
        "area": "مدينة نصر",
    })
    assert res.status_code == 200, res.text
    headers = auth(res.json()["token"])
    me = client.get("/api/me/photographer", headers=headers).json()["photographer"]
    assert me["city"] == "القاهرة الكبرى" and me["area"] == ""
    ids = [p["id"] for p in client.get("/api/photographers", params={"city": "القاهرة الكبرى"}).json()["photographers"]]
    assert me["id"] in ids
    app_js = client.get("/app.js").text
    assert 'city === "القاهرة الكبرى"' in app_js
    dart = open(os.path.join(os.path.dirname(__file__), "..", "mobile-flutter", "lib", "main.dart"),
                encoding="utf-8").read()
    assert "القاهرة الكبرى" in dart and "_city != 'القاهرة الكبرى'" in dart


def test_dark_mode_choice_is_persisted():
    # Website: choice saved in localStorage and applied before first paint.
    index = client.get("/").text
    assert 'localStorage.getItem("kadr_dark_v2")==="dark"' in index
    assert index.index("kadr_dark_v2") < index.index("style.css")
    app_js = client.get("/app.js").text
    assert 'localStorage.setItem(LS_THEME_MODE, dark ? "dark" : "light")' in app_js
    # App: durable SharedPreferences (not temp/cache), read before runApp,
    # written on every toggle.
    dart = open(os.path.join(os.path.dirname(__file__), "..", "mobile-flutter", "lib", "main.dart"),
                encoding="utf-8").read()
    assert "shared_preferences" in dart and "kadr_dark_mode" in dart
    assert "initialDarkMode: cfg['dark_mode'] == true" in dart
    assert "LocalConfigStore.save(darkMode: dark)" in dart
    assert "Directory.systemTemp" not in dart.split("One-time migration")[0].split("class LocalConfigStore")[1]
    pubspec = open(os.path.join(os.path.dirname(__file__), "..", "mobile-flutter", "pubspec.yaml"),
                   encoding="utf-8").read()
    assert "shared_preferences:" in pubspec


def test_admin_accounts_list_permissions_and_search():
    # Owner (registered in the team-roles test) sees full contact details.
    owner_h = auth(login("montosasa84@gmail.com", "secret123"))
    res = client.get("/api/admin/accounts", headers=owner_h)
    assert res.status_code == 200, res.text
    data = res.json()
    assert data["contact_details"] is True and data["total"] == len(data["accounts"]) >= 2
    owner_row = next(a for a in data["accounts"] if a["email"] == "montosasa84@gmail.com")
    assert owner_row["admin_role"] == "owner" and owner_row["created_at"]
    assert all("password" not in a and "password_hash" not in a for a in data["accounts"])
    # Search by name and by email.
    by_name = client.get("/api/admin/accounts", params={"q": "منتصر"}, headers=owner_h).json()["accounts"]
    assert any(a["email"] == "montosasa84@gmail.com" for a in by_name)
    by_email = client.get("/api/admin/accounts", params={"q": "client@kadr.demo"}, headers=owner_h).json()["accounts"]
    assert len(by_email) == 1 and by_email[0]["account_role"] == "client" and by_email[0]["phone"]

    # Moderator/editor: list visible, email + mobile withheld server-side,
    # and email search cannot be used to probe addresses.
    client.post("/api/admin/members", json={"email": "acc-mod@kadr.test", "admin_role": "moderator"}, headers=owner_h)
    mod = _register("acc-mod@kadr.test", "مشرف الحسابات")
    mod_h = auth(mod["token"])
    res = client.get("/api/admin/accounts", headers=mod_h)
    assert res.status_code == 200, res.text
    assert res.json()["contact_details"] is False
    assert all(a["email"] is None and a["phone"] is None for a in res.json()["accounts"])
    assert client.get("/api/admin/accounts", params={"q": "montosasa84@gmail.com"}, headers=mod_h).json()["accounts"] == []
    assert client.get("/api/admin/accounts", params={"q": "مشرف الحسابات"}, headers=mod_h).json()["total"] == 1

    # Regular users and guests get nothing.
    client_h = auth(login("client@kadr.demo", "123456"))
    assert client.get("/api/admin/accounts", headers=client_h).status_code == 403
    assert client.get("/api/admin/accounts").status_code == 401

    # UI: accounts tab + search in web and app.
    app_js = client.get("/app.js").text
    assert 'data-atab="accounts"' in app_js and "accounts-search" in app_js and "/api/admin/accounts" in app_js
    dart = open(os.path.join(os.path.dirname(__file__), "..", "mobile-flutter", "lib", "main.dart"),
                encoding="utf-8").read()
    assert "/api/admin/accounts" in dart and "ابحث بالاسم أو الإيميل" in dart


def test_admin_accounts_drawer_sections_photographers_visitors_all():
    owner_h = auth(login("montosasa84@gmail.com", "secret123"))
    # Fresh accounts in each drawer section.
    _register("drawer-visitor@kadr.test", "زائر الدرج")
    res = client.post("/api/auth/register", json={
        "name": "مصور الدرج", "email": "drawer-photographer@kadr.test",
        "password": "secret123", "role": "photographer", "phone": "01055551236",
        "national_id": "29001011234099", "specialty": "weddings",
        "country": "EG", "city": "القاهرة", "area": "مدينة نصر",
    })
    assert res.status_code == 200, res.text

    all_data = client.get("/api/admin/accounts", headers=owner_h).json()
    assert all_data["section"] == "all"
    counts = all_data["counts"]
    assert counts["all"] == len(all_data["accounts"]) >= counts["photographers"] + counts["visitors"]
    assert counts["photographers"] >= 1 and counts["visitors"] >= 1

    photographers = client.get("/api/admin/accounts", params={"section": "photographers"}, headers=owner_h).json()
    assert photographers["section"] == "photographers"
    assert photographers["total"] == counts["photographers"]
    assert all(a["account_role"] == "photographer" for a in photographers["accounts"])
    assert any(a["email"] == "drawer-photographer@kadr.test" for a in photographers["accounts"])
    assert not any(a["email"] == "drawer-visitor@kadr.test" for a in photographers["accounts"])

    visitors = client.get("/api/admin/accounts", params={"section": "visitors"}, headers=owner_h).json()
    assert visitors["section"] == "visitors"
    assert visitors["total"] == counts["visitors"]
    assert all(a["account_role"] == "client" for a in visitors["accounts"])
    assert any(a["email"] == "drawer-visitor@kadr.test" for a in visitors["accounts"])

    # Search still works inside the chosen section.
    found = client.get("/api/admin/accounts", params={"section": "visitors", "q": "زائر الدرج"}, headers=owner_h).json()
    assert found["total"] == 1 and found["accounts"][0]["email"] == "drawer-visitor@kadr.test"
    assert client.get("/api/admin/accounts", params={"section": "photographers", "q": "زائر الدرج"}, headers=owner_h).json()["total"] == 0
    # Unknown section is rejected, guests/regular users still get nothing.
    assert client.get("/api/admin/accounts", params={"section": "nope"}, headers=owner_h).status_code == 400
    assert client.get("/api/admin/accounts", params={"section": "visitors"}).status_code == 401

    # UI: drawer chips with counts in web, segmented sections in app.
    app_js = client.get("/app.js").text
    assert 'data-account-section' in app_js and "حسابات المصورين" in app_js and "حسابات الزوار" in app_js
    assert "accountSection" in app_js and "accountCounts" in app_js
    dart = open(os.path.join(os.path.dirname(__file__), "..", "mobile-flutter", "lib", "main.dart"),
                encoding="utf-8").read()
    assert "_accountSection" in dart and "حسابات المصورين" in dart and "حسابات الزوار" in dart


def test_account_soft_delete_badge_restore_and_permanent_delete():
    owner_h = auth(login("montosasa84@gmail.com", "secret123"))

    # A photographer with a booking, so history preservation is checked.
    victim = client.post("/api/auth/register", json={
        "name": "مصور هيتحذف", "email": "soft-delete@kadr.test",
        "password": "secret123", "role": "photographer", "phone": "01055551235",
        "national_id": "29001011234567",
        "specialty": "weddings", "country": "EG", "city": "القاهرة", "area": "مدينة نصر",
    }).json()
    victim_h = auth(victim["token"])
    profile = client.get("/api/me/photographer", headers=victim_h).json()["photographer"]
    pid = profile["id"]
    booking = client.post("/api/bookings", json={
        "photographer_id": pid, "package_name": "طلب حجز مخصص", "price_egp": 0,
        "client_name": "عميل تاريخي",
        "client_phone": "01012345678", "booking_date": future(),
    })
    assert booking.status_code == 200, booking.text
    accounts = client.get("/api/admin/accounts", headers=owner_h).json()["accounts"]
    victim_id = next(a["id"] for a in accounts if a["email"] == "soft-delete@kadr.test")
    owner_id = next(a["id"] for a in accounts if a["email"] == "montosasa84@gmail.com")

    # Permanent deletion is archive-only; owner/self/moderator are refused.
    assert client.delete(f"/api/admin/archive/accounts/{victim_id}", headers=owner_h).status_code == 409
    assert client.delete(f"/api/admin/accounts/{owner_id}", headers=owner_h).status_code == 403
    mod_h = auth(login("acc-mod@kadr.test", "secret123"))
    assert client.delete(f"/api/admin/accounts/{victim_id}", headers=mod_h).status_code == 403
    assert client.delete(f"/api/admin/accounts/{victim_id}").status_code == 401

    # Soft delete: hidden publicly, login blocked, session revoked...
    res = client.delete(f"/api/admin/accounts/{victim_id}", headers=owner_h)
    assert res.status_code == 200 and res.json()["archived"] is True
    assert pid not in [p["id"] for p in client.get("/api/photographers").json()["photographers"]]
    assert client.get(f"/api/photographers/{pid}").status_code == 404
    assert client.post("/api/bookings", json={
        "photographer_id": pid, "package_name": "طلب حجز مخصص", "price_egp": 0,
        "client_name": "عميل", "client_phone": "01012345678",
        "booking_date": future(),
    }).status_code == 404
    assert client.post("/api/auth/login", json={
        "email": "soft-delete@kadr.test", "password": "secret123"}).status_code == 403
    assert client.get("/api/auth/me", headers=victim_h).status_code == 401

    # ...removed from the admin photographers list, but still in the
    # users/accounts list with the red deleted badge.
    row = next(a for a in client.get("/api/admin/accounts", headers=owner_h).json()["accounts"]
               if a["id"] == victim_id)
    assert row["archived"] is True and row["archived_at"]
    overview = client.get("/api/admin/overview", headers=owner_h).json()
    assert pid not in [p["id"] for p in overview["photographers"]]
    assert any(b["photographer_name"] for b in overview["bookings"])

    # Re-registering with the deleted user's email or mobile is banned;
    # fresh data registers normally.
    for payload in (
        {"name": "رجوع بالإيميل", "email": "soft-delete@kadr.test",
         "password": "secret123", "role": "client", "phone": "01077778888"},
        {"name": "رجوع بالموبايل", "email": "fresh-mail@kadr.test",
         "password": "secret123", "role": "client", "phone": "01055551235"},
        {"name": "رجوع بالموبايل الدولي", "email": "fresh-mail2@kadr.test",
         "password": "secret123", "role": "photographer", "phone": "+201055551235",
         "specialty": "weddings", "country": "EG", "city": "القاهرة"},
        {"name": "رجوع بالرقم القومي", "email": "fresh-mail3@kadr.test",
         "password": "secret123", "role": "client", "phone": "01066667777",
         "national_id": "29001011234567"},
    ):
        res = client.post("/api/auth/register", json=payload)
        assert res.status_code == 403 and res.json()["detail"] == "المستخدم محظور", res.text
    res = client.post("/api/auth/register", json={
        "name": "مستخدم جديد", "email": "brand-new@kadr.test",
        "password": "secret123", "role": "client", "phone": "01077779999"})
    assert res.status_code == 200, res.text
    assert client.post("/api/auth/register", json={
        "name": "رقم قومي غلط", "email": "bad-nid@kadr.test",
        "password": "secret123", "role": "client", "phone": "01077779998",
        "national_id": "12345"}).status_code == 400
    assert client.post("/api/auth/register", json={
        "name": "مصور من غير رقم قومي", "email": "no-nid@kadr.test",
        "password": "secret123", "role": "photographer", "phone": "01077779997",
        "specialty": "weddings", "country": "EG", "city": "القاهرة"}).status_code == 400
    client_row = next(a for a in client.get("/api/admin/accounts", headers=owner_h).json()["accounts"]
                      if a["email"] == "brand-new@kadr.test")
    assert not client_row["national_id_masked"]
    # National ID is stored hashed: owner sees it masked only, never full.
    row = next(a for a in client.get("/api/admin/accounts", headers=owner_h).json()["accounts"]
               if a["id"] == victim_id)
    assert row["national_id_masked"].endswith("4567")
    assert "29001011234567" not in str(row)
    mod_row = next(a for a in client.get("/api/admin/accounts", headers=mod_h).json()["accounts"]
                   if a["id"] == victim_id)
    assert mod_row["national_id_masked"] is None

    # Restore from the same list brings account + profile back.
    res = client.post(f"/api/admin/archive/accounts/{victim_id}/restore", headers=owner_h)
    assert res.status_code == 200 and res.json()["restored"] is True
    assert client.get(f"/api/photographers/{pid}").status_code == 200
    assert client.post("/api/auth/login", json={
        "email": "soft-delete@kadr.test", "password": "secret123"}).status_code == 200

    # Delete again, then permanent deletion erases but keeps the booking
    # anonymized.
    assert client.delete(f"/api/admin/accounts/{victim_id}", headers=owner_h).status_code == 200
    res = client.delete(f"/api/admin/archive/accounts/{victim_id}", headers=owner_h)
    assert res.status_code == 200 and res.json()["deleted"] is True
    assert res.json()["preserved_bookings"] >= 1
    assert victim_id not in [a["id"] for a in
                             client.get("/api/admin/accounts", headers=owner_h).json()["accounts"]]
    overview = client.get("/api/admin/overview", headers=owner_h).json()
    assert pid not in [p["id"] for p in overview["photographers"]]
    anon = [b for b in overview["bookings"]
            if b["photographer_id"] is None and b["client_name"] == "عميل تاريخي"]
    assert anon and all(b["photographer_name"] == "مصور هيتحذف" for b in anon)
    assert all(b["photographer_account_deleted"] == 2 for b in anon)

    # Profile-only soft delete + restore, permanent only from deleted.
    solo = client.post("/api/auth/register", json={
        "name": "بروفايل هيتحذف", "email": "soft-profile@kadr.test",
        "password": "secret123", "role": "photographer", "phone": "01055551236", "national_id": "29001011234005",
        "specialty": "portrait", "country": "EG", "city": "الجيزة", "area": "الدقي",
    }).json()
    solo_h = auth(solo["token"])
    solo_pid = client.get("/api/me/photographer", headers=solo_h).json()["photographer"]["id"]
    assert client.delete(f"/api/admin/archive/photographers/{solo_pid}",
                         headers=owner_h).status_code == 409
    assert client.delete(f"/api/admin/photographers/{solo_pid}", headers=owner_h).status_code == 200
    assert client.get(f"/api/photographers/{solo_pid}").status_code == 404
    overview = client.get("/api/admin/overview", headers=owner_h).json()
    assert solo_pid not in [p["id"] for p in overview["photographers"]]
    # Account itself still logs in; only the profile is deleted.
    assert client.post("/api/auth/login", json={
        "email": "soft-profile@kadr.test", "password": "secret123"}).status_code == 200
    assert client.post(f"/api/admin/archive/photographers/{solo_pid}/restore",
                       headers=owner_h).status_code == 200
    assert client.get(f"/api/photographers/{solo_pid}").status_code == 200

    # UI: red deleted badge + delete/restore/permanent in web and app,
    # with no separate archive tab.
    app_js = client.get("/app.js").text
    assert "محذوف" in app_js and "data-adm-del-a" in app_js and "reg-national-id" in app_js
    index_html = client.get("/").text
    assert index_html.index('id="reg-photographer-fields"') < index_html.index('id="reg-national-id"')
    assert 'document.getElementById("reg-national-id").required = role === "photographer"' in app_js
    assert "data-adm-restore-a" in app_js and "data-adm-perm-a" in app_js
    assert 'data-atab="archive"' not in app_js
    dart = open(os.path.join(os.path.dirname(__file__), "..", "mobile-flutter", "lib", "main.dart"),
                encoding="utf-8").read()
    assert "محذوف" in dart and "الرقم القومي" in dart and "'national_id': _role == 'photographer'" in dart and "حذف الحساب" in dart and "استرجاع" in dart and "حذف نهائي" in dart
    assert "/api/admin/accounts/" in dart and "/api/admin/archive/accounts/" in dart


def test_admin_stat_cards_are_the_section_buttons():
    # Web: the stat cards themselves are the buttons (same numbers/labels),
    # with no duplicated tabs row underneath; team is a card too.
    app_js = client.get("/app.js").text
    for tab in ("accounts", "photographers", "bookings", "reviews", "team"):
        assert f'class="dash-stat ${{state.adminTab === "{tab}" ? "active" : ""}}" data-atab="{tab}"' in app_js
    assert app_js.count('class="tabs-bar"') == 2  # profile/dashboard only, not admin
    assert "المصورون (${d.photographers.length})" not in app_js
    css = client.get("/style.css").text
    assert "button.dash-stat" in css and ".dash-stat.active" in css
    # App: same stat cards select the admin section, active card highlighted.
    dart = open(os.path.join(os.path.dirname(__file__), "..", "mobile-flutter", "lib", "main.dart"),
                encoding="utf-8").read()
    assert "statCard('accounts'" in dart and "statCard('team'" in dart
    assert "_adminSection = section" in dart and "إجمالي الحسابات" in dart


def test_my_work_stat_squares_are_clickable():
    """Reported: the squares in «أعمالي»/photographer page should be the
    things you tap, each opening its own section (web + app)."""
    app_js = client.get("/app.js").text
    for target in ("reviews", "packages", "photos", "bookings"):
        assert f'data-dstat="{target}"' in app_js
    # Squares are real buttons, not plain divs.
    assert '<div class="dash-stat"><strong class="ltr-num">${p.packages.length}' not in app_js
    assert 'document.querySelectorAll("[data-dstat]")' in app_js
    assert 'state.dashTab = target' in app_js
    assert 'state.view = "bookings"' in app_js
    css = client.get("/style.css").text
    assert "button.dash-stat" in css
    dart = open(os.path.join(os.path.dirname(__file__), "..", "mobile-flutter", "lib", "main.dart"),
                encoding="utf-8").read()
    for target in ("reviews", "packages", "photos", "bookings"):
        assert f"myStatCard(\n                      '{target}'" in dart or f"myStatCard('{target}'" in dart
    assert "Widget myStatCard" in dart and "_mySection = section" in dart
    assert "الباقات المنشورة" in dart and "حجوزات بانتظار التأكيد" in dart
    assert "_myPackagesKey" in dart and "_myBookingsKey" in dart


def test_hero_text_has_no_commas_and_gold_accent():
    app_js = client.get("/app.js").text
    assert "اكتشف مصورك،" not in app_js and "كل مصور ليه بروفايل،" not in app_js
    assert 'اكتشف <span class="hero-accent">مصورك</span> وقارن الأسعار واحجز موعدك أونلاين' in app_js
    assert "ومن غير رسوم." in app_js and "Find your" in app_js and "with no fees." in app_js
    css = client.get("/style.css").text
    assert ".hero-accent" in css and "background-clip: text" in css


def test_currency_list_full_names_abbreviation_opposite_label():
    """Reported: opened currency list showed abbreviations only. The
    abbreviation stays opposite «نوع العملة»; the opened list (web and
    app) shows full names like جنيه مصري / ريال سعودي."""
    app_js = client.get("/app.js").text
    assert 'id="header-currency-list"' in client.get("/").text
    assert "currencyBtn.textContent" in app_js
    assert "data-currency=" in app_js
    css = client.get("/style.css").text
    assert "max-width: 76px" not in css and "max-width: 92px" not in css
    assert ".currency-select" in css and "white-space: nowrap" in css
    dart = open(os.path.join(os.path.dirname(__file__), "..", "mobile-flutter", "lib", "main.dart"),
                encoding="utf-8").read()
    assert "isExpanded: true" in dart
    assert "selectedItemBuilder" in dart
    assert "DropdownMenuItem(value: c.code, child: Text(c.label))" in dart


def test_session_survives_refresh_without_logged_out_flash():
    """Refresh must restore the session before first paint: boot overlay
    while revalidating, cached profile, persisted tab, and the token is
    only cleared on an explicit 401 (never on a network hiccup)."""
    import pathlib
    root = pathlib.Path(__file__).resolve().parent
    app_js = (root / "app.js").read_text(encoding="utf-8")
    index = (root / "index.html").read_text(encoding="utf-8")
    css = (root / "style.css").read_text(encoding="utf-8")
    dart = (root.parent / "mobile-flutter" / "lib" / "main.dart").read_text(encoding="utf-8")
    # Web: overlay shown pre-paint only when a token exists, removed after restore.
    assert "session-restoring" in index and "boot-overlay" in index
    assert "session-restoring" in css
    assert 'document.getElementById("boot-overlay")?.remove()' in app_js
    # Cached profile + persisted tab restore the right dashboard on refresh.
    assert "kadr_user_v1" in app_js and "kadr_view_v1" in app_js
    assert "persistView()" in app_js and "saveSessionUser" in app_js
    # Token cleared only via clearSession on explicit 401 / logout.
    assert "err.status === 401" in app_js
    assert app_js.count("localStorage.removeItem(LS_TOKEN)") == 1  # inside clearSession
    # App: same guarantees.
    assert "class ApiException" in dart and "e.statusCode == 401" in dart
    assert "kadr_user" in dart and "kadr_tab" in dart
    assert "_restoringSession" in dart


def test_visitor_statistics_now_and_periods_privacy_light():
    """Visitors now (real-time, seconds) + today/week/month/year unique & visits.

    Only a hash of a random on-device id is stored (no IP/personal
    data), internal API calls are not counted, and the stats endpoint
    is admin-team only.
    """
    from datetime import datetime, timedelta

    admin = login("admin@kadr.demo", "admin123")
    before = client.get("/api/admin/visitors", headers=auth(admin)).json()["visitors"]

    # Internal API traffic alone must not create visitors.
    client.get("/api/photographers")
    client.get("/api/settings")
    after_api = client.get("/api/admin/visitors", headers=auth(admin)).json()["visitors"]
    assert after_api == before

    # Two visitors arrive; one returns in a new session, then heartbeats.
    for vid, new_visit in [
        ("visitor-alpha-0001", True),
        ("visitor-beta-00002", True),
        ("visitor-alpha-0001", True),
        ("visitor-alpha-0001", False),
    ]:
        res = client.post("/api/visit", json={"visitor_id": vid, "source": "web", "new_visit": new_visit})
        assert res.status_code == 200, res.text
    # Invalid ids/sources are rejected and not counted.
    assert client.post("/api/visit", json={"visitor_id": "x", "source": "web"}).status_code == 400
    assert client.post("/api/visit", json={"visitor_id": "visitor-gamma-0003", "source": "bot"}).status_code == 400

    stats = client.get("/api/admin/visitors", headers=auth(admin)).json()["visitors"]
    assert stats["now"] == before["now"] + 2
    for period in ("today", "week", "month", "year"):
        assert stats[period]["unique_visitors"] == before[period]["unique_visitors"] + 2
        assert stats[period]["visits"] == before[period]["visits"] + 3

    # Older activity lands only in the wider periods, and a visitor last
    # seen a minute ago is no longer "now" (real-time, not last 5 min).
    now = server.cairo_now()
    with server.get_db() as conn:
        server.record_visit(conn, "visitor-old-week-04", "app", True, now - timedelta(days=3))
        server.record_visit(conn, "visitor-old-month-5", "web", True, now - timedelta(days=20))
        server.record_visit(conn, "visitor-old-year-06", "web", True, now - timedelta(days=200))
        server.record_visit(conn, "visitor-stale-now-7", "web", True, now - timedelta(minutes=1))
        # Only hashes are stored: the raw id never appears in the table.
        rows = conn.execute("SELECT visitor_hash FROM visitor_activity").fetchall()
        assert rows and all("visitor-" not in r[0] for r in rows)
        cols = [r[1] for r in conn.execute("PRAGMA table_info(visitor_activity)").fetchall()]
        assert "ip" not in cols and "email" not in cols and "name" not in cols
    stats = client.get("/api/admin/visitors", headers=auth(admin)).json()["visitors"]
    assert stats["now"] == before["now"] + 2  # stale visitor not counted
    assert stats["today"]["unique_visitors"] == before["today"]["unique_visitors"] + 3  # + stale (today)
    assert stats["week"]["unique_visitors"] == before["week"]["unique_visitors"] + 4
    assert stats["month"]["unique_visitors"] == before["month"]["unique_visitors"] + 5
    assert stats["year"]["unique_visitors"] == before["year"]["unique_visitors"] + 6

    # Clients card: client accounts only (total + periods),
    # archived clients and photographers excluded.
    reg_before = stats["registered"]
    assert reg_before["total"] >= 1  # seeded demo client
    with server.get_db() as conn:
        for email, role, days_ago, archived in [
            ("reg-visitor-today@kadr.test", "client", 0, None),
            ("reg-visitor-old@kadr.test", "client", 40, None),
            ("reg-visitor-archived@kadr.test", "client", 0, "2027-01-01"),
            ("reg-photographer@kadr.test", "photographer", 0, None),
        ]:
            conn.execute(
                "INSERT INTO users (name, email, password_hash, role, phone, created_at, archived_at) "
                "VALUES (?, ?, 'x', ?, '', ?, ?)",
                (email, email, role, (now - timedelta(days=days_ago)).isoformat(), archived),
            )
    reg = client.get("/api/admin/visitors", headers=auth(admin)).json()["visitors"]["registered"]
    assert reg["total"] == reg_before["total"] + 2
    assert reg["today"] == reg_before["today"] + 1
    assert reg["month"] == reg_before["month"] + 1
    assert reg["year"] == reg_before["year"] + 2

    # Overview embeds the same stats for the dashboard cards.
    overview = client.get("/api/admin/overview", headers=auth(admin)).json()
    assert overview["visitors"]["now"] == stats["now"]
    assert overview["visitors"]["registered"]["total"] == reg["total"]
    assert stats["active_seconds"] == server.VISITOR_ACTIVE_SECONDS <= 30

    # Leaving ping drops a visitor out of "now" immediately, while the
    # day's unique/visits figures stay.
    res = client.post("/api/visit", json={"visitor_id": "visitor-beta-00002", "source": "web", "leaving": True})
    assert res.status_code == 200, res.text
    after_leave = client.get("/api/admin/visitors", headers=auth(admin)).json()["visitors"]
    assert after_leave["now"] == stats["now"] - 1
    assert after_leave["today"] == stats["today"]

    # Admin-team only: guests 401, ordinary clients 403.
    assert client.get("/api/admin/visitors").status_code == 401
    client_token = login("client@kadr.demo", "123456")
    assert client.get("/api/admin/visitors", headers=auth(client_token)).status_code == 403

    # Web + app surfaces: ping, card and period section.
    import pathlib
    root = pathlib.Path(__file__).resolve().parent
    app_js = (root / "app.js").read_text(encoding="utf-8")
    assert 'api("/api/visit"' in app_js and "startVisitorPing" in app_js
    assert 'data-atab="visitors"' in app_js and "الزوار الآن" in app_js
    assert "الأسبوع (آخر 7 أيام)" in app_js and "السنة (آخر 365 يوم)" in app_js
    dart = (root.parent / "mobile-flutter" / "lib" / "main.dart").read_text(encoding="utf-8")
    assert "'/api/visit'" in dart and "_startVisitorPing" in dart
    assert "statCard('visitors'" in dart and "إحصائيات الزوار" in dart


# --- Auto location (nearest country/city on-device) ---

def test_city_coords_cover_every_city_and_nearest_city():
    countries = client.get("/api/countries").json()["countries"]
    for c in countries:
        coords = c["city_coords"]
        for city in c["cities"]:
            if city == "القاهرة الكبرى":
                # Manual-only choice; auto-detection lands on a real city.
                assert city not in coords
                continue
            lat, lng = coords[city]
            assert -90 <= lat <= 90 and -180 <= lng <= 180
    # Settings payload carries the same public coordinates for the web UI.
    settings = client.get("/api/settings").json()
    eg = next(c for c in settings["countries"] if c["code"] == "EG")
    assert eg["city_coords"]["القاهرة"] == [30.044, 31.236]

    import server as srv
    assert srv.nearest_city(30.05, 31.25)[:2] == ("EG", "القاهرة")
    assert srv.nearest_city(31.25, 29.95)[:2] == ("EG", "الإسكندرية")
    assert srv.nearest_city(25.27, 55.30)[:2] == ("AE", "دبي")
    assert srv.nearest_city(24.71, 46.68)[:2] == ("SA", "الرياض")
    # Far from every supported country: no auto-selection, manual choice.
    assert srv.nearest_city(48.85, 2.35) is None


def test_auto_location_surfaces_web_and_app():
    import pathlib
    root = pathlib.Path(__file__).resolve().parent
    app_js = (root / "app.js").read_text(encoding="utf-8")
    assert "navigator.geolocation.getCurrentPosition" in app_js
    assert "nearestSupportedCity" in app_js and "initLocationPrompt" in app_js
    assert "detect-location-btn" in app_js and "حدد موقعي" in app_js
    # Coordinates are matched on-device only: never posted to the API.
    assert "coords.latitude" in app_js
    assert "/api/location" not in app_js
    privacy = client.get("/privacy").text
    assert "إحداثيات موقعك الدقيقة لا تُرسل" in privacy

    dart = (root.parent / "mobile-flutter" / "lib" / "main.dart").read_text(encoding="utf-8")
    assert "kCityCoords" in dart and "nearestSupportedCity" in dart
    assert "MethodChannel('kadr/location')" in dart
    assert "_promptLocationOnce" in dart and "حدد موقعي" in dart
    manifest = (root.parent / "mobile-flutter" / "android" / "app" / "src" / "main"
                / "AndroidManifest.xml").read_text(encoding="utf-8")
    assert "ACCESS_COARSE_LOCATION" in manifest and "ACCESS_FINE_LOCATION" in manifest
    plist = (root.parent / "mobile-flutter" / "ios" / "Runner" / "Info.plist").read_text(encoding="utf-8")
    assert "NSLocationWhenInUseUsageDescription" in plist



def test_profile_location_button_fills_country_city_area():
    import pathlib
    import server as srv
    # Nearest area inside the detected city (on-device data, public coords).
    assert srv.nearest_area("EG", "القاهرة", 30.051, 31.365)[0] == "مدينة نصر"
    assert srv.nearest_area("EG", "الجيزة", 30.053, 31.200)[0] == "المهندسين"
    assert srv.nearest_area("EG", "الإسكندرية", 31.210, 29.947)[0] == "سموحة"
    assert srv.nearest_area("EG", "المنصورة", 31.041, 31.378) is None
    # Area coordinates travel with the countries payload for the web UI.
    settings = client.get("/api/settings").json()
    eg = next(c for c in settings["countries"] if c["code"] == "EG")
    assert eg["area_coords"]["القاهرة"]["مدينة نصر"] == [30.051, 31.365]
    # Every area with coordinates is a real selectable area of that city.
    for code, cities in srv.AREA_COORDS.items():
        for city, areas in cities.items():
            for area in areas:
                assert area in srv.AREAS_BY_CITY[code][city], (code, city, area)

    root = pathlib.Path(__file__).resolve().parent
    app_js = (root / "app.js").read_text(encoding="utf-8")
    index = (root / "index.html").read_text(encoding="utf-8")
    # Button in edit-profile, create-profile and registration forms.
    for btn in ("dp-detect-location-btn", "cp-detect-location-btn"):
        assert btn in app_js
    assert "reg-detect-location-btn" in index and "reg-detect-location-btn" in app_js
    assert "detectProfileLocation" in app_js and "nearestSupportedArea" in app_js
    assert "حدد مكاني تلقائيًا" in app_js and "حدد مكاني تلقائيًا" in index

    dart = (root.parent / "mobile-flutter" / "lib" / "main.dart").read_text(encoding="utf-8")
    assert "kAreaCoords" in dart and "nearestSupportedArea" in dart
    assert dart.count("حدد مكاني تلقائيًا") >= 2  # edit profile + registration


# --- Support chat (guests + signed-in users, admin replies) ---

def test_support_chat_guest_user_admin_and_privacy():
    guest = "guest-support-test-1234567890"
    other_guest = "other-support-test-0987654321"
    # Guest sends; thread is private to that guest id.
    # Guest without the mandatory mobile is rejected.
    res = client.post("/api/support/messages", json={
        "body": "عندي مشكلة في الحجز", "guest_id": guest, "name": "زائر تجريبي",
    })
    assert res.status_code == 400, res.text
    res = client.post("/api/support/messages", json={
        "body": "عندي مشكلة في الحجز", "guest_id": guest, "name": "زائر تجريبي",
        "phone": "01001234567", "email": "guest@example.com",
    })
    assert res.status_code == 200, res.text
    conv_id = res.json()["conversation"]["id"]
    assert res.json()["messages"][-1]["body"] == "عندي مشكلة في الحجز"
    assert res.json()["conversation"]["contact_phone"].replace(" ", "") == "01001234567"
    assert res.json()["conversation"]["contact_email"] == "guest@example.com"
    mine = client.get(f"/api/support/conversation?guest_id={guest}").json()
    assert [m["body"] for m in mine["messages"]] == ["عندي مشكلة في الحجز"]
    other = client.get(f"/api/support/conversation?guest_id={other_guest}").json()
    assert other["conversation"] is None and other["messages"] == []
    # Only a hash of the guest id is stored, never the raw id.
    with server.get_db() as conn:
        row = conn.execute(
            "SELECT guest_key_hash FROM support_conversations WHERE id = ?", (conv_id,)
        ).fetchone()
    assert row[0] and guest not in row[0]

    # Signed-in client has their own thread.
    token = login("client@kadr.demo", "123456")
    res = client.post("/api/support/messages", json={"body": "سؤال من عميل مسجل"}, headers=auth(token))
    assert res.status_code == 200, res.text
    assert res.json()["conversation"]["is_guest"] is False
    assert res.json()["conversation"]["contact_email"] == "client@kadr.demo"

    # Admin list needs the support permission: guest 401, client 403.
    assert client.get("/api/admin/support/conversations").status_code == 401
    assert client.get("/api/admin/support/conversations", headers=auth(token)).status_code == 403
    admin = login("admin@kadr.demo", "admin123")
    listing = client.get("/api/admin/support/conversations", headers=auth(admin))
    assert listing.status_code == 200, listing.text
    assert listing.json()["unread_total"] >= 2
    assert any(c["id"] == conv_id and c["unread_admin"] == 1 for c in listing.json()["conversations"])
    guest_row = next(c for c in listing.json()["conversations"] if c["id"] == conv_id)
    assert guest_row["contact_phone"].replace(" ", "") == "01001234567"
    assert guest_row["contact_email"] == "guest@example.com"
    assert any(c["contact_email"] == "client@kadr.demo" for c in listing.json()["conversations"])
    overview = client.get("/api/admin/overview", headers=auth(admin)).json()
    assert overview["stats"]["support_unread"] >= 2

    # Opening marks read; reply reaches the guest and bumps unread_user.
    opened = client.get(f"/api/admin/support/conversations/{conv_id}", headers=auth(admin)).json()
    assert opened["conversation"]["unread_admin"] == 0
    assert opened["conversation"]["contact_email"] == "guest@example.com"
    assert opened["conversation"]["contact_phone"].replace(" ", "") == "01001234567"
    res = client.post(
        f"/api/admin/support/conversations/{conv_id}/reply",
        json={"body": "أهلاً بيك، المشكلة اتحلت"}, headers=auth(admin),
    )
    assert res.status_code == 200, res.text
    # Red badge: unread count for the guest, and checking it twice
    # must not mark the reply read; another guest sees nothing.
    assert client.get(f"/api/support/unread?guest_id={guest}").json()["unread"] == 1
    assert client.get(f"/api/support/unread?guest_id={guest}").json()["unread"] == 1
    assert client.get(f"/api/support/unread?guest_id={other_guest}").json()["unread"] == 0
    guest_view = client.get(f"/api/support/conversation?guest_id={guest}").json()
    assert guest_view["messages"][-1]["sender_type"] == "admin"
    assert guest_view["messages"][-1]["body"] == "أهلاً بيك، المشكلة اتحلت"
    # Opening the chat cleared the badge.
    assert client.get(f"/api/support/unread?guest_id={guest}").json()["unread"] == 0

    # Close/reopen from the admin side.
    res = client.put(
        f"/api/admin/support/conversations/{conv_id}/status",
        json={"status": "closed"}, headers=auth(admin),
    )
    assert res.json()["conversation"]["status"] == "closed"


def test_support_chat_spam_protection():
    guest = "spam-support-test-1234567890ab"
    # Honeypot filled -> rejected.
    res = client.post("/api/support/messages", json={
        "body": "spam", "guest_id": guest, "website": "http://spam.example",
    })
    assert res.status_code == 400
    # Too many links -> rejected.
    res = client.post("/api/support/messages", json={
        "body": "a http://x.example http://y.example http://z.example", "guest_id": guest,
    })
    assert res.status_code == 400
    # Invalid guest id -> rejected.
    res = client.post("/api/support/messages", json={"body": "hi", "guest_id": "short", "phone": "01001234567"})
    assert res.status_code == 400
    # Duplicate within a minute, then rate limit at 5/minute.
    assert client.post("/api/support/messages", json={"body": "نفس الرسالة", "guest_id": guest, "phone": "01001234567"}).status_code == 200
    assert client.post("/api/support/messages", json={"body": "نفس الرسالة", "guest_id": guest, "phone": "01001234567"}).status_code == 400
    for i in range(4):
        assert client.post("/api/support/messages", json={"body": f"رسالة {i}", "guest_id": guest, "phone": "01001234567"}).status_code == 200
    assert client.post("/api/support/messages", json={"body": "رسالة زيادة", "guest_id": guest, "phone": "01001234567"}).status_code == 429


def test_support_chat_surfaces_web_and_app():
    import pathlib
    root = pathlib.Path(__file__).resolve().parent
    index = (root / "index.html").read_text(encoding="utf-8")
    assert 'id="floating-support-btn"' in index and 'id="support-modal"' in index
    assert 'id="drawer-support-btn"' in index and "الدعم الفني" in index
    app_js = (root / "app.js").read_text(encoding="utf-8")
    assert 'data-atab="support"' in app_js and "شات الدعم" in app_js
    assert "/api/admin/support/conversations" in app_js and "/api/support/messages" in app_js
    assert 'id="support-phone"' in index and 'id="support-email"' in index
    assert "رقم الموبايل (إجباري)" in index and "الإيميل الشخصي" in index
    assert "contact_phone" in app_js and "contact_email" in app_js
    dart = (root.parent / "mobile-flutter" / "lib" / "main.dart").read_text(encoding="utf-8")
    assert "SupportChatScreen" in dart and "AdminSupportThreadScreen" in dart
    assert "statCard('support'" in dart and "شات الدعم" in dart
    assert "'/api/support/messages'" in dart
    assert "رقم الموبايل (إجباري)" in dart and "الإيميل الشخصي" in dart
    assert "contact_phone" in dart and "contact_email" in dart
    # Red unread badge on the support button (web floating + drawer, app drawer).
    assert 'id="support-unread-badge"' in index and 'id="drawer-support-badge"' in index
    assert "/api/support/unread" in app_js and "renderSupportBadge" in app_js
    assert "/api/support/unread" in dart and "_supportUnread" in dart

def test_photographer_profile_share_button_web_and_app():
    import pathlib
    root = pathlib.Path(__file__).resolve().parent
    app_js = (root / "app.js").read_text(encoding="utf-8")
    assert "data-share-profile" in app_js and "مشاركة" in app_js
    assert "navigator.share" in app_js
    assert "/photographer/${encodeURIComponent(btn.dataset.shareProfile)}" in app_js
    assert "تم نسخ رابط البروفايل" in app_js
    server = (root / "server.py").read_text(encoding="utf-8")
    assert 'id="share-profile-btn"' in server and "مشاركة البروفايل" in server
    dart = (root.parent / "mobile-flutter" / "lib" / "main.dart").read_text(encoding="utf-8")
    assert "Icons.share" in dart and "مشاركة البروفايل" in dart
    assert "MethodChannel('kadr/share')" in dart
    assert "/photographer/${_data['id']}" in dart
    assert dart.count("onPressed: _shareProfile") == 2
    kotlin = (root.parent / "mobile-flutter" / "android" / "app" / "src" / "main"
              / "kotlin" / "com" / "kadr" / "kadr_app" / "MainActivity.kt").read_text(encoding="utf-8")
    assert '"kadr/share"' in kotlin and "ACTION_SEND" in kotlin
    swift = (root.parent / "mobile-flutter" / "ios" / "Runner" / "AppDelegate.swift").read_text(encoding="utf-8")
    assert '"kadr/share"' in swift and "UIActivityViewController" in swift


def test_bottom_bar_tidy_and_my_work_label():
    import pathlib
    root = pathlib.Path(__file__).resolve().parent
    index_html = (root / "index.html").read_text(encoding="utf-8")
    # Photographer/visitor/client tab is «أعمالي»; admin tab stays staff-only.
    assert 'id="nav-dashboard-btn" hidden>أعمالي</button>' in index_html
    assert '<span>أعمالي</span>' in index_html
    assert '<span>لوحة الإدارة</span>' in index_html
    assert 'id="mob-admin-btn" hidden' in index_html
    css = (root / "style.css").read_text(encoding="utf-8")
    # Visible bottom-bar buttons share the width evenly (no empty slot
    # left where «خروج» used to be).
    assert "grid-auto-flow: column; grid-auto-columns: minmax(0, 1fr);" in css
    app_js = (root / "app.js").read_text(encoding="utf-8")
    assert '"أعمالي": "My work"' in app_js
    dart = (root.parent / "mobile-flutter" / "lib" / "main.dart").read_text(encoding="utf-8")
    assert "'لوحة الإدارة'" in dart and "'أعمالي'" in dart
    assert "حسابي ولوحتي" not in dart


def test_direct_chat_client_photographer_privacy_and_unread():
    # Guests cannot chat; a signed-in client can message a photographer.
    assert client.post("/api/chat/start", json={"photographer_id": "youssef-mansoury"}).status_code == 401
    client_token = login("client@kadr.demo", "123456")
    res = client.post("/api/chat/start", json={"photographer_id": "youssef-mansoury"},
                      headers=auth(client_token))
    assert res.status_code == 200, res.text
    conv_id = res.json()["conversation"]["id"]
    # Starting again returns the same thread, not a duplicate.
    again = client.post("/api/chat/start", json={"photographer_id": "youssef-mansoury"},
                        headers=auth(client_token))
    assert again.json()["conversation"]["id"] == conv_id
    # The photographer cannot message themself.
    photog_token = login("youssef@kadr.demo", "123456")
    assert client.post("/api/chat/start", json={"photographer_id": "youssef-mansoury"},
                       headers=auth(photog_token)).status_code == 400
    # Client sends; photographer sees one unread and can reply.
    res = client.post(f"/api/chat/conversations/{conv_id}/messages",
                      json={"body": "أهلاً، عندك موعد يوم الجمعة؟"}, headers=auth(client_token))
    assert res.status_code == 200, res.text
    assert client.get("/api/chat/unread", headers=auth(photog_token)).json()["unread"] >= 1
    thread = client.get(f"/api/chat/conversations/{conv_id}", headers=auth(photog_token))
    assert thread.status_code == 200
    msgs = thread.json()["conversation"]["messages"]
    assert msgs[-1]["body"] == "أهلاً، عندك موعد يوم الجمعة؟" and msgs[-1]["mine"] is False
    # Opening the thread cleared the photographer's unread badge.
    assert client.get("/api/chat/unread", headers=auth(photog_token)).json()["unread"] == 0
    res = client.post(f"/api/chat/conversations/{conv_id}/messages",
                      json={"body": "أهلاً بيك، الجمعة متاح"}, headers=auth(photog_token))
    assert res.status_code == 200
    assert client.get("/api/chat/unread", headers=auth(client_token)).json()["unread"] >= 1
    # A third account cannot read the private thread.
    other = client.post("/api/auth/register", json={
        "name": "عميل فضولي", "email": "chat-outsider@example.com",
        "password": "secret123", "role": "client", "phone": "01098765432",
    })
    assert other.status_code == 200, other.text
    assert client.get(f"/api/chat/conversations/{conv_id}",
                      headers=auth(other.json()["token"])).status_code == 404


def test_saved_alerts_notify_on_new_photographer_in_area():
    client_token = login("client@kadr.demo", "123456")
    res = client.post("/api/alerts", json={
        "country": "EG", "city": "المنصورة", "area": "", "specialty": "events",
    }, headers=auth(client_token))
    assert res.status_code == 200, res.text
    alert_id = res.json()["alert"]["id"]
    # Same alert again is de-duplicated.
    again = client.post("/api/alerts", json={
        "country": "EG", "city": "المنصورة", "area": "", "specialty": "events",
    }, headers=auth(client_token))
    assert again.json()["created"] is False and again.json()["alert"]["id"] == alert_id
    # A matching new photographer triggers the alert.
    reg = client.post("/api/auth/register", json={
        "name": "مصور المنصورة", "email": "mansoura-events@example.com",
        "password": "secret123", "role": "photographer", "phone": "01012345099",
        "national_id": "29001011234099", "specialty": "events",
        "country": "EG", "city": "المنصورة",
    })
    assert reg.status_code == 200, reg.text
    alerts = client.get("/api/alerts", headers=auth(client_token)).json()
    mine = [a for a in alerts["alerts"] if a["id"] == alert_id][0]
    assert mine["unseen"] >= 1
    assert any(n["name"] == "مصور المنصورة" for n in mine["notifications"])
    assert client.get("/api/alerts/unseen", headers=auth(client_token)).json()["unseen"] >= 1
    client.post("/api/alerts/seen", headers=auth(client_token))
    assert client.get("/api/alerts/unseen", headers=auth(client_token)).json()["unseen"] == 0
    # Deleting removes it; guests cannot use alerts.
    assert client.delete(f"/api/alerts/{alert_id}", headers=auth(client_token)).status_code == 200
    assert client.get("/api/alerts").status_code == 401


def test_advanced_filters_near_me_and_newest():
    # Verified-only + rating + price filters actually narrow the list.
    res = client.get("/api/photographers", params={"verified_only": "true"})
    assert res.status_code == 200
    assert all(p["verified"] for p in res.json()["photographers"])
    res = client.get("/api/photographers", params={"min_rating": 4.9})
    assert all(p["rating"] >= 4.9 for p in res.json()["photographers"])
    res = client.get("/api/photographers", params={"max_price": 2000})
    assert all(0 < p["min_price_egp"] <= 2000 for p in res.json()["photographers"])
    res = client.get("/api/photographers", params={"min_price": 9000})
    assert all(p["min_price_egp"] >= 9000 for p in res.json()["photographers"])
    # Near-me puts the same city first (place names only, no coordinates).
    res = client.get("/api/photographers", params={
        "sort": "near", "near_country": "EG", "near_city": "القاهرة"})
    items = res.json()["photographers"]
    cairo = [i for i, p in enumerate(items) if p["city"] == "القاهرة"]
    other = [i for i, p in enumerate(items) if p["city"] != "القاهرة" and p["country"] == "EG"]
    if cairo and other:
        assert max(cairo) < min(other)
    # Newest sort works and area filter matches exactly.
    assert client.get("/api/photographers", params={"sort": "newest"}).status_code == 200
    res = client.get("/api/photographers", params={"area": "التجمع الخامس"})
    assert all(p["area"] == "التجمع الخامس" for p in res.json()["photographers"])


def test_easy_profile_and_package_management():
    token = login("youssef@kadr.demo", "123456")
    dash = client.get("/api/me/photographer", headers=auth(token)).json()["photographer"]
    pkg = dash["packages"][0]
    # Duplicate a package, hide the copy, then delete it.
    res = client.post(f"/api/me/packages/{pkg['id']}/duplicate", headers=auth(token))
    assert res.status_code == 200, res.text
    copies = [p for p in res.json()["photographer"]["packages"] if "(نسخة)" in p["name"]]
    assert copies
    copy_id = copies[0]["id"]
    res = client.put(f"/api/me/packages/{copy_id}/visibility",
                     json={"is_published": False}, headers=auth(token))
    assert res.status_code == 200
    hidden = [p for p in res.json()["photographer"]["packages"] if p["id"] == copy_id][0]
    assert hidden["is_active"] is False
    # Hidden packages disappear from the public profile and cannot be booked.
    public = client.get("/api/photographers/youssef-mansoury").json()["photographer"]
    assert all(p["id"] != copy_id for p in public["packages"])
    booking = client.post("/api/bookings", json={
        "photographer_id": "youssef-mansoury", "package_id": copy_id,
        "package_name": "x", "price_egp": 1, "client_name": "عميل",
        "client_phone": "01012345678", "booking_date": future(),
    })
    assert booking.status_code == 400
    assert client.delete(f"/api/me/packages/{copy_id}", headers=auth(token)).status_code == 200
    # Pause the profile: gone from public list/profile, owner still sees it.
    res = client.put("/api/me/photographer/visibility",
                     json={"is_published": False}, headers=auth(token))
    assert res.status_code == 200 and res.json()["photographer"]["is_published"] is False
    listed = client.get("/api/photographers").json()["photographers"]
    assert all(p["id"] != "youssef-mansoury" for p in listed)
    assert client.get("/api/photographers/youssef-mansoury").status_code == 404
    assert client.get("/api/photographers/youssef-mansoury",
                      headers=auth(token)).status_code == 200
    # Republish brings it back.
    res = client.post("/api/me/photographer/republish", headers=auth(token))
    assert res.status_code == 200 and res.json()["photographer"]["is_published"] is True
    assert res.json()["photographer"]["republished_at"]
    listed = client.get("/api/photographers").json()["photographers"]
    assert any(p["id"] == "youssef-mansoury" for p in listed)


def test_dubizzle_features_surfaces_web_and_app():
    import pathlib
    root = pathlib.Path(__file__).resolve().parent
    index = (root / "index.html").read_text(encoding="utf-8")
    assert 'id="drawer-chat-btn"' in index and "محادثاتي" in index
    assert 'id="drawer-alerts-btn"' in index and "تنبيهاتي" in index
    assert 'id="chat-modal"' in index and 'id="alerts-modal"' in index
    app_js = (root / "app.js").read_text(encoding="utf-8")
    for needle in ("/api/chat/start", "/api/chat/conversations", "/api/alerts",
                   "data-chat-profile", "مراسلة المصور", "نبّهني بمصور جديد هنا",
                   "الأقرب لي", "موثّق بس", "إعادة نشر بروفايلي",
                   "data-duplicate-pkg", "data-toggle-pkg", "data-edit-pkg"):
        assert needle in app_js, needle
    dart = (root.parent / "mobile-flutter" / "lib" / "main.dart").read_text(encoding="utf-8")
    for needle in ("ChatListScreen", "ChatThreadScreen", "AlertsScreen",
                   "/api/chat/start", "/api/alerts", "محادثاتي", "تنبيهاتي",
                   "مراسلة المصور", "فلاتر متقدمة", "نبّهني بمصور جديد هنا",
                   "إعادة نشر بروفايلي", "/duplicate", "إيقاف مؤقت (إخفاء)"):
        assert needle in dart, needle
    # No paid/promoted photographer feature was added (postponed by owner).
    server = (root / "server.py").read_text(encoding="utf-8")
    assert "promoted" not in server.lower() and "مصور مدفوع" not in app_js
def test_featured_photographer_built_but_disabled_by_default():
    # Ships OFF: nothing visible/orderable for visitors or photographers.
    os.environ.pop("KADR_FEATURED_PHOTOGRAPHERS", None)
    settings = client.get("/api/settings").json()
    assert settings["featured"] == {"enabled": False, "plans": []}
    assert "featured_enabled" not in settings
    assert "featured_plans_json" not in settings
    photographers = client.get("/api/photographers").json()["photographers"]
    assert photographers and all(p["is_featured"] is False for p in photographers)
    assert all(p["featured_until"] is None for p in photographers)

    admin = login("admin@kadr.demo", "admin123")
    photog = login("youssef@kadr.demo", "123456")
    mine = client.get("/api/me/featured", headers=auth(photog)).json()
    assert mine["enabled"] is False and mine["plans"] == []
    res = client.post("/api/me/featured/orders", json={"days": 30},
                      headers=auth(photog))
    assert res.status_code == 403
    # Guests/clients cannot order or see admin config.
    assert client.get("/api/admin/featured").status_code == 401
    client_token = login("client@kadr.demo", "123456")
    assert client.get("/api/admin/featured",
                      headers=auth(client_token)).status_code == 403

    # One lock alone is not enough: priced + setting on, env still off.
    res = client.put("/api/admin/featured/config", headers=auth(admin), json={
        "enabled": True,
        "plans": [{"days": 7, "price_egp": 100},
                  {"days": 30, "price_egp": 300},
                  {"days": 90, "price_egp": 700}],
    })
    assert res.status_code == 200, res.text
    assert res.json()["config"]["enabled"] is False
    assert client.get("/api/settings").json()["featured"]["enabled"] is False
    assert client.post("/api/me/featured/orders", json={"days": 30},
                       headers=auth(photog)).status_code == 403

    try:
        # Both locks open: now (and only now) it becomes orderable.
        os.environ["KADR_FEATURED_PHOTOGRAPHERS"] = "1"
        settings = client.get("/api/settings").json()
        assert settings["featured"]["enabled"] is True
        assert {p["days"] for p in settings["featured"]["plans"]} == {7, 30, 90}
        res = client.post("/api/me/featured/orders",
                          json={"days": 30, "payment_note": "تحويل تجريبي"},
                          headers=auth(photog))
        assert res.status_code == 200, res.text
        order = res.json()["order"]
        assert order["status"] == "pending" and order["price_egp"] == 300
        # No duplicate pending order; not featured before approval.
        assert client.post("/api/me/featured/orders", json={"days": 7},
                           headers=auth(photog)).status_code == 409
        profile = client.get("/api/photographers/youssef-mansoury").json()["photographer"]
        assert profile["is_featured"] is False
        # Admin approves after confirming payment: badge + first in list.
        res = client.post(f"/api/admin/featured/orders/{order['id']}/approve",
                          headers=auth(admin))
        assert res.status_code == 200, res.text
        profile = client.get("/api/photographers/youssef-mansoury").json()["photographer"]
        assert profile["is_featured"] is True and profile["featured_until"]
        listed = client.get("/api/photographers?sort=price-asc").json()["photographers"]
        assert listed[0]["id"] == "youssef-mansoury"
        # Revoke removes it again.
        assert client.post("/api/admin/featured/revoke/youssef-mansoury",
                           headers=auth(admin)).status_code == 200
        profile = client.get("/api/photographers/youssef-mansoury").json()["photographer"]
        assert profile["is_featured"] is False
    finally:
        # Restore the shipped state: OFF and unpriced.
        os.environ.pop("KADR_FEATURED_PHOTOGRAPHERS", None)
        client.put("/api/admin/featured/config", headers=auth(admin), json={
            "enabled": False,
            "plans": [{"days": 7, "price_egp": 0},
                      {"days": 30, "price_egp": 0},
                      {"days": 90, "price_egp": 0}],
        })
    assert client.get("/api/settings").json()["featured"]["enabled"] is False

    # Surfaces exist in web + app but are gated on the server flag.
    import pathlib
    root = pathlib.Path(__file__).resolve().parent
    app_js = (root / "app.js").read_text(encoding="utf-8")
    assert "⭐ مصور مميز" in app_js and 'data-dtab="featured"' in app_js
    assert "fd?.enabled" in app_js and "/api/me/featured/orders" in app_js
    assert 'data-atab="featured"' in app_js
    assert "/api/admin/featured/config" in app_js
    dart = (root.parent / "mobile-flutter" / "lib" / "main.dart").read_text(encoding="utf-8")
    assert "isFeatured" in dart and "مصور مميز" in dart
    assert "_featured?['enabled'] == true" in dart
    assert "'/api/me/featured/orders'" in dart
    assert "statCard('featured'" in dart
    assert "'/api/admin/featured/config'" in dart


def test_photographer_avatar_beside_name_card_profile_and_chat():
    photog_token = login("youssef@kadr.demo", "123456")
    # Default: no avatar yet, field present and empty everywhere.
    profile = client.get("/api/photographers/youssef-mansoury").json()["photographer"]
    assert profile["avatar_url"] == ""
    # Upload a photo through the existing upload endpoint, then set it.
    up = client.post(
        "/api/upload",
        files={"file": ("me.jpg", b"\xff\xd8\xff\xe0fake-jpeg", "image/jpeg")},
        headers=auth(photog_token),
    )
    assert up.status_code == 200, up.text
    avatar_url = up.json()["url"]
    res = client.put("/api/me/photographer", json={"avatar_url": avatar_url},
                     headers=auth(photog_token))
    assert res.status_code == 200, res.text
    assert res.json()["photographer"]["avatar_url"] == avatar_url
    # Card list + public profile carry the avatar beside the name.
    cards = client.get("/api/photographers").json()["photographers"]
    mine = [p for p in cards if p["id"] == "youssef-mansoury"][0]
    assert mine["avatar_url"] == avatar_url
    profile = client.get("/api/photographers/youssef-mansoury").json()["photographer"]
    assert profile["avatar_url"] == avatar_url
    # A profile update that omits avatar_url keeps the photo.
    res = client.put("/api/me/photographer", json={"bio": profile["bio"]},
                     headers=auth(photog_token))
    assert res.json()["photographer"]["avatar_url"] == avatar_url
    # Chat conversation carries the photographer's avatar for the list.
    client_token = login("client@kadr.demo", "123456")
    conv = client.post("/api/chat/start", json={"photographer_id": "youssef-mansoury"},
                       headers=auth(client_token)).json()["conversation"]
    assert conv["photographer_avatar"] == avatar_url
    convs = client.get("/api/chat/conversations", headers=auth(client_token)).json()["conversations"]
    assert [c for c in convs if c["id"] == conv["id"]][0]["photographer_avatar"] == avatar_url
    # Clearing with "" removes it again.
    res = client.put("/api/me/photographer", json={"avatar_url": ""},
                     headers=auth(photog_token))
    assert res.json()["photographer"]["avatar_url"] == ""

    # Surfaces: small round avatar beside the name in web + app, with
    # upload/change/remove in «أعمالي».
    import pathlib
    root = pathlib.Path(__file__).resolve().parent
    app_js = (root / "app.js").read_text(encoding="utf-8")
    assert "function avatarHtml" in app_js and "ph-avatar" in app_js
    assert "avatarHtml(p.name, p.avatar_url)" in app_js
    # The photo sits immediately BEFORE the name (first in reading
    # order), grouped with it: card, profile header and chat list.
    assert app_js.index('class="ph-name-row"') < app_js.index('class="card-name"')
    card = app_js[app_js.index("function renderCard"):app_js.index("function renderDirectory")]
    assert card.index("avatarHtml(p.name, p.avatar_url)") < card.index('class="card-name"')
    assert 'class="ph-name-row" style="gap:12px;"' in app_js
    assert 'class="ph-name-row">${avatarHtml(c.other_name' in app_js
    assert "ph-avatar-lg" in app_js
    assert "c.photographer_avatar" in app_js
    assert 'id="dp-avatar-file"' in app_js and "dp-avatar-remove" in app_js
    assert "صورة البروفايل" in app_js
    # «أعمالي»: the photo sits after the name up top and the old
    # explanation line is gone (web + app).
    assert "بتظهر صغيرة ودائرية" not in app_js
    hero = app_js[app_js.index("لوحة تحكم المصور — ${esc(p.name)}"):]
    assert hero.index('avatarHtml(p.name, p.avatar_url, "ph-avatar-lg")') < hero.index("hero-desc")
    css = (root / "style.css").read_text(encoding="utf-8")
    assert ".ph-avatar" in css and "border-radius: 50%" in css
    assert ".ph-name-row" in css
    dart = (root.parent / "mobile-flutter" / "lib" / "main.dart").read_text(encoding="utf-8")
    assert "class PhotographerAvatar" in dart and "CircleAvatar" in dart
    # App card: avatar is the first item in the row, before the name.
    assert "Profile photo immediately before the name" in dart
    card_dart = dart[dart.index("Profile photo immediately before the name"):]
    assert card_dart.index("PhotographerAvatar(") < card_dart.index("p['name'].toString(),\n                                                  style:")
    assert "p['avatar_url']" in dart and "_data['avatar_url']" in dart
    assert "c['photographer_avatar']" in dart
    assert "_changeAvatar" in dart and "_removeAvatar" in dart
    assert "بتظهر صغيرة ودائرية" not in dart
    greeting = dart[dart.index("Profile photo right after the name in the greeting"):]
    assert greeting.index("أهلاً ${widget.user['name']}") < greeting.index("PhotographerAvatar(")
    assert "uploadImage" in dart and "ImagePicker" in dart
    pubspec = (root.parent / "mobile-flutter" / "pubspec.yaml").read_text(encoding="utf-8")
    assert "image_picker" in pubspec


def test_new_accounts_red_badge_on_accounts_square():
    # Owner: opening the accounts list once marks everything seen;
    # from then on only fresh registrations count as new.
    owner_h = auth(login("montosasa84@gmail.com", "secret123"))
    assert client.get("/api/admin/accounts", headers=owner_h).status_code == 200
    stats = client.get("/api/admin/overview", headers=owner_h).json()["stats"]
    assert stats["new_accounts"] == 0

    # Two fresh registrations -> badge counts exactly those two.
    _register("badge-new-1@kadr.test", "حساب جديد واحد")
    _register("badge-new-2@kadr.test", "حساب جديد اتنين")
    stats = client.get("/api/admin/overview", headers=owner_h).json()["stats"]
    assert stats["new_accounts"] == 2
    # Checking again does not clear it; only opening the list does.
    stats = client.get("/api/admin/overview", headers=owner_h).json()["stats"]
    assert stats["new_accounts"] == 2

    # A second admin has his own badge: seeded on first look, then
    # counts only registrations after that.
    mod_h = auth(login("acc-mod@kadr.test", "secret123"))
    assert client.get("/api/admin/accounts", headers=mod_h).status_code == 200
    assert client.get("/api/admin/overview", headers=mod_h).json()["stats"]["new_accounts"] == 0
    _register("badge-new-3@kadr.test", "حساب جديد تلاتة")
    assert client.get("/api/admin/overview", headers=mod_h).json()["stats"]["new_accounts"] == 1
    assert client.get("/api/admin/overview", headers=owner_h).json()["stats"]["new_accounts"] == 3

    # Opening the accounts list clears the badge for that admin only.
    assert client.get("/api/admin/accounts", headers=owner_h).status_code == 200
    assert client.get("/api/admin/overview", headers=owner_h).json()["stats"]["new_accounts"] == 0
    assert client.get("/api/admin/overview", headers=mod_h).json()["stats"]["new_accounts"] == 1
    assert client.get("/api/admin/accounts", headers=mod_h).status_code == 200
    assert client.get("/api/admin/overview", headers=mod_h).json()["stats"]["new_accounts"] == 0

    # Guests and regular users never see the badge data.
    assert client.get("/api/admin/overview").status_code == 401
    client_h = auth(login("client@kadr.demo", "123456"))
    assert client.get("/api/admin/overview", headers=client_h).status_code == 403

    # UI: red badge on the accounts square, web and app.
    import pathlib
    root = pathlib.Path(__file__).resolve().parent
    app_js = (root / "app.js").read_text(encoding="utf-8")
    assert "s.new_accounts" in app_js and "dash-stat-badge" in app_js
    assert 'state.adminTab === "accounts"' in app_js
    css = (root / "style.css").read_text(encoding="utf-8")
    assert ".dash-stat-badge" in css
    dart = (root.parent / "mobile-flutter" / "lib" / "main.dart").read_text(encoding="utf-8")
    assert "stats['new_accounts']" in dart and "badge:" in dart
    assert "section == 'accounts'" in dart


def test_visitors_square_updates_live_without_refresh():
    import pathlib
    root = pathlib.Path(__file__).resolve().parent
    app_js = (root / "app.js").read_text(encoding="utf-8")
    assert "refreshVisitorsLive" in app_js
    # Real-time: dashboard refreshes every 2s, heartbeat every 5s,
    # and closing/hiding the page sends a leaving ping.
    assert "setInterval(refreshVisitorsLive, 2000)" in app_js
    assert "setInterval(() => pingVisit(false), 5000)" in app_js
    assert "leaving" in app_js and "pagehide" in app_js
    assert 'api("/api/admin/visitors")' in app_js
    assert "data-live-visitors-now" in app_js
    assert "data-live-visitors-unique" in app_js
    dart = (root.parent / "mobile-flutter" / "lib" / "main.dart").read_text(encoding="utf-8")
    assert "_refreshVisitorsLive" in dart
    assert "Timer.periodic(const Duration(seconds: 2)" in dart
    assert "Timer.periodic(const Duration(seconds: 5)" in dart
    assert "leaving" in dart
    assert "/api/admin/visitors" in dart


def test_welcome_email_on_registration(monkeypatch):
    # Not configured by default: registration works and nothing is sent.
    for var in ("KADR_SMTP_HOST", "KADR_SMTP_USER", "KADR_SMTP_PASSWORD"):
        monkeypatch.delenv(var, raising=False)
    assert server.welcome_email_configured() is False
    assert server.send_welcome_email("زائر", "nobody@example.com", "client") is False

    # Message content: Arabic welcome, name, role-specific text, site link.
    monkeypatch.setenv("KADR_SMTP_USER", "hello@kadr.example")
    msg = server.build_welcome_email("سارة", "sara@example.com", "photographer")
    assert msg["To"] == "sara@example.com"
    assert "كادر" in msg["Subject"]
    body = msg.get_body(("plain",)).get_content()
    assert "سارة" in body and "مصور" in body
    assert "kadrplatform.pythonanywhere.com" in body
    html = msg.get_body(("html",)).get_content()
    assert 'dir="rtl"' in html and "أهلًا بيك في كادر" in html

    # Registration queues exactly one welcome email for the new account.
    queued = []
    monkeypatch.setattr(
        server, "queue_welcome_email",
        lambda name, email, role, code="": queued.append((name, email, role)),
    )
    res = client.post("/api/auth/register", json={
        "name": "عميل ترحيب", "email": "welcome-client@example.com",
        "password": "secret123", "role": "client", "phone": "01001234567",
        "country": "EG",
    })
    assert res.status_code == 200, res.text
    assert queued == [("عميل ترحيب", "welcome-client@example.com", "client")]

    # SMTP failure never breaks sending/registration flow.
    monkeypatch.setenv("KADR_SMTP_HOST", "127.0.0.1")
    monkeypatch.setenv("KADR_SMTP_PORT", "9")
    monkeypatch.setenv("KADR_SMTP_PASSWORD", "x")
    assert server.welcome_email_configured() is True
    assert server.send_welcome_email("سارة", "sara@example.com", "client") is False
    monkeypatch.setenv("KADR_WELCOME_EMAIL", "0")
    assert server.welcome_email_configured() is False


def test_yellow_cooperative_badge_for_visitors_and_photographers():
    # Visitor earns «زائر متعاون» after 5 friends register with the code.
    res = client.post("/api/auth/register", json={
        "name": "زائر دعوة", "email": "invite-visitor@example.com",
        "password": "secret123", "role": "client", "phone": "01001110001",
        "country": "EG",
    })
    assert res.status_code == 200, res.text
    visitor = res.json()["user"]
    assert visitor["referral_code"].startswith("KADR-")
    assert visitor["cooperative"] is False
    assert visitor["cooperative_label"] == "زائر متعاون"
    for i in range(5):
        r = client.post("/api/auth/register", json={
            "name": f"صديق زائر {i}", "email": f"invite-vfriend{i}@example.com",
            "password": "secret123", "role": "client",
            "phone": f"0100111001{i}", "country": "EG",
            "referral_code": visitor["referral_code"].lower(),
        })
        assert r.status_code == 200, r.text
    me = client.get("/api/auth/me", headers=auth(res.json()["token"])).json()["user"]
    assert me["referral_count"] == 5 and me["cooperative"] is True
    assert me["cooperative_label"] == "زائر متعاون"

    # Photographer earns «مصور متعاون» the same way, shown on the card.
    res = client.post("/api/auth/register", json={
        "name": "مصور دعوة", "email": "invite-photographer@example.com",
        "password": "secret123", "role": "photographer", "phone": "01001110002",
        "country": "EG", "national_id": "29801011234567",
        "specialties": ["portrait"], "city": "القاهرة",
    })
    assert res.status_code == 200, res.text
    photographer = res.json()["user"]
    assert photographer["cooperative_label"] == "مصور متعاون"
    for i in range(5):
        r = client.post("/api/auth/register", json={
            "name": f"صديق مصور {i}", "email": f"invite-pfriend{i}@example.com",
            "password": "secret123", "role": "client",
            "phone": f"0100111002{i}", "country": "EG",
            "referral_code": photographer["referral_code"],
        })
        assert r.status_code == 200, r.text
    card = client.get(
        f"/api/photographers/{photographer['photographer_id']}").json()["photographer"]
    assert card["cooperative"] is True
    assert card["cooperative_label"] == "مصور متعاون"
    assert card["referral_count"] == 5

    # Welcome email carries the code, invite link and yellow-badge promise
    # for both roles.
    for role, label in (("client", "زائر متعاون"), ("photographer", "مصور متعاون")):
        msg = server.build_welcome_email("سارة", "sara@example.com", role, "KADR-ABC123")
        body = msg.get_body(("plain",)).get_content()
        assert "KADR-ABC123" in body and "?ref=KADR-ABC123" in body
        assert "الصفرا" in body and label in body

    # Web + app surfaces exist.
    import pathlib
    root = pathlib.Path(__file__).resolve().parent.parent
    app_js = (root / "web-backend" / "app.js").read_text(encoding="utf-8")
    index = (root / "web-backend" / "index.html").read_text(encoding="utf-8")
    dart = (root / "mobile-flutter" / "lib" / "main.dart").read_text(encoding="utf-8")
    assert "coopBadge(p.cooperative" in app_js
    assert "other_cooperative" in app_js and "author_cooperative" in app_js
    assert "reg-referral-code" in index and "drawer-invite-btn" in index
    assert "CooperativeBadge" in dart and "_referralCode" in dart


def test_welcome_support_message_and_email_tool_on_registration():
    # New photographer: welcome lands in their support thread
    # automatically, with the invite code and the yellow-badge promise,
    # and shows as one unread reply (red dot) until opened.
    res = client.post("/api/auth/register", json={
        "name": "مصور ترحيب", "email": "welcome-support-photo@example.com",
        "password": "secret123", "role": "photographer",
        "phone": "01001112233", "country": "EG",
        "national_id": "29801019876543", "specialties": ["portrait"],
        "city": "القاهرة",
    })
    assert res.status_code == 200, res.text
    token = res.json()["token"]
    code = res.json()["user"]["referral_code"]
    assert client.get("/api/support/unread", headers=auth(token)).json()["unread"] == 1
    conv = client.get("/api/support/conversation", headers=auth(token)).json()
    assert conv["conversation"]["contact_email"] == "welcome-support-photo@example.com"
    assert len(conv["messages"]) == 1
    body = conv["messages"][0]["body"]
    assert conv["messages"][0]["sender_type"] == "admin"
    assert "أهلًا بيك في كادر" in body and "مصور ترحيب" in body
    assert code in body and f"?ref={code}" in body and "مصور متعاون" in body
    # Opening the chat clears the red dot.
    assert client.get("/api/support/unread", headers=auth(token)).json()["unread"] == 0

    # New visitor gets the visitor wording.
    res = client.post("/api/auth/register", json={
        "name": "زائر ترحيب", "email": "welcome-support-client@example.com",
        "password": "secret123", "role": "client", "phone": "01001112244",
        "country": "EG",
    })
    assert res.status_code == 200, res.text
    conv = client.get("/api/support/conversation",
                      headers=auth(res.json()["token"])).json()
    assert "زائر متعاون" in conv["messages"][0]["body"]

    # Site tool for existing accounts: admin re-sends the welcome from
    # the accounts list; ordinary users and guests cannot.
    admin = login("admin@kadr.demo", "admin123")
    uid = res.json()["user"]["id"]
    assert client.post(f"/api/admin/support/welcome/{uid}").status_code == 401
    assert client.post(f"/api/admin/support/welcome/{uid}",
                       headers=auth(res.json()["token"])).status_code == 403
    out = client.post(f"/api/admin/support/welcome/{uid}",
                      headers=auth(admin)).json()
    assert out["ok"] is True and out["support_sent"] is True
    assert out["email_configured"] is False  # no SMTP in tests
    conv = client.get("/api/support/conversation",
                      headers=auth(res.json()["token"])).json()
    assert len(conv["messages"]) == 2
    assert client.post("/api/admin/support/welcome/999999",
                       headers=auth(admin)).status_code == 404

    # Web surface: welcome button in the accounts list.
    import pathlib
    root = pathlib.Path(__file__).resolve().parent.parent
    app_js = (root / "web-backend" / "app.js").read_text(encoding="utf-8")
    assert "data-adm-welcome-a" in app_js
    assert "/api/admin/support/welcome/" in app_js

def test_welcome_channel_choice_email_support_or_both(monkeypatch):
    # Owner 2026-12-31: when sending a welcome, choose email, support
    # message, or both; only the chosen channel is used.
    import server as srv
    queued = []
    monkeypatch.setattr(srv, "queue_welcome_email",
                        lambda *a: queued.append(a))
    res = client.post("/api/auth/register", json={
        "name": "قناة ترحيب", "email": "welcome-channel@example.com",
        "password": "secret123", "role": "client", "phone": "01001112255",
        "country": "EG",
    })
    assert res.status_code == 200, res.text
    token = res.json()["token"]
    uid = res.json()["user"]["id"]
    admin = login("admin@kadr.demo", "admin123")
    queued.clear()  # registration welcome is not under test here

    def support_count():
        conv = client.get("/api/support/conversation",
                          headers=auth(token)).json()
        return len(conv["messages"])

    before = support_count()
    # Email only: no new support message, email queued once.
    out = client.post(f"/api/admin/support/welcome/{uid}",
                      json={"channel": "email"},
                      headers=auth(admin)).json()
    assert out["channel"] == "email" and out["support_sent"] is False
    assert support_count() == before and len(queued) == 1
    # Support only: one new support message, no email queued.
    out = client.post(f"/api/admin/support/welcome/{uid}",
                      json={"channel": "support"},
                      headers=auth(admin)).json()
    assert out["channel"] == "support" and out["support_sent"] is True
    assert support_count() == before + 1 and len(queued) == 1
    # Both: support message plus email.
    out = client.post(f"/api/admin/support/welcome/{uid}",
                      json={"channel": "both"},
                      headers=auth(admin)).json()
    assert out["channel"] == "both" and out["support_sent"] is True
    assert support_count() == before + 2 and len(queued) == 2
    # No body keeps the old behaviour (both), bad channel rejected.
    out = client.post(f"/api/admin/support/welcome/{uid}",
                      headers=auth(admin)).json()
    assert out["channel"] == "both"
    assert client.post(f"/api/admin/support/welcome/{uid}",
                       json={"channel": "whatsapp"},
                       headers=auth(admin)).status_code == 400
    # Web surface: three choices in the modal, channel sent to API.
    import pathlib
    root = pathlib.Path(__file__).resolve().parent
    app_js = (root / "app.js").read_text(encoding="utf-8")
    index = (root / "index.html").read_text(encoding="utf-8")
    for needle in ('data-welcome-channel="email"',
                   'data-welcome-channel="support"',
                   'data-welcome-channel="both"',
                   "على الإيميل بس", "رسالة دعم بس", "على الاتنين"):
        assert needle in index
    assert "welcome-channel-modal" in app_js
    assert "body: { channel }" in app_js
    sw = (root / "sw.js").read_text(encoding="utf-8")
    assert 'CACHE_NAME = "kadr-v80"' in sw




def test_welcome_messages_show_cairo_send_date_and_time():
    # Owner 2026-12-31: add the send date/time (Cairo) to the welcome
    # in both channels — email text + HTML and the support welcome.
    import re
    from datetime import datetime
    import server as srv
    fixed = datetime(2026, 12, 31, 18, 35, tzinfo=srv.CAIRO_TZ)
    assert srv.welcome_sent_stamp(fixed) == (
        "🕐 اتبعتت يوم الخميس 31 ديسمبر 2026، "
        "الساعة 6:35 مساءً بتوقيت القاهرة.")
    morning = datetime(2027, 1, 1, 0, 5, tzinfo=srv.CAIRO_TZ)
    assert "الساعة 12:05 صباحًا" in srv.welcome_sent_stamp(morning)
    pattern = re.compile(
        r"اتبعتت يوم \S+ \d{1,2} \S+ \d{4}، الساعة \d{1,2}:\d{2} "
        r"(صباحًا|مساءً) بتوقيت القاهرة")
    msg = srv.build_welcome_email("سارة", "sara@example.com", "client",
                                  "KADR-ABC123")
    text = msg.get_body(("plain",)).get_content()
    html = msg.get_body(("html",)).get_content()
    assert pattern.search(text), text
    assert pattern.search(html), html
    body = srv.welcome_support_body("سارة", "client", "KADR-ABC123")
    assert pattern.search(body), body


def test_welcome_email_anti_spam_headers(monkeypatch):
    # Owner 2026-12-31: welcome mail landed in spam — plain subject
    # (no emoji) plus Date / Message-ID / Reply-To headers, while the
    # text + HTML bodies keep the Cairo send stamp.
    import re
    from email.utils import parseaddr, parsedate_to_datetime

    import server as srv

    monkeypatch.setenv("KADR_SMTP_FROM", "kadrplatform@gmail.com")
    monkeypatch.setenv("KADR_SMTP_USER", "kadrplatform@gmail.com")
    monkeypatch.setenv("KADR_SMTP_FROM_NAME", "كادر")
    msg = srv.build_welcome_email("سارة", "sara@example.com", "client",
                                  "KADR-ABC123")
    assert str(msg["Subject"]) == "أهلًا بيك في كادر"
    assert "🎉" not in str(msg["Subject"])
    assert parseaddr(str(msg["Reply-To"]))[1] == "kadrplatform@gmail.com"
    assert parsedate_to_datetime(str(msg["Date"])) is not None
    message_id = str(msg["Message-ID"])
    assert message_id.startswith("<") and message_id.endswith("@gmail.com>")
    stamp = re.compile(r"اتبعتت يوم .+ بتوقيت القاهرة")
    assert stamp.search(msg.get_body(("plain",)).get_content())
    assert stamp.search(msg.get_body(("html",)).get_content())


def test_advanced_filters_moved_from_directory_to_dashboard():
    # Owner 2026-12-31: «مش عاوزها هنا عاوزها في الداش بورد» — the
    # advanced filters (area/price/rating/verified/alert) must not render
    # on the photographers page; they live in the admin dashboard and
    # filter the dashboard photographers list there.
    import pathlib
    root = pathlib.Path(__file__).resolve().parent
    app_js = (root / "app.js").read_text(encoding="utf-8")
    directory = app_js.split("function renderDirectory() {", 1)[1].split(
        "function renderProfile(", 1)[0]
    for needle in ('id="area-filter"', 'id="min-price-filter"',
                   'id="max-price-filter"', 'id="min-rating-filter"',
                   'id="verified-only-filter"', 'id="save-alert-btn"',
                   "filters-advanced", "advancedFiltersHtml"):
        assert needle not in directory, needle
    # Basic search stays on the photographers page.
    for needle in ('id="search-input"', 'id="country-filter"',
                   'id="city-filter"', 'id="sort-select"', "category-strip"):
        assert needle in directory, needle
    admin = app_js.split("function renderAdmin() {", 1)[1]
    assert "فلاتر البحث المتقدمة" in admin
    assert "advancedFiltersHtml(d.photographers)" in admin
    assert "bindAdvancedFilters(renderAdmin)" in admin
    assert "adminFilteredPhotographers" in admin
    # The controls themselves still exist exactly once (in the helper).
    for needle in ('id="area-filter"', 'id="min-price-filter"',
                   'id="max-price-filter"', 'id="min-rating-filter"',
                   'id="verified-only-filter"', 'id="save-alert-btn"'):
        assert app_js.count(needle) == 1, needle
    # Cache bumped so returning visitors get the moved filters.
    sw = (root / "sw.js").read_text(encoding="utf-8")
    assert 'CACHE_NAME = "kadr-v80"' in sw
    assert '"./app.js?v=68"' in sw


def test_new_photographer_alert_saved_on_total_accounts_square():
    # Owner 2026-12-31: «خليه يحفظة علي اجمالي الحسابات» — the
    # «نبّهني بمصور جديد» alert is saved from the إجمالي الحسابات
    # square in the admin dashboard, not from the advanced filters.
    import pathlib
    root = pathlib.Path(__file__).resolve().parent
    app_js = (root / "app.js").read_text(encoding="utf-8")
    # The button no longer lives in the advanced-filters helper.
    helper = app_js.split("function advancedFiltersHtml(", 1)[1].split(
        "function bindAdvancedFilters(", 1)[0]
    assert 'id="save-alert-btn"' not in helper
    assert "نبّهني بمصور جديد" not in helper
    # It lives exactly once, in the accounts pane opened from the
    # إجمالي الحسابات square, with a «تنبيهاتي» shortcut beside it.
    assert app_js.count('id="save-alert-btn"') == 1
    accounts = app_js.split("const accountsPane = `", 1)[1].split(
        "const visitorsPane", 1)[0]
    assert 'id="save-alert-btn"' in accounts
    assert "نبّهني بمصور جديد هنا" in accounts
    assert 'id="accounts-alerts-btn"' in accounts
    # The square itself carries the alert hint.
    assert app_js.count("dash-stat-alert-hint") >= 2
    assert "🔔 نبّهني بمصور جديد" in app_js
    # Buttons are bound in the admin render to the existing handlers.
    assert 'getElementById("save-alert-btn")?.addEventListener("click", saveCurrentAlert)' in app_js
    assert 'getElementById("accounts-alerts-btn")?.addEventListener("click", openAlerts)' in app_js
    # Cache bumped so returning visitors get the moved alert.
    sw = (root / "sw.js").read_text(encoding="utf-8")
    assert 'CACHE_NAME = "kadr-v80"' in sw
    assert '"./app.js?v=68"' in sw


def test_support_compose_text_clear_in_light_and_dark():
    # Owner 2026-12-31: «الخط لونه مش واضح في بوكس الكتابة في الدعم».
    # The support/chat textarea had no background of its own, so it kept
    # the browser's white box while inheriting the theme text color —
    # near-white text on white in dark mode. It must use theme colors.
    import pathlib
    root = pathlib.Path(__file__).resolve().parent
    css = (root / "style.css").read_text(encoding="utf-8")
    compose = css.split(".support-compose textarea {", 1)[1].split("}", 1)[0]
    assert "background: var(--surface-subtle)" in compose
    assert "color: var(--text)" in compose
    assert "caret-color: var(--accent)" in compose
    assert ".support-compose textarea::placeholder" in css
    assert "color: var(--text-secondary); opacity: 1" in css
    # Both themes define the variables the box now relies on.
    assert css.count("--surface-subtle:") == 2
    assert css.count("--text:") == 2
    # Cache bumped so returning visitors get the clearer box.
    sw = (root / "sw.js").read_text(encoding="utf-8")
    assert 'CACHE_NAME = "kadr-v80"' in sw
    assert '"./style.css?v=50"' in sw


def test_photographer_qr_code_auto_generated_and_profile_button():
    # Owner 2026-12-31: every photographer gets a QR code (باركود) that
    # scanning opens their profile; generated automatically when the
    # account is created, shown from a button on the profile.
    res = client.post(
        "/api/auth/register",
        json={
            "name": "مصور الباركود",
            "email": "qr-photographer@example.com",
            "password": "secret123",
            "role": "photographer",
            "phone": "01098765432",
            "national_id": "29001011234999",
            "specialty": "weddings",
            "city": "القاهرة",
        },
    )
    assert res.status_code == 200, res.text
    photographer_id = res.json()["user"]["photographer_id"]
    assert photographer_id

    # The QR exists immediately after account creation, no setup step.
    profile = client.get(f"/api/photographers/{photographer_id}").json()["photographer"]
    assert profile["qr_url"] == f"/api/photographers/{photographer_id}/qr.svg"
    qr = client.get(profile["qr_url"])
    assert qr.status_code == 200
    assert qr.headers["content-type"].startswith("image/svg+xml")
    assert b"<svg" in qr.content

    # Existing photographers have one too; unknown ids 404.
    assert client.get("/api/photographers/youssef-mansoury/qr.svg").status_code == 200
    assert client.get("/api/photographers/no-such-id/qr.svg").status_code == 404

    # Profile button + modal on the website; cache bumped.
    import pathlib
    root = pathlib.Path(__file__).resolve().parent
    app_js = (root / "app.js").read_text(encoding="utf-8")
    assert "data-qr-profile" in app_js and "الباركود" in app_js
    assert "/qr.svg" in app_js and 'openModal("qr-modal")' in app_js
    index = (root / "index.html").read_text(encoding="utf-8")
    assert 'id="qr-modal"' in index and 'id="qr-profile-img"' in index
    assert "تنزيل الباركود" in index
    sw = (root / "sw.js").read_text(encoding="utf-8")
    assert 'CACHE_NAME = "kadr-v80"' in sw
    assert '"./app.js?v=68"' in sw


def test_app_qr_barcode_download_button_saves_png():
    # Owner 2027-01-01: the app QR dialog had share only, no download.
    # Both QR dialogs (photographer profile + own dashboard) now have
    # «تنزيل الباركود», rendering a PNG locally and saving it through
    # the native side into Downloads (Android) / share sheet (iOS).
    import pathlib
    root = pathlib.Path(__file__).resolve().parent.parent
    dart = (root / "mobile-flutter" / "lib" / "main.dart").read_text(encoding="utf-8")
    assert dart.count("تنزيل الباركود") >= 2
    assert "downloadQrBarcode" in dart and "QrPainter" in dart
    assert "toImageData(1024" in dart and "'saveImage'" in dart
    assert "kadr-qr-" in dart and "تم تنزيل الباركود في التنزيلات" in dart
    kotlin = (root / "mobile-flutter" / "android" / "app" / "src" / "main"
              / "kotlin" / "com" / "kadr" / "kadr_app"
              / "MainActivity.kt").read_text(encoding="utf-8")
    assert '"saveImage"' in kotlin and "MediaStore.Downloads" in kotlin
    manifest = (root / "mobile-flutter" / "android" / "app" / "src" / "main"
                / "AndroidManifest.xml").read_text(encoding="utf-8")
    assert "WRITE_EXTERNAL_STORAGE" in manifest and 'maxSdkVersion="28"' in manifest
    swift = (root / "mobile-flutter" / "ios" / "Runner"
             / "AppDelegate.swift").read_text(encoding="utf-8")
    assert '"saveImage"' in swift


def test_five_colour_strength_badge_levels():
    # Five colours only, weakest to strongest, by successful invite signups.
    cases = [
        (0, 0, "", "زائر متعاون", 5, 5),
        (4, 0, "", "زائر متعاون", 5, 1),
        (5, 1, "yellow", "زائر متعاون", 10, 5),
        (9, 1, "yellow", "زائر متعاون", 10, 1),
        (10, 2, "green", "زائر نشيط", 20, 10),
        (19, 2, "green", "زائر نشيط", 20, 1),
        (20, 3, "blue", "زائر مؤثر", 50, 30),
        (49, 3, "blue", "زائر مؤثر", 50, 1),
        (50, 4, "purple", "زائر قوي", 100, 50),
        (99, 4, "purple", "زائر قوي", 100, 1),
        (100, 5, "gold", "زائر أسطورة", None, 0),
        (250, 5, "gold", "زائر أسطورة", None, 0),
    ]
    for count, level, color, label, next_goal, remaining in cases:
        info = server.cooperative_info_from_count(count, "client")
        assert info["cooperative_level"] == level, (count, info)
        assert info["cooperative_color"] == color, (count, info)
        assert info["cooperative"] is (level > 0)
        assert info["cooperative_label"] == label
        assert info["referral_next_goal"] == next_goal
        assert info["referral_remaining"] == remaining
    assert server.cooperative_info_from_count(100, "photographer")[
        "cooperative_label"] == "مصور أسطورة"
    assert [t["color"] for t in server.BADGE_TIERS] == [
        "yellow", "green", "blue", "purple", "gold"]

    # End to end: crossing 5 -> 10 turns yellow into green on /me.
    res = client.post("/api/auth/register", json={
        "name": "زائر مستويات", "email": "levels-visitor@example.com",
        "password": "secret123", "role": "client", "phone": "01001119901",
        "country": "EG",
    })
    assert res.status_code == 200, res.text
    code = res.json()["user"]["referral_code"]
    token = res.json()["token"]
    for i in range(10):
        r = client.post("/api/auth/register", json={
            "name": f"صديق مستويات {i}",
            "email": f"levels-friend{i}@example.com",
            "password": "secret123", "role": "client",
            "phone": f"0100111991{i}", "country": "EG",
            "referral_code": code,
        })
        assert r.status_code == 200, r.text
        if i == 4:
            me = client.get("/api/auth/me", headers=auth(token)).json()["user"]
            assert me["cooperative_color"] == "yellow"
            assert me["cooperative_level"] == 1
    me = client.get("/api/auth/me", headers=auth(token)).json()["user"]
    assert me["referral_count"] == 10
    assert me["cooperative_color"] == "green"
    assert me["cooperative_color_label"] == "أخضر"
    assert me["cooperative_label"] == "زائر نشيط"
    assert me["referral_next_goal"] == 20 and me["referral_remaining"] == 10

    # Website surfaces carry the colour; cache bumped.
    import pathlib
    root = pathlib.Path(__file__).resolve().parent
    app_js = (root / "app.js").read_text(encoding="utf-8")
    css = (root / "style.css").read_text(encoding="utf-8")
    for color in ("yellow", "green", "blue", "purple", "gold"):
        assert f"badge-{color}" in css
        assert color in app_js
    assert "cooperative_color" in app_js
    assert "other_cooperative_color" in app_js
    assert "author_cooperative_color" in app_js
    sw = (root / "sw.js").read_text(encoding="utf-8")
    assert 'CACHE_NAME = "kadr-v80"' in sw


def test_photographer_portfolio_video_beside_photos():
    """A photographer can upload a video and it sits in the gallery
    beside the photos, labelled as a video end to end."""
    token = login("youssef@kadr.demo", "123456")

    # Upload a small MP4: accepted, reported as video.
    up = client.post(
        "/api/upload", headers=auth(token),
        files={"file": ("clip.mp4", b"\x00\x00\x00\x18ftypmp42" + b"0" * 64, "video/mp4")},
    )
    assert up.status_code == 200, up.text
    assert up.json()["media_type"] == "video"
    assert up.json()["url"].endswith(".mp4")

    # Add it to the portfolio next to the existing photos.
    res = client.post("/api/me/portfolio", headers=auth(token), json={
        "image_url": up.json()["url"], "title": "فيديو من شغلي",
        "media_type": up.json()["media_type"],
    })
    assert res.status_code == 200, res.text
    items = res.json()["photographer"]["portfolio"]
    video = next(it for it in items if it["title"] == "فيديو من شغلي")
    assert video["media_type"] == "video"
    assert any(it["media_type"] == "photo" for it in items)

    # Public profile carries it too, still labelled video.
    pub = client.get("/api/photographers/youssef-mansoury").json()["photographer"]
    assert any(it["media_type"] == "video" for it in pub["portfolio"])

    # Extension is the truth: a photo cannot be labelled a video.
    res = client.post("/api/me/portfolio", headers=auth(token), json={
        "image_url": "./uploads/fake.jpg", "title": "مش فيديو", "media_type": "video",
    })
    item = next(it for it in res.json()["photographer"]["portfolio"] if it["title"] == "مش فيديو")
    assert item["media_type"] == "photo"
    client.delete(f"/api/me/portfolio/{item['id']}", headers=auth(token))

    # Oversized video and unsupported types are refused.
    big = client.post(
        "/api/upload", headers=auth(token),
        files={"file": ("big.mp4", b"0" * (50 * 1024 * 1024 + 1), "video/mp4")},
    )
    assert big.status_code == 400
    bad = client.post(
        "/api/upload", headers=auth(token),
        files={"file": ("clip.avi", b"0" * 16, "video/x-msvideo")},
    )
    assert bad.status_code == 400

    # Website surfaces: upload accepts video, gallery + lightbox play
    # it, cache bumped so the new UI shows right away.
    import pathlib
    root = pathlib.Path(__file__).resolve().parent
    app_js = (root / "app.js").read_text(encoding="utf-8")
    index = (root / "index.html").read_text(encoding="utf-8")
    assert "video/mp4" in app_js and "isVideoItem" in app_js
    assert "lightbox-video" in app_js and "lightbox-video" in index
    assert "رفع صورة أو فيديو إلى معرض أعمالك" in app_js
    assert 'CACHE_NAME = "kadr-v80"' in (root / "sw.js").read_text(encoding="utf-8")

    # Clean up so later tests see the seeded gallery unchanged.
    client.delete(f"/api/me/portfolio/{video['id']}", headers=auth(token))


# --- Attack / abuse protection (rate limits, lockout, headers) ---

@pytest.fixture(autouse=True)
def _clear_security_buckets():
    """Each test starts with clean rate-limit / lockout buckets."""
    server._rate_buckets.clear()
    server._login_failures.clear()
    yield
    server._rate_buckets.clear()
    server._login_failures.clear()


def test_security_headers_and_no_api_docs():
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.headers["x-content-type-options"] == "nosniff"
    assert res.headers["x-frame-options"] == "SAMEORIGIN"
    assert "frame-ancestors 'self'" in res.headers["content-security-policy"]
    assert "geolocation=(self)" in res.headers["permissions-policy"]
    # Interactive docs / OpenAPI map are not exposed.
    assert client.get("/docs").status_code == 404
    assert client.get("/openapi.json").status_code == 404
    assert client.get("/.env").status_code == 404
    # CORS no longer allows every origin.
    res = client.get("/api/health", headers={"Origin": "https://evil.example"})
    assert res.headers.get("access-control-allow-origin") != "*"


def test_rate_limit_blocks_hammering_with_retry_after(monkeypatch):
    monkeypatch.setitem(server.RATE_LIMITS, "api_read", (3, 60))
    for _ in range(3):
        assert client.get("/api/photographers").status_code == 200
    res = client.get("/api/photographers")
    assert res.status_code == 429
    assert int(res.headers["retry-after"]) >= 1
    assert res.headers["x-content-type-options"] == "nosniff"
    # Health checks stay available while a visitor is limited.
    assert client.get("/api/health").status_code == 200


def test_register_and_booking_have_tight_limits(monkeypatch):
    monkeypatch.setitem(server.RATE_LIMITS, "register", (2, 3600))
    payload = {"name": "زائر", "email": "not-an-email", "password": "secret123",
               "phone": "01055551234", "role": "client"}
    assert client.post("/api/auth/register", json=payload).status_code == 400
    assert client.post("/api/auth/register", json=payload).status_code == 400
    assert client.post("/api/auth/register", json=payload).status_code == 429

    server._rate_buckets.clear()
    monkeypatch.setitem(server.RATE_LIMITS, "booking", (1, 3600))
    booking = {"photographer_id": "nope", "package_name": "x", "price_egp": 0,
               "client_name": "زائر", "client_phone": "01055551234",
               "booking_date": future()}
    assert client.post("/api/bookings", json=booking).status_code == 404
    assert client.post("/api/bookings", json=booking).status_code == 429


def test_login_lockout_after_repeated_failures():
    for _ in range(server.LOGIN_MAX_FAILURES):
        res = client.post("/api/auth/login",
                          json={"email": "client@kadr.demo", "password": "wrong"})
        assert res.status_code == 401
    # Even the correct password is refused until the lockout passes.
    res = client.post("/api/auth/login",
                      json={"email": "client@kadr.demo", "password": "123456"})
    assert res.status_code == 429
    assert int(res.headers["retry-after"]) >= 1
    # A different account from the same visitor is not locked out.
    res = client.post("/api/auth/login",
                      json={"email": "youssef@kadr.demo", "password": "123456"})
    assert res.status_code == 200


def test_oversized_body_rejected_before_processing():
    res = client.post(
        "/api/bookings",
        content=b'{"photographer_id": "' + b"x" * (1024 * 1024) + b'"}',
        headers={"Content-Type": "application/json"},
    )
    assert res.status_code == 413


def test_visitor_fingerprint_never_stores_raw_ip():
    scope = {"client": ("203.0.113.77", 12345), "headers": []}
    fingerprint = server.visitor_fingerprint(scope)
    assert "203.0.113.77" not in fingerprint
    client.get("/api/photographers")
    assert all("testclient" not in key for key in server._rate_buckets)


def test_account_presence_online_and_last_seen_admin_only():
    owner_h = auth(login("montosasa84@gmail.com", "secret123"))
    user = _register("presence@kadr.test", "مستخدم الحضور")
    user_h = auth(user["token"])
    # Authenticated activity marks the account online for admins.
    assert client.get("/api/auth/me", headers=user_h).status_code == 200
    accounts = client.get("/api/admin/accounts", headers=owner_h).json()["accounts"]
    row = next(a for a in accounts if a["email"] == "presence@kadr.test")
    assert row["online"] is True and row["last_seen_at"]
    # Backdate activity: offline, with the last-seen time preserved.
    with server.get_db() as conn:
        conn.execute("UPDATE users SET last_seen_at = ? WHERE email = ?",
                     ("2026-01-01T10:00:00+00:00", "presence@kadr.test"))
    accounts = client.get("/api/admin/accounts", headers=owner_h).json()["accounts"]
    row = next(a for a in accounts if a["email"] == "presence@kadr.test")
    assert row["online"] is False
    assert row["last_seen_at"] == "2026-01-01T10:00:00+00:00"
    # Signed-in visitor heartbeat refreshes presence again.
    res = client.post("/api/visit", json={
        "visitor_id": "presencevisitor123456", "source": "app", "new_visit": False,
    }, headers=user_h)
    assert res.status_code == 200, res.text
    accounts = client.get("/api/admin/accounts", headers=owner_h).json()["accounts"]
    row = next(a for a in accounts if a["email"] == "presence@kadr.test")
    assert row["online"] is True
    # Presence never leaks to regular users or guests.
    assert client.get("/api/admin/accounts", headers=user_h).status_code == 403
    assert client.get("/api/admin/accounts").status_code == 401
    me = client.get("/api/auth/me", headers=user_h).json()["user"]
    assert "last_seen_at" not in me and "online" not in me
    # UI: presence pill in the admin accounts list.
    app_js = client.get("/app.js").text
    assert "presenceHtml" in app_js and "أونلاين" in app_js and "أوف" in app_js


def test_review_client_only_not_self_no_duplicates():
    detail = client.get("/api/photographers/youssef-mansoury").json()["photographer"]
    before = detail["review_count"]
    # Guest must sign in first.
    res = client.post("/api/photographers/youssef-mansoury/reviews",
                      json={"author": "زائر", "rating": 5, "comment": "رائع"})
    assert res.status_code == 401
    # Registered client can rate; rating again updates, no duplicate.
    reg = client.post("/api/auth/register", json={
        "name": "عميل التقييم", "email": "review-client@example.com",
        "password": "secret123", "role": "client", "phone": "01055550000"})
    assert reg.status_code == 200, reg.text
    token = reg.json()["token"]
    for rating in (5, 4):
        res = client.post("/api/photographers/youssef-mansoury/reviews",
                          json={"author": "عميل التقييم", "rating": rating, "comment": "تجربة"},
                          headers=auth(token))
        assert res.status_code == 200, res.text
    assert res.json()["photographer"]["review_count"] == before + 1
    # Photographer cannot rate themselves.
    own = login("youssef@kadr.demo", "123456")
    res = client.post("/api/photographers/youssef-mansoury/reviews",
                      json={"author": "يوسف", "rating": 5, "comment": "أنا"},
                      headers=auth(own))
    assert res.status_code == 400


def test_permanent_delete_account_with_support_chat_alerts_and_booking():
    # Owner session (created by earlier tests in a full run).
    res = client.post("/api/auth/login", json={
        "email": "montosasa84@gmail.com", "password": "secret123"})
    if res.status_code != 200:
        res = client.post("/api/auth/register", json={
            "name": "المالك", "email": "montosasa84@gmail.com",
            "password": "secret123", "role": "client", "phone": "01000000001"})
    assert res.status_code == 200, res.text
    owner_h = auth(res.json()["token"])

    # A photographer: registration alone gives them a welcome support
    # conversation, which used to block permanent deletion (FK error
    # shown as «حدث خطأ غير متوقع»).
    victim = client.post("/api/auth/register", json={
        "name": "Monto", "email": "perm-delete@kadr.test",
        "password": "secret123", "role": "photographer", "phone": "01055551237",
        "national_id": "29001011234006",
        "specialty": "weddings", "country": "EG", "city": "القاهرة",
    })
    assert victim.status_code == 200, victim.text
    victim_h = auth(victim.json()["token"])
    pid = client.get("/api/me/photographer", headers=victim_h).json()["photographer"]["id"]

    # A client who books, chats with the photographer and saves an alert.
    guest = client.post("/api/auth/register", json={
        "name": "عميل الحذف النهائي", "email": "perm-delete-client@kadr.test",
        "password": "secret123", "role": "client", "phone": "01055551238",
    })
    assert guest.status_code == 200, guest.text
    guest_h = auth(guest.json()["token"])
    booking = client.post("/api/bookings", json={
        "photographer_id": pid, "package_name": "طلب حجز مخصص", "price_egp": 0,
        "client_name": "عميل الحذف النهائي", "client_phone": "01055551238",
        "booking_date": future(),
    }, headers=guest_h)
    assert booking.status_code == 200, booking.text
    conv = client.post("/api/chat/start", json={"photographer_id": pid}, headers=guest_h)
    assert conv.status_code == 200, conv.text
    conv_id = conv.json()["conversation"]["id"]
    assert client.post(f"/api/chat/conversations/{conv_id}/messages",
                       json={"body": "أهلاً"}, headers=guest_h).status_code == 200
    assert client.post("/api/alerts", json={
        "country": "EG", "city": "القاهرة", "area": "", "specialty": "weddings",
    }, headers=victim_h).status_code == 200

    accounts = client.get("/api/admin/accounts", headers=owner_h).json()["accounts"]
    victim_id = next(a["id"] for a in accounts if a["email"] == "perm-delete@kadr.test")
    guest_id = next(a["id"] for a in accounts if a["email"] == "perm-delete-client@kadr.test")

    # Archive, then permanent deletion must succeed despite the welcome
    # support thread, the direct chat and the saved alert.
    assert client.delete(f"/api/admin/accounts/{victim_id}", headers=owner_h).status_code == 200
    # Temporary deletion: booking keeps the names, labelled deleted.
    overview = client.get("/api/admin/overview", headers=owner_h).json()
    temp = [b for b in overview["bookings"] if b["client_name"] == "عميل الحذف النهائي"]
    assert temp and all(b["photographer_account_deleted"] == 1 for b in temp)
    assert all(b["photographer_name"] == "Monto" for b in temp)
    res = client.delete(f"/api/admin/archive/accounts/{victim_id}", headers=owner_h)
    assert res.status_code == 200 and res.json()["deleted"] is True, res.text
    assert res.json()["preserved_bookings"] >= 1
    assert victim_id not in [a["id"] for a in
                             client.get("/api/admin/accounts", headers=owner_h).json()["accounts"]]
    # Historical booking stays as booked, with both names kept.
    overview = client.get("/api/admin/overview", headers=owner_h).json()
    anon = [b for b in overview["bookings"]
            if b["photographer_id"] is None and b["client_name"] == "عميل الحذف النهائي"]
    assert anon and all(b["photographer_name"] == "Monto" for b in anon)
    assert all(b["photographer_account_deleted"] == 2 for b in anon)
    assert all(b["client_phone"].replace(" ", "").endswith("55551238") for b in anon)
    # The client account itself is untouched and can still sign in.
    assert client.post("/api/auth/login", json={
        "email": "perm-delete-client@kadr.test", "password": "secret123"}).status_code == 200

    # Same for a client account (welcome support + chat + booking as client).
    assert client.delete(f"/api/admin/accounts/{guest_id}", headers=owner_h).status_code == 200
    overview = client.get("/api/admin/overview", headers=owner_h).json()
    temp = [b for b in overview["bookings"] if b["client_name"] == "عميل الحذف النهائي"]
    assert temp and all(b["client_account_deleted"] == 1 for b in temp)
    res = client.delete(f"/api/admin/archive/accounts/{guest_id}", headers=owner_h)
    assert res.status_code == 200 and res.json()["deleted"] is True, res.text
    overview = client.get("/api/admin/overview", headers=owner_h).json()
    kept = [b for b in overview["bookings"] if b["client_name"] == "عميل الحذف النهائي"]
    assert kept and all(b["client_phone"].replace(" ", "").endswith("55551238") for b in kept)
    assert all(b["client_account_deleted"] == 2 for b in kept)


def test_email_verification_code_flow(monkeypatch):
    sent = []
    monkeypatch.setattr(
        server, "queue_email_verification_email",
        lambda name, email, code: sent.append((email, code)),
    )
    res = client.post("/api/auth/register", json={
        "name": "عميل تأكيد", "email": "verify-client@example.com",
        "password": "secret123", "role": "client", "phone": "01007776655",
        "country": "EG",
    })
    assert res.status_code == 200, res.text
    assert res.json()["user"]["email_verified"] is False
    assert res.json()["user"]["email_verification_required"] is True
    token = res.json()["token"]
    assert len(sent) == 1 and sent[0][0] == "verify-client@example.com"
    code = sent[0][1]
    assert len(code) == 6 and code.isdigit()
    # Message carries the code.
    msg = server.build_email_verification_email("عميل تأكيد", "verify-client@example.com", code)
    assert code in msg.get_body(("plain",)).get_content()
    # Wrong code is rejected and counts an attempt; right code verifies.
    wrong = "000000" if code != "000000" else "111111"
    bad = client.post("/api/auth/email-verification/verify",
                      json={"code": wrong}, headers=auth(token))
    assert bad.status_code == 400
    ok = client.post("/api/auth/email-verification/verify",
                     json={"code": code}, headers=auth(token))
    assert ok.status_code == 200 and ok.json()["email_verified"] is True
    me = client.get("/api/auth/me", headers=auth(token)).json()["user"]
    assert me["email_verified"] is True
    # Resend after verification is a no-op; guest cannot verify.
    again = client.post("/api/auth/email-verification/resend", headers=auth(token))
    assert again.status_code == 200 and again.json()["already_verified"] is True
    assert client.post("/api/auth/email-verification/verify",
                       json={"code": code}).status_code == 401
    # Admin accounts list shows the verified flag; old/demo accounts
    # are grandfathered as verified and never locked.
    admin = login("admin@kadr.demo", "admin123")
    accounts = client.get("/api/admin/accounts", headers=auth(admin)).json()["accounts"]
    row = next(a for a in accounts if a["email"] == "verify-client@example.com")
    assert row["email_verified"] is True
    demo_row = next(a for a in accounts if a["email"] == "client@kadr.demo")
    assert demo_row["email_verified"] is True
    # A fresh unverified account can re-send after the cooldown by
    # backdating the last send, and the new code replaces the old one.
    res2 = client.post("/api/auth/register", json={
        "name": "عميل إعادة", "email": "verify-resend@example.com",
        "password": "secret123", "role": "client", "phone": "01007776656",
        "country": "EG",
    })
    token2 = res2.json()["token"]
    first_code = sent[-1][1]
    cooled = client.post("/api/auth/email-verification/resend", headers=auth(token2))
    assert cooled.status_code == 429
    with server.get_db() as conn:
        conn.execute(
            "UPDATE users SET email_verify_sent_at = '2020-01-01T00:00:00+00:00' "
            "WHERE email = 'verify-resend@example.com'")
    resent = client.post("/api/auth/email-verification/resend", headers=auth(token2))
    assert resent.status_code == 200, resent.text
    new_code = sent[-1][1]
    if new_code != first_code:
        stale = client.post("/api/auth/email-verification/verify",
                            json={"code": first_code}, headers=auth(token2))
        assert stale.status_code == 400
    done = client.post("/api/auth/email-verification/verify",
                       json={"code": new_code}, headers=auth(token2))
    assert done.status_code == 200 and done.json()["email_verified"] is True


def test_header_account_and_centered_dashboard_banner():
    import pathlib
    root = pathlib.Path(__file__).resolve().parent
    index = (root / "index.html").read_text(encoding="utf-8")
    app_js = (root / "app.js").read_text(encoding="utf-8")
    style = (root / "style.css").read_text(encoding="utf-8")
    main_dart = (root.parent / "mobile-flutter" / "lib" / "main.dart").read_text(encoding="utf-8")
    assert 'id="header-account-btn"' in index
    assert 'id="header-account-avatar"' in index
    assert 'id="header-account-name"' in index
    assert "header-account-avatar" in app_js
    assert '<div class="dash-banner"><h1 class="hero-title dash-title">لوحة تحكم المصور</h1></div>' in app_js
    assert ".dash-banner" in style and "text-align: center" in style
    # Signed in, the profile photo replaces the Kadr logo at the top
    # with the account name right after it (site + app).
    assert "brandBtn.hidden = !!state.user" in app_js
    assert "profile photo takes the Kadr logo's place" in app_js
    assert "profile photo takes the Kadr logo's place" in main_dart
    assert "ownAvatarUrl" in main_dart
    # Header text beside the icon: guests «كادر», signed in
    # «كادر - أول اسم» only, with the first name fully visible (site + app).
    assert 'id="brand-title-text">كادر</span>' in index
    assert r'const firstName = (state.user.name || "").trim().split(/\s+/)[0]' in app_js
    assert '`${tr(state.settings.brand_name || "كادر")} - ${firstName}`' in app_js
    assert r".trim().split(RegExp(r'\s+')).first" in main_dart
    assert ".header-account-name { max-width: 45vw; overflow: visible;" in style
    assert "Text(widget.brandName," in main_dart
    assert "isPhotog ? 'لوحة تحكم المصور'" in main_dart
    assert "textAlign: TextAlign.center" in main_dart


def test_photographer_profile_does_not_overflow_screen():
    import pathlib
    root = pathlib.Path(__file__).resolve().parent
    style = (root / "style.css").read_text(encoding="utf-8")
    main_dart = (root.parent / "mobile-flutter" / "lib" / "main.dart").read_text(encoding="utf-8")
    # Profile topbar buttons wrap instead of pushing the page sideways,
    # and the profile grid columns can shrink below their content.
    assert ".profile-topbar { display: flex; flex-wrap: wrap;" in style
    assert "grid-template-columns: minmax(0, 1.4fr) minmax(0, 0.85fr)" in style
    assert ".profile-hero-grid > * { min-width: 0; max-width: 100%; }" in style
    assert ".profile-view { padding: 18px 0 60px; min-width: 0; max-width: 100%; overflow-x: clip; }" in style
    assert "grid-template-columns: minmax(0, 1fr); }" in style
    # App profile name/badges wrap instead of overflowing the row.
    assert "crossAxisAlignment: WrapCrossAlignment.center" in main_dart


def test_cover_slider_uses_photographers_own_photos_not_stock():
    # Two wedding photographers must not share the stock wedding cover.
    ids = []
    for i in (1, 2):
        res = client.post("/api/auth/register", json={
            "name": f"مصور غلاف {i}", "email": f"cover-slider-{i}@example.com",
            "password": "secret123", "role": "photographer", "phone": f"0101234567{i}",
            "national_id": f"2900101123401{i}", "specialty": "weddings", "city": "القاهرة",
        })
        assert res.status_code == 200, res.text
        ids.append((res.json()["user"]["photographer_id"], res.json()["token"]))
    for pid, _ in ids:
        profile = client.get(f"/api/photographers/{pid}").json()["photographer"]
        assert profile["cover"] == ""
        assert profile["cover_photos"] == []
        assert all(item["src"] not in server.STOCK_COVER_URLS for item in profile["portfolio"])
    # Uploaded own photos become the slider, newest first.
    pid, token = ids[0]
    for n in (1, 2):
        res = client.post("/api/me/portfolio", headers=auth(token),
                          json={"image_url": f"./uploads/own-{n}.jpg", "title": f"عمل {n}"})
        assert res.status_code == 200, res.text
    profile = client.get(f"/api/photographers/{pid}").json()["photographer"]
    assert profile["cover_photos"] == ["./uploads/own-2.jpg", "./uploads/own-1.jpg"]
    assert profile["cover"] == "./uploads/own-2.jpg"
    listed = client.get("/api/photographers").json()["photographers"]
    assert next(p for p in listed if p["id"] == pid)["cover_photos"] == profile["cover_photos"]
    # The slider moves automatically and by hand: swipe/drag and tappable
    # dots on the site, swipeable PageView with tappable dots in the app.
    app_js = client.get("/app.js").text
    assert "bindCoverSliderSwipe" in app_js
    assert "data-cover-dot" in app_js
    from pathlib import Path
    main_dart = (Path(__file__).resolve().parent.parent / "mobile-flutter" / "lib" / "main.dart").read_text(encoding="utf-8")
    assert "PageView.builder" in main_dart
    assert "_startTimer" in main_dart
    # Temporary note for photographers only: add photos of your work.
    # Site: inside the photographer dashboard, dismissible per profile.
    assert "ملحوظة: يُفضّل تضيف صور من شغلك" in app_js
    assert "kadr_photo_note_dismissed_" in app_js
    assert "photo-note-close" in app_js
    # App: same note, only in the photographer section, dismissible.
    assert "ملحوظة: يُفضّل تضيف صور من شغلك" in main_dart
    assert "_photoNoteDismissed" in main_dart
    assert "kadr_photo_note_dismissed_" in main_dart


def test_kadr_montage_page_and_download_links(tmp_path, monkeypatch):
    # Kadr Cut: built static page served at /montage/ from the server
    # folder only; download link on the website and in the app.
    montage = tmp_path / "montage"
    (montage / "editor").mkdir(parents=True)
    (montage / "index.html").write_text("<title>Kadr Cut</title>", encoding="utf-8")
    (montage / "editor" / "index.html").write_text("<title>المحرر</title>", encoding="utf-8")
    monkeypatch.setattr(server, "MONTAGE_DIR", montage)
    res = client.get("/montage/")
    assert res.status_code == 200 and "Kadr Cut" in res.text
    assert "wasm-unsafe-eval" in res.headers["content-security-policy"]
    assert client.get("/montage/editor/").status_code == 200
    # Never serve files outside the montage folder.
    res = client.get("/montage/%2e%2e/server.py")
    assert res.status_code in (404, 503) and "FastAPI" not in res.text
    # Kadr Cut is its own standalone app: the download button delivers
    # the versioned APK file (kadr-cut-app-<version>.apk) from its own
    # GitHub release tag, and every version stays available forever.
    expected_cut = (
        "https://github.com/Montaser84/kadr-photographers-platform"
        f"/releases/download/kadr-cut-v{server.CUT_APP_VERSION}"
        f"/{server.CUT_APP_APK_FILENAME}"
    )
    assert server.CUT_APP_APK_FILENAME == f"kadr-cut-app-{server.CUT_APP_VERSION}.apk"
    for path in ("/download/kadr-montage",
                 f"/download/{server.CUT_APP_APK_FILENAME}"):
        res = client.get(path, follow_redirects=False)
        assert res.status_code in (302, 307)
        assert res.headers["location"] == expected_cut
    home = client.get("/").text
    assert "نزّل Kadr Cut" in home
    assert f'href="./download/{server.CUT_APP_APK_FILENAME}"' in home
    from pathlib import Path
    main_dart = (Path(__file__).resolve().parent.parent / "mobile-flutter" / "lib" / "main.dart").read_text(encoding="utf-8")
    assert "نزّل Kadr Cut" in main_dart
    assert "/download/kadr-cut-app-" in main_dart
    assert "/montage/" in main_dart  # big editor button still opens it
    # Light montage tools removed: Kadr Cut is the only editor, with a
    # big professional button on the site and in the app.
    app_js = (Path(__file__).resolve().parent / "app.js").read_text(encoding="utf-8")
    assert "تعديل صورة" not in app_js and "مونتاج فيديو" not in app_js
    assert "data-open-editor" not in app_js
    assert 'font-size:34px' in app_js and ">Kadr Cut</span>" in app_js
    assert "تعديل صورة" not in main_dart and "PhotoEditorPage" not in main_dart
    assert "Icons.movie_creation, size: 32" in main_dart


def test_profile_visits_counter_for_photographer():
    # Each photographer sees how many people opened their profile.
    res = client.post("/api/auth/register", json={
        "name": "مصور زيارات", "email": "profile-visits@example.com",
        "password": "secret123", "role": "photographer", "phone": "01012345679",
        "national_id": "29001011234019", "specialty": "weddings", "city": "القاهرة",
    })
    assert res.status_code == 200, res.text
    pid = res.json()["user"]["photographer_id"]
    token = res.json()["token"]
    # Two distinct devices, one of them twice (web + app).
    for vid, source in (("visitor-device-aaaa", "web"), ("visitor-device-aaaa", "web"),
                        ("visitor-device-bbbb", "app")):
        r = client.post(f"/api/photographers/{pid}/visit",
                        json={"visitor_id": vid, "source": source})
        assert r.status_code == 200 and r.json()["counted"] is True, r.text
    # The owner's own opening does not count.
    r = client.post(f"/api/photographers/{pid}/visit", headers=auth(token),
                    json={"visitor_id": "visitor-device-cccc", "source": "web"})
    assert r.status_code == 200 and r.json()["counted"] is False
    # Stats are private to the photographer's own dashboard.
    me = client.get("/api/me/photographer", headers=auth(token)).json()["photographer"]
    assert me["profile_visits"] == {"visitors": 2, "visits": 3,
                                    "today_visitors": 2, "today_visits": 3}
    public = client.get(f"/api/photographers/{pid}").json()["photographer"]
    assert "profile_visits" not in public
    # Site + app ping the counter and show the square.
    app_js = client.get("/app.js").text
    assert "pingProfileVisit" in app_js and "زيارات بروفايلك" in app_js
    from pathlib import Path
    main_dart = (Path(__file__).resolve().parent.parent / "mobile-flutter" / "lib" / "main.dart").read_text(encoding="utf-8")
    assert "/visit" in main_dart and "زيارات بروفايلك" in main_dart


def test_availability_bulk_many_days_free_and_busy_lists():
    token = login("youssef@kadr.demo", "123456")
    free = [future(200), future(201), future(202)]
    busy = [future(210), future(211)]
    res = client.post("/api/me/availability/bulk",
                      json={"dates": free, "status": "available"}, headers=auth(token))
    assert res.status_code == 200, res.text
    res = client.post("/api/me/availability/bulk",
                      json={"dates": busy, "status": "busy", "note": "إجازة"}, headers=auth(token))
    assert res.status_code == 200, res.text
    avails = {a["date"]: a["status"] for a in res.json()["photographer"]["availability"]}
    assert all(avails[d] == "available" for d in free)
    assert all(avails[d] == "busy" for d in busy)
    # Repeat: flip one free day to busy and back, unlimited selections.
    res = client.post("/api/me/availability/bulk",
                      json={"dates": [free[0]], "status": "busy"}, headers=auth(token))
    avails = {a["date"]: a["status"] for a in res.json()["photographer"]["availability"]}
    assert avails[free[0]] == "busy"
    res = client.post("/api/me/availability/bulk",
                      json={"dates": [], "status": "busy"}, headers=auth(token))
    assert res.status_code == 400


def test_guest_auth_popup_optional_and_hidden_when_signed_in():
    index = client.get("/").text
    app_js = client.get("/app.js").text
    # The popup is the login / new-account page with an X on top and a
    # X on top to close it (not mandatory, no guest button).
    assert 'id="auth-modal"' in index
    assert 'id="auth-tab-login"' in index and 'id="auth-tab-register"' in index
    assert 'class="icon-btn auth-close-btn" data-close-modal="auth-modal"' in index
    assert "كمل تصفح من غير تسجيل" not in index
    assert 'id="auth-guest-btn"' not in index
    # It opens on entry for guests only: a signed-in visitor (saved
    # user/token) never sees it, and closing it is remembered for the
    # rest of the browser session.
    assert "maybeShowGuestAuthPopup" in app_js
    assert "if (state.user || state.token) return;" in app_js
    assert 'sessionStorage.getItem("kadr_auth_popup_seen")' in app_js
    assert "maybeShowGuestAuthPopup();" in app_js


def test_app_guest_auth_popup_optional_and_hidden_when_signed_in():
    from pathlib import Path
    dart = (Path(__file__).resolve().parent.parent
            / "mobile-flutter" / "lib" / "main.dart").read_text(encoding="utf-8")
    # Same popup in the app: title, welcome line, login / new-account
    # tabs and an X on top that closes it.
    assert "تسجيل الدخول أو إنشاء حساب" in dart
    assert "أهلًا بيك في كادر 👋 سجّل دخولك أو اعمل حساب جديد." in dart
    assert "ButtonSegment(value: false, label: Text('تسجيل الدخول'))" in dart
    assert "ButtonSegment(value: true, label: Text('حساب جديد'))" in dart
    assert "icon: const Icon(Icons.close)" in dart
    # Nothing tells the guest they can keep browsing without signing up.
    assert "كمل تصفح" not in dart
    assert "من غير تسجيل" not in dart
    # Guests only, once per app open, after the session restore: a
    # signed-in user (saved user or token) never sees it.
    assert "_maybeShowGuestAuthPopup" in dart
    assert "await _maybeShowGuestAuthPopup();" in dart
    assert "if (widget.currentUser != null) return;" in dart
    assert "if (token != null && token.isNotEmpty) return;" in dart
    assert "_guestAuthPopupShown" in dart


def test_admin_raises_photographer_total_storage_from_profile():
    """ONE total space per photographer: photos + videos together.

    Default 50 MB total (not per file); owner/admin raises it per
    photographer from the profile (site + app), admin-only: guests,
    clients, the photographer themself and moderator/editor team
    members cannot change or even see it on the public profile.
    Uploads must fit the REMAINING total, attaching counts too, and
    deleting a portfolio item frees its space again.
    """
    pid = "youssef-mansoury"
    url = f"/api/admin/photographers/{pid}/storage-limit"
    admin_h = auth(login("admin@kadr.demo", "admin123"))
    photographer_h = auth(login("youssef@kadr.demo", "123456"))
    client_h = auth(login("client@kadr.demo", "123456"))

    res = client.post("/api/admin/members", headers=admin_h, json={
        "email": "storage-limit-mod@kadr.test", "admin_role": "moderator"})
    assert res.status_code in (200, 400), res.text
    try:
        moderator = _register("storage-limit-mod@kadr.test", "مشرف المساحة")
        moderator_h = auth(moderator["token"])
    except AssertionError:
        moderator_h = auth(login("storage-limit-mod@kadr.test", "secret123"))

    # Default: 50 MB total, private to photographer and admin.
    me = client.get("/api/me/photographer", headers=photographer_h).json()["photographer"]
    assert me["storage_limit_mb"] == 50
    assert "storage_used_mb" in me and "storage_remaining_mb" in me
    assert "video_upload_limit_mb" not in me
    assert "image_upload_limit_mb" not in me
    public = client.get(f"/api/photographers/{pid}").json()["photographer"]
    assert "storage_limit_mb" not in public
    as_client = client.get(f"/api/photographers/{pid}", headers=client_h).json()["photographer"]
    assert "storage_limit_mb" not in as_client
    as_admin = client.get(f"/api/photographers/{pid}", headers=admin_h).json()["photographer"]
    assert as_admin["storage_limit_mb"] == 50

    # Only the owner/admin can change it, and never below 50.
    assert client.put(url, json={"storage_limit_mb": 75}).status_code == 401
    for headers in (photographer_h, client_h, moderator_h):
        assert client.put(url, json={"storage_limit_mb": 75},
                          headers=headers).status_code == 403
    assert client.put(url, json={"storage_limit_mb": 49},
                      headers=admin_h).status_code == 422

    # A photo bigger than the old 8 MB per-photo limit now uploads:
    # the limit is the total, not each file. Attach it so it counts.
    up = client.post(
        "/api/upload", headers=photographer_h,
        files={"file": ("big.jpg", b"0" * (30 * 1024 * 1024), "image/jpeg")},
    )
    assert up.status_code == 200, up.text
    assert up.json()["storage_limit_mb"] == 50
    photo_url = up.json()["url"]
    res = client.post("/api/me/portfolio", headers=photographer_h,
                      json={"image_url": photo_url, "title": "صورة كبيرة"})
    assert res.status_code == 200, res.text
    me = res.json()["photographer"]
    assert me["storage_used_mb"] >= 30
    assert me["storage_remaining_mb"] <= 20
    item_id = me["portfolio"][0]["id"]

    try:
        # A 30 MB video no longer fits the remaining total.
        big = client.post(
            "/api/upload", headers=photographer_h,
            files={"file": ("big.mp4", b"0" * (30 * 1024 * 1024), "video/mp4")},
        )
        assert big.status_code == 400
        assert "50" in big.json()["detail"]

        # Admin raises the TOTAL to 75: the same video now uploads.
        res = client.put(url, json={"storage_limit_mb": 75}, headers=admin_h)
        assert res.status_code == 200, res.text
        assert res.json()["storage_limit_mb"] == 75
        assert res.json()["photographer"]["storage_limit_mb"] == 75
        up = client.post(
            "/api/upload", headers=photographer_h,
            files={"file": ("big.mp4", b"0" * (30 * 1024 * 1024), "video/mp4")},
        )
        assert up.status_code == 200, up.text
        assert up.json()["storage_limit_mb"] == 75
        (server.UPLOAD_DIR / up.json()["filename"]).unlink(missing_ok=True)
    finally:
        res = client.put(url, json={"storage_limit_mb": 50}, headers=admin_h)
        assert res.status_code == 200, res.text

    # Deleting the portfolio photo frees its space again.
    res = client.delete(f"/api/me/portfolio/{item_id}", headers=photographer_h)
    assert res.status_code == 200, res.text
    me = res.json()["photographer"]
    assert me["storage_used_mb"] < 30
    assert not (server.UPLOAD_DIR / photo_url.rsplit("/", 1)[-1]).exists()

    # Site + app: one admin-only total-storage card on the profile,
    # dynamic used/total in the photographer's upload area.
    from pathlib import Path
    root = Path(__file__).resolve().parent
    app_js = (root / "app.js").read_text(encoding="utf-8")
    dart = (root.parent / "mobile-flutter" / "lib" / "main.dart").read_text(encoding="utf-8")
    assert 'can("settings") && !p.is_showcase' in app_js
    assert "زوّد المساحة" not in app_js and "الحد الجديد بالميجا" not in app_js
    assert "admin-storage-limit-mb" not in app_js
    assert "p.storage_limit_mb" in app_js
    assert "video-upload-limit" not in app_js
    assert "image-upload-limit" not in app_js
    assert "_canManageStorageLimit" in dart
    assert "زوّد المساحة" not in dart and "الحد الجديد بالميجا" not in dart
    assert "/storage-limit" not in dart
    assert "storageLimitMb" in dart
    assert 'CACHE_NAME = "kadr-v80"' in (root / "sw.js").read_text(encoding="utf-8")
    assert "./app.js?v=68" in (root / "index.html").read_text(encoding="utf-8")


def test_admin_adds_storage_packages_50mb_then_250mb_to_10gb():
    """«إضافة مساحة» adds fixed packages to the current total.

    Packages start with 50 MB, then step every 250 MB from 250 MB
    to 10 GB (10000 MB), for photographers only, owner/admin only,
    on site + app.
    """
    pid = "youssef-mansoury"
    add_url = f"/api/admin/photographers/{pid}/storage/add"
    set_url = f"/api/admin/photographers/{pid}/storage-limit"
    admin_h = auth(login("admin@kadr.demo", "admin123"))
    photographer_h = auth(login("youssef@kadr.demo", "123456"))
    assert client.put(set_url, json={"storage_limit_mb": 50},
                      headers=admin_h).status_code == 200
    try:
        assert client.post(add_url, json={"add_mb": 250}).status_code == 401
        assert client.post(add_url, json={"add_mb": 250},
                           headers=photographer_h).status_code == 403
        for bad in (0, 49, 100, 249, 300, 10250):
            assert client.post(add_url, json={"add_mb": bad},
                               headers=admin_h).status_code == 422
        res = client.post(add_url, json={"add_mb": 50}, headers=admin_h)
        assert res.status_code == 200, res.text
        assert res.json()["added_mb"] == 50
        assert res.json()["storage_limit_mb"] == 100
        res = client.post(add_url, json={"add_mb": 250}, headers=admin_h)
        assert res.status_code == 200, res.text
        assert res.json()["added_mb"] == 250
        assert res.json()["storage_limit_mb"] == 350
        res = client.post(add_url, json={"add_mb": 10000}, headers=admin_h)
        assert res.status_code == 200, res.text
        assert res.json()["storage_limit_mb"] == 10350
        assert res.json()["photographer"]["storage_limit_mb"] == 10350
    finally:
        assert client.put(set_url, json={"storage_limit_mb": 50},
                          headers=admin_h).status_code == 200

    from pathlib import Path
    root = Path(__file__).resolve().parent
    app_js = (root / "app.js").read_text(encoding="utf-8")
    dart = (root.parent / "mobile-flutter" / "lib" / "main.dart").read_text(encoding="utf-8")
    assert "إضافة مساحة" in app_js and "admin-storage-add-mb" in app_js
    assert "[50, ...Array.from({ length: 40 }, (_, i) => (i + 1) * 250)]" in app_js
    assert "/storage/add" in app_js and "add_mb" in app_js
    assert "إضافة مساحة" in dart and "اختر مساحة الإضافة" in dart
    assert "[50, ...List.generate(40, (i) => (i + 1) * 250)]" in dart
    assert "/storage/add" in dart and "'add_mb': addMb" in dart


def test_app_drawer_logout_always_visible():
    # The drawer menu grew past one screen: a plain Column pushed
    # «تسجيل الخروج» off the bottom. Menu items must scroll in a
    # ListView and logout must stay pinned after (outside) it.
    from pathlib import Path
    dart = (Path(__file__).resolve().parent.parent / "mobile-flutter" / "lib" / "main.dart").read_text(encoding="utf-8")
    drawer = dart[dart.index("endDrawer: Drawer("):dart.index("body: pages[_tab]")]
    assert "child: ListView(" in drawer
    assert "const Spacer(),\n              const Padding(" not in drawer
    assert drawer.index("child: ListView(") < drawer.index("تسجيل الخروج")
    # Logout comes after the ListView/Expanded close, i.e. pinned
    # at the drawer bottom, and only for signed-in users.
    assert drawer.rindex("],\n                ),\n              ),") < drawer.index("تسجيل الخروج")
    assert "if (widget.currentUser != null)" in drawer[drawer.rindex("],\n                ),\n              ),"):]


def test_admin_photographers_list_shows_email_copy_and_profile_button():
    # Owner request (app screenshot of the dashboard photographers
    # list): from that list the email is visible, with a copy-email
    # button and a button that enters the photographer's profile —
    # on the website and in the app. The account email is admin-only:
    # the public photographers list must never carry it.
    public = client.get("/api/photographers").json()["photographers"]
    assert public and all("email" not in p for p in public)
    detail = client.get(f"/api/photographers/{public[0]['id']}").json()["photographer"]
    assert "email" not in detail

    admin = login("admin@kadr.demo", "admin123")
    overview = client.get("/api/admin/overview", headers=auth(admin)).json()
    rows = overview["photographers"]
    assert rows and all("email" in p for p in rows)
    assert any(p["email"] for p in rows)

    from pathlib import Path
    root = Path(__file__).resolve().parent
    app_js = (root / "app.js").read_text(encoding="utf-8")
    dart = (root.parent / "mobile-flutter" / "lib" / "main.dart").read_text(encoding="utf-8")
    # Website admin list: email line + copy button + profile button.
    assert "data-copy-email" in app_js and "نسخ الإيميل" in app_js
    assert "دخول البروفايل" in app_js
    assert "تم نسخ الإيميل" in app_js
    # App admin list: same email + copy + enter-profile buttons.
    assert "نسخ الإيميل" in dart and "دخول البروفايل" in dart
    assert "تم نسخ الإيميل" in dart
    assert 'CACHE_NAME = "kadr-v80"' in (root / "sw.js").read_text(encoding="utf-8")
    assert "./app.js?v=68" in (root / "index.html").read_text(encoding="utf-8")


def test_alerts_each_photographer_own_box_with_preview_profile_button():
    # Owner request (alerts screenshot): in «تنبيهاتي» every new
    # photographer sits in his own box with a «معاينة البروفايل»
    # button — website and app.
    from pathlib import Path
    root = Path(__file__).resolve().parent
    app_js = (root / "app.js").read_text(encoding="utf-8")
    dart = (root.parent / "mobile-flutter" / "lib" / "main.dart").read_text(encoding="utf-8")
    assert "alert-photographer-box" in app_js
    assert "معاينة البروفايل" in app_js and "data-alert-profile" in app_js
    assert '"معاينة البروفايل": "Preview profile"' in app_js
    alerts_dart = dart[dart.index("class AlertsScreen"):dart.index("class SupportChatScreen")]
    assert "معاينة البروفايل" in alerts_dart
    assert "Border.all(color: const Color(0xFFD9A056))" in alerts_dart
    assert 'CACHE_NAME = "kadr-v80"' in (root / "sw.js").read_text(encoding="utf-8")
    assert "./app.js?v=68" in (root / "index.html").read_text(encoding="utf-8")


def test_admin_support_box_tap_opens_chat_modal():
    # Owner request (support chat screenshot): tapping a conversation
    # box in «شات الدعم» opens the chat with that photographer right
    # away (popup), instead of rendering it far below the list.
    from pathlib import Path
    root = Path(__file__).resolve().parent
    app_js = (root / "app.js").read_text(encoding="utf-8")
    index = (root / "index.html").read_text(encoding="utf-8")
    dart = (root.parent / "mobile-flutter" / "lib" / "main.dart").read_text(encoding="utf-8")
    assert 'id="admin-support-modal"' in index
    assert 'id="admin-support-modal-messages"' in index
    assert 'id="admin-support-modal-send"' in index
    assert "openAdminSupportModal()" in app_js
    assert "دوس على مربع أي مصور" in app_js
    # App: tapping the box already opens the thread screen.
    assert "AdminSupportThreadScreen(" in dart
    assert 'CACHE_NAME = "kadr-v80"' in (root / "sw.js").read_text(encoding="utf-8")
    assert "./app.js?v=68" in index


def test_registered_clients_card_opens_client_profiles_not_visitors():
    # Owner report (dashboard screenshot): «العملاء المسجلون» was
    # linked to «الزوار الآن» (both cards opened visitor stats and lit
    # up together). Tapping registered clients must show the client
    # profiles instead, on website and app.
    from pathlib import Path
    root = Path(__file__).resolve().parent
    app_js = (root / "app.js").read_text(encoding="utf-8")
    dart = (root.parent / "mobile-flutter" / "lib" / "main.dart").read_text(encoding="utf-8")
    # Website: clients card has its own tab; visitors card keeps its.
    assert 'data-atab="clients"><strong class="ltr-num" data-live-registered-visitors>' in app_js
    assert app_js.count('data-atab="visitors"') == 1
    assert 'state.adminTab === "clients" ? clientsPane' in app_js
    assert "بروفايلات العملاء المسجلين" in app_js
    assert 'a.account_role === "client" && !a.archived' in app_js
    assert '"بروفايلات العملاء المسجلين": "Registered client profiles"' in app_js
    # App: same split.
    assert "statCard('clients'," in dart
    assert dart.count("statCard('visitors',") == 1
    assert "_adminSection == 'clients'" in dart
    assert "بروفايلات العملاء المسجلين" in dart
    assert 'CACHE_NAME = "kadr-v80"' in (root / "sw.js").read_text(encoding="utf-8")
    assert "./app.js?v=68" in (root / "index.html").read_text(encoding="utf-8")


def test_close_conversation_button_visibly_closes():
    # Owner report (screen recording): «زرار غلق المحادثة مش شغال».
    # The status did flip server-side, but the popup stayed open with
    # only the label changing, so it read as broken. Closing from the
    # popup must shut the popup, refresh the list and confirm; the
    # app thread screen must go back to the list the same way.
    from pathlib import Path
    root = Path(__file__).resolve().parent
    app_js = (root / "app.js").read_text(encoding="utf-8")
    dart = (root.parent / "mobile-flutter" / "lib" / "main.dart").read_text(encoding="utf-8")
    modal_toggle = app_js[app_js.index('getElementById("admin-support-modal-toggle")'):]
    modal_toggle = modal_toggle[:modal_toggle.index('getElementById("support-input")')]
    assert 'closeModal("admin-support-modal")' in modal_toggle
    assert 'toast("اتقفلت المحادثة")' in modal_toggle
    assert 'toast("اتفتحت المحادثة")' in modal_toggle
    assert "e.currentTarget.disabled = true" in modal_toggle
    assert '"اتقفلت المحادثة": "Conversation closed"' in app_js
    thread = dart[dart.index("class _AdminSupportThreadScreenState"):]
    thread = thread[:thread.index("class _CoverSlider") if "class _CoverSlider" in thread else len(thread)]
    assert "Navigator.of(context).pop()" in thread
    assert "اتقفلت المحادثة" in thread
    assert "_togglingStatus ? null : _toggleStatus" in thread
    assert 'CACHE_NAME = "kadr-v80"' in (root / "sw.js").read_text(encoding="utf-8")
    assert "./app.js?v=68" in (root / "index.html").read_text(encoding="utf-8")


def test_support_chat_seen_ticks():
    # Owner request: «عاوزين نضيف علامة السين في الدعم» — my own
    # support messages show ✓ when sent and ✓✓ once the other side
    # opens the thread, on website and app.
    from pathlib import Path
    root = Path(__file__).resolve().parent
    server = (root / "server.py").read_text(encoding="utf-8")
    app_js = (root / "app.js").read_text(encoding="utf-8")
    dart = (root.parent / "mobile-flutter" / "lib" / "main.dart").read_text(encoding="utf-8")
    # Server: read_at column + migration, seen flag, marking on open.
    assert "read_at TEXT" in server
    assert 'ALTER TABLE support_messages ADD COLUMN read_at TEXT' in server
    assert 'msg["seen"] = bool(msg.get("read_at"))' in server
    assert 'support_mark_seen(conn, conv["id"], "admin")' in server
    assert 'support_mark_seen(conn, conversation_id, "user")' in server
    # Website: ticks on my messages only, with translation.
    assert 'class="support-ticks' in app_js
    assert '"✓✓" : "✓"' in app_js
    assert '"اتشافت": "Seen"' in app_js
    # App: same ticks in the support bubble.
    assert "✓✓ اتشافت" in dart
    assert "✓ اتبعتت" in dart
    assert 'CACHE_NAME = "kadr-v80"' in (root / "sw.js").read_text(encoding="utf-8")
    assert "./app.js?v=68" in (root / "index.html").read_text(encoding="utf-8")
