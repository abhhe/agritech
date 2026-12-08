from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

ROOT = Path(__file__).resolve().parent.parent
BACKEND_DIR = ROOT / "backend"
TEST_DB = ROOT / "tests" / "test_kisan_suite.db"

sys.path.insert(0, str(BACKEND_DIR))
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB.as_posix()}"

from fastapi.testclient import TestClient  # noqa: E402
from app.core.config import get_settings  # noqa: E402
from app.core.security import (  # noqa: E402
    create_session_token,
    hash_password,
    verify_password,
    verify_session_token,
)
from app.database.session import SessionLocal, engine  # noqa: E402
from app.main import app  # noqa: E402
from app.models.entities import CachedMarketRecord, RateLimitRecord  # noqa: E402
from app.services.market_service import prune_expired_market_records  # noqa: E402
from app.services.rag_service import retrieve_context  # noqa: E402


def _clear_rate_limits() -> None:
    db = SessionLocal()
    try:
        db.query(RateLimitRecord).delete()
        db.commit()
    finally:
        db.close()


class KisanSaathiBackendTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        if TEST_DB.exists():
            TEST_DB.unlink()
        cls.client_cm = TestClient(app)
        cls.client = cls.client_cm.__enter__()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.client_cm.__exit__(None, None, None)
        engine.dispose()
        if TEST_DB.exists():
            TEST_DB.unlink()

    def setUp(self) -> None:
        _clear_rate_limits()

    def test_01_health_and_status(self) -> None:
        r = self.client.get("/health")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["database"], "connected")
        st = self.client.get("/api/status")
        self.assertEqual(st.status_code, 200)
        self.assertIn("gemini_model", st.json())

    def test_02_security_hashing_and_tokens(self) -> None:
        hashed = hash_password("StrongPass123")
        self.assertNotIn("StrongPass123", hashed)
        self.assertTrue(verify_password("StrongPass123", hashed))
        self.assertFalse(verify_password("WrongPass", hashed))
        token = create_session_token(42, "kisan42")
        payload = verify_session_token(token)
        self.assertIsNotNone(payload)
        self.assertEqual(payload["username"], "kisan42")

    def test_03_rag_retrieval_and_guardrail(self) -> None:
        hits = retrieve_context("khaira disease in paddy", language="en")
        self.assertGreaterEqual(len(hits), 1)
        empty = retrieve_context("quantum computing spaceship", language="en")
        self.assertEqual(len(empty), 0)

    def test_04_auth_access_control_and_profile_persistence(self) -> None:
        reg_a = self.client.post(
            "/api/auth/register",
            json={
                "username": "farmer_a",
                "password": "password123",
                "name": "Ramesh",
                "district": "Patna",
                "village": "Bihta",
                "preferred_language": "hi",
            },
        )
        self.assertEqual(reg_a.status_code, 200)
        token_a = reg_a.json()["token"]
        cid_a = reg_a.json()["client_id"]

        reg_b = self.client.post(
            "/api/auth/register",
            json={"username": "farmer_b", "password": "password456", "name": "Suresh"},
        )
        self.assertEqual(reg_b.status_code, 200)
        token_b = reg_b.json()["token"]

        self.assertEqual(self.client.get(f"/api/farmer/profile?client_id={cid_a}").status_code, 403)
        self.assertEqual(
            self.client.get(
                f"/api/farmer/profile?client_id={cid_a}",
                headers={"Authorization": f"Bearer {token_b}"},
            ).status_code,
            403,
        )

        hdr_a = {"Authorization": f"Bearer {token_a}"}
        prof = self.client.get(f"/api/farmer/profile?client_id={cid_a}", headers=hdr_a)
        self.assertEqual(prof.status_code, 200)
        self.assertEqual(prof.json()["village"], "Bihta")

        upd = self.client.put(
            "/api/farmer/profile",
            headers=hdr_a,
            json={
                "client_id": cid_a,
                "name": "Ramesh Kumar",
                "preferred_language": "hi",
                "village": "Danapur",
                "district": "Patna",
                "primary_crop": "Wheat",
                "crops_grown": "Paddy, Wheat",
                "land_area_acres": 4.0,
                "soil_type": "Young Alluvium (Khadar)",
                "irrigation_available": "Tubewell",
                "consent_given": True,
            },
        )
        self.assertEqual(upd.status_code, 200)
        self.assertEqual(upd.json()["village"], "Danapur")

        # Persistent token revocation across requests
        self.assertEqual(self.client.post("/api/auth/logout", headers=hdr_a).status_code, 200)
        self.assertEqual(self.client.get(f"/api/farmer/profile?client_id={cid_a}", headers=hdr_a).status_code, 401)

    def test_05_assistant_hindi_followup_and_empty_validation(self) -> None:
        bad = self.client.post(
            "/api/assistant/chat",
            json={"client_id": "t5", "message": "", "language": "hi", "district": "Patna"},
        )
        self.assertEqual(bad.status_code, 422)

        r1 = self.client.post(
            "/api/assistant/chat",
            json={
                "client_id": "t5",
                "message": "मेरे धान के पत्ते पीले क्यों हो रहे हैं?",
                "language": "hi",
                "district": "Patna",
            },
        )
        self.assertEqual(r1.status_code, 200)
        cid = r1.json()["conversation_id"]

        r2 = self.client.post(
            "/api/assistant/chat",
            json={
                "client_id": "t5",
                "conversation_id": cid,
                "message": "मदद चाहिए",
                "language": "hi",
                "district": "Patna",
            },
        )
        self.assertEqual(r2.status_code, 200)
        self.assertGreaterEqual(len(r2.json()["follow_up_questions"]), 1)
        self.assertEqual(self.client.delete(f"/api/assistant/conversations/{cid}").status_code, 200)

    def test_06_mocked_gemini_and_invalid_key_handling(self) -> None:
        settings = get_settings()
        orig_key = settings.GEMINI_API_KEY
        try:
            settings.GEMINI_API_KEY = "mock-key"

            class _MockResp:
                def __init__(self, status_code: int, payload: dict):
                    self.status_code = status_code
                    self._payload = payload

                def raise_for_status(self):
                    if self.status_code >= 400:
                        raise RuntimeError(f"HTTP {self.status_code}")

                def json(self):
                    return self._payload

            async def _ok(*args, **kwargs):
                return _MockResp(
                    200,
                    {"candidates": [{"content": {"parts": [{"text": "धान में जल निकासी व जिंक जांच करें।"}]}}]},
                )

            with patch("app.services.ai_service.httpx.AsyncClient.post", side_effect=_ok):
                r = self.client.post(
                    "/api/assistant/chat",
                    json={"client_id": "t6", "message": "धान की सलाह", "language": "hi", "district": "Patna"},
                )
                self.assertEqual(r.status_code, 200)
                self.assertFalse(r.json()["is_fallback"])
                self.assertTrue(r.json()["provider"].startswith("gemini:"))

            async def _unauth(*args, **kwargs):
                return _MockResp(401, {"error": {"message": "Invalid key"}})

            with patch("app.services.ai_service.httpx.AsyncClient.post", side_effect=_unauth):
                r_bad = self.client.post(
                    "/api/assistant/chat",
                    json={"client_id": "t6", "message": "गेहूं सलाह", "language": "hi", "district": "Patna"},
                )
                self.assertEqual(r_bad.status_code, 200)
                self.assertTrue(r_bad.json()["is_fallback"])
                self.assertIn("rejected or invalid", r_bad.json()["notice"])
        finally:
            settings.GEMINI_API_KEY = orig_key

    @unittest.skipUnless(os.environ.get("GEMINI_API_KEY", "").strip(), "GEMINI_API_KEY not set")
    def test_07_live_gemini_integration(self) -> None:
        settings = get_settings()
        settings.GEMINI_API_KEY = os.environ["GEMINI_API_KEY"].strip()
        r = self.client.post(
            "/api/assistant/chat",
            json={"client_id": "live1", "message": "बिहार में गेहूं की पहली सिंचाई कब करें?", "language": "hi", "district": "Patna"},
        )
        self.assertEqual(r.status_code, 200)
        self.assertFalse(r.json()["is_fallback"])

    def test_08_diagnosis_upload_magic_bytes_and_size_limits(self) -> None:
        ok = self.client.post(
            "/api/diagnosis/analyze",
            data={"crop": "Paddy", "symptoms": "Spots", "growth_stage": "Tillering", "client_id": "t8"},
            files={"image": ("leaf.png", b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR", "image/png")},
        )
        self.assertEqual(ok.status_code, 200)
        self.assertTrue(ok.json()["expert_confirmation_needed"])

        spoof = self.client.post(
            "/api/diagnosis/analyze",
            data={"crop": "Paddy", "client_id": "t8"},
            files={"image": ("evil.png", b"not really a png file", "image/png")},
        )
        self.assertEqual(spoof.status_code, 400)

        big = b"\x89PNG\r\n\x1a\n" + (b"0" * (5 * 1024 * 1024 + 10))
        oversized = self.client.post(
            "/api/diagnosis/analyze",
            data={"crop": "Paddy", "client_id": "t8"},
            files={"image": ("big.png", big, "image/png")},
        )
        self.assertEqual(oversized.status_code, 413)

    def test_09_weather_and_market_cache_pruning(self) -> None:
        with patch("app.services.weather_service.httpx.AsyncClient.get", side_effect=RuntimeError("Down")):
            w = self.client.get("/api/weather?district=Gaya")
            self.assertEqual(w.status_code, 200)
            self.assertFalse(w.json()["available"])

        m_unavail = self.client.get("/api/markets/prices?state=Bihar")
        self.assertEqual(m_unavail.status_code, 200)
        self.assertFalse(m_unavail.json()["available"])

        # Test CachedMarketRecord expiration & retention pruning
        db = SessionLocal()
        try:
            now = datetime.now(timezone.utc)
            db.add(
                CachedMarketRecord(
                    state="Bihar", district="Patna", market_name="Old", commodity="Wheat",
                    min_price=2000, max_price=2100, modal_price=2050, price_date="old",
                    source="test", is_sample=False, fetched_at=now - timedelta(days=10),
                )
            )
            db.add(
                CachedMarketRecord(
                    state="Bihar", district="Patna", market_name="Fresh", commodity="Wheat",
                    min_price=2200, max_price=2400, modal_price=2300, price_date="fresh",
                    source="test", is_sample=False, fetched_at=now - timedelta(days=1),
                )
            )
            db.commit()
            deleted = prune_expired_market_records(db, max_age_days=7)
            self.assertEqual(deleted, 1)
            remaining = db.query(CachedMarketRecord).all()
            self.assertEqual(len(remaining), 1)
            self.assertEqual(remaining[0].market_name, "Fresh")
        finally:
            db.close()

    def test_10_persistent_rate_limit_across_restart(self) -> None:
        settings = get_settings()
        orig_limit = settings.RATE_LIMIT_PER_MIN
        try:
            settings.RATE_LIMIT_PER_MIN = 2
            _clear_rate_limits()
            self.assertEqual(self.client.get("/health").status_code, 200)
            self.assertEqual(self.client.get("/health").status_code, 200)
            # Simulate new TestClient (app restart) — DB rate-limit state persists!
            with TestClient(app) as restarted_client:
                self.assertEqual(restarted_client.get("/health").status_code, 429)
        finally:
            settings.RATE_LIMIT_PER_MIN = orig_limit
            _clear_rate_limits()

    def test_11_concurrent_rate_limit_enforcement(self) -> None:
        settings = get_settings()
        orig_limit = settings.RATE_LIMIT_PER_MIN
        try:
            settings.RATE_LIMIT_PER_MIN = 3
            _clear_rate_limits()

            def hit_health(_: int) -> int:
                return self.client.get("/health").status_code

            with ThreadPoolExecutor(max_workers=4) as pool:
                statuses = list(pool.map(hit_health, range(8)))

            self.assertEqual(statuses.count(200), 3)
            self.assertEqual(statuses.count(429), 5)
        finally:
            settings.RATE_LIMIT_PER_MIN = orig_limit
            _clear_rate_limits()

    def test_12_diagnosis_malformed_gemini_json_fallback(self) -> None:
        settings = get_settings()
        orig_key = settings.GEMINI_API_KEY
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.raise_for_status.return_value = None
        mock_resp.json.return_value = {
            "candidates": [{"content": {"parts": [{"text": "not valid json output"}]}}]
        }
        try:
            settings.GEMINI_API_KEY = "test-fake-key"
            with patch("app.services.diagnosis_service.httpx.AsyncClient.post", return_value=mock_resp):
                r = self.client.post(
                    "/api/diagnosis/analyze",
                    data={"crop": "Wheat", "symptoms": "Yellowing", "growth_stage": "Tillering", "client_id": "t12"},
                    files={"image": ("leaf.png", b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR", "image/png")},
                )
            self.assertEqual(r.status_code, 200)
            body = r.json()
            self.assertFalse(body["is_multimodal_ai"])
            self.assertTrue(body["expert_confirmation_needed"])
        finally:
            settings.GEMINI_API_KEY = orig_key

    def test_13_auth_token_revocation_on_logout(self) -> None:
        reg = self.client.post(
            "/api/auth/register",
            json={
                "username": "sita_devi",
                "password": "StrongPassword!2026",
                "name": "Sita Devi",
                "district": "Gaya",
            },
        )
        self.assertEqual(reg.status_code, 200)
        token = reg.json()["token"]
        cid = reg.json()["client_id"]
        headers = {"Authorization": f"Bearer {token}"}

        prof_ok = self.client.get(f"/api/farmer/profile?client_id={cid}", headers=headers)
        self.assertEqual(prof_ok.status_code, 200)

        logout = self.client.post("/api/auth/logout", headers=headers)
        self.assertEqual(logout.status_code, 200)

        prof_revoked = self.client.get(f"/api/farmer/profile?client_id={cid}", headers=headers)
        self.assertIn(prof_revoked.status_code, (401, 403))

    def test_14_knowledge_schemes_and_recommendations_endpoints(self) -> None:
        k_list = self.client.get("/api/knowledge?category=All")
        self.assertEqual(k_list.status_code, 200)
        articles = k_list.json()["items"]
        self.assertGreater(len(articles), 0)
        k_detail = self.client.get(f"/api/knowledge/{articles[0]['id']}")
        self.assertEqual(k_detail.status_code, 200)
        self.assertEqual(self.client.get("/api/knowledge/nonexistent-id").status_code, 404)

        s_list = self.client.get("/api/schemes?category=All")
        self.assertEqual(s_list.status_code, 200)
        schemes = s_list.json()["items"]
        self.assertGreater(len(schemes), 0)
        s_detail = self.client.get(f"/api/schemes/{schemes[0]['id']}")
        self.assertEqual(s_detail.status_code, 200)
        self.assertEqual(self.client.get("/api/schemes/nonexistent-scheme").status_code, 404)

        rec_gen = self.client.post(
            "/api/recommendations/generate",
            json={
                "client_id": "t14",
                "district": "Patna",
                "crop": "Paddy",
                "soil_type": "Alluvial",
                "irrigation_available": "Tubewell",
                "land_area_acres": 2.5,
                "language": "hi",
            },
        )
        self.assertEqual(rec_gen.status_code, 200)
        cards = rec_gen.json()["recommendations"]
        self.assertGreater(len(cards), 0)

        rec_save = self.client.post(
            "/api/recommendations/save",
            json={
                "client_id": "t14",
                "district": "Patna",
                "crop": "Paddy",
                "title": cards[0]["title"],
                "what_to_do": cards[0]["what_to_do"],
                "category": cards[0]["category"],
            },
        )
        self.assertEqual(rec_save.status_code, 200)
        rec_list = self.client.get("/api/recommendations?client_id=t14")
        self.assertEqual(rec_list.status_code, 200)
        self.assertEqual(len(rec_list.json()), 1)

    def test_15_suggestions_and_render_cors_preflight(self) -> None:
        sug = self.client.get("/api/assistant/suggestions?language=hi")
        self.assertEqual(sug.status_code, 200)
        self.assertIn("suggestions", sug.json())
        self.assertIn("voice", sug.json())

        cors = self.client.options(
            "/api/status",
            headers={
                "Origin": "https://kisan-saathi-ai.onrender.com",
                "Access-Control-Request-Method": "GET",
            },
        )
        self.assertEqual(cors.status_code, 200)
        self.assertEqual(
            cors.headers.get("access-control-allow-origin"),
            "https://kisan-saathi-ai.onrender.com",
        )

    def test_16_weather_met_no_fallback_on_open_meteo_429(self) -> None:
        from app.services import weather_service

        weather_service._weather_cache.clear()
        err_resp = MagicMock()
        err_resp.raise_for_status.side_effect = RuntimeError("429 Too Many Requests")

        met_resp = MagicMock()
        met_resp.raise_for_status.return_value = None
        met_resp.json.return_value = {
            "properties": {
                "timeseries": [
                    {
                        "time": "2026-12-05T07:00:00Z",
                        "data": {
                            "instant": {
                                "details": {
                                    "air_temperature": 23.5,
                                    "relative_humidity": 55.0,
                                    "wind_speed": 2.0,
                                }
                            },
                            "next_1_hours": {"details": {"precipitation_amount": 0.0}},
                        },
                    }
                ]
            }
        }

        async def fake_get(url: str, **_: object):
            if "open-meteo.com" in url:
                return err_resp
            return met_resp

        with patch("app.services.weather_service.httpx.AsyncClient.get", side_effect=fake_get):
            w = self.client.get("/api/weather?district=Patna")
        self.assertEqual(w.status_code, 200)
        body = w.json()
        self.assertTrue(body["available"])
        self.assertEqual(body["source"], "MET Norway Live API")
        self.assertEqual(body["temperature_c"], 23.5)
        weather_service._weather_cache.clear()

    def test_17_net_realization_and_market_comparison_with_ai_fallback(self) -> None:
        nr = self.client.post(
            "/api/markets/net-realization",
            json={
                "modal_price_per_qtl": 2200,
                "quantity_qtl": 10,
                "distance_km": 20,
                "cost_per_km_per_qtl": 0.5,
                "base_loading_cost": 100,
                "handling_cost_per_qtl": 25,
                "mandi_fee_pct": 1.0,
                "other_expenses": 50,
            },
        )
        self.assertEqual(nr.status_code, 200)
        d = nr.json()
        # gross = 22000, transport = 20*0.5*10 + 100 = 200, handling = 250, charges = 220, other = 50 -> total = 720 -> net = 21280
        self.assertEqual(d["gross_value"], 22000.0)
        self.assertEqual(d["total_expenses"], 720.0)
        self.assertEqual(d["net_realization"], 21280.0)

        cmp_res = self.client.post(
            "/api/markets/compare",
            json={
                "client_id": "test-cmp",
                "origin_district": "Patna",
                "commodity": "Paddy",
                "grade": "FAQ",
                "quantity_qtl": 20,
                "include_sample": True,
            },
        )
        self.assertEqual(cmp_res.status_code, 200)
        cbody = cmp_res.json()
        self.assertTrue(cbody["available"])
        self.assertTrue(cbody["contains_sample_data"])
        self.assertGreaterEqual(len(cbody["ranked_options"]), 2)
        self.assertGreaterEqual(
            cbody["ranked_options"][0]["calculation"]["net_realization"],
            cbody["ranked_options"][1]["calculation"]["net_realization"],
        )

        adv = self.client.post(
            "/api/markets/ai-advice",
            json={
                "comparison_id": cbody["comparison_id"],
                "language": "te",
                "commodity": "Paddy",
                "origin_district": "Patna",
                "quantity_qtl": 20,
            },
        )
        self.assertEqual(adv.status_code, 200)
        self.assertTrue(adv.json()["is_fallback"])
        self.assertIn("సిఫార్సు", adv.json()["advice"])

    def test_18_rbac_buyer_verification_and_admin_approval(self) -> None:
        from app.models.entities import User

        reg_buyer = self.client.post(
            "/api/auth/register",
            json={"username": "buyer_patna", "password": "password123", "role": "buyer", "name": "AgriCorp"},
        )
        self.assertEqual(reg_buyer.status_code, 200)
        b_token = reg_buyer.json()["token"]
        b_hdr = {"Authorization": f"Bearer {b_token}"}

        prof = self.client.post(
            "/api/buyers/profile",
            headers=b_hdr,
            json={
                "business_name": "Patna Grain Traders",
                "buyer_type": "Wholesaler",
                "license_or_gst": "10ABCDE1234F1Z5",
                "district": "Patna",
            },
        )
        self.assertEqual(prof.status_code, 200)
        buyer_id = prof.json()["id"]
        self.assertEqual(prof.json()["verification_status"], "pending")

        # Unverified buyer cannot publish live demand
        unverified_demand = self.client.post(
            "/api/buyers/demands",
            headers=b_hdr,
            json={
                "commodity": "Paddy",
                "grade": "FAQ",
                "required_quantity_qtl": 50,
                "offered_price_per_qtl": 2300,
                "delivery_location": "Patna",
            },
        )
        self.assertEqual(unverified_demand.status_code, 403)

        # Create admin user directly in DB and login
        self.client.post(
            "/api/auth/register",
            json={"username": "platform_admin", "password": "adminpassword", "role": "farmer"},
        )
        db = SessionLocal()
        try:
            u = db.query(User).filter(User.username == "platform_admin").first()
            u.role = "admin"
            db.commit()
        finally:
            db.close()

        adm_login = self.client.post(
            "/api/auth/login",
            json={"username": "platform_admin", "password": "adminpassword"},
        )
        adm_hdr = {"Authorization": f"Bearer {adm_login.json()['token']}"}

        # Buyer cannot access admin endpoint
        self.assertEqual(self.client.get("/api/admin/verifications", headers=b_hdr).status_code, 403)

        # Admin approves buyer
        ver = self.client.patch(
            f"/api/admin/buyers/{buyer_id}/verify",
            headers=adm_hdr,
            json={"status": "verified", "notes": "GST verified"},
        )
        self.assertEqual(ver.status_code, 200)
        self.assertEqual(ver.json()["verification_status"], "verified")

        # Now buyer can publish demand
        dem = self.client.post(
            "/api/buyers/demands",
            headers=b_hdr,
            json={
                "commodity": "Paddy",
                "grade": "FAQ",
                "required_quantity_qtl": 50,
                "offered_price_per_qtl": 2320,
                "delivery_location": "Patna",
            },
        )
        self.assertEqual(dem.status_code, 200)
        self.assertEqual(dem.json()["verification_status"], "verified")

    def test_19_end_to_end_selling_request_offer_order_delivery_payment(self) -> None:
        reg_f = self.client.post(
            "/api/auth/register",
            json={"username": "farmer_e2e", "password": "password123", "role": "farmer", "name": "Mohan"},
        )
        f_hdr = {"Authorization": f"Bearer {reg_f.json()['token']}"}
        f_cid = reg_f.json()["client_id"]

        b_login = self.client.post(
            "/api/auth/login",
            json={"username": "buyer_patna", "password": "password123"},
        )
        b_hdr = {"Authorization": f"Bearer {b_login.json()['token']}"}

        # Farmer registers produce
        prod = self.client.post(
            "/api/produce",
            headers=f_hdr,
            json={"commodity": "Paddy", "grade": "FAQ", "quantity_qtl": 25, "district": "Patna"},
        )
        self.assertEqual(prod.status_code, 200)

        # Farmer creates selling request
        sreq = self.client.post(
            "/api/orders/requests",
            headers=f_hdr,
            json={
                "produce_listing_id": prod.json()["id"],
                "commodity": "Paddy",
                "grade": "FAQ",
                "quantity_qtl": 25,
                "asking_price_per_qtl": 2300,
            },
        )
        self.assertEqual(sreq.status_code, 200)
        req_id = sreq.json()["id"]

        # Buyer submits offer
        off = self.client.post(
            f"/api/orders/requests/{req_id}/offers",
            headers=b_hdr,
            json={"offered_price_per_qtl": 2310, "quantity_qtl": 25, "transport_borne_by": "buyer"},
        )
        self.assertEqual(off.status_code, 200)
        offer_id = off.json()["id"]

        # Farmer accepts offer -> order created
        acc = self.client.post(f"/api/orders/offers/{offer_id}/accept", headers=f_hdr)
        self.assertEqual(acc.status_code, 200)
        order_id = acc.json()["order_id"]
        self.assertEqual(acc.json()["net_payable"], 2310 * 25)

        # Delivery & payment progression
        d1 = self.client.patch(
            f"/api/orders/{order_id}/delivery",
            headers=f_hdr,
            json={"status": "dispatched", "vehicle_no": "BR01AB1234"},
        )
        self.assertEqual(d1.status_code, 200)
        d2 = self.client.patch(
            f"/api/orders/{order_id}/delivery",
            headers=b_hdr,
            json={"status": "delivered"},
        )
        self.assertEqual(d2.status_code, 200)
        pay = self.client.patch(
            f"/api/orders/{order_id}/payment",
            headers=b_hdr,
            json={"payment_status": "paid", "reference_no": "UTR998877"},
        )
        self.assertEqual(pay.status_code, 200)
        self.assertEqual(pay.json()["payment_status"], "paid")

        # Farmer dashboard reflects counts
        dash = self.client.get(f"/api/farmer/dashboard?client_id={f_cid}", headers=f_hdr)
        self.assertEqual(dash.status_code, 200)
        self.assertEqual(dash.json()["produce_count"], 1)
        self.assertEqual(dash.json()["active_orders"], 1)

    def test_20_qa_regressions_zero_handling_and_invalid_target_buyer(self) -> None:
        # Zero handling override must yield 0.0 handling_cost for verified buyer options too
        cmp_res = self.client.post(
            "/api/markets/compare",
            json={
                "origin_district": "Patna",
                "commodity": "Paddy",
                "grade": "FAQ",
                "quantity_qtl": 10,
                "include_sample": False,
                "custom_handling_per_qtl": 0.0,
            },
        )
        self.assertEqual(cmp_res.status_code, 200)
        buyer_opts = [o for o in cmp_res.json()["ranked_options"] if o["option_type"] == "verified_buyer"]
        self.assertGreaterEqual(len(buyer_opts), 1)
        self.assertEqual(buyer_opts[0]["calculation"]["handling_cost"], 0.0)

        # Invalid target_buyer_id must return 404 instead of 200/500
        f_login = self.client.post(
            "/api/auth/login",
            json={"username": "farmer_e2e", "password": "password123"},
        )
        f_hdr = {"Authorization": f"Bearer {f_login.json()['token']}"}
        bad_sr = self.client.post(
            "/api/orders/requests",
            headers=f_hdr,
            json={"target_buyer_id": 99999, "commodity": "Paddy", "grade": "FAQ", "quantity_qtl": 10},
        )
        self.assertEqual(bad_sr.status_code, 404)


if __name__ == "__main__":
    unittest.main(verbosity=2)
