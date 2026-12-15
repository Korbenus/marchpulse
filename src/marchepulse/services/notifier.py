"""Automated notification delivery (Webhook POST and Resend Email)."""

from __future__ import annotations

from email.utils import parseaddr
import html
import logging

import httpx

from marchepulse.config import BREVO_API_URL, RESEND_API_URL, Settings
from marchepulse.models import AlertSubscription, NormalizedTender

logger = logging.getLogger(__name__)


class NotificationError(RuntimeError):
    """Raised when sending an email or webhook notification fails."""


class Notifier:
    """Delivers tender alert digests and onboarding API keys."""

    def __init__(
        self,
        settings: Settings,
        timeout: float = 10.0,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self.settings = settings
        self.timeout = timeout
        self.transport = transport

    def send_alert_digest(
        self, sub: AlertSubscription, tenders: list[NormalizedTender]
    ) -> bool:
        """Send matched tenders to a subscription's target channel."""
        if not tenders:
            return True

        if sub.channel == "webhook":
            return self._post_webhook(sub, tenders)
        if sub.channel == "email":
            return self._send_tender_email(sub, tenders)

        logger.warning("Unsupported notification channel '%s' on sub %d", sub.channel, sub.id)
        return False

    def _post_webhook(
        self, sub: AlertSubscription, tenders: list[NormalizedTender]
    ) -> bool:
        payload = {
            "source": "MarchePulse",
            "subscription_id": sub.id,
            "subscription_name": sub.name,
            "count": len(tenders),
            "tenders": [t.model_dump() for t in tenders],
            # Discord/Slack friendly fallback text
            "text": (
                f"[MarchePulse] {len(tenders)} nouveau(x) marche(s) pour '{sub.name}':\n"
                + "\n".join(
                    f"- {t.title[:100]} ({', '.join(t.departments) or 'FR'}) -> {t.source_url}"
                    for t in tenders[:5]
                )
            ),
        }
        try:
            with httpx.Client(timeout=self.timeout, transport=self.transport) as client:
                resp = client.post(sub.target, json=payload)
                resp.raise_for_status()
            return True
        except (httpx.HTTPError, ValueError) as exc:
            logger.error("Webhook delivery failed for sub %d: %s", sub.id, exc)
            return False

    @property
    def has_email_provider(self) -> bool:
        """Return True when either Brevo or Resend is configured."""
        return bool(self.settings.brevo_api_key or self.settings.resend_api_key)

    def _send_tender_email(
        self, sub: AlertSubscription, tenders: list[NormalizedTender]
    ) -> bool:
        if not self.has_email_provider:
            logger.warning(
                "Neither MP_BREVO_API_KEY nor MP_RESEND_API_KEY configured; cannot email sub %d",
                sub.id,
            )
            return False

        items_html = "".join(
            f"<li><strong>{html.escape(t.title)}</strong> — "
            f"{html.escape(t.buyer_name or 'Acheteur public')} "
            f"({html.escape(', '.join(t.departments) or 'FR')}) — "
            f"<a href='{html.escape(t.source_url)}'>Voir l'avis</a></li>"
            for t in tenders[:20]
        )
        body_html = (
            f"<h2>MarchePulse — Alerte : {html.escape(sub.name)}</h2>"
            f"<p>{len(tenders)} nouveau(x) marche(s) detecte(s) :</p>"
            f"<ul>{items_html}</ul>"
        )
        return self.send_email(
            to_email=sub.target,
            subject=f"[MarchePulse] {len(tenders)} nouveau(x) marche(s) — {sub.name}",
            html_body=body_html,
        )

    def send_onboarding_key_email(
        self, *, to_email: str, api_key: str, plan: str
    ) -> bool:
        """Automatically deliver a freshly provisioned API key to a paying customer."""
        if not self.has_email_provider:
            logger.info(
                "Skipping onboarding email to %s (no email provider configured)", to_email
            )
            return False

        docs_url = f"{self.settings.base_url}/docs"
        portal_html = ""
        if self.settings.stripe_portal_url and plan.lower() != "free":
            safe_portal = html.escape(self.settings.stripe_portal_url)
            portal_html = (
                f"<p>Gérer ou résilier votre abonnement en 1 clic : "
                f"<a href='{safe_portal}'>Portail de facturation Stripe</a></p>"
            )
        html_body = (
            "<h2>Bienvenue sur MarchePulse</h2>"
            f"<p>Votre abonnement <strong>{html.escape(plan.upper())}</strong> est actif.</p>"
            f"<p>Voici votre cle API (a conserver en lieu sur) :</p>"
            f"<pre><code>{html.escape(api_key)}</code></pre>"
            f"<p>Documentation interactive : <a href='{html.escape(docs_url)}'>{html.escape(docs_url)}</a></p>"
            "<p>Exemple d'appel : <code>curl -H \"X-API-Key: VOTRE_CLE\" "
            f"{html.escape(self.settings.base_url)}/v1/tenders</code></p>"
            f"{portal_html}"
        )
        return self.send_email(
            to_email=to_email,
            subject=f"[MarchePulse] Votre cle API ({plan.upper()}) est prete",
            html_body=html_body,
        )

    def send_email(self, *, to_email: str, subject: str, html_body: str) -> bool:
        """Send a transactional email via Brevo (priority) or Resend (fallback)."""
        if self.settings.brevo_api_key:
            return self._send_via_brevo(
                to_email=to_email, subject=subject, html_body=html_body
            )
        if self.settings.resend_api_key:
            return self._send_via_resend(
                to_email=to_email, subject=subject, html_body=html_body
            )
        return False

    def _send_via_brevo(self, *, to_email: str, subject: str, html_body: str) -> bool:
        sender_name, sender_email = parseaddr(self.settings.email_from)
        if not sender_email:
            sender_email = self.settings.legal_email
        sender_obj: dict[str, str] = {"email": sender_email}
        if sender_name:
            sender_obj["name"] = sender_name
        else:
            sender_obj["name"] = "MarchePulse"

        headers = {
            "api-key": self.settings.brevo_api_key,
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        payload = {
            "sender": sender_obj,
            "to": [{"email": to_email}],
            "subject": subject,
            "htmlContent": html_body,
        }
        try:
            with httpx.Client(timeout=self.timeout, transport=self.transport) as client:
                resp = client.post(BREVO_API_URL, headers=headers, json=payload)
                resp.raise_for_status()
            return True
        except httpx.HTTPStatusError as exc:
            logger.error(
                "Brevo email delivery failed to %s (HTTP %s): %s",
                to_email,
                exc.response.status_code,
                exc.response.text[:400],
            )
            return False
        except httpx.HTTPError as exc:
            logger.error("Brevo email delivery failed to %s (network): %s", to_email, exc)
            return False

    def _send_via_resend(self, *, to_email: str, subject: str, html_body: str) -> bool:
        headers = {
            "Authorization": f"Bearer {self.settings.resend_api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "from": self.settings.email_from,
            "to": [to_email],
            "subject": subject,
            "html": html_body,
        }
        try:
            with httpx.Client(timeout=self.timeout, transport=self.transport) as client:
                resp = client.post(RESEND_API_URL, headers=headers, json=payload)
                resp.raise_for_status()
            return True
        except httpx.HTTPStatusError as exc:
            logger.error(
                "Resend email delivery failed to %s (HTTP %s): %s",
                to_email,
                exc.response.status_code,
                exc.response.text[:400],
            )
            return False
        except httpx.HTTPError as exc:
            logger.error("Resend email delivery failed to %s (network): %s", to_email, exc)
            return False
