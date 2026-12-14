"""Public HTML SEO pages and XML sitemap rendering for organic acquisition."""

from __future__ import annotations

import html
import xml.etree.ElementTree as ET

from marchepulse.config import Settings
from marchepulse.models import NormalizedTender

_BASE_STYLE = """
:root { color-scheme: dark; --bg: #0f172a; --card: #1e293b; --text: #f8fafc; --muted: #94a3b8; --accent: #38bdf8; --ok: #22c55e; }
* { box-sizing: border-box; }
body { font-family: system-ui, -apple-system, sans-serif; margin: 0; background: var(--bg); color: var(--text); line-height: 1.6; }
.wrap { max-width: 980px; margin: 0 auto; padding: 2.5rem 1.25rem; }
a { color: var(--accent); }
h1 { font-size: 2.2rem; margin: 0 0 .5rem; }
.lead { color: var(--muted); font-size: 1.1rem; margin-bottom: 1.75rem; }
.cta-row { display: flex; gap: .75rem; flex-wrap: wrap; margin-bottom: 2rem; }
.btn { display: inline-block; padding: .7rem 1.15rem; border-radius: .5rem; text-decoration: none; font-weight: 600; cursor: pointer; border: none; font-size: .95rem; }
.btn-primary { background: var(--accent); color: #0f172a; }
.btn-secondary { border: 1px solid #475569; color: var(--text); background: transparent; }
.grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 1rem; margin-top: 1.5rem; }
.card { background: var(--card); border-radius: .75rem; padding: 1.25rem; border: 1px solid #334155; }
.price { font-size: 1.5rem; font-weight: 700; color: var(--accent); margin: .25rem 0 .5rem; }
.badge { display: inline-block; padding: .15rem .5rem; border-radius: 999px; font-size: .8rem; background: #0284c733; color: #7dd3fc; margin-right: .35rem; }
.trial-box { background: var(--card); border: 1px solid #334155; border-radius: .75rem; padding: 1.25rem; margin: 1.5rem 0; }
.trial-form { display: flex; gap: .75rem; flex-wrap: wrap; margin-top: .75rem; }
input[type="email"] { flex: 1; min-width: 220px; padding: .7rem .9rem; border-radius: .5rem; border: 1px solid #475569; background: #020617; color: var(--text); font-size: .95rem; }
pre, code { background: #020617; padding: .2rem .4rem; border-radius: .35rem; font-size: .88rem; overflow-x: auto; }
pre { padding: .85rem; }
.tender-item { background: var(--card); border: 1px solid #334155; border-radius: .75rem; padding: 1rem 1.25rem; margin-bottom: .9rem; }
.meta { color: var(--muted); font-size: .9rem; margin-top: .35rem; }
footer { margin-top: 3rem; color: var(--muted); font-size: .9rem; border-top: 1px solid #1e293b; padding-top: 1.25rem; }
"""


def _layout(title: str, description: str, body_html: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(description)}" />
  <style>{_BASE_STYLE}</style>
</head>
<body>
  <main class="wrap">
    {body_html}
    <footer>
      <a href="/">Accueil</a> ·
      <a href="/marches">Appels d'offres recents</a> ·
      <a href="/docs">Documentation API</a> ·
      <a href="/feed.xml">Flux RSS</a> ·
      <a href="/sitemap.xml">Sitemap</a> ·
      <a href="/mentions-legales">Mentions legales</a> ·
      <a href="/cgv">CGV</a> ·
      <a href="/confidentialite">Confidentialite</a>
      <br />Donnees publiques sous Licence Ouverte Etalab 2.0 : BOAMP (DILA) &amp; API Recherche d'entreprises (DINUM / INSEE).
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
            return url, "Passer a l'offre Pro"
        return "#trial-form", "Demarrer l'essai gratuit"
    if settings.rapidapi_listing_url:
        return settings.rapidapi_listing_url, "Acceder a l'API sur RapidAPI"
    return "/docs", "Explorer la specification OpenAPI"


def _plan_cta_html(url: str, label: str = "S'abonner") -> str:
    if not url:
        return ""
    return f'<p style="margin-top:.85rem; margin-bottom:0;"><a class="btn btn-primary" href="{html.escape(url)}">{html.escape(label)}</a></p>'


def render_landing_html(
    settings: Settings, cached_tenders: int, active_departments: list[str]
) -> str:
    """Render the public API/Open-Data landing page (RapidAPI-only or direct billing)."""
    cta_url, cta_label = _primary_api_cta(settings)
    dept_links = "".join(
        f'<a class="badge" href="/marches/departement/{html.escape(d)}">Dept. {html.escape(d)}</a>'
        for d in active_departments[:12]
    )
    dept_section = (
        f'<p style="margin-top:1.5rem">Exploration par departement : {dept_links}</p>'
        if dept_links
        else ""
    )

    commercial_blocks = ""
    if settings.direct_billing_enabled:
        starter_btn = _plan_cta_html(settings.stripe_starter_url or settings.stripe_checkout_url)
        pro_btn = _plan_cta_html(settings.stripe_pro_url or settings.stripe_checkout_url)
        enterprise_btn = _plan_cta_html(
            settings.stripe_enterprise_url or settings.stripe_checkout_url
        )
        commercial_blocks = f"""
    <section class="trial-box">
      <h2 style="margin:0 0 .35rem; font-size:1.2rem;">Tester gratuitement maintenant (100 requetes/mois)</h2>
      <p style="margin:0; color:var(--muted); font-size:.95rem;">
        Obtenez une cle API instantanement pour tester les endpoints et configurer vos alertes.
      </p>
      <form class="trial-form" id="trial-form">
        <input type="email" id="trial-email" placeholder="vous@entreprise.fr" required />
        <button class="btn btn-primary" type="submit">Generer ma cle gratuite</button>
      </form>
      <div id="trial-result" style="margin-top:.85rem;"></div>
    </section>

    <section class="grid">
      <article class="card">
        <h3>Starter</h3>
        <p class="price">19 EUR / mois</p>
        <p>2 500 requetes/mois, filtres departement &amp; CPV, enrichissement acheteur, alertes Webhook/Email.</p>
        {starter_btn}
      </article>
      <article class="card">
        <h3>Pro</h3>
        <p class="price">49 EUR / mois</p>
        <p>25 000 requetes/mois, veille multi-criteres illimitee, support prioritaire.</p>
        {pro_btn}
      </article>
      <article class="card">
        <h3>Enterprise</h3>
        <p class="price">149 EUR / mois</p>
        <p>250 000 requetes/mois pour CRM, ESN, cabinets de conseil et plateformes SaaS.</p>
        {enterprise_btn}
      </article>
    </section>
    """ + """
    <script>
      const form = document.getElementById('trial-form');
      const resultBox = document.getElementById('trial-result');
      form.addEventListener('submit', async (e) => {
        e.preventDefault();
        const email = document.getElementById('trial-email').value.trim();
        resultBox.textContent = 'Creation de la cle en cours...';
        try {
          const resp = await fetch('/v1/trial', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email })
          });
          const data = await resp.json();
          if (!resp.ok) {
            resultBox.textContent = data.detail || 'Erreur';
            resultBox.style.color = '#f87171';
            return;
          }
          resultBox.innerHTML = '';
          resultBox.style.color = '';
          const okMsg = document.createElement('p');
          okMsg.style.color = 'var(--ok)';
          okMsg.textContent = 'Cle creee (copiez-la maintenant) :';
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
          resultBox.textContent = 'Erreur reseau lors de la creation.';
        }
      });
    </script>
        """
    else:
        commercial_blocks = """
    <section class="grid">
      <article class="card">
        <h3>Donnees BOAMP normalisees</h3>
        <p>Filtrage par departement, mots-cles, type de marche (SERVICES, FOURNITURES, TRAVAUX) et calcul automatique du delai restant.</p>
      </article>
      <article class="card">
        <h3>Enrichissement SIREN officiel</h3>
        <p>Qualification automatique de l'acheteur public via l'API Recherche d'entreprises (DINUM / INSEE).</p>
      </article>
      <article class="card">
        <h3>Alertes Webhook &amp; RSS</h3>
        <p>Abonnements multi-criteres automatises via API ou flux public RSS/JSON.</p>
      </article>
    </section>
        """

    body = f"""
    <h1>MarchePulse API</h1>
    <p class="lead">
      API REST normalisee sur les appels d'offres publics francais (BOAMP + enrichissement SIREN officiel).
      Actuellement <strong>{cached_tenders}</strong> avis indexes.
    </p>
    <div class="cta-row">
      <a class="btn btn-primary" href="{html.escape(cta_url)}">{html.escape(cta_label)}</a>
      <a class="btn btn-secondary" href="/marches">Parcourir les avis publics</a>
      <a class="btn btn-secondary" href="/docs">Documentation OpenAPI</a>
    </div>
    {commercial_blocks}
    {dept_section}
    """
    return _layout(
        "MarchePulse — API & Open Data Marches Publics BOAMP",
        "API REST normalisee sur les appels d'offres publics francais (BOAMP + SIREN).",
        body,
    )


def render_tenders_directory_html(
    tenders: list[NormalizedTender],
    *,
    total: int,
    department: str | None,
    active_departments: list[str],
) -> str:
    """Render public SEO directory page for open public procurement tenders."""
    heading = (
        f"Appels d'offres publics — Departement {department}"
        if department
        else "Appels d'offres publics recents en France"
    )
    dept_pills = "".join(
        f'<a class="badge" href="/marches/departement/{html.escape(d)}">{html.escape(d)}</a>'
        for d in active_departments[:20]
    )
    cards: list[str] = []
    for t in tenders:
        deps = ", ".join(t.departments) or "FR"
        mtypes = ", ".join(t.market_types) or "Public"
        deadline_txt = t.deadline[:10] if t.deadline else "Non precisee"
        cards.append(
            f"""
            <article class="tender-item">
              <div>
                <span class="badge">{html.escape(deps)}</span>
                <span class="badge">{html.escape(mtypes)}</span>
              </div>
              <h2 style="font-size:1.1rem; margin:.4rem 0;">
                <a href="/marches/{html.escape(t.idweb)}">{html.escape(t.title)}</a>
              </h2>
              <div class="meta">
                Acheteur : <strong>{html.escape(t.buyer_name or 'Acheteur public')}</strong> ·
                Publication : {html.escape(t.publication_date or '-')} ·
                Date limite : {html.escape(deadline_txt)}
              </div>
            </article>
            """
        )

    cards_html = (
        "".join(cards)
        if cards
        else "<p>Aucun marche ouvert trouve pour ce filtre actuellement.</p>"
    )
    body = f"""
    <h1>{html.escape(heading)}</h1>
    <p class="lead">{total} avis en base · Donnees normalisees BOAMP &amp; SIREN.</p>
    <div class="cta-row">
      <a class="btn btn-primary" href="/docs">Documentation OpenAPI</a>
      <a class="btn btn-secondary" href="/marches">Tous les departements</a>
    </div>
    <p>{dept_pills}</p>
    {cards_html}
    """
    return _layout(
        f"{heading} | MarchePulse",
        f"Consultez {total} appels d'offres publics BOAMP filtres et enrichis.",
        body,
    )


def render_tender_detail_html(tender: NormalizedTender, settings: Settings) -> str:
    """Render public SEO detail page for one tender with buyer SIREN info."""
    deps = ", ".join(tender.departments) or "France"
    buyer_block = ""
    if tender.buyer and tender.buyer.siren:
        buyer_block = f"""
        <div class="card" style="margin-top:1rem;">
          <h3 style="margin-top:0;">Profil officiel de l'acheteur</h3>
          <p>
            <strong>{html.escape(tender.buyer.nom_complet or tender.buyer_name)}</strong><br />
            SIREN : <code>{html.escape(tender.buyer.siren)}</code> ·
            Commune : {html.escape(tender.buyer.commune or '-')} ({html.escape(tender.buyer.code_postal or '-')})
          </p>
        </div>
        """

    cta_url, _ = _primary_api_cta(settings)
    body = f"""
    <p><a href="/marches">&larr; Retour a la liste des marches</a></p>
    <h1>{html.escape(tender.title)}</h1>
    <p class="lead">
      Acheteur : <strong>{html.escape(tender.buyer_name or 'Acheteur public')}</strong> ·
      Departement(s) : {html.escape(deps)}
    </p>
    <div class="card">
      <p><strong>Reference BOAMP :</strong> <code>{html.escape(tender.idweb)}</code></p>
      <p><strong>Date de publication :</strong> {html.escape(tender.publication_date or '-')}</p>
      <p><strong>Date limite de reponse :</strong> {html.escape((tender.deadline or '-')[:16])}</p>
      <p><strong>Type de marche :</strong> {html.escape(', '.join(tender.market_types) or '-')}</p>
      <p><strong>Procedure :</strong> {html.escape(tender.procedure or '-')}</p>
      <p><strong>Descripteurs :</strong> {html.escape(', '.join(tender.descriptors) or '-')}</p>
      <div class="cta-row" style="margin-top:1rem; margin-bottom:0;">
        <a class="btn btn-primary" href="{html.escape(tender.source_url)}" rel="noopener nofollow" target="_blank">Voir l'avis officiel BOAMP</a>
        <a class="btn btn-secondary" href="{html.escape(cta_url)}">Utiliser l'API</a>
      </div>
    </div>
    {buyer_block}
    """
    return _layout(
        f"{tender.title[:70]} — Marches publics {deps} | MarchePulse",
        f"Appel d'offres public {tender.idweb} par {tender.buyer_name} ({deps}).",
        body,
    )


def render_mentions_legales_html(settings: Settings) -> str:
    """Render French LCEN legal notice page parameterized by environment settings."""
    publisher = html.escape(settings.legal_publisher_name)
    siret = html.escape(settings.legal_siret)
    address = html.escape(settings.legal_address)
    email = html.escape(settings.legal_email)
    host = html.escape(settings.legal_host)
    body = f"""
    <p><a href="/">&larr; Retour a l'accueil</a></p>
    <h1>Mentions legales</h1>
    <p class="lead">Conformement aux dispositions de la loi n&deg; 2004-575 du 21 juin 2004 pour la confiance dans l'economie numerique (LCEN).</p>
    <section class="card" style="margin-bottom:1rem;">
      <h2>1. Editeur du service</h2>
      <p>
        <strong>Service :</strong> MarchePulse (veille et API B2B sur les marches publics francais)<br />
        <strong>Editeur / Directeur de publication :</strong> {publisher}<br />
        <strong>Statut :</strong> Entrepreneur individuel (micro-entreprise, France)<br />
        <strong>SIRET :</strong> <code>{siret}</code><br />
        <strong>Adresse :</strong> {address}<br />
        <strong>Contact :</strong> <a href="mailto:{email}">{email}</a>
      </p>
    </section>
    <section class="card" style="margin-bottom:1rem;">
      <h2>2. Hebergement</h2>
      <p>{host}</p>
    </section>
    <section class="card" style="margin-bottom:1rem;">
      <h2>3. Sources de donnees publiques</h2>
      <p>
        Les donnees d'appels d'offres et d'acheteurs publics diffusees sur MarchePulse proviennent de sources ouvertes officielles re-utilisees sous
        <strong>Licence Ouverte Etalab 2.0</strong> : Bulletin Officiel des Annonces des Marches Publics (BOAMP / DILA) et API Recherche d'entreprises (DINUM / INSEE).
        MarchePulse est un service prive independant et n'est pas affilie a l'Etat francais.
      </p>
    </section>
    <section class="card">
      <h2>4. Propriete intellectuelle</h2>
      <p>
        Le code source, l'interface, la structure de l'API et la marque MarchePulse restent la propriete exclusive de l'editeur.
        Toute reproduction non autorisee hors des donnees sous Licence Ouverte est interdite.
      </p>
    </section>
    """
    return _layout(
        "Mentions legales | MarchePulse",
        "Mentions legales de MarchePulse (editeur, SIRET, hebergement et sources Open Data).",
        body,
    )


def render_cgv_html(settings: Settings) -> str:
    """Render B2B Terms of Sale (CGV) adapted for French micro-entreprise + Lemon Squeezy MoR."""
    publisher = html.escape(settings.legal_publisher_name)
    email = html.escape(settings.legal_email)
    body = f"""
    <p><a href="/">&larr; Retour a l'accueil</a></p>
    <h1>Conditions Generales de Vente (CGV B2B)</h1>
    <p class="lead">Applicables aux abonnements SaaS et acces API professionnels fournis par MarchePulse.</p>
    <section class="card" style="margin-bottom:1rem;">
      <h2>1. Objet et champ d'application</h2>
      <p>
        Les presentes Conditions Generales de Vente regissent l'acces aux services en ligne <strong>MarchePulse</strong>
        (veille automatisee BOAMP, alertes email/webhook et API REST enrichie) edites par {publisher}.
        Les offres MarchePulse sont destinees exclusivement a une clientele professionnelle (<strong>B2B</strong> : entreprises,
        associations, independants, cabinets de conseil et organismes).
      </p>
    </section>
    <section class="card" style="margin-bottom:1rem;">
      <h2>2. Tarifs, paiement et facturation (Merchant of Record)</h2>
      <p>
        Les tarifs des abonnements mensuels (Starter 19 EUR/mois, Pro 49 EUR/mois, Enterprise 149 EUR/mois) sont indiques
        sur la page d'accueil et la page de commande.
      </p>
      <p>
        Les paiements par carte bancaire, la collecte de la TVA applicable selon le pays du client et l'emission des factures
        sont geres par notre revendeur officiel (<em>Merchant of Record</em>) : <strong>Stripe (Stripe Managed Payments / Stripe Payments Europe, Ltd.)</strong>.
        En validant votre commande, vous acceptez egalement les conditions d'achat de Stripe.
      </p>
    </section>
    <section class="card" style="margin-bottom:1rem;">
      <h2>3. Duree, renouvellement et resiliation sans engagement</h2>
      <p>
        Les abonnements sont conclus sans engagement de duree et se renouvellent automatiquement chaque mois.
        Le client peut resilier a tout moment en un clic depuis son portail de facturation Stripe (lien present sur chaque recu)
        ou par email a <a href="mailto:{email}">{email}</a>. La resiliation prend effet a la fin de la periode deja payee.
      </p>
    </section>
    <section class="card" style="margin-bottom:1rem;">
      <h2>4. Remboursement et droit de retractation</h2>
      <p>
        S'agissant de prestations numeriques B2B executees immediatement apres creation de la cle API (avec offre d'essai gratuit
        prealable disponible), le droit de retractation consommateur ne s'applique pas. Toute demande commerciale de remboursement
        en cas d'incident technique averee peut etre adressee sous 14 jours a <a href="mailto:{email}">{email}</a>.
      </p>
    </section>
    <section class="card" style="margin-bottom:1rem;">
      <h2>5. Disponibilite et responsabilite</h2>
      <p>
        MarchePulse met en oeuvre des moyens raisonnables pour assurer la continuite du service et la fraicheur des donnees.
        Les avis etant issus des API officielles BOAMP et DINUM/INSEE, l'editeur ne saurait etre tenu responsable d'une erreur,
        d'un retard de publication ou d'une indisponibilite de ces sources publiques. Il appartient toujours au client de verifier
        l'avis officiel BOAMP avant de deposer une offre.
      </p>
    </section>
    <section class="card">
      <h2>6. Droit applicable</h2>
      <p>
        Les presentes CGV sont soumises au droit francais. Tout litige relatif a leur execution fera l'objet d'une recherche
        de solution amiable prealable avant saisine des tribunaux competents.
      </p>
    </section>
    """
    return _layout(
        "Conditions Generales de Vente (CGV) | MarchePulse",
        "CGV B2B MarchePulse : abonnements sans engagement, facturation Stripe Managed Payments et responsabilite.",
        body,
    )


def render_confidentialite_html(settings: Settings) -> str:
    """Render GDPR privacy policy page."""
    publisher = html.escape(settings.legal_publisher_name)
    email = html.escape(settings.legal_email)
    body = f"""
    <p><a href="/">&larr; Retour a l'accueil</a></p>
    <h1>Politique de confidentialite (RGPD)</h1>
    <p class="lead">Information sur le traitement des donnees personnelles collecte via MarchePulse.</p>
    <section class="card" style="margin-bottom:1rem;">
      <h2>1. Responsable du traitement</h2>
      <p>
        Le responsable du traitement est {publisher}. Pour toute question relative a vos donnees personnelles,
        contactez : <a href="mailto:{email}">{email}</a>.
      </p>
    </section>
    <section class="card" style="margin-bottom:1rem;">
      <h2>2. Donnees collectees et finalites</h2>
      <p>
        MarchePulse applique un principe de minimisation stricte et ne collecte que les donnees necessaires a la fourniture du service :
      </p>
      <ul>
        <li><strong>Adresse email professionnelle</strong> : creation de compte essai/abonne, envoi de la cle API et reception des alertes d'appels d'offres.</li>
        <li><strong>Criteres de veille et URL de webhook</strong> : filtrage automatise des avis BOAMP configures par l'utilisateur.</li>
        <li><strong>Empreinte cryptographique (hash SHA-256) de la cle API et compteurs d'usage</strong> : authentification et gestion des quotas.</li>
        <li><strong>Journaux techniques serveur</strong> : securite et diagnostic d'incidents.</li>
      </ul>
      <p>Aucune donnee bancaire n'est stockee sur nos serveurs : les paiements sont traites exclusivement par Stripe (Stripe Managed Payments).</p>
    </section>
    <section class="card" style="margin-bottom:1rem;">
      <h2>3. Sous-traitants techniques</h2>
      <ul>
        <li><strong>Render</strong> : hebergement de l'application API et web.</li>
        <li><strong>Neon</strong> : hebergement de la base de donnees PostgreSQL.</li>
        <li><strong>Resend</strong> : envoi des emails transactionnels et alertes de veille.</li>
        <li><strong>Stripe (Stripe Managed Payments)</strong> : paiement, facturation et gestion de la TVA (Merchant of Record).</li>
      </ul>
    </section>
    <section class="card" style="margin-bottom:1rem;">
      <h2>4. Duree de conservation et cookies</h2>
      <p>
        Les donnees de compte et d'alerte sont conservees pendant toute la duree d'activation du compte, puis supprimees
        dans un delai maximal de 12 mois apres resiliation ou sur simple demande. MarchePulse n'utilise aucun cookie
        publicitaire ni traceur tiers de profilage.
      </p>
    </section>
    <section class="card">
      <h2>5. Vos droits (RGPD)</h2>
      <p>
        Conformement au Reglement General sur la Protection des Donnees (RGPD), vous disposez d'un droit d'acces,
        de rectification, d'effacement, de limitation et de portabilite de vos donnees en ecrivant a
        <a href="mailto:{email}">{email}</a>. Vous pouvez egalement introduire une reclamation aupres de la CNIL (www.cnil.fr).
      </p>
    </section>
    """
    return _layout(
        "Politique de confidentialite | MarchePulse",
        "Politique de confidentialite RGPD de MarchePulse : donnees traitees, sous-traitants et droits.",
        body,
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
