import json
import os
import urllib.request
from datetime import datetime, timezone

SITE_URL: str = "https://live-rate-tools.pages.dev"

# ==================================================
# VERIFICATION TAGS & MONETAG AD SCRIPTS
# ==================================================
AD_HEAD: str = """
<meta name="google-site-verification" content="LDsBDEUrtgOHJ5PER6CoW6jA1LrIRVb2kMe1mJCVXMo" />
<meta name="monetag" content="69f43f11c8c5ab5c538daccf83f881c7">
<script>(function(s){s.dataset.zone='12373438',s.src='https://nap5k.com/tag.min.js'})([document.documentElement, document.body].filter(Boolean).pop().appendChild(document.createElement('script')))</script>
<script>(function(s){s.dataset.zone='12373444',s.src='https://n6wxm.com/vignette.min.js'})([document.documentElement, document.body].filter(Boolean).pop().appendChild(document.createElement('script')))</script>
"""

AD_TOP: str = ""

AD_BOTTOM: str = ""
# ==================================================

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
  body { font-family: system-ui, sans-serif; max-width: 720px; margin: 2rem auto; padding: 0 1rem; background: #0f172a; color: #f8fafc; }
  .card { background: #1e293b; padding: 1.5rem; border-radius: 12px; margin: 1rem 0; }
  .ad-slot { margin: 1rem 0; text-align: center; overflow: hidden; }
  input { width: 100%; padding: 0.75rem; font-size: 1.1rem; border-radius: 8px; border: 1px solid #334155; background: #0f172a; color: #fff; box-sizing: border-box; }
  table { width: 100%; border-collapse: collapse; margin-top: 1rem; }
  td, th { padding: 0.6rem; border-bottom: 1px solid #334155; text-align: left; }
  a { color: #38bdf8; text-decoration: none; }
  .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 0.6rem; }
</style>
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
  {AD_HEAD}
</head>
<body>
  <p><a href="index.html">&larr; All Converters</a></p>
  <h1>{title}</h1>
  <div class="ad-slot">{AD_TOP}</div>
  <div class="card">
    <p><strong>1 {base} = {rate} {quote}</strong> (Updated: {rate_date})</p>
    <input id="amt" type="number" value="100" oninput="document.getElementById('out').innerText=(this.value*{rate}).toFixed(4)+' {quote}'">
    <h2 id="out">{round(100 * rate, 4)} {quote}</h2>
  </div>
  <div class="card">
    <h3>Quick Reference Table</h3>
    <table><tr><th>{base}</th><th>{quote}</th></tr>{rows}</table>
  </div>
  <div class="ad-slot">{AD_BOTTOM}</div>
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
  {AD_HEAD}
</head>
<body>
  <h1>Live Currency Converters</h1>
  <p>Auto-updated official rates for {rate_date}. Select any pair below:</p>
  <div class="ad-slot">{AD_TOP}</div>
  <div class="card grid">{"".join(links)}</div>
  <div class="ad-slot">{AD_BOTTOM}</div>
</body>
</html>"""

    with open("dist/index.html", "w", encoding="utf-8") as f:
        f.write(index_html)

    sitemap_lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for u in [""] + urls:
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
