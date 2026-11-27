#!/usr/bin/env python3
"""Builds ../site (plain static HTML) from this src folder.
Run: python3 src/build.py
The output folder needs no build step to serve; this script only saves retyping
the header/footer on every page."""
import html, json, re, shutil
from pathlib import Path
from urllib.parse import quote

SRC = Path(__file__).resolve().parent
OUT = SRC.parent / "site"
BASE = "https://contractor-mac-guide.pages.dev"
SITE = "Contractor Mac Guide"
UPDATED = "November 2026"
UPDATED_ISO = "2026-11-27"
EMAIL = "paladinrenewable@gmail.com"
STORE_SEARCH = "https://www.bhphotovideo.com/c/search?q="

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
         '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@500&family=Space+Grotesk:wght@500;600;700&display=swap" rel="stylesheet">')

ICONS = {
    "mac": '<rect x="5" y="11" width="22" height="10" rx="3"/><path d="M9 24h14"/>',
    "compare": '<rect x="3" y="13" width="11" height="7" rx="2"/><rect x="17" y="9" width="12" height="13" rx="2"/><path d="M5 24h7M19 25h8"/>',
    "desk": '<rect x="6" y="5" width="20" height="13" rx="2"/><path d="M16 18v4M11 22h10M4 27h24"/>',
    "drive": '<rect x="5" y="8" width="22" height="16" rx="3"/><path d="M5 18h22"/><circle cx="22" cy="21" r="1"/>',
    "drone": '<circle cx="8" cy="9" r="4"/><circle cx="24" cy="9" r="4"/><circle cx="8" cy="23" r="4"/><circle cx="24" cy="23" r="4"/><rect x="12" y="12" width="8" height="8" rx="2"/><path d="M11 12l-1-1M21 12l1-1M11 20l-1 1M21 20l1 1"/>',
    "mic": '<rect x="12" y="4" width="8" height="15" rx="4"/><path d="M8 15a8 8 0 0 0 16 0M16 23v5M11 28h10"/>',
    "check": '<rect x="6" y="5" width="20" height="23" rx="3"/><path d="M11 12l2 2 4-4M11 20l2 2 4-4M20 13h2M20 21h2"/>',
}

NAV = [("/", "Home"), ("/guides/", "Guides"), ("/about", "About"), ("/contact", "Contact")]

FINE = ('<p class="fine">Check price links go to B&amp;H Photo Video. We may earn a commission if you buy, '
        'at no extra cost to you. <a href="/affiliate-disclosure">Disclosure</a>.</p>')


def esc(s):
    return html.escape(s, quote=True)


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def store_link(name, query, cls="btn"):
    return (f'<a class="{cls}" href="{STORE_SEARCH}{quote(query)}" rel="sponsored nofollow noopener" target="_blank" '
            f'aria-label="Check price: {esc(name)} (opens a store page in a new tab)">Check price <span aria-hidden="true">&#8599;</span></a>')


def expand_products(body):
    def repl(m):
        items = []
        for line in m.group(1).strip().splitlines():
            name, note, query = [p.strip() for p in line.split("|")]
            items.append(f'<li class="product"><div><b>{esc(name)}</b><span>{esc(note)}</span></div>{store_link(name, query)}</li>')
        return '<ul class="products">\n' + "\n".join(items) + "\n</ul>\n" + FINE
    return re.sub(r"\[\[products\]\](.*?)\[\[/products\]\]", repl, body, flags=re.S)


def add_h2_ids(body):
    toc = []
    def repl(m):
        text = re.sub("<.*?>", "", m.group(1))
        i = slug(html.unescape(text))
        toc.append((i, text))
        return f'<h2 id="{i}">{m.group(1)}</h2>'
    return re.sub(r"<h2>(.*?)</h2>", repl, body), toc


def head(title, desc, path, og_type="website", extra=""):
    url = BASE + path
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:site_name" content="{SITE}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:type" content="{og_type}">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="en_US">
<meta name="twitter:card" content="summary">
<meta name="theme-color" content="#0a0a0c">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
{FONTS}
<link rel="stylesheet" href="/assets/site.css">
{extra}</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-head"><div class="wrap">
<a class="mark" href="/"><i></i>{SITE}</a>
<nav aria-label="Main"><ul class="nav">{nav(path)}</ul></nav>
</div></header>
"""


def nav(path):
    out = []
    for href, label in NAV:
        cur = path == href or (href == "/guides/" and path.startswith("/guides/"))
        attr = ' aria-current="page"' if cur else ""
        out.append(f'<li><a href="{href}"{attr}>{label}</a></li>')
    return "".join(out)


FOOT = f"""<footer class="site-foot"><div class="wrap cols">
<div>
<b>{SITE}</b>
<p>Plain buying and setup guides for the computers, cameras, drones and audio gear that small businesses and contractor offices run on.</p>
<p><strong>Affiliate disclosure:</strong> links marked Check price go to B&amp;H Photo Video, and we may earn a commission if you buy through them, at no extra cost to you. Prices and models change; check the store page before you buy.</p>
<p>&copy; 2026 {SITE}. Published by Paladin Renewable LLC.</p>
</div>
<div><b>Guides</b><ul>
<li><a href="/guides/mac-for-ai-agents">Choosing a Mac for AI agents</a></li>
<li><a href="/guides/mac-mini-vs-mac-studio">Mac mini vs Mac Studio</a></li>
<li><a href="/guides/office-desk-setup">Desk setup</a></li>
<li><a href="/guides/">All guides</a></li>
</ul></div>
<div><b>Site</b><ul>
<li><a href="/about">About</a></li>
<li><a href="/contact">Contact</a></li>
<li><a href="/privacy">Privacy policy</a></li>
<li><a href="/affiliate-disclosure">Affiliate disclosure</a></li>
</ul></div>
</div></footer>
</body>
</html>
"""


def write(rel, text):
    p = OUT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)


def load_articles():
    arts = []
    for f in sorted((SRC / "pages").glob("*.html")):
        meta_txt, body = f.read_text().split("\n---\n", 1)
        meta = dict(l.split(": ", 1) for l in meta_txt.strip().splitlines())
        meta["slug"] = f.stem
        meta["body"] = body
        meta["order"] = int(meta["order"])
        arts.append(meta)
    return sorted(arts, key=lambda a: a["order"])


def words(htmltext):
    t = re.sub(r"<[^>]+>", " ", htmltext)
    t = re.sub(r"\[\[/?products\]\]", " ", t)
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'’.\-]*", html.unescape(t)))


def gcard(a):
    return (f'<a class="gcard" href="/guides/{a["slug"]}"><span class="icon"><svg viewBox="0 0 32 32" aria-hidden="true">{ICONS[a["icon"]]}</svg></span>'
            f'<span class="cat">{esc(a["category"])}</span><h3>{esc(a["h1"][0].upper() + a["h1"][1:])}</h3><p>{esc(a["summary"])}</p><span class="more">Read the guide &rarr;</span></a>')


def build_article(a, arts):
    path = f"/guides/{a['slug']}"
    body, toc = add_h2_ids(a["body"])
    body = expand_products(body)
    n = words(a["body"])
    mins = max(1, round(n / 230))
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": a["h1"][0].upper() + a["h1"][1:],
          "description": a["description"], "dateModified": UPDATED_ISO, "datePublished": UPDATED_ISO,
          "author": {"@type": "Person", "name": "Aaron Allen", "url": BASE + "/about"},
          "publisher": {"@type": "Organization", "name": SITE}, "mainEntityOfPage": BASE + path}
    extra = f'<script type="application/ld+json">{json.dumps(ld)}</script>\n'
    toc_html = "".join(f'<li><a href="#{i}">{t}</a></li>' for i, t in toc)
    related = [x for x in arts if x["slug"] != a["slug"]]
    related = sorted(related, key=lambda x: (x["category"] != a["category"], x["order"]))[:3]
    page = head(f"{a['title']} | {SITE}", a["description"], path, "article", extra)
    page += f"""<main id="main" class="wrap narrow">
<p class="crumbs"><a href="/">Home</a> / <a href="/guides/">Guides</a> / {esc(a['category'])}</p>
<header class="article-head">
<p class="eyebrow">{esc(a['category'])}</p>
<h1>{esc(a['h1'][0].upper() + a['h1'][1:])}</h1>
<p class="byline">By <a href="/about">Aaron Allen</a> &middot; Updated {UPDATED} &middot; {mins} min read</p>
</header>
<p class="disclose"><strong>Affiliate disclosure:</strong> this guide has Check price links to a retailer, B&amp;H Photo Video. If you buy through them we may earn a commission, at no extra cost to you. It doesn't change what we recommend. <a href="/affiliate-disclosure">How this site makes money</a>.</p>
<nav class="toc" aria-label="In this guide"><b>In this guide</b><ol>{toc_html}</ol></nav>
<article class="prose">
{body}
</article>
<section class="related" aria-labelledby="related-h"><h2 id="related-h">More guides</h2>
<div class="grid">{''.join(gcard(r) for r in related)}</div></section>
</main>
"""
    write(f"guides/{a['slug']}.html", page + FOOT)
    return n


def simple_page(rel, path, title, desc, h1, inner, show_date=False):
    page = head(f"{title} | {SITE}" if path != "/" else title, desc, path)
    date = f'<p class="date">Updated {UPDATED}</p>' if show_date else ""
    page += f'<main id="main" class="wrap narrow page prose">\n<h1>{h1}</h1>\n{date}\n{inner}\n</main>\n'
    write(rel, page + FOOT)


def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    (OUT / "assets").mkdir()
    shutil.copy(SRC / "site.css", OUT / "assets/site.css")
    write("favicon.svg", '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="7" fill="#0a0a0c"/><rect x="10" y="10" width="12" height="12" rx="3" fill="#ff2d55"/></svg>\n')
    arts = load_articles()
    counts = {a["slug"]: build_article(a, arts) for a in arts}

    # ---------- Home ----------
    tiers = [
        ("Up to 5 people", "Mac mini M6", "32 GB memory, 1 TB storage", "mac mini M6 32GB", False),
        ("6 to 15 people", "Mac mini M5 Pro", "48 GB memory, 1 TB storage. Where most growing offices land.", "mac mini M5 Pro 48GB", True),
        ("16 to 30 people or 2+ offices", "Mac Studio M5 Max", "64 GB memory, 2 TB storage", "mac studio M5 Max 64GB", False),
        ("31+ people on one Mac", "Mac Studio M5 Max", "128 GB memory, 4 TB storage", "mac studio M5 Max 128GB", False),
    ]
    tier_html = "".join(
        f'<div class="tier{" pick" if pick else ""}"><span class="tag">{t}</span><h3>{m}</h3><p>{d}</p>{store_link(m + ", " + d.split(".")[0], q, "btn" if pick else "btn ghost")}</div>'
        for t, m, d, q, pick in tiers)
    home_desc = "Plain buying and setup guides for small-business and contractor offices: which Mac runs AI agents, desk setup, backups, drones for roof photos and call audio."
    page = head(f"{SITE}: Office Tech Guides for Contractors and Small Businesses", home_desc, "/",
                extra='<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "WebSite", "name": SITE, "url": BASE + "/"}) + '</script>\n')
    page += f"""<main id="main">
<section class="hero"><div class="wrap">
<p class="eyebrow">Guides for small-business offices</p>
<h1>The right office tech, <em>bought once.</em></h1>
<p class="lede">Plain buying and setup guides for owners and office managers of contracting firms and other small businesses: the Mac that runs your AI agents, the desk around it, backups, drones for roof photos, and sounding clear on calls. No jargon, no fake reviews.</p>
<div class="rule">
<div class="num"><b>32</b> GB<small>Memory, the least an office Mac should have</small></div>
<p><strong>Memory first.</strong> On a Mac with an Apple chip, memory can't be added later. Storage can. Buy enough memory the first time and the computer stays useful for years. <a href="/guides/mac-for-ai-agents">Why 32 GB is the floor</a>.</p>
</div>
</div></section>

<div class="wrap">
<h2>Guides</h2>
<p class="sub">Start with the computer, then the desk, the backups and the gear around it. Updated {UPDATED}.</p>
<div class="grid">{''.join(gcard(a) for a in arts)}</div>

<h2>The office Mac, by team size</h2>
<p class="sub">Count everyone in the business, not just the office. The full reasoning is in <a href="/guides/mac-for-ai-agents">our Mac guide</a>.</p>
<div class="tiers">{tier_html}</div>
{FINE}

<h2>How these guides are written</h2>
<div class="grid">
<div class="gcard"><h3>What to look for, not hype</h3><p>Each guide explains what matters for the job and why, so you can judge any model on the shelf, including ones newer than this page.</p></div>
<div class="gcard"><h3>No invented test results</h3><p>We don't run a test lab and don't pretend to. Advice comes from setting up office computers for small businesses, manufacturer specs and public rules like the FAA's.</p></div>
<div class="gcard"><h3>Clear about money</h3><p>Check price links may earn us a commission. Nobody pays to be included or ranked. <a href="/affiliate-disclosure">Read the disclosure</a>.</p></div>
</div>
</div>
</main>
"""
    write("index.html", page + FOOT)

    # ---------- Guides index ----------
    cats = []
    for a in arts:
        if a["category"] not in cats:
            cats.append(a["category"])
    sections = "".join(
        f'<h2 id="{slug(c)}">{esc(c)}</h2><div class="grid">' + "".join(gcard(a) for a in arts if a["category"] == c) + "</div>"
        for c in cats)
    page = head(f"All Guides | {SITE}", "Every buying and setup guide on the site: office Macs for AI agents, Mac mini vs Mac Studio, desk setup, backups, drones for roof photos and call audio.", "/guides/")
    page += f"""<main id="main" class="wrap">
<p class="crumbs"><a href="/">Home</a> / Guides</p>
<header class="article-head"><h1>All guides</h1>
<p class="lede">Buying and setup guides for small-business and contractor offices. Each one explains what to look for, so it stays useful when new models come out. Updated {UPDATED}.</p></header>
{sections}
</main>
"""
    write("guides/index.html", page + FOOT)

    # ---------- About ----------
    simple_page("about.html", "/about", "About", "Who writes these guides, how they're written and how the site makes money.", "About this site", f"""
<p class="lede">{SITE} is a small, independent site of buying and setup guides for the people who end up running the technology in a small business: owners, office managers and whoever got handed the job of "the computer person."</p>
<h2>Who writes it</h2>
<p>The guides are written by <strong>Aaron Allen</strong>. Aaron works in small-business operations and sets up Macs and AI tools for small companies: choosing the hardware, getting the office computer on the network and a battery backup, setting up accounts, passwords and backups, and getting AI agents running so they keep working when everyone goes home. The guides here are the same advice he gives when a business owner asks what to buy.</p>
<h2>How the guides are written</h2>
<ul>
<li><strong>From real setup work.</strong> The advice comes from setting up office computers and the gear around them, from manufacturers' published specifications, and from public rules such as the FAA's for drones.</li>
<li><strong>No made-up testing.</strong> We don't run a test lab, and we don't publish star ratings, scores or "we tested" claims. Instead, each guide explains what to look for and why.</li>
<li><strong>No prices on the page.</strong> Prices change daily. Check price buttons take you to the store's current listing instead.</li>
<li><strong>Dated.</strong> Every guide shows when it was last updated. When products or rules change, the guides are updated.</li>
</ul>
<h2>How the site makes money</h2>
<p>Some links are affiliate links. If you buy through them, the site may earn a small commission at no extra cost to you. Nobody pays to have a product included or ranked, and commissions don't decide what we recommend. Full details are on the <a href="/affiliate-disclosure">affiliate disclosure</a> page.</p>
<h2>Who publishes it</h2>
<p>{SITE} is published by Paladin Renewable LLC. Questions, corrections and suggestions are welcome on the <a href="/contact">contact page</a>.</p>
""")

    # ---------- Contact ----------
    simple_page("contact.html", "/contact", "Contact", "How to reach the person who writes these guides, with corrections, questions or suggestions.", "Contact", f"""
<p class="lede">The best way to reach us is email.</p>
<p><a class="btn" href="mailto:{EMAIL}">Email {EMAIL}</a></p>
<h2>Good reasons to write</h2>
<ul>
<li><strong>Corrections.</strong> If something in a guide is wrong or out of date, please say which page and what changed. Corrections are the most useful email we get.</li>
<li><strong>Questions.</strong> If a guide didn't answer what you needed, ask. Common questions often become new sections.</li>
<li><strong>Suggestions</strong> for new guides on office tech for small businesses.</li>
</ul>
<h2>What to expect</h2>
<p>This is a small site run by one person, so replies can take a few days. We don't accept payment to include, review or rank products, and we don't sell your email address or add it to any list. See the <a href="/privacy">privacy policy</a>.</p>
""")

    # ---------- Privacy ----------
    simple_page("privacy.html", "/privacy", "Privacy Policy", "What this site collects (very little), how store links and cookies work, and how to contact us about privacy.", "Privacy policy", f"""
<p>This policy explains what information is collected when you use {SITE} ({BASE}). The site is published by Paladin Renewable LLC ("we", "us").</p>
<h2>What we collect</h2>
<p>We don't ask for your name, email address or any other personal information to read the site. There are no accounts, no comment forms, no newsletter sign-up and no contact forms. We don't run our own analytics, advertising or tracking scripts.</p>
<h2>Hosting and technical logs</h2>
<p>The site is hosted on Cloudflare Pages. Like any web host, Cloudflare processes technical information such as your IP address, browser type and the pages requested in order to deliver the site and protect it from abuse. That processing is covered by Cloudflare's own privacy policy.</p>
<h2>Fonts</h2>
<p>The site loads its fonts from Google Fonts. When your browser requests the fonts, Google receives your IP address and basic browser information. Google's privacy policy covers that information.</p>
<h2>Affiliate links and store cookies</h2>
<p>Some links on this site, including the Check price buttons, go to B&amp;H Photo Video and may be affiliate links. When you click one, the store may place cookies on your browser and collect information about your visit and any purchase so it can credit the referral to us. That information is collected by the store, not by us, and is handled under the store's privacy policy. We receive reports of referred sales and commissions; those reports don't identify you to us.</p>
<p>You can block or delete cookies in your browser settings. Doing so won't affect your use of this site, though the store may not be able to credit a referral.</p>
<h2>Email</h2>
<p>If you email us, we receive your email address and whatever you choose to write. We use it only to reply, don't add it to any mailing list, and don't sell or share it.</p>
<h2>Children</h2>
<p>This site is written for business owners and isn't directed at children under 13. We don't knowingly collect information from children.</p>
<h2>Your choices</h2>
<p>Because we don't collect personal information through the site, there is usually nothing for us to access or delete. If you've emailed us and want that correspondence deleted, ask and we'll delete it.</p>
<h2>Changes</h2>
<p>If this policy changes, we'll update it on this page and change the date above.</p>
<h2>Contact</h2>
<p>Privacy questions: <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
""", show_date=True)

    # ---------- Affiliate disclosure ----------
    simple_page("affiliate-disclosure.html", "/affiliate-disclosure", "Affiliate Disclosure", "How this site makes money: what affiliate links are, which retailer they go to, and why they don't change what we recommend.", "Affiliate disclosure", f"""
<p class="lede">In plain words: some links on this site can earn us money. Here is exactly how.</p>
<h2>What an affiliate link is</h2>
<p>An affiliate link is a link to a store that tells the store which site sent you. If you buy something after clicking it, the store may pay that site a small percentage of the sale as a commission. You pay the same price either way.</p>
<h2>Which links on this site</h2>
<p>Buttons labelled <strong>Check price</strong> go to B&amp;H Photo Video, a retailer of computers, cameras, drones and audio gear. These links may be affiliate links, and we may earn a commission on purchases made after you click them, including other items in the same order. Every page with these links says so near the links and in the footer.</p>
<p>Ordinary links to manufacturer or government websites (such as the FAA) are not affiliate links.</p>
<h2>What it doesn't change</h2>
<ul>
<li>Nobody pays to have a product included, reviewed or ranked.</li>
<li>We don't get free products in exchange for coverage.</li>
<li>Guides recommend what fits the job, such as the right amount of memory, even when a cheaper or more expensive option would earn a different commission.</li>
<li>We don't show prices, ratings or "deal" claims that could go stale. The store page shows the current price.</li>
</ul>
<h2>Questions</h2>
<p>Email <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
<p>This disclosure is made in line with the US Federal Trade Commission's guidance on endorsements and testimonials.</p>
""", show_date=True)

    # ---------- 404 ----------
    page = head(f"Page Not Found | {SITE}", "The page you were looking for isn't here. Browse all guides instead.", "/404")
    page = page.replace(f'<link rel="canonical" href="{BASE}/404">\n', '<meta name="robots" content="noindex">\n')
    page += f"""<main id="main" class="wrap narrow page prose">
<h1>Page not found</h1>
<p class="lede">That page isn't here. It may have moved when the site was reorganized.</p>
<ul>
<li><a href="/">Home</a></li>
<li><a href="/guides/">All guides</a></li>
<li><a href="/guides/mac-for-ai-agents">How to choose a Mac to run AI agents</a></li>
<li><a href="/contact">Contact</a></li>
</ul>
</main>
"""
    write("404.html", page + FOOT)

    # ---------- sitemap + robots ----------
    urls = ["/", "/guides/"] + [f"/guides/{a['slug']}" for a in arts] + ["/about", "/contact", "/privacy", "/affiliate-disclosure"]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sm += "".join(f"  <url><loc>{BASE}{u}</loc><lastmod>{UPDATED_ISO}</lastmod></url>\n" for u in urls)
    sm += "</urlset>\n"
    write("sitemap.xml", sm)
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")

    for s, n in counts.items():
        print(f"{n:5d} words  {s}")


if __name__ == "__main__":
    build()
