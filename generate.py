import json
import os
import urllib.request
from datetime import datetime, timezone

SITE_URL: str = "https://live-rate-tools.pages.dev"
SITE_NAME: str = "Live Rate Tools"
OPERATOR_NAME: str = "Site Operator (Monetag Account Holder)"
OPERATOR_LOCATION: str = "Kavala, Greece"
CONTACT_EMAIL: str = "liveratetools.contact@gmail.com"

# ==================================================
# VERIFICATION META TAGS (Always present, no cookies)
# ==================================================
VERIFY_HEAD: str = """
<meta name="google-site-verification" content="LDsBDEUrtgOHJ5PER6CoW6jA1LrIRVb2kMe1mJCVXMo" />
<meta name="monetag" content="69f43f11c8c5ab5c538daccf83f881c7">
"""

CURRENCIES: dict[str, str] = {
    "EUR": "Euro",
    "USD": "US Dollar",
    "GBP": "British Pound",
    "JPY": "Japanese Yen",
    "CHF": "Swiss Franc",
    "CAD": "Canadian Dollar",
    "AUD": "Australian Dollar",
    "NZD": "New Zealand Dollar",
    "SEK": "Swedish Krona",
    "NOK": "Norwegian Krone",
    "DKK": "Danish Krone",
    "PLN": "Polish Zloty",
    "CZK": "Czech Koruna",
    "HUF": "Hungarian Forint",
    "RON": "Romanian Leu",
    "TRY": "Turkish Lira",
    "CNY": "Chinese Yuan",
    "HKD": "Hong Kong Dollar",
    "SGD": "Singapore Dollar",
    "KRW": "South Korean Won",
    "INR": "Indian Rupee",
    "IDR": "Indonesian Rupiah",
    "MYR": "Malaysian Ringgit",
    "THB": "Thai Baht",
    "PHP": "Philippine Peso",
    "MXN": "Mexican Peso",
    "BRL": "Brazilian Real",
    "ZAR": "South African Rand",
    "ILS": "Israeli New Shekel",
    "ISK": "Icelandic Krona",
}

STYLE: str = """
<style>
  body { font-family: system-ui, sans-serif; max-width: 720px; margin: 2rem auto; padding: 0 1rem 5.5rem; background: #0f172a; color: #f8fafc; line-height: 1.55; }
  .card { background: #1e293b; padding: 1.5rem; border-radius: 12px; margin: 1rem 0; }
  input { width: 100%; padding: 0.75rem; font-size: 1.1rem; border-radius: 8px; border: 1px solid #334155; background: #0f172a; color: #fff; box-sizing: border-box; }
  table { width: 100%; border-collapse: collapse; margin-top: 1rem; }
  td, th { padding: 0.6rem; border-bottom: 1px solid #334155; text-align: left; }
  a { color: #38bdf8; text-decoration: none; }
  a:hover { text-decoration: underline; }
  .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 0.6rem; }
  footer { margin-top: 2.5rem; padding-top: 1rem; border-top: 1px solid #334155; font-size: 0.85rem; color: #94a3b8; text-align: center; }
  .link-btn { background: none; border: none; color: #38bdf8; font: inherit; cursor: pointer; padding: 0; text-decoration: underline; }
  #cookie-banner { position: fixed; bottom: 0; left: 0; right: 0; background: #1e293b; border-top: 1px solid #475569; padding: 1rem; z-index: 9999; box-shadow: 0 -4px 20px rgba(0,0,0,0.45); display: none; }
  .cb-inner { max-width: 720px; margin: 0 auto; display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 0.75rem; }
  .cb-text { font-size: 0.88rem; color: #e2e8f0; flex: 1 1 360px; margin: 0; }
  .cb-actions { display: flex; gap: 0.6rem; flex-shrink: 0; }
  .cb-btn { padding: 0.55rem 1.1rem; border-radius: 8px; border: 1px solid #475569; font-weight: 600; font-size: 0.9rem; cursor: pointer; background: #0f172a; color: #f8fafc; }
  .cb-btn:hover { background: #334155; }
</style>
"""

FOOTER_HTML: str = """
<footer>
  <p>Reference exchange rates sourced from the European Central Bank via Frankfurter. Provided for informational purposes only; not financial advice.</p>
  <p>
    <a href="index.html">All Converters</a> &middot;
    <a href="terms.html">Terms &amp; Legal Notice</a> &middot;
    <a href="privacy.html">Privacy &amp; Cookie Policy</a> &middot;
    <button type="button" class="link-btn" onclick="openCookieSettings()">Cookie Settings</button>
  </p>
</footer>
"""

CONSENT_BLOCK: str = """
<div id="cookie-banner" role="dialog" aria-live="polite" aria-label="Cookie Consent">
  <div class="cb-inner">
    <p class="cb-text">
      We use third-party advertising cookies (Monetag) to keep this currency tool free. You can accept or reject advertising cookies without affecting converter access. See our <a href="privacy.html">Privacy &amp; Cookie Policy</a>.
    </p>
    <div class="cb-actions">
      <button type="button" class="cb-btn" onclick="setConsent('rejected')">Reject</button>
      <button type="button" class="cb-btn" onclick="setConsent('accepted')">Accept</button>
    </div>
  </div>
</div>
<script>
(function() {
  var KEY = 'lrt_cookie_consent_v1';
  var SIX_MONTHS_MS = 180 * 24 * 60 * 60 * 1000;
  var wasAccepted = false;

  function loadMonetagAds() {
    if (window.__monetagLoaded) return;
    window.__monetagLoaded = true;
    var zones = [
      { zone: '12373438', src: 'https://nap5k.com/tag.min.js' },
      { zone: '12373444', src: 'https://n6wxm.com/vignette.min.js' }
    ];
    zones.forEach(function(z) {
      var s = document.createElement('script');
      s.dataset.zone = z.zone;
      s.src = z.src;
      (document.documentElement || document.body).appendChild(s);
    });
  }

  function readConsent() {
    try {
      var raw = localStorage.getItem(KEY);
      if (!raw) return null;
      var parsed = JSON.parse(raw);
      if (!parsed || !parsed.status || !parsed.ts) return null;
      if (Date.now() - parsed.ts > SIX_MONTHS_MS) {
        localStorage.removeItem(KEY);
        return null;
      }
      return parsed.status;
    } catch (e) {
      return null;
    }
  }

  window.setConsent = function(choice) {
    try {
      localStorage.setItem(KEY, JSON.stringify({ status: choice, ts: Date.now() }));
    } catch (e) {}
    var banner = document.getElementById('cookie-banner');
    if (banner) banner.style.display = 'none';
    if (choice === 'accepted') {
      wasAccepted = true;
      loadMonetagAds();
    } else if (wasAccepted) {
      location.reload();
    }
  };

  window.openCookieSettings = function() {
    var banner = document.getElementById('cookie-banner');
    if (banner) banner.style.display = 'block';
  };

  var current = readConsent();
  if (current === 'accepted') {
    wasAccepted = true;
    loadMonetagAds();
  } else if (current === 'rejected') {
    // Keep ad scripts blocked
  } else if (navigator.globalPrivacyControl === true) {
    window.setConsent('rejected');
  } else {
    var banner = document.getElementById('cookie-banner');
    if (banner) banner.style.display = 'block';
  }
})();
</script>
"""


def fetch_rates() -> tuple[dict[str, float], str]:
    url = "https://api.frankfurter.dev/v1/latest?base=EUR"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    rates: dict[str, float] = {k: float(v) for k, v in data["rates"].items()}
    rates["EUR"] = 1.0
    rate_date: str = data.get("date", datetime.now(timezone.utc).strftime("%Y-%m-%d"))
    return rates, rate_date


def build_privacy_page(rate_date: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Privacy &amp; Cookie Policy - {SITE_NAME}</title>
  <meta name="description" content="GDPR Privacy Policy and Cookie Disclosure for {SITE_NAME}.">
  <link rel="canonical" href="{SITE_URL}/privacy.html">
  {STYLE}
  {VERIFY_HEAD}
</head>
<body>
  <p><a href="index.html">&larr; All Converters</a></p>
  <h1>Privacy &amp; Cookie Policy</h1>
  <p>Last updated: {rate_date}</p>

  <div class="card">
    <h2>1. Data Controller &amp; Contact</h2>
    <p>{SITE_NAME} ({SITE_URL}) is operated by {OPERATOR_NAME}, based in {OPERATOR_LOCATION}. We do not require user accounts, registration, or form submissions. For GDPR or privacy requests, contact: <a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a>.</p>
  </div>

  <div class="card">
    <h2>2. Strictly Necessary Storage</h2>
    <p>To remember your cookie preference, we store a single strictly necessary entry (<code>lrt_cookie_consent_v1</code>) in your browser's local storage for up to 6 months. This entry stores only your choice (<code>accepted</code> or <code>rejected</code>) and a timestamp, and is never used to track you across websites.</p>
  </div>

  <div class="card">
    <h2>3. Hosting &amp; Security Logs</h2>
    <p>This website is hosted on Cloudflare Pages. Cloudflare processes technical connection metadata (such as IP addresses and request headers) strictly to deliver pages securely and mitigate automated abuse under GDPR Article 6(1)(f).</p>
  </div>

  <div class="card">
    <h2>4. Advertising Cookies (Monetag)</h2>
    <p>If—and only if—you click <strong>Accept</strong> on our cookie banner (GDPR Article 6(1)(a) and ePrivacy Directive Article 5(3)), we load third-party advertising scripts provided by <strong>Monetag</strong> (In-Page Push and Vignette formats). Monetag may use cookies, local storage, and device identifiers to deliver and measure ads. If you click <strong>Reject</strong> or enable Global Privacy Control (GPC), Monetag scripts remain blocked.</p>
    <p>You can withdraw your consent at any time by clicking <button type="button" class="link-btn" onclick="openCookieSettings()">Cookie Settings</button> below or reviewing <a href="https://monetag.com/privacy/" target="_blank" rel="noopener noreferrer">Monetag's Privacy Policy</a>.</p>
  </div>

  <div class="card">
    <h2>5. Your EU / GDPR Rights</h2>
    <p>Under the General Data Protection Regulation (GDPR), EU/EEA visitors have the right to access, rectify, or erase personal data, restrict or object to processing, withdraw consent at any time without affecting prior lawful processing, and lodge a complaint with their supervisory authority (in Greece: the Hellenic Data Protection Authority, <a href="https://www.dpa.gr" target="_blank" rel="noopener noreferrer">www.dpa.gr</a>).</p>
  </div>

  {FOOTER_HTML}
  {CONSENT_BLOCK}
</body>
</html>"""


def build_terms_page(rate_date: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Terms of Use &amp; Legal Notice - {SITE_NAME}</title>
  <meta name="description" content="Terms of Use, Legal Imprint, and Financial Disclaimer for {SITE_NAME}.">
  <link rel="canonical" href="{SITE_URL}/terms.html">
  {STYLE}
  {VERIFY_HEAD}
</head>
<body>
  <p><a href="index.html">&larr; All Converters</a></p>
  <h1>Terms of Use &amp; Legal Notice</h1>
  <p>Last updated: {rate_date}</p>

  <div class="card">
    <h2>1. Information Society Service Provider (P.D. 131/2003)</h2>
    <p><strong>Website:</strong> {SITE_NAME} ({SITE_URL})<br>
    <strong>Operator:</strong> {OPERATOR_NAME}<br>
    <strong>Location:</strong> {OPERATOR_LOCATION}<br>
    <strong>Contact Email:</strong> <a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a></p>
  </div>

  <div class="card">
    <h2>2. Informational Purpose &amp; No Financial Advice</h2>
    <p>All currency conversions and reference tables displayed on {SITE_NAME} are calculated from daily reference exchange rates published by the European Central Bank and served via the open-source Frankfurter API. Rates are updated periodically and do not reflect real-time interbank trading spreads, bank fees, or payment processor markups.</p>
    <p>Nothing on this website constitutes financial, investment, tax, or foreign-exchange advice. Always confirm the exact executable rate with your bank, card issuer, or licensed financial institution before making a transaction.</p>
  </div>

  <div class="card">
    <h2>3. Limitation of Liability &amp; Intellectual Property</h2>
    <p>This website and its tools are provided "as is" without warranties of any kind, express or implied, regarding continuous availability, real-time accuracy, or fitness for a particular purpose. To the fullest extent permitted by Greek and European Union law, the operator shall not be liable for any direct, indirect, or consequential financial loss resulting from reliance on the figures displayed on this site.</p>
    <p>Reference exchange rate data is acknowledged as originating from the European Central Bank via Frankfurter. Original page templates and layout remain the property of {SITE_NAME}.</p>
  </div>

  <div class="card">
    <h2>4. Governing Law</h2>
    <p>These Terms of Use are governed by the laws of the Hellenic Republic (Greece) and applicable European Union regulations.</p>
  </div>

  {FOOTER_HTML}
  {CONSENT_BLOCK}
</body>
</html>"""


def build_site() -> None:
    os.makedirs("dist", exist_ok=True)
    eur_rates, rate_date = fetch_rates()

    links: list[str] = []
    urls: list[str] = []

    for base, base_name in CURRENCIES.items():
        if base not in eur_rates:
            continue
        for quote, quote_name in CURRENCIES.items():
            if base == quote or quote not in eur_rates:
                continue

            rate = round(eur_rates[quote] / eur_rates[base], 6)
            slug = f"{base.lower()}-to-{quote.lower()}.html"
            title = f"{base} to {quote} Converter ({base_name} to {quote_name})"

            rows = "".join(
                f"<tr><td>{amt} {base}</td><td>{round(amt * rate, 4)} {quote}</td></tr>"
                for amt in (1, 5, 10, 50, 100, 500, 1000)
            )

            page_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title} - Live Rate</title>
  <meta name="description" content="Convert {base_name} ({base}) to {quote_name} ({quote}). 1 {base} = {rate} {quote} as of {rate_date}.">
  <link rel="canonical" href="{SITE_URL}/{slug}">
  {STYLE}
  {VERIFY_HEAD}
</head>
<body>
  <p><a href="index.html">&larr; All Converters</a></p>
  <h1>{title}</h1>
  <div class="card">
    <p><strong>1 {base} = {rate} {quote}</strong> (Updated: {rate_date})</p>
    <input id="amt" type="number" value="100" oninput="document.getElementById('out').innerText=(this.value*{rate}).toFixed(4)+' {quote}'">
    <h2 id="out">{round(100 * rate, 4)} {quote}</h2>
  </div>
  <div class="card">
    <h3>Quick Reference Table</h3>
    <table><tr><th>{base}</th><th>{quote}</th></tr>{rows}</table>
  </div>
  {FOOTER_HTML}
  {CONSENT_BLOCK}
</body>
</html>"""

            with open(f"dist/{slug}", "w", encoding="utf-8") as f:
                f.write(page_html)

            links.append(f'<a href="{slug}">{base} &rarr; {quote}</a>')
            urls.append(slug)

    index_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Live Currency &amp; Rate Converters</title>
  <meta name="description" content="Auto-updated live currency exchange rate converters for {len(urls)} currency pairs.">
  <link rel="canonical" href="{SITE_URL}/">
  {STYLE}
  {VERIFY_HEAD}
</head>
<body>
  <h1>Live Currency Converters</h1>
  <p>Auto-updated official rates for {rate_date}. Select any pair below:</p>
  <div class="card grid">{"".join(links)}</div>
  {FOOTER_HTML}
  {CONSENT_BLOCK}
</body>
</html>"""

    with open("dist/index.html", "w", encoding="utf-8") as f:
        f.write(index_html)

    with open("dist/privacy.html", "w", encoding="utf-8") as f:
        f.write(build_privacy_page(rate_date))

    with open("dist/terms.html", "w", encoding="utf-8") as f:
        f.write(build_terms_page(rate_date))

    sitemap_lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for u in ["", "privacy.html", "terms.html"] + urls:
        sitemap_lines.append(
            f"  <url><loc>{SITE_URL}/{u}</loc><lastmod>{rate_date}</lastmod></url>"
        )
    sitemap_lines.append("</urlset>")

    with open("dist/sitemap.xml", "w", encoding="utf-8") as f:
        f.write("\n".join(sitemap_lines))

    robots_txt = f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n"
    with open("dist/robots.txt", "w", encoding="utf-8") as f:
        f.write(robots_txt)


if __name__ == "__main__":
    build_site()
