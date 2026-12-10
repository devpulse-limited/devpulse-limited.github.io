#!/usr/bin/env python3
"""Builds every Office Meltdown page from this folder, so the header, footer and metadata are the same everywhere.

    python3 build.py          writes ../index.html, ../privacy/, ../terms/, ../support/ and ../guides/
    python3 build.py --check  builds nothing, only runs the copy rules over what would be written

The pages it writes are plain static HTML. Nothing on the site needs this script to run.

facts.json is written by read_facts.py from the game's code (the tables in scripts/game.gd, hud.gd, missions.gd and
world.gd, each character's hearts and speed, and the single numbers in NUM). Numbers on the pages are read from it
wherever that is practical. The game calls its characters by toy names in code (tock, zip,
brick and so on). Those keys never reach a page, NAMES below maps them to the names players see.
"""
import html, json, math, pathlib, re, sys

HERE = pathlib.Path(__file__).parent
OUT = HERE.parent
BASE = "https://devpulse.co.uk/office-meltdown/"
ORG = "https://devpulse.co.uk/#organization"
TODAY = "2026-12-10"
TODAY_WORDS = "10 December 2026"
# TODAY is the date the facts were last checked and the pages last built (dateModified). The dates below are
# written out, so a later rebuild does not move them. Change them only when that page really changes.
POLICY_UPDATED = "10 December 2026"
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


def date_words(iso):
    y, m, d = iso.split("-")
    return f"{int(d)} {MONTHS[int(m) - 1]} {y}"
EMAIL = "support@devpulse.co.uk"
MAILTO = "mailto:support@devpulse.co.uk?subject=Office%20Meltdown"
F = json.loads((HERE / "facts.json").read_text())
A = json.loads((HERE / "assets.json").read_text())

NAMES = {"tock": "Dave", "zip": "Tingting", "brick": "Lars", "rivet": "Rosa", "cog": "Safiyah", "fan": "Tyrone",
         "coil": "José", "pip": "Hamish", "gear": "Karen", "bolt": "Pooja"}
ORDER = ["tock", "zip", "brick", "cog", "gear", "fan", "coil", "bolt", "rivet", "pip"]
BOSS_NAME = {b["type"]: b["name"] for b in F["BOSSES"]}
SLUG = {k: NAMES[k].lower().replace("é", "e") for k in NAMES}
SHOP = {u["k"]: u for u in F["SHOP"]}
PERKS = [u for u in F["SHOP"] if not u.get("hero")]
UP = {u["k"]: u for u in F["UPS"]}
N = F["NUM"]
GUN_SECONDS = int(F["WEAPONS"]["marble"]["time"])
GUNS = [F["WEAPONS"][k]["name"] for k in ("marble", "rocket", "disc", "glue")]
HIRE = [u["c"] for u in F["SHOP"] if u.get("hero")]
# The staff you fight, in the order they first turn up. Keys are the game's, names are what players see.
FOE_NAME = {"dice": "Intern", "chomp": "Copier", "bear": "Coffee Machine", "block": "Security Guard", "doll": "Middle Manager", "jack": "Human Resources",
            "tank": "Filing Tank", "top": "Office Chair", "music": "Conference Phone"}
FOE_ORDER = [t for t, _, _ in sorted(F["SPAWN"], key=lambda o: (o[1], -o[2]))]
assert set(FOE_ORDER) == set(FOE_NAME), "the staff you fight have changed, update FOE_NAME"
# Each member of staff has a tint of their own, the one behind their portrait (make_assets.py chooses it).
TINT = {k: A["tints"][SLUG[k]] for k in NAMES}
ORDINAL = ["first", "second", "third", "fourth", "fifth"]
SECOND_WORDS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten", 12: "twelve"}


def words(n):
    return SECOND_WORDS.get(n, str(n))


def secs(x):
    return f"{x:g}"

# ---------------------------------------------------------------- copy rules
# Visible copy uses commas, full stops, question marks and exclamation marks only, plus an apostrophe inside a word
# and a percent sign after a number. The names in ALLOW are the game's own on screen names and keep their punctuation.
ALLOW = ["CD-ROM", "Cc'd Everyone", "Health & Safety", "SIL Open Font License", EMAIL]
# Phrases that must not appear anywhere in a page, metadata and JSON-LD included. The price has not been announced,
# so nothing may hint at one, and the game's menus no longer use the old words.
BANNED = re.compile(r"real money|nothing to buy|nothing for sale|clock in\b|latest version|free to play|for free", re.I)
MARKS = re.compile(r"[:;—–\-'’‘\"“”&/()\[\]%+*=#@]")
INTERNAL = re.compile(r"\b(tock|zip|brick|rivet|cog|coil|pip|bolt|scrap|battery|batteries|overwound|overwind|nails?|king|toys?|marbles?|glue)\b", re.I)
AMERICAN = re.compile(r"\b(colou?r(?!s?\b)|color|center|favorite|armor|gray|defense|offense|organiz|realiz|customiz|recogniz|analyz|traveling|canceled|program\b|licenses?\b|practice[ds]\b|airplane)\w*", re.I)
SLOP = re.compile(r"\b(seamless|robust|leverage|delve|effortless|game changer|unlock the|elevate|ultimate|must have|look no further|immersive|addictive)\b", re.I)


def visible(page):
    text = re.sub(r"<(script|style)\b.*?</\1>", " ", page, flags=re.S)
    text = re.sub(r"<head>.*?</head>", " ", text, flags=re.S)
    text = re.sub(r"<[^>]+>", " ", text)
    return html.unescape(text)


def issues(text):
    plain = text
    for name in ALLOW:
        plain = plain.replace(name, "NAME")
    plain = re.sub(r"(?<=[A-Za-z])'(?=[a-z])", "", plain)
    plain = re.sub(r"(?<=\d)%", "", plain)
    found = [f"mark {m.group()!r} | …{plain[max(0, m.start() - 40):m.end() + 30].strip()}…" for m in MARKS.finditer(plain)]
    for rule, label in ((INTERNAL, "internal word"), (AMERICAN, "spelling"), (SLOP, "slop word")):
        found += [f"{label} {m.group()!r} | …{plain[max(0, m.start() - 30):m.end() + 30].strip()}…" for m in rule.finditer(plain)]
    return found


def head_copy(page):
    """Titles, descriptions and alt text are copy too."""
    parts = re.findall(r"<title>(.*?)</title>", page) + re.findall(r'(?:content|alt|aria-label|title|data-scroll)="([^"]*)"', page)
    return " \n ".join(html.unescape(p) for p in parts if not p.startswith(("http", "width=", "#", "index,", "summary_", "en_", "website", "article", "20", "assets/", "../")))


# ---------------------------------------------------------------- small helpers
def e(text):
    return html.escape(text, quote=True)


def burst(word, fill="#ffd21f", ink="#14121c", color="#14121c", cls="", points=14, seed=3, size=46):
    """A word burst, as the game throws up when staff go down. The words are the game's own."""
    pts = []
    for i in range(points * 2):
        a = math.pi * i / points
        wob = ((i * 7 + seed * 13) % 5) / 5
        r = (96 + wob * 14) if i % 2 == 0 else (64 + wob * 8)
        pts.append(f"{150 + math.cos(a) * r * 1.42:.0f},{110 + math.sin(a) * r:.0f}")
    lines = word.split("|")
    y0 = 110 - (len(lines) - 1) * size * .46 + size * .34
    text = "".join(f'<text x="150" y="{y0 + i * size * .92:.0f}" text-anchor="middle" font-size="{size}" fill="{color}" transform="skewX(-8)" style="transform-origin:150px 110px;transform-box:view-box">{e(t)}</text>' for i, t in enumerate(lines))
    return (f'<svg class="burst {cls}" viewBox="0 0 300 220" aria-hidden="true"><polygon points="{" ".join(pts)}" fill="{fill}" '
            f'stroke="{ink}" stroke-width="7" stroke-linejoin="miter"/>{text}</svg>')


def need_words(u):
    bits = []
    if u.get("after"):
        bits.append(f"you own {SHOP[u['after']]['n']}")
    if u.get("need"):
        bits.append(f"you have beaten {BOSS_NAME[u['need']]}")
    return " and ".join(bits)


def trait_words(text):
    """The Shop card's own lines, with the one the copy rules would trip over written out."""
    return text.replace("3s longer", "3 seconds longer")


def speed_word(speed):
    # the same thresholds the Shop card uses in hud.gd
    return "Fast" if speed > 1.02 else "Slow" if speed < .98 else "Normal"


def staff_alt(k):
    """Name, job and how they play. Never how anyone looks."""
    return f"{NAMES[k]}, {F['HERO_JOBS'][k]}. {trait_words(F['HERO_TRAITS'][k]['up'][0])}."


def boss_alt(i):
    b = F["BOSSES"][i]
    return f"{b['name']}, the {ORDINAL[i]} of {words(len(F['BOSSES']))} bosses, at wave {N['boss_every'] * (i + 1)}."


def hero_cost(k):
    if k == "tock":
        return "Yours from the start."
    u = SHOP[k]
    return f"{u['c']} coins" + (f", after you beat {BOSS_NAME[u['need']]}." if u.get("need") else ".")


def ld(nodes):
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": nodes}, ensure_ascii=False) + "</script>"


ORG_NODE = {"@type": "Organization", "@id": ORG, "name": "DevPulse", "legalName": "Devpulse Limited", "url": "https://devpulse.co.uk/",
            "email": EMAIL, "logo": {"@type": "ImageObject", "url": "https://devpulse.co.uk/apple-touch-icon.png", "width": 180, "height": 180}}
SITE_NODE = {"@type": "WebSite", "@id": BASE + "#website", "url": BASE, "name": "Office Meltdown", "inLanguage": "en-GB", "publisher": {"@id": ORG}}
GAME_DESC = ("A twin stick arena shooter drawn like a comic book, coming soon to iPhone and Android. Fight through waves of office staff "
             "with a staple gun and other office guns, drink coffees to work Overtime, pick upgrades and beat five bosses. "
             "Ten playable staff. No ads, no purchases inside the game, no accounts and no data collection.")
# VideoGame alone until the game is out. At launch add MobileApplication, operatingSystem, offers and installUrl.
GAME_NODE = {"@type": "VideoGame", "@id": BASE + "#game", "name": "Office Meltdown", "url": BASE,
             "description": GAME_DESC, "genre": ["Twin stick shooter", "Arena shooter", "Action"],
             "gamePlatform": ["iOS", "Android"], "playMode": "SinglePlayer", "numberOfPlayers": 1, "inLanguage": "en-GB",
             "image": BASE + "assets/app-icon-512.png", "screenshot": [BASE + "assets/images/shot-play.webp", BASE + "assets/images/shot-boss.webp"],
             "author": {"@id": ORG}, "publisher": {"@id": ORG}, "trailer": {"@id": BASE + "#clip"}}
GAME_REF = {"@type": "VideoGame", "@id": BASE + "#game", "name": "Office Meltdown", "url": BASE, "image": BASE + "assets/app-icon-512.png", "publisher": {"@id": ORG}}
ROOT_TRAIL = [("DevPulse", "https://devpulse.co.uk/"), ("Apps", "https://devpulse.co.uk/apps/"), ("Office Meltdown", BASE)]


def crumbs(trail):
    return {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(trail)]}


def faq_node(url, faq):
    return {"@type": "FAQPage", "@id": url + "#faq", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}} for q, a in faq]}


DEFAULT_OG = ("social-preview.jpg", "Dave from Accounts fights off the office staff in Office Meltdown, a comic book twin stick shooter.")


def page(path, title, description, body, nodes, depth, current="", og_type="website", extra_head="", og=DEFAULT_OG, preload=""):
    """path is the folder under office-meltdown, '' for the home page. depth is how many folders deep it is."""
    up = "../" * depth
    url = BASE + (path + "/" if path else "")
    home = up or "./"
    og_file, image_alt = og
    og_w, og_h, _ = A[og_file]

    def nav(href, label, key, wide=""):
        cur = ' aria-current="page"' if key == current else ""
        return f'<a class="nav-link{" " + wide if wide else ""}" href="{href}"{cur}>{label}</a>'
    if current == "home":
        links = nav("#how", "How It Plays", "", "wide") + nav("#staff", "Staff", "", "mid") + nav("#bosses", "Bosses", "", "mid") + nav("#questions", "Questions", "", "wide") + nav("support/", "Support", "support")
    else:
        links = nav(home, "Home", "home") + nav(up + "support/", "Support", "support") + nav(up + "privacy/", "Privacy", "privacy", "wide") + nav(up + "terms/", "Terms", "terms", "wide")
    guides_cur = ' aria-current="page"' if current == "guides" else ""
    doc = f"""<!doctype html>
<html lang="en-GB">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#ffd21f">
  <title>{e(title)}</title>
  <meta name="description" content="{e(description)}">
  <link rel="canonical" href="{url}">
  <meta name="robots" content="index, follow, max-image-preview:large">
  <link rel="alternate" type="text/plain" href="https://devpulse.co.uk/llms.txt" title="Summary for AI agents">
  <meta property="og:title" content="{e(title)}">
  <meta property="og:description" content="{e(description)}">
  <meta property="og:type" content="{og_type}">
  <meta property="og:url" content="{url}">
  <meta property="og:site_name" content="Office Meltdown">
  <meta property="og:locale" content="en_GB">
  <meta property="og:image" content="{BASE}assets/images/{og_file}">
  <meta property="og:image:width" content="{og_w}">
  <meta property="og:image:height" content="{og_h}">
  <meta property="og:image:alt" content="{e(image_alt)}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{e(title)}">
  <meta name="twitter:description" content="{e(description)}">
  <meta name="twitter:image" content="{BASE}assets/images/{og_file}">
  <meta name="twitter:image:alt" content="{e(image_alt)}">{extra_head}
  {ld(nodes)}
  <link rel="icon" type="image/png" href="{up}assets/favicon.png">
  <link rel="apple-touch-icon" href="{up}assets/apple-touch-icon.png">
  <link rel="preload" href="/office-meltdown/assets/fonts/Bangers-Regular.ttf" as="font" type="font/ttf" crossorigin>
  <link rel="preload" href="/office-meltdown/assets/fonts/Figtree-Variable.ttf" as="font" type="font/ttf" crossorigin>{preload}
  <link rel="stylesheet" href="{up}styles.css">
  <script src="{up}script.js" defer></script>
</head>
<body>
  <a class="skip-link" href="#main">Skip to content</a>
  <header class="site-header{'' if current == 'home' else ' inner'}">
    <div class="wrap header-row">
      <a class="brand" href="{home}" aria-label="Office Meltdown home"><img src="{up}assets/app-icon-96.png" width="42" height="42" alt=""><span>Office Meltdown</span></a>
      <nav aria-label="Main navigation">{links}<a class="btn small" href="{up}guides/"{guides_cur}>Guides</a></nav>
    </div>
  </header>

  <main id="main">
{body}
  </main>

  <footer class="site-footer">
    <div class="wrap footer-row">
      <a class="brand" href="{home}" aria-label="Office Meltdown home"><img src="{up}assets/app-icon-96.png" width="42" height="42" alt=""><span>Office Meltdown</span></a>
      <p>A comic book twin stick shooter, on its way to iPhone and Android. Made in the UK by Devpulse Limited.</p>
      <div class="footer-links"><a href="{home}">Home</a><a href="{up}guides/">Guides</a><a href="{up}support/">Support</a><a href="{up}privacy/">Privacy</a><a href="{up}terms/">Terms</a><a href="https://devpulse.co.uk/apps/">More DevPulse Apps</a><a href="https://devpulse.co.uk/">Made by DevPulse</a></div>
      <p class="fine"><a href="{up}terms/#fonts">Font licences</a></p>
    </div>
  </footer>
</body>
</html>
"""
    return path, doc


def page_hero(title, lede="", trail=(), caption="", extra="", art="", word="", up="../"):
    """The yellow band at the top of an inner page. art is an image from assets/images shown in a tilted panel, and
    word is one of the game's own shouts, drawn as a burst over it. Both are decoration. On a phone the panel shrinks
    to a small tile beside the title (see .page-hero in styles.css)."""
    t = ""
    if trail:
        full = [("DevPulse", "https://devpulse.co.uk/"), ("Apps", "https://devpulse.co.uk/apps/")] + list(trail)
        t = '<nav class="trail" aria-label="Breadcrumb"><ol>' + "".join(f'<li><a href="{u}">{n}</a></li>' for n, u in full) + "</ol></nav>"
    c = f'<p class="caption bone">{caption}</p>' if caption else ""
    l = f'<p class="lede box">{lede}</p>' if lede else ""
    side = ""
    if art:
        w, h, _ = A[art]
        side = (f'<div class="page-art" aria-hidden="true"><img class="box" src="{up}assets/images/{art}" width="{w}" height="{h}" alt="">'
                + (burst(word, fill="#ff4f8b", color="#fffdf4", cls="still", seed=len(word), size=40 if len(word) > 8 else 50) if word else "") + "</div>")
    return f"""    <section class="page-hero{' has-art' if art else ''}" aria-labelledby="page-title">
      <div class="rays" aria-hidden="true"></div>
      <div class="wrap page-hero-grid">
        {t}
        <div class="page-hero-title">{c}<h1 class="page-title" id="page-title">{title}</h1></div>
        {side}
        <div class="page-hero-more">{l}{extra}</div>
      </div>
    </section>"""


def contents(sections, up, kind):
    """The list of sections. A rail that stays in view on a wide screen, a box that folds shut on a phone."""
    more = {"guide": f'<a href="../">All the Guides</a><a href="{up}">About the Game</a>', "doc": f'<a href="{up}guides/">Read the Guides</a><a href="{up}">About the Game</a>'}[kind]
    return ('<nav class="rail" aria-label="On this page"><details class="contents" open><summary>On This Page</summary><ol>' + "".join(f'<li><a href="#{i}">{h}</a></li>' for i, h, _ in sections) + "</ol></details>"
            f'<div class="rail-card"><img src="{up}assets/app-icon-192.png" width="56" height="56" alt="" loading="lazy" decoding="async"><p>Office Meltdown</p>{more}</div></nav>')


def guide_cards(slugs, prefix, img_prefix, cls=""):
    by = {g["slug"]: g for g in GUIDES}
    out = ""
    for s in slugs:
        g = by[s]
        out += (f'<li><a class="box" href="{prefix}{s}/"><img src="{img_prefix}thumb-{g["art"]}.webp" width="720" height="405" loading="lazy" decoding="async" alt="">'
                f'<span class="card-text"><strong>{g["title"]}</strong><span>{g["card"]}</span></span></a></li>')
    return f'<ul class="guide-cards{" " + cls if cls else ""}">{out}</ul>'


def promo(text, up):
    return (f'<aside class="inline-game" aria-label="About Office Meltdown"><img src="{up}assets/app-icon-192.png" width="64" height="64" alt="" loading="lazy" decoding="async">'
            f'<p>{text} <a href="{up}">See the game</a>.</p></aside>')


# ---------------------------------------------------------------- the home page
# Three questions, each with an answer. When the game comes out and what it costs are not known yet, so the page does
# not pretend to answer them. The support page says so in one line.
HOME_FAQ = [
    ("Are there ads or purchases inside the game?", "No. No ads and no purchases inside the game. Everything in the Shop is bought with coins you earn by playing."),
    ("Do I need an account or internet?", 'No. There is no account, the game never uses the internet and it collects no data. The <a href="privacy/">privacy policy</a> has the details.'),
    ("Portrait or landscape?", "Both. Turn your phone and the game follows."),
]
CLIP_SECONDS = 28
CLIP_WORDS = ("A silent 28 second clip of Office Meltdown. Quick shots of Overtime in a crowd, the hole punch, the CD-ROM, toner rockets and correction fluid, "
              "cut with the five bosses in turn. The Area Manager and the Paper Shredder go down, the Mega Copier slams the floor, "
              "the HR Director lands and the CEO is beaten at the end.")


def foe_slug(k):
    return FOE_NAME[k].lower().replace(" ", "-")


def home():
    staff = ""
    for k in ORDER:
        staff += (f'<li class="box" style="--tint:{TINT[k]}"><img src="assets/images/staff-{SLUG[k]}.webp" width="480" height="480" loading="lazy" decoding="async" alt="{staff_alt(k)}">'
                  f'<div><h3>{NAMES[k]}</h3><p class="job">{F["HERO_JOBS"][k]}</p><p class="style">{trait_words(F["HERO_TRAITS"][k]["up"][0])}.</p></div></li>')
    bosses = "".join(f'<li class="reveal"><img src="assets/images/boss-{i + 1}.webp" width="360" height="360" loading="lazy" decoding="async" alt="{boss_alt(i)}">'
                     f'<div><h3>{b["name"]}</h3><p>{b["short"]}.</p></div></li>' for i, b in enumerate(F["BOSSES"]))
    faq = "".join(f"<details class=\"box\"><summary>{q}</summary><p>{a}</p></details>" for q, a in HOME_FAQ)
    b = burst
    vw, vh, _ = A["hero-play.mp4"]
    # the smaller file first, for the phones that can play it. The type has to be in single quotes, as the codec is quoted
    # the AV1 copy is smaller and sharper, so it is listed first: a browser that cannot play it takes the H.264 file
    hevc = "<source src=\"assets/video/hero-play-av1.webm\" type='video/webm; codecs=\"av01.0.08M.08\"'>\n              " if "hero-play-av1.webm" in A else ""
    body = f"""    <section class="hero" aria-labelledby="hero-title">
      <div class="rays" aria-hidden="true"></div>
      <div class="wrap hero-grid">
        <div class="hero-head">
          <p class="status"><span class="status-dot" aria-hidden="true"></span>Coming soon to iPhone and Android</p>
          <h1 id="hero-title" class="logo">Office <br>Meltdown</h1>
        </div>
        <div class="hero-stage">
          {b("PAPER|JAM!", cls="pop b1", seed=2, size=44)}
          {b("FIRED!", fill="#ff4f8b", color="#fffdf4", cls="pop b2", seed=5, size=54)}
          {b("PROMOTED!", fill="#27c8ff", cls="pop b3", seed=8, size=40)}
          <div class="phone">
            <video id="hero-video" autoplay muted loop playsinline preload="metadata" poster="assets/images/hero-play-poster.webp" width="{vw}" height="{vh}" aria-label="{CLIP_WORDS}">
              {hevc}<source src="assets/video/hero-play.mp4" type="video/mp4">
              <a href="assets/video/hero-play.mp4">Watch the clip of Office Meltdown</a>
            </video>
          </div>
          <script>(function () {{ var v = document.getElementById('hero-video'), c = navigator.connection, m = window.matchMedia; if ((m && m('(prefers-reduced-motion: reduce)').matches) || (c && (c.saveData || /2g/.test(c.effectiveType || '')))) {{ v.held = []; v.removeAttribute('autoplay'); v.preload = 'none'; while (v.querySelector('source')) v.held.push(v.removeChild(v.querySelector('source'))); v.load(); document.documentElement.classList.add('still'); }} }})();</script>
          <button class="video-toggle" type="button" aria-controls="hero-video" hidden>Pause clip</button>
        </div>
        <div class="hero-body">
          <p class="hero-lede box"><span class="long">The office has lost it. Grab a <strong>staple gun</strong>. </span>Fight your way up to <strong>the CEO</strong>.</p>
          <div class="hero-cta"><a class="btn" href="#how">See How It Plays</a>
            <ul class="chips"><li>No ads</li><li>No accounts</li><li>No internet needed</li></ul></div>
        </div>
      </div>
    </section>

    <section class="band blue" id="how" aria-labelledby="how-title">
      <div class="wrap">
        <p class="caption bone">How it plays</p>
        <h2 id="how-title">Two Thumbs. <em>No Meetings.</em></h2>
        <p class="lede">One thumb moves. One thumb aims and fires. Every run builds something different.</p>
        <ul class="strip">
          <li class="panel"><img src="assets/images/panel-waves.webp" width="640" height="800" loading="lazy" decoding="async" alt="A worker with a staple gun backs away from a crowd of purple copiers with teeth."><p class="say">Staff pour in, wave after wave.</p><a class="tag" href="guides/office-meltdown-weapons/">Meet the Guns</a></li>
          <li class="panel"><img src="assets/images/panel-pads.webp" width="640" height="800" loading="lazy" decoding="async" alt="Two upgrade pads drop onto the office floor, each with a name plate."><p class="say">Every third level, two upgrades drop in.</p><a class="tag" href="guides/office-meltdown-best-upgrades/">See Every Upgrade</a></li>
          <li class="panel"><img src="assets/images/panel-boss.webp" width="640" height="800" loading="lazy" decoding="async" alt="A boss fight at night, with the boss health bar across the top of the screen."><p class="say">Every fifth wave, a boss turns up.</p><a class="tag" href="#bosses">Meet the Bosses</a></li>
        </ul>
      </div>
    </section>

    <section class="band yellow" id="staff" aria-labelledby="staff-title">
      <div class="wrap">
        <p class="caption blue">The staff</p>
        <h2 id="staff-title">Ten Staff. <em>Ten Ways to Play.</em></h2>
        <p class="lede">Dave from Accounts is yours from the start. Hire the other nine with coins. <a href="guides/office-meltdown-characters/">Compare all ten</a>.</p>
        <ul class="staff" data-scroll="The ten staff, scroll sideways for more">{staff}</ul>
      </div>
    </section>

    <section class="band night on-dark" id="bosses" aria-labelledby="bosses-title">
      <div class="wrap">
        <p class="caption">The bosses</p>
        <h2 id="bosses-title">Five Bosses. <em>One Way Up.</em></h2>
        <p class="lede">The lights go down and a boss walks in. You get one tip. <a href="guides/office-meltdown-boss-guide/">How to beat every boss</a>.</p>
        <ol class="bosses">{bosses}</ol>
      </div>
    </section>

    <section class="band pale" id="screens" aria-labelledby="screens-title">
      <div class="wrap shots-head">
        <div>
          <p class="caption">A look inside</p>
          <h2 id="screens-title">Ink, Dots and <em>Flying Staples.</em></h2>
        </div>
        <div class="shots-nav" hidden>
          <button type="button" class="shots-btn" data-dir="-1" aria-label="Previous screenshots"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 4 7 12l8 8" fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="square"/></svg></button>
          <button type="button" class="shots-btn" data-dir="1" aria-label="Next screenshots"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m9 4 8 8-8 8" fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="square"/></svg></button>
        </div>
      </div>
      <div class="shots" id="shots" data-scroll="Screenshots, scroll sideways for more">
        {SHOTS}
      </div>
    </section>

    <section class="band yellow closing" id="coming-soon" aria-labelledby="soon-title">
      <div class="wrap closing-grid">
        <div class="box soon-card">
          {b("BOOM!", fill="#ff4f8b", color="#fffdf4", cls="pop b1", seed=9, size=56)}
          <img src="assets/app-icon-512.png" width="124" height="124" loading="lazy" alt="The Office Meltdown app icon.">
          <h2 id="soon-title">Coming Soon to <em>iPhone and Android.</em></h2>
          <p class="lede">Until then, learn the job.</p>
          <p class="next"><a class="btn" href="guides/office-meltdown-beginner-tips/">Read the Beginner Guide</a><a class="all" href="guides/">Browse all {len(GUIDES)} guides</a></p>
        </div>
        <div class="closing-faq" id="questions">
          <h3 id="faq-title">Quick Questions</h3>
          <div class="faq-list">{faq}</div>
        </div>
      </div>
    </section>"""
    clip = {"@type": "VideoObject", "@id": BASE + "#clip", "name": "Office Meltdown Gameplay Clip", "description": CLIP_WORDS,
            "thumbnailUrl": BASE + "assets/images/hero-play-poster.webp", "contentUrl": BASE + "assets/video/hero-play.mp4", "uploadDate": CLIP_DATE + "T00:00:00+00:00",
            "duration": f"PT{CLIP_SECONDS}S", "width": vw, "height": vh, "encodingFormat": "video/mp4", "inLanguage": "en-GB", "isFamilyFriendly": True, "publisher": {"@id": ORG}, "about": {"@id": BASE + "#game"}}
    nodes = [ORG_NODE, SITE_NODE, GAME_NODE,
             {"@type": "WebPage", "@id": BASE + "#webpage", "url": BASE, "name": "Office Meltdown", "description": HOME_DESC, "inLanguage": "en-GB", "isPartOf": {"@id": BASE + "#website"}, "about": {"@id": BASE + "#game"}, "dateModified": TODAY,
              "primaryImageOfPage": {"@type": "ImageObject", "@id": BASE + "#primaryimage", "url": BASE + "assets/images/social-preview.jpg", "width": A["social-preview.jpg"][0], "height": A["social-preview.jpg"][1]}},
             clip, crumbs(ROOT_TRAIL),
             faq_node(BASE, HOME_FAQ)]
    path, doc = page("", HOME_TITLE, HOME_DESC, body, nodes, 0, "home",
                     preload='\n  <link rel="preload" href="assets/images/hero-play-poster.webp" as="image" type="image/webp" fetchpriority="high">')
    said = visible(doc).lower().count("coming soon")
    assert said <= 2, f"the home page says coming soon {said} times, twice is the limit"
    said = visible(doc).lower().count("no ads")
    assert said <= 2, f"the home page says no ads {said} times, once in the hero and once in the questions is the limit"
    return path, doc


HOME_TITLE = "Office Meltdown, Comic Book Twin Stick Shooter for Phones"
# The day the hero clip was put on the site. Change it only when the clip itself is replaced.
CLIP_DATE = "2026-12-10"
HOME_DESC = "Office Meltdown is a comic book twin stick arena shooter, coming soon to iPhone and Android. Ten staff, five bosses, office guns and Overtime. No ads."

# Each upgrade in the site's words, checked against the "d" line in facts.json.
UP_TEXT = {
    "rate": "All guns fire 20% faster. Up to 4 times.",
    "dmg": "Every gun hits twice as hard, then three times as hard. Up to 2 times.",
    "twin": "Every gun fires one more of whatever it fires. Up to 2 times.",
    "pierce": "Staples punch through one more enemy and bite 25% deeper into a boss. Up to 2 times.",
    "ricochet": "Staples bounce off cover and walls, and a staple that has bounced hits one and a half times as hard. Up to 2 times.",
    "windup": "Stand still a moment and you hit twice as hard for 3 seconds. Up to 2 times.",
    "pinata": "Some takedowns burst into a ring of staples. So do chunks shot off a boss. Up to 2 times.",
    "speed": "Move 10% faster. Up to 3 times.",
    "magnet": "Pickups fly to you from further away. Up to 2 times.",
    "oil": "Run 20% faster while your combo is at three or more. Once.",
    "rails": "Run far faster along the yellow tape, and the mail bot only shoves you. Once.",
    "lockin": "Keep the office gun you last held for good, for the price of a heart. Tap its plate twice to swap back to staples. Once.",
    "sawn": "The hole punch hits three times as hard up close and throws staff right back. Once.",
    "cluster": "Toner rockets throw three small ones as they go off. Once.",
    "blade": "Catch a CD-ROM and another flies straight back out. Once.",
    "hotglue": "Pools of correction fluid burn twice as hot. Once.",
    "heart": "One more heart, and one heart healed. Up to 3 times.",
    "boots": "When you are hit, a shockwave throws staff away. Up to 2 times.",
    "long": "Overtime and office guns last longer. An Overtime without a scratch gives a coffee back. Up to 2 times.",
    "sticky": "Shooting a boss charges your coffees. Once.",
}
EVO_TEXT = {
    "evo_rail": "Staples go through everything and bounce once more.",
    "evo_fountain": "Bursts are bigger and come far more often.",
    "evo_main": "You focus in half the time and fire faster while focused.",
    "evo_stomp": "Running flat out throws out a shockwave every few seconds.",
    "evo_red": "With your combo at three or more, every gun fires 40% faster.",
    "evo_jump": "Overtime heals a heart, and bosses charge your coffees faster.",
    "evo_live": "During Overtime every pickup adds time and flies to you.",
    "evo_hoard": "Far more stars drop, and each is worth double, in points and in coins.",
}
assert set(UP_TEXT) == set(UP) and set(EVO_TEXT) == {v["k"] for v in F["EVOS"]}, "upgrades have changed, update UP_TEXT and EVO_TEXT"
for _k, _t in list(UP_TEXT.items()) + list(EVO_TEXT.items()):
    _d = UP[_k]["d"] if _k in UP else next(v["d"] for v in F["EVOS"] if v["k"] == _k)
    for _n in re.findall(r"(\d+)%", _d):
        assert _n + "%" in _t, f"{_k}: the game says {_n}% and the page does not"
    if _k in UP:
        assert (f"Up to {UP[_k]['max']} times." if UP[_k]["max"] > 1 else "Once.") in _t, f"{_k}: how many times it can be taken has changed"

CEO_TIP = F["BOSSES"][4]["short"].replace(". ", ", ")
GALLERY = [
    ("shot-play", "Mid run on level 6 in portrait. A combo of six is running and a mission has just paid 30 coins.", "Combo running hot"),
    ("shot-overtime", "Overtime on level 11 in portrait, with a combo of twelve and staples flying into a crowd of staff.", "Overtime, combo of twelve"),
    [("land-hr", "The HR Director boss fight in landscape, with the tip Shoot them when they land.", "The HR Director, in landscape"),
     ("land-play", "A run in landscape, with staff caught in a pool of correction fluid.", "Turn the phone and it follows")],
    ("shot-shop", "The Shop, with cards for Dave, Tingting, Lars, Rosa, Tyrone and Safiyah showing health, speed, what each does best and the best level reached with Dave and Tingting.", "Hire the rest of the staff"),
]


def _shot(n, alt, cap):
    return f'<figure><img src="assets/images/{n}.webp" width="{A[n + ".webp"][0]}" height="{A[n + ".webp"][1]}" loading="lazy" decoding="async" alt="{alt}"><figcaption>{cap}</figcaption></figure>'


SHOTS = "\n        ".join(f'<div class="pair">{"".join(_shot(*x) for x in g)}</div>' if isinstance(g, list) else _shot(*g) for g in GALLERY)


# ---------------------------------------------------------------- privacy, terms, support
def doc_page(path, title, h1, description, summary, sections, current, caption, lede="", faq=None, art="", word="", note=""):
    main = "".join(f'<section id="{i}"><h2>{h}</h2>{t}</section>' for i, h, t in sections)
    extra = f'<p class="byline note">{note}</p>' if note else ""
    body = page_hero(h1, lede, [("Office Meltdown", "../")], caption, extra, art=art, word=word) + f"""
    <section class="band paper doc-band">
      <div class="wrap doc-grid">
        {contents(sections, "../", "doc")}
        <article class="box doc">
          {summary}
          {main}
        </article>
      </div>
    </section>"""
    url = BASE + path + "/"
    nodes = [ORG_NODE, SITE_NODE,
             {"@type": "WebPage", "@id": url + "#webpage", "url": url, "name": title, "description": description, "inLanguage": "en-GB", "isPartOf": {"@id": BASE + "#website"}, "about": {"@id": BASE + "#game"}, "dateModified": TODAY},
             GAME_REF, crumbs(ROOT_TRAIL + [(h1, url)])]
    if faq:
        nodes.append(faq_node(url, faq))
    return page(path, title, description, body, nodes, 1, current)


def privacy():
    summary = """<section class="doc-summary" aria-label="Summary"><p class="doc-summary-title">The Short Version</p>
            <p>Office Meltdown collects no personal data. It has no ads, no accounts, no purchases inside the game and no tracking, and it never connects to the internet. Your progress is saved on your device. The only personal data we ever handle is an email you choose to send us.</p></section>"""
    sections = [
        ("who-we-are", "Who We Are", f'<p>Office Meltdown is made by DevPulse, the trading name of Devpulse Limited, a company based in the United Kingdom, at <a href="https://devpulse.co.uk/">devpulse.co.uk</a>. In this policy, we and us mean Devpulse Limited.</p><p>Devpulse Limited is the controller of the personal data described in this policy. In practice that means the emails people send to our support address, as the game itself gives us nothing. You can reach us at <a href="{MAILTO}">{EMAIL}</a>.</p>'),
        ("what-the-game-collects", "What the Game Collects", "<p>Nothing. The game has no code that talks to the internet. It has no analytics, no advertising software, no crash reporting service of ours and no sign in. The game sends us no information about you or about how you play.</p>"),
        ("what-stays-on-your-device", "What Stays on Your Device", """<p>The game keeps one save file on your device. It holds</p>
          <ul><li>your coins, the staff you have hired and the one you are playing,</li><li>the perks you have bought in the Shop,</li><li>your missions and how far each has got,</li><li>the bosses you have beaten, how many runs you have played, your best score and the best level of each member of staff,</li><li>your choices for sound and vibration.</li></ul>
          <p>This file is never sent to us or to anyone else. Deleting the game deletes it. You can also wipe your progress yourself at any time. Open About from the title screen and tap Reset progress twice.</p>
          <p>If you back up your phone, the backup may include this file. That backup is handled by the maker of your phone or by whichever backup service you use, under their terms.</p>"""),
        ("permissions", "Permissions", "<p>On Android the game asks for one permission, vibration, so that it can buzz your phone when you are hit. You can turn vibration off on the pause screen. The game asks for no other permission on either platform. It does not use your location, camera, microphone, contacts, photos or advertising identifier.</p>"),
        ("ads-and-purchases", "Ads and Purchases", "<p>The game shows no adverts and sells nothing inside the game. Coins are earned by playing and have no cash value.</p>"),
        ("app-stores", "The App Store and Google Play", "<p>When the game is released you will get it from the App Store or Google Play. Apple and Google will handle your download, and anything you pay them, under their own terms and privacy policies.</p><p>Apple and Google show developers figures added up across everyone who has a game, such as sales, how often it is used, and crash reports from people who have chosen to share them. Those figures do not identify you, and we will not be able to use them to work out who you are.</p>"),
        ("children", "Children", "<p>The game collects nothing from anyone, whatever their age. That includes children. There are no links out of the game, no chat and no way to share anything from inside it.</p>"),
        ("this-website", "This Website", "<p>These pages use no cookies, no analytics and no trackers, and they load nothing from other sites.</p><p>The website is hosted by GitHub Pages. Like any web host, GitHub processes technical details such as your IP address in its server logs, in order to deliver the pages and keep the service secure. We do not see those logs and we have no access to them.</p>"),
        ("if-you-email-us", "If You Email Us", f"""<p>If you write to <a href="{MAILTO}">{EMAIL}</a>, we receive your email address, your name as you give it and whatever you choose to tell us.</p>
          <ul><li><strong>What we use it for.</strong> Only to answer you and to fix the problem you wrote about. We do not use it for marketing and we do not sell it or pass it on.</li><li><strong>Our lawful basis.</strong> Our legitimate interests in answering the people who write to us and in supporting our game.</li><li><strong>How long we keep it.</strong> Only as long as needed to resolve your request and to meet our legal obligations. Then we delete it.</li><li><strong>Where it is kept.</strong> In our email account.</li></ul>"""),
        ("your-rights", "Your Rights", f'<p>Data protection law in the UK gives you rights over personal data that an organisation holds about you. You can ask to see it, to have it corrected or deleted, to have its use restricted, and you can object to how it is used. The game gives us none to hold, so in practice these rights apply to emails you have sent us. Write to <a href="{MAILTO}">{EMAIL}</a> and we will deal with your request within one month.</p><p>You also have the right to complain to the Information Commissioner\'s Office, the UK regulator for data protection, at ico.org.uk. We would be glad of the chance to put things right first.</p>'),
        ("changes", "Changes to This Policy", "<p>If the game ever changes in a way that affects your privacy, we will update this page and change the date at the top before the change reaches you.</p>"),
    ]
    return doc_page("privacy", "Office Meltdown Privacy Policy", "Privacy Policy", "The Office Meltdown privacy policy. The game collects no personal data, has no ads, accounts or tracking, and saves your progress on your device only.",
                    summary, sections, "privacy", f"Last updated {POLICY_UPDATED}", art="art-privacy.webp", word="ON MUTE!",
                    note="The game is not out yet. This policy describes the game as it will be released.")


def terms():
    summary = """<section class="doc-summary" aria-label="Summary"><p class="doc-summary-title">The Short Version</p>
            <p>Play the game and enjoy it. It is for your own personal use. There will be no purchases inside the game and no account to look after. The game and its art belong to Devpulse Limited. Your progress will live on your device, so look after it there. The law of England and Wales applies.</p></section>"""
    sections = [
        ("about-these-terms", "About These Terms", f'<p>These terms are an agreement between you and Devpulse Limited, which trades as DevPulse and is based in the United Kingdom. They cover Office Meltdown, a game for iPhone and Android, and the Office Meltdown pages on this website. The game has not been released yet. These terms apply from the day it is released, and from then on you agree to them by installing or playing the game. If you do not agree, please do not play. If anything here is unclear, write to <a href="{MAILTO}">{EMAIL}</a>.</p>'),
        ("who-can-play", "Who Can Play", "<p>The game is made for a general audience. It has cartoon fighting and nothing else that needs an age limit from us, and the age rating shown on its store page will apply. It will have no chat, no accounts, no purchases inside the game and no links out, and it will collect no personal data from anyone of any age.</p><p>If you are under 18, please make sure a parent or guardian has read these terms and is happy for you to play. They agree to these terms on your behalf.</p>"),
        ("your-licence", "Your Licence to Play", "<p>Once you have the game, we give you a personal licence to install Office Meltdown and play it on devices that you own or control, for your own enjoyment and not for business. The licence is not exclusive, you cannot transfer it to anyone else, and it lasts until it ends in one of the ways set out under Ending These Terms. The game is licensed to you, not sold, and we keep every right that these terms do not give you.</p><p>You will need no account to play, and the game will work without an internet connection.</p>"),
        ("acceptable-use", "Acceptable Use", "<p>Please play fair with us. You must not</p><ul><li>copy, resell, rent or redistribute the game or any part of it,</li><li>take the game apart to get at its code or art, or make your own version of it, except where the law says you may,</li><li>use the game or this website to break the law, or to interfere with other people or their devices,</li><li>pass the game or its characters off as your own.</li></ul><p>You are welcome to share your own screenshots and clips of the game.</p>"),
        ("coins-and-the-shop", "Coins and the Shop", "<p>Coins are earned by playing and are spent in the Shop inside the game. They are part of the game and nothing more. They cannot be bought, sold, transferred or exchanged for money, and they have no value outside the game. There will be no purchases inside the game.</p>"),
        ("your-progress", "Your Progress", "<p>Your progress will be saved on your device only. We will keep no copy, so we cannot restore it if it is lost. Deleting the game, resetting your progress or changing phone without restoring a backup will remove it.</p>"),
        ("intellectual-property", "Intellectual Property", "<p>The game, its name, characters, art, music, sound and code belong to Devpulse Limited or its licensors and are protected by copyright and other laws. Nothing in these terms passes ownership of any of it to you.</p><p>The fonts in the game, Bangers and Figtree, are used under the SIL Open Font License. The game is built on open source software, and those licences are listed in the About screen.</p>"),
        ("app-stores", "The App Store and Google Play", "<p>You will get the game through the App Store or Google Play, and their terms will apply to you as well as these. Where a store's rules about how you may use an app are stricter than ours, the store's rules apply. Apple and Google are not parties to these terms, and they are not responsible for the game or for supporting it. Please bring any problem with the game to us.</p>"),
        ("ending-these-terms", "Ending These Terms", f"""<p>You can end this agreement at any time by deleting the game from every device you have it on. You do not need to tell us.</p>
          <p>We may end your licence if you seriously break these terms, for example by copying or reselling the game, and do not put things right within a reasonable time of our asking, where it can be put right. Your licence then stops and you must delete the game.</p>
          <p>We may also stop offering or updating the game. If we do, a copy you already have will keep working on your device for as long as the device and its software can run it, as the game needs nothing from us in order to play.</p>
          <p>When this agreement ends, the sections on intellectual property, our liability and governing law carry on applying. Ending it does not take away any legal right you already have.</p>"""),
        ("no-warranty-and-liability", "What We Promise and Our Liability", f"""<p>We make the game with reasonable care and skill, and we want it to work well. If something goes wrong, contact <a href="../support/">Support</a> and we will try to put it right.</p>
          <p>Beyond what the law requires, we do not promise that the game will always be available, that it will work on every device, or that it will never have a fault. We are not liable for loss that we could not reasonably have foreseen, for loss that was not caused by our breaking these terms, or for any business loss, as the game is for personal use only.</p>
          <p>Nothing in these terms excludes or limits our liability for death or personal injury caused by our negligence, for fraud or fraudulent misrepresentation, or for anything else that cannot be excluded or limited under UK law. Nothing in these terms affects your legal rights as a consumer, including your rights to digital content that is of satisfactory quality, fit for its purpose and as described.</p>"""),
        ("governing-law", "Governing Law", "<p>These terms are governed by the law of England and Wales, and the courts of England and Wales can hear any dispute about them. If you live in Scotland or Northern Ireland, you can also bring a claim in the courts where you live.</p>"),
        ("changes", "Changes to These Terms", f'<p>We may update the game and these terms as the game grows, for example when the law changes or the game gains something new. The date at the top shows when this version was written, and the current version will always be on this page. If you keep playing after a change, the new terms apply to you. How information is handled is set out in the <a href="../privacy/">privacy policy</a>.</p>'),
        ("fonts", "Fonts", '<p>The lettering in the game and on these pages is Bangers and the text is Figtree. Both are used under the SIL Open Font License, which lets anyone use and share them. Read the <a href="../assets/licences/OFL-Bangers.txt">Bangers licence</a> and the <a href="../assets/licences/OFL-Figtree.txt">Figtree licence</a>.</p>'),
        ("contact", "Contact", f'<p>Write to Devpulse Limited at <a href="{MAILTO}">{EMAIL}</a>.</p>'),
    ]
    return doc_page("terms", "Office Meltdown Terms of Use", "Terms of Use", "The terms of use for Office Meltdown, the comic book twin stick shooter by DevPulse. A personal licence, no account, and the law of England and Wales.",
                    summary, sections, "terms", f"Last updated {POLICY_UPDATED}", art="art-terms.webp", word="FILED!",
                    note="These terms apply from the day the game is released.")


def support():
    summary = f"""<section class="doc-summary" aria-label="Contact"><p class="doc-summary-title">Need a Hand?</p>
            <p>Tell us your phone model, its software version and what happened, and we will get back to you.</p>
            <a class="btn small bone" href="{MAILTO}">Email Us</a>
            <p>Or write to <a href="{MAILTO}">{EMAIL}</a>.</p></section>"""
    sections = [
        ("when-is-it-out", "When Is the Game Out?", "<p>Office Meltdown is coming soon to iPhone and Android. There is no release date yet, and the price has not been announced. The help below describes the game as it is being built, so details may change before release.</p>"),
        ("how-to-play", "How Do I Play?", f"""<p>Your left thumb moves and your right thumb aims and fires. Drag either thumb in the direction you want. You fire for as long as your right thumb is down.</p>
          <ul><li>Staff arrive in waves from off the screen. Take them all down to clear the wave.</li><li>Pick up the gold stars they drop. Stars add to your score and your coins, and they keep your combo going.</li><li>You lose a heart each time you are hit. Lose them all and it is Game over.</li><li>You level up as you take staff down. The bar at the top shows how close the next level is.</li><li>Every fifth wave is a boss. The level bar shows Boss next when one is due.</li></ul>
          <p>New to the game? Start with our <a href="../guides/office-meltdown-beginner-tips/">beginner tips</a>, then see <a href="../guides/office-meltdown-enemies/">how to handle each kind of staff</a>.</p>"""),
        ("overtime", "What Are the Coffees For?", f"""<p>Coffees power Overtime. Collect {words(N["coffees"])}, then tap the coffee cup. Overtime lasts {N["overtime"]} seconds unless you have something that makes it longer. While it lasts you cannot lose a heart, you run faster and you fire a fan of staples.</p>
          <p>Coffees drop from staff now and then. You can also grab one at break time, when a sunbeam with a coffee in it appears on the floor. Our guide to <a href="../guides/office-meltdown-overtime-and-coffees/">Overtime and coffees</a> has more.</p>"""),
        ("office-guns", "What Are Office Guns?", f"""<p>Supply boxes hold an office gun. There are {words(len(GUNS))}.</p>
          <ul>{"".join(f"<li>{('The ' + g.lower()) if g in ('Hole punch',) else ('The ' + g) if g == 'CD-ROM' else g}.</li>" for g in GUNS)}</ul>
          <p>An office gun replaces your staples for {GUN_SECONDS} seconds. Its plate on screen shows which one you are holding. Tap the plate twice to drop the gun and go back to staples. The <a href="../guides/office-meltdown-weapons/">office guns guide</a> explains each one.</p>"""),
        ("upgrades", "How Do Upgrades Work?", """<p>Every third level two upgrade pads drop onto the floor, and beating a boss brings a pair as well. Step on the one you want. Each pad shows its name, what it does and which upgrade it pairs with. Upgrades last until the run ends.</p>
          <p>Hold both halves of a pair and they merge into a super upgrade for the rest of the run. The pause screen lists every upgrade you are holding. See the <a href="../guides/office-meltdown-best-upgrades/">full list of upgrades and pairs</a>.</p>"""),
        ("bosses", "How Do I Beat a Boss?", f"""<p>There are {words(len(F["BOSSES"]))} bosses, and they arrive in the same order every run. Each has a short tip under its name when it arrives. Pause during the fight to read the longer tip.</p>
          <ol>""" + "".join(f"<li><strong>{b['name']}.</strong> {b['short']}.</li>" for b in F["BOSSES"]) + """</ol>
          <p>Our <a href="../guides/office-meltdown-boss-guide/">boss guide</a> goes through each fight.</p>"""),
        ("coins-and-shop", "What Are Coins For?", f"""<p>Coins are spent in the Shop, which you open from the title screen or from the Game over screen. You earn coins by taking staff down, picking up gold stars, beating bosses and finishing missions. The Shop has {words(len(HIRE))} more staff to hire and {len(PERKS)} perks that last for good. Some can only be bought once you have beaten a certain boss, and the card says which. Anything that costs {N["shop_ask"]} coins or more asks you to tap a second time before it is bought. There are no purchases inside the game.</p>
          <p>Read <a href="../guides/office-meltdown-coins-and-shop/">how coins and the Shop work</a> for every price.</p>"""),
        ("characters", "How Do I Change Character?", """<p>Open the Shop and tap a member of staff you own to play as them. Dave is yours from the start. The others cost coins. Each card also shows the best level you have reached with that member of staff. Our guide <a href="../guides/office-meltdown-characters/">compares all ten</a>.</p>"""),
        ("missions", "How Do Missions Work?", f"""<p>You always have {words(N["mission_slots"])} missions, such as earning a number of gold stars or reaching a level. Each one pays coins the moment you finish it, and a new one takes its place before your next run. You can see them on the pause screen and on the Game over screen. Here is <a href="../guides/office-meltdown-missions/">every mission and what it pays</a>.</p>"""),
        ("game-over", "What Does the Game Over Screen Tell Me?", "<p>It names what knocked you out, shows your score, your level and your best score, and tells you how many coins the run earned and what they could buy. From there you can tap Play again, Shop or Menu.</p>"),
        ("starting-further-in", "Can I Start Further In?", f"""<p>Yes. Once you have beaten a boss, the title screen gains a second button, named after the furthest boss you have beaten. It starts a run just after that boss, at a higher level and with upgrades waiting to be picked. The first wave holds off until you have taken them. Coins from such a run count for half. Restart or Play again after such a run and you start from the same boss. It does not count towards missions that ask you to reach a level, or towards the best level on a Shop card.</p>
          <p>Beat the last boss and the game asks whether to end the run there or keep playing into a tougher second lap.</p>"""),
        ("pausing", "Pausing, Restarting and Quitting", "<p>Tap the pause button in the top corner. From the pause screen you can tap Resume, turn sound or vibration on or off, restart the run or quit to the menu. Restart and quit each ask you to tap twice, so a stray thumb cannot end your run, and both bank the coins you have earned so far.</p>"),
        ("portrait-and-landscape", "Portrait and Landscape", "<p>The game plays both ways. Turn your phone and it follows. If it does not turn, check that rotation lock is off in the settings of your phone.</p>"),
        ("progress", "Will I Lose My Progress?", "<p>Your progress is saved on your device, so it stays put between sessions. Deleting the game deletes it, unless you restore it from a backup of your phone. To start again on purpose, open About from the title screen and tap Reset progress twice. That erases your coins, purchases, missions and bests, and it cannot be undone.</p>"),
        ("something-is-not-right", "Something Is Not Right", f"""<ul><li><strong>No sound.</strong> Check the Sound button on the title screen or the pause screen, then the volume and silent switch of your phone.</li><li><strong>No vibration.</strong> Check the Vibration button on the pause screen, and that vibration is allowed in the settings of your phone.</li><li><strong>The game is slow or stuck.</strong> Close it from the app switcher and open it again. If that does not help, restart your phone.</li><li><strong>Something else.</strong> <a href="{MAILTO}">Email us</a> with your phone model and what happened, and we will help.</li></ul>"""),
        ("privacy", "Privacy", '<p>There is no account to create and the game collects no personal data. The <a href="../privacy/">privacy policy</a> has the details, and the <a href="../terms/">terms of use</a> set out your licence to play.</p>'),
    ]
    return doc_page("support", "Office Meltdown Support, How to Play and Get Help", "Support", "Help for Office Meltdown. How to play, how Overtime, office guns, upgrades, bosses, coins and missions work, simple fixes, and how to contact DevPulse.",
                    summary, sections, "support", "We are here to help", art="art-support.webp", word="QUICK|WORD?")


# ---------------------------------------------------------------- guides
exec((HERE / "guides.py").read_text(), globals())
_figs = [n for g in GUIDES for _, _, t in g["sections"] for n in re.findall(r"\{img\}([\w-]+)\.webp", t) if not n.startswith(("staff-", "boss-", "foe-"))]
assert len(_figs) == len(set(_figs)), f"a figure is used in two guides: {sorted(n for n in set(_figs) if _figs.count(n) > 1)}"
assert len({g["promo"] for g in GUIDES}) == len(GUIDES), "two guides share the same promo wording"


def guide_page(g):
    url = BASE + "guides/" + g["slug"] + "/"
    up = "../../"
    sections = list(g["sections"])
    if g.get("faq"):
        sections.append(("more-questions", "More Questions", "".join(f"<h3>{q}</h3><p>{a}</p>" for q, a in g["faq"])))
    main = "".join(f'<section id="{i}"><h2>{h}</h2>{t}</section>' for i, h, t in sections).replace("{soon}", promo(g["promo"], up)).replace("{img}", up + "assets/images/")
    checked = "Game facts checked" if g["kind"] == "game" else "Office Meltdown facts checked"
    # One line under the title: who and when. The note that the game is not out sits beside it on a wide screen and at
    # the end of the article on a phone, where the top of the page is better spent on the guide itself.
    byline = (f'<p class="byline">By <a href="https://devpulse.co.uk/">DevPulse</a>, <time datetime="{g["published"]}">{date_words(g["published"])}</time></p>'
              '<p class="byline note head-note">Written before release, numbers may change.</p>')
    endnote = (f'<p class="endnote">{checked} against the game on <time datetime="{TODAY}">{TODAY_WORDS}</time>.'
               '<span class="foot-note"> Written before release, numbers may change.</span></p>')
    body = page_hero(g["title"], g["lede"], [("Office Meltdown", up), ("Guides", "../")], "", byline, art=f'thumb-{g["art"]}.webp', up=up) + f"""
    <section class="band paper doc-band">
      <div class="wrap doc-grid">
        {contents(sections, up, "guide")}
        <article class="box doc">
          {main}
          {endnote}
        </article>
        <section class="after" aria-labelledby="more-title">
          <h2 id="more-title">More <em>Guides</em></h2>
          {guide_cards(g["related"], "../", up + "assets/images/")}
          <p class="more"><a class="btn bone small" href="../">See All Guides</a> &nbsp; <a class="btn small" href="{up}">About the Game</a></p>
        </section>
      </div>
    </section>"""
    og_file = f'og-{g["art"]}.jpg'
    nodes = [ORG_NODE, SITE_NODE,
             {"@type": "WebPage", "@id": url + "#webpage", "url": url, "name": g["meta_title"], "description": g["description"], "inLanguage": "en-GB", "isPartOf": {"@id": BASE + "#website"}, "datePublished": g["published"], "dateModified": TODAY},
             {"@type": "Article", "@id": url + "#article", "headline": g["title"], "description": g["description"], "inLanguage": "en-GB", "datePublished": g["published"], "dateModified": TODAY,
              "author": {"@id": ORG}, "publisher": {"@id": ORG}, "image": BASE + "assets/images/" + og_file, "mainEntityOfPage": {"@id": url + "#webpage"}, "about": {"@id": BASE + "#game"}},
             GAME_REF,
             crumbs(ROOT_TRAIL + [("Guides", BASE + "guides/"), (g["title"], url)])]
    if g.get("faq"):
        nodes.append(faq_node(url, g["faq"]))
    extra = f'\n  <meta property="article:published_time" content="{g["published"]}">\n  <meta property="article:modified_time" content="{TODAY}">'
    return page("guides/" + g["slug"], g["meta_title"], g["description"], body, nodes, 2, "guides", "article", extra, og=(og_file, g["og_alt"]))


def guides_index():
    url = BASE + "guides/"
    game = [g["slug"] for g in GUIDES if g["kind"] == "game"]
    wider = [g["slug"] for g in GUIDES if g["kind"] == "wider"]
    # the grids are four across on a wide screen, with wide cards first, so neither group leaves a row part full
    assert len(wider) == 5 and len(game) == 10, "the guide grids are laid out for five general guides and ten game guides, see .guide-cards.lead-one and .lead-two"
    desc = "Guides to twin stick shooters on a phone and to Office Meltdown. How the genre works, touch controls, kiting, upgrades, bosses, characters and weapons."
    body = page_hero("Office Meltdown Guides", "Five guides to twin stick shooters on a phone, then ten to Office Meltdown itself. The game is not out yet, so its numbers may change before release.", [("Office Meltdown", "../")], f"{len(GUIDES)} guides", art="staff-dave.webp", word="PROMOTED!") + f"""
    <section class="band paper doc-band">
      <div class="wrap">
        <p class="caption blue">For any game</p>
        <h2 id="wider-guides">Twin Stick Shooters, <em>Explained</em></h2>
        <p class="lede">How the genre works and how to get good at it on a touch screen. Office Meltdown is the worked example.</p>
        {guide_cards(wider, "", "../assets/images/", "lead-one")}
        <p class="caption group">For this game</p>
        <h2 id="game-guides">Playing <em>Office Meltdown</em></h2>
        <p class="lede">Tips, tables and tactics, with every number read from the game itself.</p>
        {guide_cards(game, "", "../assets/images/", "lead-two")}
        <p class="more"><a class="btn small" href="../">About the Game</a></p>
      </div>
    </section>"""
    nodes = [ORG_NODE, SITE_NODE,
             {"@type": "CollectionPage", "@id": url + "#webpage", "url": url, "name": "Office Meltdown Guides", "description": desc, "inLanguage": "en-GB", "isPartOf": {"@id": BASE + "#website"}, "about": {"@id": BASE + "#game"}, "dateModified": TODAY},
             {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": g["title"], "url": url + g["slug"] + "/"} for i, g in enumerate(sorted(GUIDES, key=lambda g: g["kind"] != "wider"))]},
             GAME_REF, crumbs(ROOT_TRAIL + [("Guides", url)])]
    return page("guides", "Twin Stick Shooter Guides and Office Meltdown Tips", desc, body, nodes, 1, "guides")


def minify_css(text):
    """Comments and spare white space only. Strings, url() and the spaces inside calc() are left as they are."""
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r" ?([{};]) ?", r"\1", text)
    text = re.sub(r"(?<=[\w)%]): (?=[^;{}]*;|[^;{}]*})", ":", text)
    text = re.sub(r", ", ",", text)
    return text.replace(";}", "}").strip() + "\n"


def minify_js(text):
    """Whole line comments, indents and blank lines only, so the code itself is untouched."""
    lines = [l.strip() for l in text.splitlines()]
    return "\n".join(l for l in lines if l and not l.startswith("//")) + "\n"


def main():
    pages = [home(), privacy(), terms(), support(), guides_index()] + [guide_page(g) for g in GUIDES]
    bad = 0
    for path, doc in pages:
        for issue in issues(visible(doc)) + issues(head_copy(doc)) + [f"banned phrase {m.group()!r}" for m in BANNED.finditer(html.unescape(doc))]:
            bad += 1
            print(f"{path or 'home'} | {issue}")
    print("copy issues", bad)
    if "--check" not in sys.argv:
        for path, doc in pages:
            target = OUT / path / "index.html"
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(doc)
        # styles.css and script.js are written from the readable copies in this folder
        for name, small in (("styles.css", minify_css), ("script.js", minify_js)):
            src = (HERE / name).read_text()
            (OUT / name).write_text(small(src))
            print(name, len(src), "to", len(small(src)), "bytes")
        print("wrote", len(pages), "pages")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
