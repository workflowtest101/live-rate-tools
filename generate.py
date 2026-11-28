import os
import json
import urllib.request
from datetime import datetime, timezone

# ==================================================
# PASTE YOUR AD SCRIPTS ONCE BELOW (APPLIES EVERYWHERE)
# ==================================================
AD_HEAD = """
<!-- Paste <head> verification meta tags or Social Bar / In-Page Push script here -->
"""

AD_TOP = """
<!-- Paste top Banner / Native ad script here -->
"""

AD_BOTTOM = """
<!-- Paste bottom Banner / Native ad script here -->
"""
# ==================================================

os.makedirs("dist", exist_ok=True)

CURRENCIES = {
    "EUR": "Euro", "USD": "US Dollar", "GBP": "British Pound",
    "JPY": "Japanese Yen", "CHF": "Swiss Franc", "CAD": "Canadian Dollar",
    "AUD": "Australian Dollar", "SEK": "Swedish Krona", "NOK": "Norwegian Krone",
    "PLN": "Polish Zloty", "TRY": "Turkish Lira", "CNY": "Chinese Yuan"
}

url = "https://api.frankfurter.dev/v1/latest?base=EUR"
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
with urllib.request.urlopen(req, timeout=15) as resp:
    data = json.loads(resp.read().decode("utf-8"))

eur_rates = data["rates"]
eur_rates["EUR"] = 1.0
rate_date = data.get("date", datetime.now(timezone.utc).strftime("%Y-%m-%d"))

STYLE = """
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

links = []
urls = []

for base in CURRENCIES:
    if base not in eur_rates:
        continue
    for quote in CURRENCIES:
        if base == quote or quote not in eur_rates:
            continue
        rate = round(eur_rates[quote] / eur_rates[base], 6)
        slug = f"{base.lower()}-to-{quote.lower()}.html"
        title = f"{base} to {quote} Converter ({CURRENCIES[base]} to {CURRENCIES[quote]})"
        rows = "".join(
            f"<tr><td>{amt} {base}</td><td>{round(amt * rate, 4)} {quote}</td></tr>"
            for amt in [1, 5, 10, 50, 100, 500, 1000]
        )
        page_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title} - Live Rate</title>
  <meta name="description" content="Convert {CURRENCIES[base]} ({base}) to {CURRENCIES[quote]} ({quote}). 1 {base} = {rate} {quote} as of {rate_date}.">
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

sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
for u in ["index.html"] + urls:
    sitemap += f"  <url><loc>/{u}</loc><lastmod>{rate_date}</lastmod></url>\n"
sitemap += "</urlset>"

with open("dist/sitemap.xml", "w", encoding="utf-8") as f:
    f.write(sitemap)
