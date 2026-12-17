"""Unit tests covering P0/P1/P2 audit fixes (billing, search, unescape, SEO, RapidAPI)."""

from __future__ import annotations

import hashlib
import hmac
import json
import logging
import time
from pathlib import Path

import httpx
from fastapi.testclient import TestClient

from marchepulse.api.app import create_app
from marchepulse.config import Settings
from marchepulse.db.database import Database
from marchepulse.models import NormalizedTender
from marchepulse.services.auth import issue_api_key
from marchepulse.services.billing import process_stripe_webhook
from marchepulse.services.normalizer import normalize_boamp_record
from marchepulse.services.notifier import Notifier


def _make_settings(tmp_path: Path) -> Settings:
    return Settings(
        env="test",
        log_level="INFO",
        base_url="https://marchepulse.example",
        db_path=tmp_path / "test.db",
        feed_dir=tmp_path / "feed",
        admin_secret="admin-secret-test",
        rapidapi_proxy_secret="rapid-secret-test",
        lemonsqueezy_webhook_secret="",
        lemonsqueezy_checkout_url="",
        stripe_webhook_secret="whsec_test_123",
        stripe_checkout_url="https://buy.stripe.com/test_default",
        resend_api_key="",
        email_from="MarchePulse <marchepulse@gmail.com>",
        boamp_fetch_limit=50,
        enrich_max_per_run=0,
        direct_billing_enabled=True,
        stripe_starter_url="https://buy.stripe.com/starter",
        stripe_pro_url="https://buy.stripe.com/pro",
        stripe_enterprise_url="https://buy.stripe.com/enterprise",
        stripe_portal_url="https://billing.stripe.com/p/login/test_portal",
        brevo_api_key="xkeysib-test",
    )


def _sign_stripe(raw: bytes, secret: str) -> str:
    ts = int(time.time())
    sig = hmac.new(secret.encode("utf-8"), f"{ts}.".encode("utf-8") + raw, hashlib.sha256).hexdigest()
    return f"t={ts},v1={sig}"


def test_normalizer_unescapes_html_entities() -> None:
    tender = normalize_boamp_record(
        {
            "idweb": "26-120478",
            "objet": "R&eacute;habilitation d&#039;un b&acirc;timent &amp; voirie",
            "nomacheteur": "Commune d&#039;Angoulême",
            "code_departement": ["16"],
            "descripteur_libelle": ["B&acirc;timent &amp; travaux"],
        }
    )
    assert tender.buyer_name == "Commune d'Angoulême"
    assert tender.title == "Réhabilitation d'un bâtiment & voirie"
    assert tender.descriptors == ["Bâtiment & travaux"]


def test_database_accent_insensitive_search_and_dynamic_deadline(tmp_path: Path) -> None:
    db = Database(tmp_path / "search.db")
    db.upsert_tenders(
        [
            NormalizedTender(
                idweb="26-001",
                title="Exploitation des marchés forains et travaux d'électricité",
                buyer_name="Ville de Béziers",
                departments=["34"],
                publication_date="2026-12-15",
                deadline="2099-01-15T12:00:00+00:00",
                days_remaining=30,
                is_open=True,
                market_types=["SERVICES"],
                source_url="https://www.boamp.fr/pages/avis/?q=idweb:26-001",
                quality_score=90,
            ),
            NormalizedTender(
                idweb="26-002",
                title="Ancien marché expiré mais is_open=1 figé",
                buyer_name="Ville de Test",
                departments=["75"],
                publication_date="2026-12-01",
                deadline="2020-01-01T12:00:00+00:00",
                days_remaining=5,
                is_open=True,
                market_types=["TRAVAUX"],
                source_url="https://www.boamp.fr/pages/avis/?q=idweb:26-002",
                quality_score=80,
            ),
        ]
    )

    items_unaccent, total_unaccent = db.query_tenders(q="marches")
    assert total_unaccent == 1
    assert items_unaccent[0].idweb == "26-001"

    items_elec, total_elec = db.query_tenders(q="electricite")
    assert total_elec == 1
    assert items_elec[0].idweb == "26-001"

    items_open, total_open = db.query_tenders(only_open=True)
    assert total_open == 1
    assert [t.idweb for t in items_open] == ["26-001"]


def test_rapidapi_brace_placeholders_and_seo_canonical_pages(tmp_path: Path) -> None:
    settings = _make_settings(tmp_path)
    db = Database(settings.db_path)
    db.upsert_tenders(
        [
            NormalizedTender(
                idweb="26-999",
                title="Marché informatique",
                buyer_name="Métropole",
                departments=["44"],
                publication_date="2026-12-15",
                deadline="2099-02-01T12:00:00+00:00",
                days_remaining=45,
                is_open=True,
                market_types=["SERVICES"],
                source_url="https://www.boamp.fr/pages/avis/?q=idweb:26-999",
                quality_score=95,
            )
        ]
    )
    raw_key, _ = issue_api_key(db, customer_email="dev@example.com", plan="free")
    app = create_app(settings=settings, db=db)
    client = TestClient(app)

    resp = client.get(
        "/v1/tenders?q=%7B%7D&department=%7B%7D&market_type=%7B%7D&limit=5",
        headers={"X-API-Key": raw_key},
    )
    assert resp.status_code == 200
    assert resp.json()["total"] == 1

    for path_url in ["/", "/marches", "/mentions-legales", "/cgv", "/confidentialite", "/paiement-reussi"]:
        page = client.get(path_url)
        assert page.status_code == 200
        expected_canonical = f'<link rel="canonical" href="https://marchepulse.example{path_url}" />'
        assert expected_canonical in page.text

    success_html = client.get("/paiement-reussi").text
    assert "https://billing.stripe.com/p/login/test_portal" in success_html

    ping_get = client.get("/ping")
    assert ping_get.status_code == 200
    assert ping_get.text == "ok"
    ping_head = client.head("/ping")
    assert ping_head.status_code == 200


def test_stripe_invoice_payment_failed_webhook(tmp_path: Path) -> None:
    settings = _make_settings(tmp_path)
    db = Database(settings.db_path)
    notifier = Notifier(settings)
    _, key_info = issue_api_key(
        db,
        customer_email="buyer@example.com",
        plan="starter",
        provider="stripe",
        external_subscription_id="sub_test_fail_1",
    )
    assert key_info.active is True

    # First retryable failure -> logged only, key stays active
    ev1 = {
        "id": "evt_pf_1",
        "type": "invoice.payment_failed",
        "data": {
            "object": {
                "subscription": "sub_test_fail_1",
                "customer_email": "buyer@example.com",
                "attempt_count": 1,
                "next_payment_attempt": 1799999999,
            }
        },
    }
    raw1 = json.dumps(ev1).encode("utf-8")
    res1 = process_stripe_webhook(
        db=db,
        settings=settings,
        notifier=notifier,
        raw_body=raw1,
        signature_header=_sign_stripe(raw1, settings.stripe_webhook_secret),
    )
    assert res1.action == "payment_failed_logged"
    assert db.find_key_by_subscription("sub_test_fail_1").active is True

    # Final failure (next_payment_attempt is None) -> key deactivated
    ev2 = {
        "id": "evt_pf_2",
        "type": "invoice.payment_failed",
        "data": {
            "object": {
                "subscription": "sub_test_fail_1",
                "customer_email": "buyer@example.com",
                "attempt_count": 4,
                "next_payment_attempt": None,
            }
        },
    }
    raw2 = json.dumps(ev2).encode("utf-8")
    res2 = process_stripe_webhook(
        db=db,
        settings=settings,
        notifier=notifier,
        raw_body=raw2,
        signature_header=_sign_stripe(raw2, settings.stripe_webhook_secret),
    )
    assert res2.action == "payment_failed_deactivated"
    assert db.find_key_by_subscription("sub_test_fail_1").active is False


def test_notifier_logs_brevo_http_error_body_and_includes_portal_link(tmp_path: Path, caplog) -> None:
    settings = _make_settings(tmp_path)
    sent_payloads: list[dict] = []

    def handler(request: httpx.Request) -> httpx.Response:
        sent_payloads.append(json.loads(request.content.decode("utf-8")))
        if len(sent_payloads) == 1:
            return httpx.Response(201, json={"messageId": "<ok@brevo>"})
        return httpx.Response(401, json={"code": "unauthorized", "message": "Unrecognised IP"})

    notifier = Notifier(settings, transport=httpx.MockTransport(handler))
    ok = notifier.send_onboarding_key_email(to_email="pro@example.com", api_key="mp_live_abc", plan="pro")
    assert ok is True
    assert "https://billing.stripe.com/p/login/test_portal" in sent_payloads[0]["htmlContent"]

    with caplog.at_level(logging.ERROR):
        failed = notifier.send_email(to_email="fail@example.com", subject="Test", html_body="<p>Hi</p>")
    assert failed is False
    assert "HTTP 401" in caplog.text
    assert "Unrecognised IP" in caplog.text
