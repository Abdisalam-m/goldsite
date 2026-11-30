#!/usr/bin/env python3
"""Static gold-price + currency site generator (stdlib only).
  python build.py --fetch   pull live prices, then build to dist/
  python build.py           build from the saved prices.json
Config via env vars: SITE_URL, SITE_NAME, ADSENSE_ID, AFFILIATE_URL, PRODUCT_URL, FORM_URL"""
import json, os, sys, shutil, urllib.request
from datetime import datetime, timezone
from pathlib import Path

SITE = os.environ.get("SITE_URL", "https://example.com").rstrip("/")
NAME = os.environ.get("SITE_NAME", "GoldLive")
ADSENSE = os.environ.get("ADSENSE_ID", "")          # ca-pub-XXXXXXXXXXXXXXXX
AFF = os.environ.get("AFFILIATE_URL", "")           # broker / gold platform affiliate link
PRODUCT = os.environ.get("PRODUCT_URL", "")         # your Gumroad product
FORM = os.environ.get("FORM_URL", "")               # email provider form action
OZ = 31.1035
KARATS = [24, 22, 21, 18, 14]
CUR = {"USD": "US Dollar", "EUR": "Euro", "GBP": "British Pound", "AED": "UAE Dirham",
       "INR": "Indian Rupee", "PKR": "Pakistani Rupee", "SAR": "Saudi Riyal", "CAD": "Canadian Dollar",
       "AUD": "Australian Dollar", "CHF": "Swiss Franc", "JPY": "Japanese Yen", "SGD": "Singapore Dollar",
       "TRY": "Turkish Lira", "EGP": "Egyptian Pound", "NGN": "Nigerian Naira", "KES": "Kenyan Shilling"}
PAIR_BASE = ["USD", "EUR", "GBP", "AED", "INR", "PKR", "SAR", "CAD", "AUD", "KES"]
AMOUNTS = [1, 5, 10, 50, 100, 500, 1000, 5000]

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)

def fetch():
    try:  # verify both endpoints still work before relying on them
        gold = get("https://api.gold-api.com/price/XAU")["price"]
        rates = get("https://open.er-api.com/v6/latest/USD")["rates"]
        data = {"gold_usd_oz": gold, "rates": {c: rates[c] for c in CUR},
                "updated": datetime.now(timezone.utc).isoformat(timespec="minutes")}
        Path("prices.json").write_text(json.dumps(data))
        print("prices updated")
    except Exception as e:
        print("fetch failed, keeping previous prices.json:", e)

def f(x):
    return f"{x:,.2f}" if x < 1000 else f"{x:,.0f}"

CSS = """:root{--bg:#f6f7f9;--fg:#15191f;--mut:#5d6672;--card:#fff;--line:#dde1e7;--gold:#9a6b00;--btn:#15191f;--btnfg:#fff}
@media(prefers-color-scheme:dark){:root{--bg:#10141a;--fg:#e8ebef;--mut:#9aa4b0;--card:#171c24;--line:#283040;--gold:#e0b04a;--btn:#e0b04a;--btnfg:#10141a}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:17px/1.6 system-ui,-apple-system,Segoe UI,Roboto,sans-serif}
main,header,footer{max-width:860px;margin:0 auto;padding:0 18px}header{padding-top:18px;padding-bottom:6px;display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px}
a{color:var(--gold)}h1{font:700 clamp(1.7rem,5vw,2.4rem)/1.2 Georgia,'Iowan Old Style',serif;margin:.6em 0 .3em}h2{font:700 1.35rem/1.3 Georgia,serif;margin:1.6em 0 .5em}
.price{font:700 clamp(2.4rem,9vw,3.6rem)/1.1 Georgia,'Iowan Old Style',serif;color:var(--gold);margin:.2em 0}.mut{color:var(--mut);font-size:.9rem}
.box{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:16px;margin:18px 0}table{width:100%;border-collapse:collapse;background:var(--card)}
th,td{padding:9px 10px;border-bottom:1px solid var(--line);text-align:right}th:first-child,td:first-child{text-align:left}.scroll{overflow-x:auto}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:8px;padding:0;list-style:none}.grid a{display:block;padding:8px 10px;border:1px solid var(--line);border-radius:6px;background:var(--card);text-decoration:none}
button,.btn{display:inline-block;background:var(--btn);color:var(--btnfg);border:0;border-radius:6px;padding:10px 16px;font:inherit;font-weight:600;text-decoration:none;cursor:pointer}
input,select{font:inherit;padding:9px;border:1px solid var(--line);border-radius:6px;background:var(--card);color:var(--fg);max-width:100%}a:focus-visible,button:focus-visible,input:focus-visible,select:focus-visible{outline:3px solid var(--gold);outline-offset:2px}footer{padding-bottom:40px}"""

def layout(path, title, desc, body, faq=None, crumbs=()):
    url = SITE + path
    ld = []
    if faq:
        ld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]})
    if crumbs:
        ld.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + p} for i, (n, p) in enumerate(crumbs)]})
    ldh = "".join(f'<script type="application/ld+json">{json.dumps(x)}</script>' for x in ld)
    ads = (f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={ADSENSE}" '
           'crossorigin="anonymous"></script>') if ADSENSE else ""
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}"><link rel="canonical" href="{url}">
<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:url" content="{url}"><meta property="og:type" content="website">
<style>{CSS}</style>{ldh}{ads}</head><body>
<header><a href="/"><strong>{NAME}</strong></a><nav><a href="/gold-calculator/">Gold calculator</a> &nbsp; <a href="/convert/">Currency converter</a></nav></header>
<main>{body}</main>
<footer><p class="mut">Prices are indicative spot rates for information only, not investment advice or a quote to buy or sell. Retail prices include premiums, making charges and taxes.</p></footer></body></html>"""

def monet():
    out = ""
    if AFF:
        out += f'<div class="box"><strong>Buy or track gold</strong><p>Compare platforms for buying gold or trading it online.</p><a class="btn" href="{AFF}" rel="sponsored nofollow">Compare platforms</a></div>'
    if PRODUCT:
        out += f'<div class="box"><strong>Trade gold with a plan</strong><p>Automated breakout signals and a risk calculator for traders.</p><a class="btn" href="{PRODUCT}" rel="sponsored">See the toolkit</a></div>'
    if FORM:
        out += f'<div class="box"><strong>Get a daily gold price email</strong><form action="{FORM}" method="post"><input type="email" name="email" placeholder="you@email.com" required aria-label="Email"> <button>Subscribe</button></form></div>'
    return out

class Site:
    def __init__(self, p):
        self.gold, self.rates, self.updated = p["gold_usd_oz"], p["rates"], p["updated"]
        self.day = self.updated[:10]
        self.pages = {}

    def gram(self, c, k=24):  # price of 1 gram at karat k in currency c
        return self.gold / OZ * self.rates[c] * k / 24

    def add(self, path, *a, **kw):
        self.pages[path] = layout(path, *a, **kw)

    def gold_pages(self):
        for c, nm in CUR.items():
            cl = c.lower(); path = f"/gold-price/{cl}/"; g = self.gram(c)
            rows = "".join(f'<tr><td><a href="/gold-price/{cl}/{k}k/">{k}K</a></td><td>{f(self.gram(c, k))}</td><td>{f(self.gram(c, k) * 10)}</td><td>{f(self.gram(c, k) * OZ)}</td></tr>' for k in KARATS)
            faq = [(f"What is the gold price in {nm} today?", f"As of {self.day}, 24K gold is {f(g)} {c} per gram and {f(g * OZ)} {c} per troy ounce."),
                   (f"How much is 22K gold per gram in {c}?", f"22K gold is about {f(self.gram(c, 22))} {c} per gram, based on 91.7% purity."),
                   ("Why do local jewelry prices differ from spot price?", "Retail prices add making charges, dealer margin and taxes on top of the spot price shown here.")]
            body = f"""<p class="mut"><a href="/">Home</a> / Gold price in {c}</p><h1>Gold price in {nm} ({c}) today</h1>
<div class="price">{f(g)} {c}</div><p class="mut">24K gold per gram, updated {self.day}. International spot price converted at the current {c}/USD rate.</p>
<h2>Gold price per gram, 10 grams and ounce in {c}</h2><div class="scroll"><table><tr><th>Karat</th><th>Per gram</th><th>Per 10 g</th><th>Per ounce</th></tr>{rows}</table></div>
{monet()}<h2>Frequently asked questions</h2>{"".join(f"<h3>{q}</h3><p>{a}</p>" for q, a in faq)}
<h2>Gold price in other currencies</h2><ul class="grid">{"".join(f'<li><a href="/gold-price/{x.lower()}/">Gold in {x}</a></li>' for x in CUR if x != c)}</ul>
<p><a href="/gold-calculator/">Calculate the value of your gold</a> · <a href="/convert/usd-to-{cl}/">Convert USD to {c}</a></p>"""
            self.add(path, f"Gold Price in {c} Today: {f(g)} per Gram (24K) | {NAME}",
                     f"Live gold price in {nm}: 24K is {f(g)} {c}/gram and {f(g * OZ)} {c}/ounce. 22K, 21K, 18K and 14K rates updated {self.day}.",
                     body, faq, [("Home", "/"), (f"Gold price in {c}", path)])
            for k in KARATS:
                kp = f"/gold-price/{cl}/{k}k/"; gk = self.gram(c, k)
                wt = "".join(f"<tr><td>{w} g</td><td>{f(gk * w)} {c}</td></tr>" for w in (1, 5, 8, 10, 20, 50, 100))
                faq2 = [(f"How much is {k}K gold per gram in {c}?", f"{k}K gold is {f(gk)} {c} per gram as of {self.day}."),
                        (f"How pure is {k}K gold?", f"{k}K gold is {k / 24 * 100:.1f}% pure gold ({k} parts of 24).")]
                body = f"""<p class="mut"><a href="/">Home</a> / <a href="{path}">Gold price in {c}</a> / {k}K</p><h1>{k}K gold price in {c} per gram</h1>
<div class="price">{f(gk)} {c}</div><p class="mut">{k}K gold ({k / 24 * 100:.1f}% pure) per gram, updated {self.day}.</p>
<h2>{k}K gold price by weight in {c}</h2><div class="scroll"><table><tr><th>Weight</th><th>Value</th></tr>{wt}</table></div>{monet()}
<h2>Questions</h2>{"".join(f"<h3>{q}</h3><p>{a}</p>" for q, a in faq2)}
<h2>Other karats in {c}</h2><ul class="grid">{"".join(f'<li><a href="/gold-price/{cl}/{x}k/">{x}K in {c}</a></li>' for x in KARATS if x != k)}</ul>
<h2>{k}K gold in other currencies</h2><ul class="grid">{"".join(f'<li><a href="/gold-price/{x.lower()}/{k}k/">{k}K in {x}</a></li>' for x in CUR if x != c)}</ul>"""
                self.add(kp, f"{k}K Gold Price in {c} per Gram Today: {f(gk)} | {NAME}",
                         f"{k}K gold costs {f(gk)} {c} per gram and {f(gk * 10)} {c} per 10 grams. Price table by weight, updated {self.day}.",
                         body, faq2, [("Home", "/"), (f"Gold price in {c}", path), (f"{k}K", kp)])

    def convert_pages(self):
        hub = []
        for a in PAIR_BASE:
            for b in CUR:
                if a == b: continue
                r = self.rates[b] / self.rates[a]; path = f"/convert/{a.lower()}-to-{b.lower()}/"
                hub.append(f'<li><a href="{path}">{a} to {b}</a></li>')
                rows = "".join(f"<tr><td>{n:,} {a}</td><td>{f(n * r)} {b}</td></tr>" for n in AMOUNTS)
                faq = [(f"How much is 1 {a} in {b}?", f"1 {a} equals {r:,.4f} {b} as of {self.day}."),
                       (f"How much is 1 {b} in {a}?", f"1 {b} equals {1 / r:,.4f} {a}.")]
                gold_link = f'<a href="/gold-price/{b.lower()}/">Gold price in {b}</a>'
                body = f"""<p class="mut"><a href="/">Home</a> / <a href="/convert/">Converter</a> / {a} to {b}</p><h1>{CUR[a]} to {CUR[b]} ({a} to {b})</h1>
<div class="price">1 {a} = {r:,.4f} {b}</div><p class="mut">Mid-market rate, updated {self.day}.</p>
<div class="box"><input id="n" type="number" value="100" aria-label="Amount in {a}"> {a} = <strong id="o">{f(100 * r)}</strong> {b}</div>
<script>var r={r};document.getElementById('n').oninput=function(){{document.getElementById('o').textContent=(this.value*r).toLocaleString(undefined,{{maximumFractionDigits:2}})}}</script>
<div class="scroll"><table><tr><th>{a}</th><th>{b}</th></tr>{rows}</table></div>{monet()}
<h2>Questions</h2>{"".join(f"<h3>{q}</h3><p>{x}</p>" for q, x in faq)}
<p><a href="/convert/{b.lower()}-to-{a.lower()}/">Convert {b} to {a}</a> · {gold_link}</p>"""
                self.add(path, f"{a} to {b}: Convert {CUR[a]} to {CUR[b]} | {NAME}",
                         f"Convert {a} to {b}: 1 {a} = {r:,.4f} {b} today. Free converter with amount table, updated {self.day}.",
                         body, faq, [("Home", "/"), ("Converter", "/convert/"), (f"{a} to {b}", path)])
        self.add("/convert/", f"Currency Converter: All Currency Pairs | {NAME}", "Free currency converter for major pairs with live mid-market rates.",
                 f'<h1>Currency converter</h1><ul class="grid">{"".join(hub)}</ul>')

    def misc(self):
        d = json.dumps({"g": self.gold / OZ, "r": self.rates})
        opts = "".join(f'<option value="{c}">{c}</option>' for c in CUR)
        body = f"""<h1>Gold calculator: value of your gold by weight and karat</h1>
<div class="box"><p><label>Weight (grams) <input id="w" type="number" value="10" min="0"></label></p>
<p><label>Karat <select id="k">{"".join(f'<option>{k}</option>' for k in KARATS)}</select></label>
<label>Currency <select id="c">{opts}</select></label></p><p class="price" id="o"></p></div>
<script>var D={d};function u(){{var v=document.getElementById('w').value*D.g*D.r[document.getElementById('c').value]*document.getElementById('k').value/24;
document.getElementById('o').textContent=v.toLocaleString(undefined,{{maximumFractionDigits:2}})+' '+document.getElementById('c').value}}
['w','k','c'].forEach(function(i){{document.getElementById(i).oninput=u}});u()</script>{monet()}
<p class="mut">Spot value only. Dealers pay less than spot and jewelers charge more.</p>"""
        self.add("/gold-calculator/", f"Gold Calculator: Value Your Gold by Gram and Karat | {NAME}",
                 "Free gold calculator. Enter weight and karat to see the spot value in 16 currencies.", body)
        top = "".join(f'<li><a href="/gold-price/{c.lower()}/">Gold price in {c}</a></li>' for c in CUR)
        body = f"""<h1>Live gold price and currency converter</h1><div class="price">{f(self.gold)} USD</div>
<p class="mut">Gold per troy ounce, updated {self.day}.</p><h2>Gold price by currency</h2><ul class="grid">{top}</ul>
<h2>Tools</h2><p><a href="/gold-calculator/">Gold calculator</a> · <a href="/convert/">Currency converter</a></p>{monet()}"""
        self.add("/", f"Live Gold Price Today and Currency Converter | {NAME}",
                 f"Gold price today in 16 currencies by gram, ounce and karat, plus a free gold calculator and currency converter. Updated {self.day}.", body)

    def write(self):
        out = Path("dist")
        shutil.rmtree(out, ignore_errors=True)
        for p, html in self.pages.items():
            d = out / p.strip("/"); d.mkdir(parents=True, exist_ok=True); (d / "index.html").write_text(html, encoding="utf-8")
        urls = "".join(f"<url><loc>{SITE}{p}</loc><lastmod>{self.day}</lastmod></url>" for p in self.pages)
        (out / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')
        (out / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
        if ADSENSE:
            (out / "ads.txt").write_text(f"google.com, {ADSENSE.replace('ca-', '')}, DIRECT, f08c47fec0942fa0\n")
        print(f"built {len(self.pages)} pages in dist/")

if __name__ == "__main__":
    if "--fetch" in sys.argv: fetch()
    if not Path("prices.json").exists():
        sys.exit("prices.json missing: run `python build.py --fetch` first")
    s = Site(json.loads(Path("prices.json").read_text()))
    s.gold_pages(); s.convert_pages(); s.misc(); s.write()
