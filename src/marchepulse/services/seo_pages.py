"""Public HTML pages (institutional B2B light theme), legal notices, and XML sitemap."""

from __future__ import annotations

import html
import xml.etree.ElementTree as ET

from marchepulse.config import Settings
from marchepulse.models import NormalizedTender

_BASE_STYLE = """
:root {
  color-scheme: light;
  --bg: #f8fafc;
  --surface: #ffffff;
  --surface-subtle: #f1f5f9;
  --text: #0f172a;
  --text-secondary: #334155;
  --muted: #64748b;
  --border: #e2e8f0;
  --border-strong: #cbd5e1;
  --accent: #1e3a8a;
  --accent-hover: #172554;
  --accent-soft: #eff6ff;
  --ok: #15803d;
  --ok-bg: #dcfce7;
  --danger: #b91c1c;
}
* { box-sizing: border-box; }
body {
  font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  margin: 0;
  background: var(--bg);
  color: var(--text);
  line-height: 1.6;
  -webkit-font-smoothing: antialiased;
}
a { color: var(--accent); text-decoration: none; }
a:hover { text-decoration: underline; }
.topbar {
  background: var(--surface);
  border-bottom: 1px solid var(--border);
  position: sticky;
  top: 0;
  z-index: 10;
}
.topbar-inner {
  max-width: 1060px;
  margin: 0 auto;
  padding: .85rem 1.25rem;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  flex-wrap: wrap;
}
.brand {
  display: inline-flex;
  align-items: center;
  gap: .55rem;
  font-weight: 700;
  font-size: 1.05rem;
  color: var(--text);
  text-decoration: none;
}
.brand:hover { text-decoration: none; }
.brand-mark {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 28px;
  height: 28px;
  border-radius: 6px;
  background: var(--accent);
  color: #ffffff;
  font-size: .8rem;
  font-weight: 700;
  letter-spacing: .02em;
}
.nav {
  display: flex;
  align-items: center;
  gap: 1.15rem;
  flex-wrap: wrap;
  font-size: .92rem;
}
.nav a { color: var(--text-secondary); font-weight: 500; }
.nav a:hover { color: var(--accent); text-decoration: none; }
.wrap { max-width: 1060px; margin: 0 auto; padding: 2.25rem 1.25rem 3rem; }
.hero {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 2rem 2rem 1.85rem;
  margin-bottom: 1.75rem;
}
.live-pill {
  display: inline-flex;
  align-items: center;
  gap: .45rem;
  padding: .25rem .7rem;
  border-radius: 999px;
  background: var(--ok-bg);
  color: var(--ok);
  font-size: .82rem;
  font-weight: 600;
  margin-bottom: .9rem;
}
.live-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--ok);
  display: inline-block;
  flex-shrink: 0;
}
h1 {
  font-size: 2rem;
  line-height: 1.22;
  letter-spacing: -.02em;
  margin: 0 0 .7rem;
  color: var(--text);
}
h2 {
  font-size: 1.25rem;
  letter-spacing: -.01em;
  margin: 0 0 .75rem;
  color: var(--text);
}
h3 { font-size: 1.05rem; margin: 0 0 .4rem; color: var(--text); }
.lead {
  color: var(--text-secondary);
  font-size: 1.05rem;
  max-width: 72ch;
  margin: 0 0 1.4rem;
}
.cta-row { display: flex; gap: .75rem; flex-wrap: wrap; align-items: center; }
.btn {
  display: inline-block;
  padding: .68rem 1.15rem;
  border-radius: 8px;
  text-decoration: none;
  font-weight: 600;
  cursor: pointer;
  border: 1px solid transparent;
  font-size: .93rem;
  transition: background .15s ease, border-color .15s ease;
}
.btn:hover { text-decoration: none; }
.btn-primary { background: var(--accent); color: #ffffff; }
.btn-primary:hover { background: var(--accent-hover); }
.btn-secondary {
  border-color: var(--border-strong);
  color: var(--text);
  background: var(--surface);
}
.btn-secondary:hover { background: var(--surface-subtle); }
.trust-strip {
  display: flex;
  flex-wrap: wrap;
  gap: 1.25rem;
  margin-top: 1.35rem;
  padding-top: 1.1rem;
  border-top: 1px solid var(--border);
  font-size: .85rem;
  color: var(--muted);
}
.trust-strip strong { color: var(--text-secondary); }
.section { margin-top: 2rem; }
.section-head {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  flex-wrap: wrap;
  gap: .5rem;
  margin-bottom: .85rem;
}
.grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 1rem;
}
.card {
  background: var(--surface);
  border-radius: 10px;
  padding: 1.3rem;
  border: 1px solid var(--border);
}
.card-featured {
  border: 2px solid var(--accent);
  background: #ffffff;
}
.price {
  font-size: 1.55rem;
  font-weight: 700;
  color: var(--text);
  margin: .35rem 0 .6rem;
}
.price span { font-size: .9rem; font-weight: 500; color: var(--muted); }
.badge {
  display: inline-block;
  padding: .18rem .55rem;
  border-radius: 6px;
  font-size: .78rem;
  font-weight: 600;
  background: var(--accent-soft);
  color: var(--accent);
  border: 1px solid #dbeafe;
  margin-right: .35rem;
  margin-bottom: .25rem;
  white-space: nowrap;
}
.badge-neutral {
  background: var(--surface-subtle);
  color: var(--text-secondary);
  border-color: var(--border);
}
.table-wrap {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 10px;
  overflow-x: auto;
}
table {
  width: 100%;
  border-collapse: collapse;
  font-size: .91rem;
}
th {
  text-align: left;
  font-weight: 600;
  font-size: .8rem;
  text-transform: uppercase;
  letter-spacing: .03em;
  color: var(--muted);
  background: var(--surface-subtle);
  padding: .75rem 1rem;
  border-bottom: 1px solid var(--border);
}
td {
  padding: .8rem 1rem;
  border-bottom: 1px solid var(--border);
  vertical-align: top;
}
tr:last-child td { border-bottom: none; }
td.col-title a { color: var(--text); font-weight: 600; }
td.col-title a:hover { color: var(--accent); }
.trial-box {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 1.35rem 1.5rem;
  margin: 1.5rem 0;
}
.trial-form { display: flex; gap: .75rem; flex-wrap: wrap; margin-top: .85rem; }
input[type="email"] {
  flex: 1;
  min-width: 240px;
  padding: .68rem .9rem;
  border-radius: 8px;
  border: 1px solid var(--border-strong);
  background: #ffffff;
  color: var(--text);
  font-size: .95rem;
}
input[type="email"]:focus {
  outline: 2px solid #93c5fd;
  border-color: var(--accent);
}
.billing-note {
  margin-top: .9rem;
  padding: .75rem 1rem;
  background: var(--surface-subtle);
  border: 1px solid var(--border);
  border-radius: 8px;
  font-size: .86rem;
  color: var(--text-secondary);
}
pre, code {
  background: var(--surface-subtle);
  color: var(--text);
  padding: .15rem .4rem;
  border-radius: 4px;
  font-size: .86rem;
  overflow-x: auto;
  border: 1px solid var(--border);
}
pre { padding: .85rem; }
pre code { border: none; padding: 0; background: transparent; }
.tender-item {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 1.1rem 1.25rem;
  margin-bottom: .8rem;
}
.meta { color: var(--muted); font-size: .88rem; margin-top: .35rem; }
.meta code { white-space: nowrap; }
.ref-chip { white-space: nowrap; }
footer {
  margin-top: 3rem;
  color: var(--muted);
  font-size: .86rem;
  border-top: 1px solid var(--border);
  padding-top: 1.35rem;
  line-height: 1.75;
}
footer a { color: var(--text-secondary); }
@media (max-width: 640px) {
  .hero { padding: 1.35rem; }
  h1 { font-size: 1.6rem; }
}
"""


def _layout(
    title: str,
    description: str,
    body_html: str,
    settings: Settings | None = None,
    canonical_path: str | None = None,
) -> str:
    pricing_nav = (
        '<a href="/#tarifs">Tarifs</a>'
        if (settings is not None and settings.direct_billing_enabled)
        else ""
    )
    portal_footer_link = (
        f' · <a href="{html.escape(settings.stripe_portal_url)}" rel="noopener" target="_blank">Gérer mon abonnement</a>'
        if (settings is not None and settings.stripe_portal_url)
        else ""
    )
    publisher_line = ""
    if settings is not None:
        pub = html.escape(settings.legal_publisher_name)
        siret = html.escape(settings.legal_siret)
        publisher_line = (
            f"Éditeur : <strong>{pub}</strong> · SIRET / SIREN : <code>{siret}</code><br />"
        )
    google_meta = (
        f'\n  <meta name="google-site-verification" content="{html.escape(settings.google_site_verification)}" />'
        if (settings is not None and settings.google_site_verification)
        else ""
    )
    canonical_tag = ""
    if settings is not None and canonical_path is not None:
        canonical_href = f"{settings.base_url.rstrip('/')}{canonical_path}"
        canonical_tag = f'\n  <link rel="canonical" href="{html.escape(canonical_href)}" />'
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(description)}" />{canonical_tag}{google_meta}
  <style>{_BASE_STYLE}</style>
</head>
<body>
  <header class="topbar">
    <div class="topbar-inner">
      <a class="brand" href="/">
        <span class="brand-mark">MP</span>
        <span>MarchePulse</span>
      </a>
      <nav class="nav" aria-label="Navigation principale">
        <a href="/marches">Appels d&rsquo;offres</a>
        {pricing_nav}
        <a href="/docs">Documentation API</a>
        <a href="/feed.xml">Flux RSS</a>
      </nav>
    </div>
  </header>
  <main class="wrap">
    {body_html}
    <footer>
      <div>
        <a href="/">Accueil</a> ·
        <a href="/marches">Appels d&rsquo;offres récents</a> ·
        <a href="/docs">Documentation API</a> ·
        <a href="/feed.xml">Flux RSS</a> ·
        <a href="/sitemap.xml">Sitemap</a> ·
        <a href="/mentions-legales">Mentions légales</a> ·
        <a href="/cgv">CGV</a> ·
        <a href="/confidentialite">Confidentialité</a>{portal_footer_link}
      </div>
      <div style="margin-top:.4rem;">
        {publisher_line}
        Données publiques réutilisées sous <strong>Licence Ouverte Etalab 2.0</strong> :
        BOAMP (DILA) &amp; API Recherche d&rsquo;entreprises (DINUM / INSEE). Service indépendant non affilié à l&rsquo;État français.
      </div>
    </footer>
  </main>
</body>
</html>"""


def _primary_api_cta(settings: Settings) -> tuple[str, str]:
    if settings.direct_billing_enabled:
        url = (
            settings.stripe_pro_url
            or settings.stripe_checkout_url
            or settings.lemonsqueezy_checkout_url
        )
        if url:
            return url, "Accès API & Alertes"
        return "#trial-form", "Démarrer l'essai gratuit"
    if settings.rapidapi_listing_url:
        return settings.rapidapi_listing_url, "Accéder à l'API sur RapidAPI"
    return "/docs", "Explorer la documentation API"


def _plan_cta_html(url: str, label: str = "S'abonner", *, primary: bool = False) -> str:
    if not url:
        return ""
    cls = "btn btn-primary" if primary else "btn btn-secondary"
    return (
        f'<p style="margin-top:1rem; margin-bottom:0;">'
        f'<a class="{cls}" href="{html.escape(url)}">{html.escape(label)}</a></p>'
    )


def _render_live_preview_table(
    tenders: list[NormalizedTender], total_count: int
) -> str:
    if not tenders:
        return ""
    rows: list[str] = []
    for t in tenders[:5]:
        deps = ", ".join(t.departments) or "FR"
        mtype = ", ".join(t.market_types) or "Public"
        deadline_txt = t.deadline[:10] if t.deadline else "Non précisée"
        buyer_txt = html.escape(t.buyer_name or "Acheteur public")
        siren_txt = (
            f'<br /><span style="color:var(--muted); font-size:.8rem;">SIREN {html.escape(t.buyer.siren)}</span>'
            if (t.buyer and t.buyer.siren)
            else ""
        )
        rows.append(
            f"""
            <tr>
              <td><span class="badge">{html.escape(deps)}</span><br /><span class="badge badge-neutral">{html.escape(mtype)}</span></td>
              <td class="col-title">
                <a href="/marches/{html.escape(t.idweb)}">{html.escape(t.title[:115])}</a>
                <div class="meta">Réf. BOAMP <code>{html.escape(t.idweb)}</code> · Publié le {html.escape(t.publication_date or '-')}</div>
              </td>
              <td>{buyer_txt}{siren_txt}</td>
              <td style="white-space:nowrap; font-weight:600; color:var(--text-secondary);">{html.escape(deadline_txt)}</td>
            </tr>
            """
        )
    return f"""
    <section class="section">
      <div class="section-head">
        <h2>Derniers appels d&rsquo;offres BOAMP ouverts</h2>
        <a href="/marches" style="font-weight:600; font-size:.92rem;">Voir les {total_count} avis indexés &rarr;</a>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Dép. / Type</th>
              <th>Objet du marché</th>
              <th>Acheteur public</th>
              <th>Date limite</th>
            </tr>
          </thead>
          <tbody>
            {"".join(rows)}
          </tbody>
        </table>
      </div>
    </section>
    """


def render_landing_html(
    settings: Settings,
    cached_tenders: int,
    active_departments: list[str],
    recent_tenders: list[NormalizedTender] | None = None,
) -> str:
    """Render the institutional B2B public landing page with live BOAMP proof."""
    cta_url, cta_label = _primary_api_cta(settings)
    tenders_list = recent_tenders or []

    latest_pub = next((t.publication_date for t in tenders_list if t.publication_date), "")
    sync_label = (
        f"Synchronisé BOAMP (dernière parution : {html.escape(latest_pub)}) · {cached_tenders} avis indexés"
        if latest_pub
        else f"Synchronisé BOAMP toutes les 6 h · {cached_tenders} avis indexés"
    )

    live_table_html = _render_live_preview_table(tenders_list, cached_tenders)

    dept_links = "".join(
        f'<a class="badge" href="/marches/departement/{html.escape(d)}">Dép. {html.escape(d)}</a>'
        for d in active_departments[:18]
    )
    dept_section = (
        f"""
        <section class="section card">
          <h3>Explorer les appels d&rsquo;offres par département</h3>
          <p style="margin:.4rem 0 0;">{dept_links}</p>
        </section>
        """
        if dept_links
        else ""
    )

    features_html = """
    <section class="section">
      <div class="grid">
        <article class="card">
          <h3>Données BOAMP normalisées</h3>
          <p style="margin:0; color:var(--text-secondary);">Filtrage précis par département, mots-clés, type de marché (Services, Fournitures, Travaux) et date limite de réponse.</p>
        </article>
        <article class="card">
          <h3>Enrichissement SIREN officiel</h3>
          <p style="margin:0; color:var(--text-secondary);">Identification automatique de l&rsquo;acheteur public via l&rsquo;API Recherche d&rsquo;entreprises (DINUM / INSEE).</p>
        </article>
        <article class="card">
          <h3>Alertes Email, Webhook &amp; API</h3>
          <p style="margin:0; color:var(--text-secondary);">Intégration directe par API REST OpenAPI, flux RSS/JSON public ou alertes automatisées toutes les 6 heures.</p>
        </article>
      </div>
    </section>
    """

    commercial_blocks = ""
    if settings.direct_billing_enabled:
        starter_btn = _plan_cta_html(
            settings.stripe_starter_url or settings.stripe_checkout_url, "Choisir Starter"
        )
        pro_btn = _plan_cta_html(
            settings.stripe_pro_url or settings.stripe_checkout_url,
            "Choisir Pro",
            primary=True,
        )
        enterprise_btn = _plan_cta_html(
            settings.stripe_enterprise_url or settings.stripe_checkout_url,
            "Choisir Enterprise",
        )
        portal_note = (
            f' · <a href="{html.escape(settings.stripe_portal_url)}" rel="noopener" target="_blank">Gérer ou résilier mon abonnement (Portail Stripe)</a>'
            if settings.stripe_portal_url
            else " depuis votre reçu Stripe"
        )
        commercial_blocks = f"""
    <section class="section" id="tarifs">
      <div class="section-head">
        <h2>Tarifs transparents et sans engagement</h2>
        <span style="color:var(--muted); font-size:.9rem;">Accès immédiat après validation · Résiliation en 1 clic</span>
      </div>
      <div class="grid">
        <article class="card">
          <h3>Starter</h3>
          <p class="price">19 € <span>/ mois</span></p>
          <p style="color:var(--text-secondary);">2 500 requêtes/mois, filtres département &amp; métier, enrichissement SIREN acheteur, alertes Email &amp; Webhook.</p>
          {starter_btn}
        </article>
        <article class="card card-featured">
          <div style="margin-bottom:.35rem;"><span class="badge">Recommandé</span></div>
          <h3>Pro</h3>
          <p class="price">49 € <span>/ mois</span></p>
          <p style="color:var(--text-secondary);">25 000 requêtes/mois, veille multi-critères illimitée, alertes automatiques toutes les 6 h, support prioritaire.</p>
          {pro_btn}
        </article>
        <article class="card">
          <h3>Enterprise</h3>
          <p class="price">149 € <span>/ mois</span></p>
          <p style="color:var(--text-secondary);">250 000 requêtes/mois pour CRM, ESN, cabinets de conseil et plateformes SaaS.</p>
          {enterprise_btn}
        </article>
      </div>
      <div class="billing-note">
        <strong>Paiement sécurisé et facturation gérés par Stripe (Stripe Managed Payments)</strong> — TVA calculée et facturée automatiquement, sans engagement de durée, résiliation en 1 clic{portal_note}.
      </div>
    </section>

    <section class="trial-box" id="trial-form-box">
      <h2 style="margin:0 0 .35rem; font-size:1.15rem;">Tester gratuitement l&rsquo;API (100 requêtes/mois)</h2>
      <p style="margin:0; color:var(--text-secondary); font-size:.94rem;">
        Générez une clé API gratuite immédiatement (aucune carte bancaire requise) pour tester les endpoints et vérifier la qualité des avis BOAMP.
      </p>
      <form class="trial-form" id="trial-form">
        <input type="email" id="trial-email" placeholder="prenom@entreprise.fr" required />
        <button class="btn btn-primary" type="submit">Générer ma clé gratuite</button>
      </form>
      <div id="trial-result" style="margin-top:.85rem;"></div>
    </section>
    """ + """
    <script>
      const form = document.getElementById('trial-form');
      const resultBox = document.getElementById('trial-result');
      form.addEventListener('submit', async (e) => {
        e.preventDefault();
        const email = document.getElementById('trial-email').value.trim();
        resultBox.textContent = 'Création de la clé en cours...';
        resultBox.style.color = 'var(--text-secondary)';
        try {
          const resp = await fetch('/v1/trial', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email })
          });
          const data = await resp.json();
          if (!resp.ok) {
            resultBox.textContent = data.detail || 'Erreur lors de la création.';
            resultBox.style.color = 'var(--danger)';
            return;
          }
          resultBox.innerHTML = '';
          resultBox.style.color = '';
          const okMsg = document.createElement('p');
          okMsg.style.color = 'var(--ok)';
          okMsg.style.fontWeight = '600';
          okMsg.textContent = 'Clé créée avec succès (copiez-la maintenant) :';
          const preKey = document.createElement('pre');
          const codeKey = document.createElement('code');
          codeKey.textContent = data.api_key;
          preKey.appendChild(codeKey);
          const preCurl = document.createElement('pre');
          const codeCurl = document.createElement('code');
          codeCurl.textContent = 'curl -H "X-API-Key: ' + data.api_key + '" ' + window.location.origin + '/v1/tenders?only_open=true';
          preCurl.appendChild(codeCurl);
          resultBox.append(okMsg, preKey, preCurl);
        } catch (err) {
          resultBox.textContent = 'Erreur réseau lors de la création.';
          resultBox.style.color = 'var(--danger)';
        }
      });
    </script>
        """

    body = f"""
    <section class="hero">
      <div class="live-pill"><span class="live-dot"></span> {sync_label}</div>
      <h1>Veille et API marchés publics BOAMP en temps réel</h1>
      <p class="lead">
        Consultez gratuitement les appels d&rsquo;offres publics français ouverts, enrichis des données officielles INSEE/SIREN des acheteurs, et automatisez vos alertes par email, webhook ou API REST.
      </p>
      <div class="cta-row">
        <a class="btn btn-primary" href="/marches">Consulter les derniers avis</a>
        <a class="btn btn-secondary" href="{html.escape(cta_url)}">{html.escape(cta_label)}</a>
        <a class="btn btn-secondary" href="/docs">Documentation OpenAPI</a>
      </div>
      <div class="trust-strip">
        <span><strong>Sources officielles :</strong> BOAMP (DILA) &amp; INSEE Sirene</span>
        <span><strong>Licence :</strong> Open Data Etalab 2.0</span>
        <span><strong>Paiement :</strong> Stripe Managed Payments (sans engagement)</span>
      </div>
    </section>
    {live_table_html}
    {features_html}
    {commercial_blocks}
    {dept_section}
    """
    return _layout(
        "MarchePulse — Veille et API marchés publics BOAMP",
        "Veille automatisée et API REST sur les appels d'offres publics français (BOAMP + enrichissement SIREN INSEE).",
        body,
        settings=settings,
        canonical_path="/",
    )


def render_tenders_directory_html(
    tenders: list[NormalizedTender],
    *,
    total: int,
    department: str | None,
    active_departments: list[str],
    settings: Settings | None = None,
) -> str:
    """Render public SEO directory page for open public procurement tenders."""
    heading = (
        f"Appels d'offres publics — Département {department}"
        if department
        else "Appels d'offres publics récents en France"
    )
    dept_pills = "".join(
        f'<a class="badge" href="/marches/departement/{html.escape(d)}">{html.escape(d)}</a>'
        for d in active_departments[:24]
    )
    cards: list[str] = []
    for t in tenders:
        deps = ", ".join(t.departments) or "FR"
        mtypes = ", ".join(t.market_types) or "Public"
        deadline_txt = t.deadline[:10] if t.deadline else "Non précisée"
        cards.append(
            f"""
            <article class="tender-item">
              <div>
                <span class="badge">{html.escape(deps)}</span>
                <span class="badge badge-neutral">{html.escape(mtypes)}</span>
              </div>
              <h2 style="font-size:1.05rem; margin:.4rem 0;">
                <a href="/marches/{html.escape(t.idweb)}" style="color:var(--text);">{html.escape(t.title)}</a>
              </h2>
              <div class="meta">
                Acheteur : <strong>{html.escape(t.buyer_name or 'Acheteur public')}</strong> ·
                <span class="ref-chip">Réf. <code>{html.escape(t.idweb)}</code></span> ·
                Publication : {html.escape(t.publication_date or '-')} ·
                Date limite : <strong>{html.escape(deadline_txt)}</strong>
              </div>
            </article>
            """
        )

    cards_html = (
        "".join(cards)
        if cards
        else "<p>Aucun marché ouvert trouvé pour ce filtre actuellement.</p>"
    )
    body = f"""
    <p><a href="/">&larr; Retour à l&rsquo;accueil</a></p>
    <h1>{html.escape(heading)}</h1>
    <p class="lead">{total} avis ouverts en base · Données officielles BOAMP &amp; enrichissement SIREN.</p>
    <div class="cta-row" style="margin-bottom:1.25rem;">
      <a class="btn btn-primary" href="/docs">Documentation OpenAPI</a>
      <a class="btn btn-secondary" href="/marches">Tous les départements</a>
    </div>
    <p style="margin-bottom:1.25rem;">{dept_pills}</p>
    {cards_html}
    """
    canonical = f"/marches/departement/{department}" if department else "/marches"
    return _layout(
        f"{heading} | MarchePulse",
        f"Consultez {total} appels d'offres publics BOAMP filtrés et enrichis.",
        body,
        settings=settings,
        canonical_path=canonical,
    )


def render_tender_detail_html(tender: NormalizedTender, settings: Settings) -> str:
    """Render public SEO detail page for one tender with buyer SIREN info."""
    deps = ", ".join(tender.departments) or "France"
    buyer_block = ""
    if tender.buyer and tender.buyer.siren:
        buyer_block = f"""
        <div class="card" style="margin-top:1rem;">
          <h3>Profil officiel de l&rsquo;acheteur (INSEE / DINUM)</h3>
          <p style="margin:.4rem 0 0;">
            <strong>{html.escape(tender.buyer.nom_complet or tender.buyer_name)}</strong><br />
            SIREN : <code>{html.escape(tender.buyer.siren)}</code> ·
            Commune : {html.escape(tender.buyer.commune or '-')} ({html.escape(tender.buyer.code_postal or '-')})
          </p>
        </div>
        """

    cta_url, _ = _primary_api_cta(settings)
    body = f"""
    <p><a href="/marches">&larr; Retour à la liste des marchés</a></p>
    <h1>{html.escape(tender.title)}</h1>
    <p class="lead">
      Acheteur : <strong>{html.escape(tender.buyer_name or 'Acheteur public')}</strong> ·
      Département(s) : {html.escape(deps)}
    </p>
    <div class="card">
      <p><strong>Référence BOAMP :</strong> <code>{html.escape(tender.idweb)}</code></p>
      <p><strong>Date de publication :</strong> {html.escape(tender.publication_date or '-')}</p>
      <p><strong>Date limite de réponse :</strong> <strong>{html.escape((tender.deadline or '-')[:16])}</strong></p>
      <p><strong>Type de marché :</strong> {html.escape(', '.join(tender.market_types) or '-')}</p>
      <p><strong>Procédure :</strong> {html.escape(tender.procedure or '-')}</p>
      <p><strong>Descripteurs :</strong> {html.escape(', '.join(tender.descriptors) or '-')}</p>
      <div class="cta-row" style="margin-top:1.25rem; margin-bottom:0;">
        <a class="btn btn-primary" href="{html.escape(tender.source_url)}" rel="noopener nofollow" target="_blank">Consulter l&rsquo;avis officiel BOAMP</a>
        <a class="btn btn-secondary" href="{html.escape(cta_url)}">Recevoir ce type d&rsquo;alerte</a>
      </div>
    </div>
    {buyer_block}
    """
    return _layout(
        f"{tender.title[:70]} — Marchés publics {deps} | MarchePulse",
        f"Appel d'offres public {tender.idweb} par {tender.buyer_name} ({deps}).",
        body,
        settings=settings,
        canonical_path=f"/marches/{tender.idweb}",
    )


def render_mentions_legales_html(settings: Settings) -> str:
    """Render French LCEN legal notice page parameterized by environment settings."""
    publisher = html.escape(settings.legal_publisher_name)
    siret = html.escape(settings.legal_siret)
    address = html.escape(settings.legal_address)
    email = html.escape(settings.legal_email)
    host = html.escape(settings.legal_host)
    body = f"""
    <p><a href="/">&larr; Retour à l&rsquo;accueil</a></p>
    <h1>Mentions légales</h1>
    <p class="lead">Conformément aux dispositions de la loi n&deg; 2004-575 du 21 juin 2004 pour la confiance dans l&rsquo;économie numérique (LCEN).</p>
    <section class="card" style="margin-bottom:1rem;">
      <h2>1. Éditeur du service</h2>
      <p>
        <strong>Service :</strong> MarchePulse (veille et API B2B sur les marchés publics français)<br />
        <strong>Éditeur / Directeur de publication :</strong> {publisher}<br />
        <strong>Statut :</strong> Entrepreneur individuel (micro-entreprise, France)<br />
        <strong>SIRET / SIREN :</strong> <code>{siret}</code><br />
        <strong>Adresse :</strong> {address}<br />
        <strong>Contact :</strong> <a href="mailto:{email}">{email}</a>
      </p>
    </section>
    <section class="card" style="margin-bottom:1rem;">
      <h2>2. Hébergement</h2>
      <p>{host}</p>
    </section>
    <section class="card" style="margin-bottom:1rem;">
      <h2>3. Sources de données publiques</h2>
      <p>
        Les données d&rsquo;appels d&rsquo;offres et d&rsquo;acheteurs publics diffusées sur MarchePulse proviennent de sources ouvertes officielles réutilisées sous
        <strong>Licence Ouverte Etalab 2.0</strong> : Bulletin Officiel des Annonces des Marchés Publics (BOAMP / DILA) et API Recherche d&rsquo;entreprises (DINUM / INSEE).
        MarchePulse est un service privé indépendant et n&rsquo;est pas affilié à l&rsquo;État français.
      </p>
    </section>
    <section class="card">
      <h2>4. Propriété intellectuelle</h2>
      <p>
        Le code source, l&rsquo;interface, la structure de l&rsquo;API et la marque MarchePulse restent la propriété exclusive de l&rsquo;éditeur.
        Toute reproduction non autorisée hors des données sous Licence Ouverte est interdite.
      </p>
    </section>
    """
    return _layout(
        "Mentions légales | MarchePulse",
        "Mentions légales de MarchePulse (éditeur, SIRET, hébergement et sources Open Data).",
        body,
        settings=settings,
        canonical_path="/mentions-legales",
    )


def render_cgv_html(settings: Settings) -> str:
    """Render B2B Terms of Sale (CGV) adapted for French micro-entreprise + Stripe Managed Payments."""
    publisher = html.escape(settings.legal_publisher_name)
    email = html.escape(settings.legal_email)
    body = f"""
    <p><a href="/">&larr; Retour à l&rsquo;accueil</a></p>
    <h1>Conditions Générales de Vente (CGV B2B)</h1>
    <p class="lead">Applicables aux abonnements SaaS et accès API professionnels fournis par MarchePulse.</p>
    <section class="card" style="margin-bottom:1rem;">
      <h2>1. Objet et champ d&rsquo;application</h2>
      <p>
        Les présentes Conditions Générales de Vente régissent l&rsquo;accès aux services en ligne <strong>MarchePulse</strong>
        (veille automatisée BOAMP, alertes email/webhook et API REST enrichie) édités par {publisher}.
        Les offres MarchePulse sont destinées exclusivement à une clientèle professionnelle (<strong>B2B</strong> : entreprises,
        associations, indépendants, cabinets de conseil et organismes).
      </p>
    </section>
    <section class="card" style="margin-bottom:1rem;">
      <h2>2. Tarifs, paiement et facturation (Merchant of Record)</h2>
      <p>
        Les tarifs des abonnements mensuels (Starter 19 €/mois, Pro 49 €/mois, Enterprise 149 €/mois) sont indiqués
        sur la page d&rsquo;accueil et la page de commande.
      </p>
      <p>
        Les paiements par carte bancaire, la collecte de la TVA applicable selon le pays du client et l&rsquo;émission des factures
        sont gérés par notre revendeur officiel (<em>Merchant of Record</em>) : <strong>Stripe (Stripe Managed Payments / Stripe Payments Europe, Ltd.)</strong>.
        En validant votre commande, vous acceptez également les conditions d&rsquo;achat de Stripe.
      </p>
    </section>
    <section class="card" style="margin-bottom:1rem;">
      <h2>3. Durée, renouvellement et résiliation sans engagement</h2>
      <p>
        Les abonnements sont conclus sans engagement de durée et se renouvellent automatiquement chaque mois.
        Le client peut résilier à tout moment en un clic depuis son portail de facturation Stripe{
            f' (<a href="{html.escape(settings.stripe_portal_url)}" rel="noopener" target="_blank">accéder au portail client</a>)'
            if settings.stripe_portal_url
            else " (lien présent sur chaque reçu)"
        }
        ou par email à <a href="mailto:{email}">{email}</a>. La résiliation prend effet à la fin de la période déjà payée.
      </p>
    </section>
    <section class="card" style="margin-bottom:1rem;">
      <h2>4. Remboursement et droit de rétractation</h2>
      <p>
        S&rsquo;agissant de prestations numériques B2B exécutées immédiatement après création de la clé API (avec offre d&rsquo;essai gratuit
        préalable disponible), le droit de rétractation consommateur ne s&rsquo;applique pas. Toute demande commerciale de remboursement
        en cas d&rsquo;incident technique avéré peut être adressée sous 14 jours à <a href="mailto:{email}">{email}</a>.
      </p>
    </section>
    <section class="card" style="margin-bottom:1rem;">
      <h2>5. Disponibilité et responsabilité</h2>
      <p>
        MarchePulse met en œuvre des moyens raisonnables pour assurer la continuité du service et la fraîcheur des données.
        Les avis étant issus des API officielles BOAMP et DINUM/INSEE, l&rsquo;éditeur ne saurait être tenu responsable d&rsquo;une erreur,
        d&rsquo;un retard de publication ou d&rsquo;une indisponibilité de ces sources publiques. Il appartient toujours au client de vérifier
        l&rsquo;avis officiel BOAMP avant de déposer une offre.
      </p>
    </section>
    <section class="card">
      <h2>6. Droit applicable</h2>
      <p>
        Les présentes CGV sont soumises au droit français. Tout litige relatif à leur exécution fera l&rsquo;objet d&rsquo;une recherche
        de solution amiable préalable avant saisine des tribunaux compétents.
      </p>
    </section>
    """
    return _layout(
        "Conditions Générales de Vente (CGV) | MarchePulse",
        "CGV B2B MarchePulse : abonnements sans engagement, facturation Stripe Managed Payments et responsabilité.",
        body,
        settings=settings,
        canonical_path="/cgv",
    )


def render_confidentialite_html(settings: Settings) -> str:
    """Render GDPR privacy policy page."""
    publisher = html.escape(settings.legal_publisher_name)
    email = html.escape(settings.legal_email)
    body = f"""
    <p><a href="/">&larr; Retour à l&rsquo;accueil</a></p>
    <h1>Politique de confidentialité (RGPD)</h1>
    <p class="lead">Information sur le traitement des données personnelles collectées via MarchePulse.</p>
    <section class="card" style="margin-bottom:1rem;">
      <h2>1. Responsable du traitement</h2>
      <p>
        Le responsable du traitement est {publisher}. Pour toute question relative à vos données personnelles,
        contactez : <a href="mailto:{email}">{email}</a>.
      </p>
    </section>
    <section class="card" style="margin-bottom:1rem;">
      <h2>2. Données collectées et finalités</h2>
      <p>
        MarchePulse applique un principe de minimisation stricte et ne collecte que les données nécessaires à la fourniture du service :
      </p>
      <ul>
        <li><strong>Adresse email professionnelle</strong> : création de compte essai/abonné, envoi de la clé API et réception des alertes d&rsquo;appels d&rsquo;offres.</li>
        <li><strong>Critères de veille et URL de webhook</strong> : filtrage automatisé des avis BOAMP configurés par l&rsquo;utilisateur.</li>
        <li><strong>Empreinte cryptographique (hash SHA-256) de la clé API et compteurs d&rsquo;usage</strong> : authentification et gestion des quotas.</li>
        <li><strong>Journaux techniques serveur</strong> : sécurité et diagnostic d&rsquo;incidents.</li>
      </ul>
      <p>Aucune donnée bancaire n&rsquo;est stockée sur nos serveurs : les paiements sont traités exclusivement par Stripe (Stripe Managed Payments).</p>
    </section>
    <section class="card" style="margin-bottom:1rem;">
      <h2>3. Sous-traitants techniques</h2>
      <ul>
        <li><strong>Render</strong> : hébergement de l&rsquo;application API et web.</li>
        <li><strong>Neon</strong> : hébergement de la base de données PostgreSQL.</li>
        <li><strong>Brevo / Resend</strong> : envoi des emails transactionnels et alertes de veille.</li>
        <li><strong>Stripe (Stripe Managed Payments)</strong> : paiement, facturation et gestion de la TVA (Merchant of Record).</li>
      </ul>
    </section>
    <section class="card" style="margin-bottom:1rem;">
      <h2>4. Durée de conservation et cookies</h2>
      <p>
        Les données de compte et d&rsquo;alerte sont conservées pendant toute la durée d&rsquo;activation du compte, puis supprimées
        dans un délai maximal de 12 mois après résiliation ou sur simple demande. MarchePulse n&rsquo;utilise aucun cookie
        publicitaire ni traceur tiers de profilage.
      </p>
    </section>
    <section class="card">
      <h2>5. Vos droits (RGPD)</h2>
      <p>
        Conformément au Règlement Général sur la Protection des Données (RGPD), vous disposez d&rsquo;un droit d&rsquo;accès,
        de rectification, d&rsquo;effacement, de limitation et de portabilité de vos données en écrivant à
        <a href="mailto:{email}">{email}</a>. Vous pouvez également introduire une réclamation auprès de la CNIL (www.cnil.fr).
      </p>
    </section>
    """
    return _layout(
        "Politique de confidentialité | MarchePulse",
        "Politique de confidentialité RGPD de MarchePulse : données traitées, sous-traitants et droits.",
        body,
        settings=settings,
        canonical_path="/confidentialite",
    )


def render_payment_success_html(settings: Settings) -> str:
    """Render clean post-Stripe checkout confirmation page."""
    email = html.escape(settings.legal_email)
    portal_cta = (
        f'<a class="btn btn-secondary" href="{html.escape(settings.stripe_portal_url)}" rel="noopener" target="_blank">Gérer mon abonnement (Stripe)</a>'
        if settings.stripe_portal_url
        else ""
    )
    body = f"""
    <p><a href="/">&larr; Retour à l&rsquo;accueil</a></p>
    <section class="hero" style="margin-top:1rem;">
      <div class="live-pill"><span class="live-dot"></span> Abonnement confirmé</div>
      <h1>Merci ! Votre abonnement MarchePulse est actif</h1>
      <p class="lead">
        Votre clé API personnelle vient d&rsquo;être générée automatiquement et envoyée par email
        (pensez à vérifier vos onglets Notifications / Indésirables si vous ne la voyez pas sous 2 minutes).
      </p>
      <div class="cta-row">
        <a class="btn btn-primary" href="/docs">Ouvrir la documentation API</a>
        <a class="btn btn-secondary" href="/marches">Voir les derniers avis BOAMP</a>
        {portal_cta}
      </div>
      <p class="meta" style="margin-top:1.1rem;">
        Besoin d&rsquo;aide ou de renvoyer votre clé ? Contactez <a href="mailto:{email}">{email}</a>.
      </p>
    </section>
    """
    return _layout(
        "Abonnement confirmé | MarchePulse",
        "Confirmation de votre abonnement MarchePulse et accès immédiat à l'API BOAMP.",
        body,
        settings=settings,
        canonical_path="/paiement-reussi",
    )


def build_sitemap_xml(
    base_url: str, departments: list[str], tenders: list[NormalizedTender]
) -> str:
    """Build XML sitemap covering landing, directory, legal pages, department pages, and recent tenders."""
    root = ET.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    urls = [
        f"{base_url}/",
        f"{base_url}/marches",
        f"{base_url}/mentions-legales",
        f"{base_url}/cgv",
        f"{base_url}/confidentialite",
    ]
    urls.extend(f"{base_url}/marches/departement/{dep}" for dep in departments)
    urls.extend(f"{base_url}/marches/{t.idweb}" for t in tenders)

    for loc in urls:
        url_el = ET.SubElement(root, "url")
        ET.SubElement(url_el, "loc").text = loc

    return ET.tostring(root, encoding="unicode", xml_declaration=True)
