#!/usr/bin/env python3
"""Generate index.html and projects/<slug>/index.html from data/*.json.

Usage:  python3 build.py
No dependencies. Edit data/site.json or data/papers.json, run this, commit the output.
"""
import json
import re
import shutil
from html import escape as e
from pathlib import Path

ROOT = Path(__file__).parent
site = json.loads((ROOT / "data/site.json").read_text(encoding="utf-8"))
papers = json.loads((ROOT / "data/papers.json").read_text(encoding="utf-8"))
work = json.loads((ROOT / "data/work.json").read_text(encoding="utf-8"))

ICON = {
    "scholar": '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 3 1 9l4 2.2v6.1c0 .4.2.8.5 1 1.6 1.3 3.9 2.7 6.5 2.7s4.900-1.400 6.500-2.700c.3-.2.500-.6.500-1v-6.100l2-1.100V17h2V9L12 3Zm0 15.500c-1.800 0-3.600-1-5-2.100v-4.100l5 2.700 5-2.700v4.100c-1.400 1.100-3.200 2.100-5 2.100Z"/></svg>',
    "github": '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 .5a11.500 11.500 0 0 0-3.640 22.420c.58.100.79-.250.79-.560v-2c-3.200.700-3.880-1.400-3.880-1.400-.52-1.340-1.280-1.690-1.280-1.690-1.040-.710.080-.700.080-.700 1.150.080 1.760 1.190 1.760 1.190 1.030 1.760 2.700 1.250 3.360.960.100-.750.400-1.250.730-1.540-2.550-.290-5.240-1.280-5.240-5.690 0-1.260.450-2.280 1.190-3.090-.120-.290-.520-1.460.110-3.050 0 0 .970-.310 3.170 1.180a11 11 0 0 1 5.780 0c2.200-1.490 3.170-1.180 3.170-1.180.630 1.590.230 2.760.110 3.050.740.810 1.190 1.830 1.190 3.090 0 4.420-2.690 5.390-5.250 5.670.410.360.780 1.060.780 2.140v3.170c0 .310.210.670.800.560A11.500 11.500 0 0 0 12 .5Z"/></svg>',
    "linkedin": '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M20.450 20.450h-3.550v-5.570c0-1.330-.030-3.040-1.850-3.040-1.860 0-2.140 1.450-2.140 2.940v5.670H9.350V9h3.410v1.560h.050c.480-.900 1.640-1.850 3.370-1.850 3.600 0 4.270 2.370 4.270 5.460v6.280ZM5.340 7.430a2.060 2.060 0 1 1 0-4.130 2.060 2.060 0 0 1 0 4.130ZM7.120 20.450H3.560V9h3.560v11.450ZM22.230 0H1.770C.79 0 0 .770 0 1.730v20.540C0 23.230.790 24 1.770 24h20.460c.980 0 1.770-.770 1.770-1.730V1.730C24 .770 23.210 0 22.230 0Z"/></svg>',
    "cv": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8l-5-5Z"/><path d="M14 3v5h5M9 13h6M9 17h6"/></svg>',
    "mail": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/></svg>',
    "paper": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8l-5-5Z"/><path d="M14 3v5h5"/></svg>',
    "code": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m8 7-5 5 5 5M16 7l5 5-5 5"/></svg>',
    "ext": '<svg class="ext" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 17 17 7M8 7h9v9"/></svg>',
    "moon": '<svg class="theme-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12.800A9 9 0 1 1 11.200 3a7 7 0 0 0 9.800 9.800Z"/></svg>',
    "sun": '<svg class="theme-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.900 4.900l1.400 1.400M17.700 17.700l1.400 1.400M2 12h2M20 12h2M4.900 19.100l1.400-1.400M17.700 6.300l1.400-1.400"/></svg>',
}

THEME_BOOT = ("<script>try{var t=localStorage.getItem('theme')||"
              "(matchMedia('(prefers-color-scheme:dark)').matches?'dark':'light');"
              "document.documentElement.dataset.theme=t}catch(e){}</script>")


def head(title, desc, base, path="", image=None):
    url = f"{site['site_url']}/{path}"
    image = image or "assets/img/avatar.jpg"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{e(url)}">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{e(url)}">
<meta property="og:image" content="{e(site['site_url'] + '/' + image)}">
<meta name="twitter:card" content="summary">
<link rel="icon" href="{base}assets/img/Icon.png" type="image/png" media="(prefers-color-scheme: light)">
<link rel="icon" href="{base}assets/img/Icon-dark.png" type="image/png" media="(prefers-color-scheme: dark)">
{THEME_BOOT}
<link rel="stylesheet" href="{base}assets/css/site.css">
</head>"""


def nav(base, home):
    sections = [("about", "About Me"), ("research", "Research"), ("news", "News"), ("work", "Selected Work"),
                ("publications", "Publications"), ("experience", "Experience")]
    items = "".join(f'<li><a href="#{i}">{l}</a></li>' for i, l in sections) if home else \
        f'<li><a href="{base}#publications">Publications</a></li><li><a href="{base}">Home</a></li>'
    return f"""<a class="skip" href="#main">Skip to content</a>
<header class="nav"><div class="wrap">
  <a class="brand" href="{base or './'}">{e(site['name'])}</a>
  <nav aria-label="Main"><ul>{items}</ul></nav>
  <button class="icon-btn theme-toggle" type="button" aria-label="Toggle dark mode">{ICON['moon']}{ICON['sun']}</button>
</div></header>"""


def footer():
    return f"""<footer><div class="wrap">
  <span>© 2026 {e(site['name'])}</span>
  <span><a href="mailto:{e(site['email'])}">{e(site['email'])}</a></span>
</div></footer>"""


def authors_html(p, note=True):
    parts = []
    for a in p["authors"]:
        n = e(a["name"]) + ("*" if a.get("equal") else "")
        parts.append(f'<span class="me">{n}</span>' if a.get("me") else n)
    out = ", ".join(parts)
    return out


def has_equal(p):
    return any(a.get("equal") for a in p["authors"])


def thumb(p, base, bare=False):
    if p.get("video"):
        inner = (f'<video autoplay muted loop playsinline preload="metadata" poster="{base}{e(p["thumb"])}" '
                 f'aria-label="Teaser animation for {e(p["title"])}"><source src="{base}{e(p["video"])}" type="video/mp4"></video>')
    elif p.get("thumb"):
        inner = f'<img src="{base}{e(p["thumb"])}" alt="Teaser figure for {e(p["title"])}" loading="lazy">'
    else:
        label = p["venue_short"] if p["type"] == "preprint" else f'{p["venue_short"]} {p["year"]}'
        return f'<div class="thumb ph" aria-hidden="true">{e(label)}</div>'
    return inner if bare else f'<div class="thumb">{inner}</div>'


def big_media(p):
    """Large media revealed when a publication card is hovered (desktop only)."""
    if p.get("video"):
        inner = (f'<video class="big" data-inview muted loop playsinline preload="none" poster="{e(p["thumb"])}" '
                 f'aria-label="Teaser animation for {e(p["title"])}"><source src="{e(p["video"])}" type="video/mp4"></video>')
    elif p.get("thumb"):
        inner = f'<img class="big" src="{e(p["thumb"])}" alt="" loading="lazy">'
    else:
        return ""
    return f'<div class="more"><div class="more-in">{inner}</div></div>'


def plinks(p):
    out = []
    for k, v in p["links"].items():
        ic = ICON["code"] if k == "Code" else ICON["paper"]
        out.append(f'<a class="chip" href="{e(v)}" target="_blank" rel="noopener">{ic}{e(k)}</a>')
    return "".join(out)


def venue_line(p):
    badge = f'<span class="badge {e(p["type"])}">{e(p["type"])}</span>'
    where = p["year"] if p["venue"].lower() == p["type"] else f'{e(p["venue"])}, {p["year"]}'
    return f'{badge}<span>{where}</span>'


# ---------------------------------------------------------------- home
def build_home():
    L = site["links"]
    socials = "".join([
        f'<a class="chip primary" href="{e(L["cv"])}">{ICON["cv"]}CV</a>',
        f'<a class="chip" href="{e(L["scholar"])}" target="_blank" rel="noopener">{ICON["scholar"]}Scholar</a>',
        f'<a class="chip" href="{e(L["github"])}" target="_blank" rel="noopener">{ICON["github"]}GitHub</a>',
        f'<a class="chip" href="{e(L["linkedin"])}" target="_blank" rel="noopener">{ICON["linkedin"]}LinkedIn</a>',
        f'<a class="chip" href="mailto:{e(site["email"])}">{ICON["mail"]}Email</a>',
    ])
    about = "".join(f"<p>{e(t)}</p>" for t in site["about"])
    cards = "".join(
        f'<div class="card reveal"><h3>{e(c["title"])}</h3><p>{e(c["text"])}</p></div>' for c in site["research"])
    works = []
    for w in work:
        ttl = e(w["title"])
        post = f' poster="{e(w["poster"])}"' if w.get("poster") else ""
        if w.get("video"):
            big = (f'<div class="work-media"><video data-inview muted loop playsinline controls preload="none"{post}'
                   f' aria-label="{ttl}"><source src="{e(w["video"])}" type="video/mp4"></video></div>')
        elif w.get("poster"):
            big = f'<div class="work-media"><img src="{e(w["poster"])}" alt="{ttl}" loading="lazy"></div>'
        else:
            big = ""
        if w.get("poster"):
            small = f'<div class="work-media work-thumb"><img src="{e(w["poster"])}" alt="" loading="lazy"></div>'
        else:
            small = f'<div class="work-media work-thumb ph" aria-hidden="true"><span>{ttl}</span></div>'
        more = f'<div class="work-more"><div class="more-in">{big}</div></div>' if big else ""
        works.append(f'<article class="work reveal{"" if big else " no-more"}">{small}<div class="work-body"><h3>{ttl}</h3>'
                     f'<p>{e(w["text"])}</p></div>{more}</article>')
    news = "".join(f'<li><time>{e(n["date"])}</time>{n["html"]}</li>' for n in site["news"])

    types = sorted({p["type"] for p in papers})
    labels = {"preprint": "Preprints", "conference": "Conference", "journal": "Journal"}
    filters = '<button type="button" data-filter="all" aria-pressed="true">All</button>' + "".join(
        f'<button type="button" data-filter="{t}" aria-pressed="false">{labels.get(t, t.title())}</button>' for t in types)

    pubs = []
    for p in papers:
        eq = '<div class="authors" style="margin:-4px 0 8px;font-size:.8rem">* equal contribution</div>' if has_equal(p) else ""
        pubs.append(f"""<article class="pub reveal{"" if p.get("thumb") else " no-big"}" data-type="{e(p['type'])}">
  <a href="projects/{e(p['slug'])}/" aria-label="Project page: {e(p['title'])}" tabindex="-1">{thumb(p, '')}</a>
  <div>
    <h3><a href="projects/{e(p['slug'])}/">{e(p['title'])}</a></h3>
    <div class="authors">{authors_html(p)}</div>{eq}
    <div class="venue">{venue_line(p)}</div>
    <div class="plinks"><a class="chip" href="projects/{e(p['slug'])}/">Project page →</a>{plinks(p)}</div>
  </div>{big_media(p)}
</article>""")

    exp = "".join(
        f'<li class="reveal"><div class="when">{e(x["period"])}</div><div class="what"><a href="{e(x["url"])}" target="_blank" rel="noopener">{e(x["org"])}{ICON["ext"]}<span class="sr-only"> (opens in a new tab)</span></a></div>'
        f'<div class="sub">{e(x["title"])} · {e(x["unit"])}</div></li>' for x in site["experience"])
    edu = "".join(
        f'<li class="reveal"><div class="when">{e(x["period"])}</div><div class="what">{e(x["org"])}</div><div class="sub">{e(x["title"])}</div>'
        f'<ul>{"".join(f"<li>{e(n)}</li>" for n in x["notes"])}</ul></li>' for x in site["education"])
    honors = "".join(f'<li><span class="y">{e(h["year"])}</span><span>{e(h["title"])}</span></li>' for h in site["honors"])
    svc = "".join(f'<dt>{e(s["label"])}</dt>' + "".join(f"<dd>{e(i)}</dd>" for i in s["items"]) for s in site["services"])

    desc = site["description"]
    return f"""{head(f"{site['name']} | {site['affiliation']}", desc, "", "")}
<body>
{nav("", True)}
<main id="main">
<section class="hero">
  <div class="wrap">
    <div>
      <div class="eyebrow">{e(site['role'])} · {e(site['affiliation'])}</div>
      <h1>{e(site['name'])}</h1>
      <p class="tagline"><span class="q" aria-hidden="true">“</span>I want to build robots that <b>help people</b>.<span class="q" aria-hidden="true">”</span></p>
      <div class="socials">{socials}</div>
    </div>
    <div class="portrait"><img src="assets/img/avatar.jpg" alt="Portrait of {e(site['name'])}"></div>
  </div>
</section>

<div class="wrap">
<section class="block" id="about"><div class="sec-head reveal"><h2>About Me</h2></div>
<div class="lead reveal">{about}</div></section>

<section class="block" id="research"><div class="sec-head reveal"><h2>Research Interests</h2></div>
<div class="cards">{cards}</div></section>

<section class="block" id="news"><div class="sec-head reveal"><h2>News</h2></div>
<ul class="news collapsed reveal">{news}</ul>
<button class="chip more-btn" type="button">Show all news</button></section>

<section class="block" id="work"><div class="sec-head reveal"><h2>Selected Work</h2></div>
<div class="works">{"".join(works)}</div></section>

<section class="block" id="publications"><div class="sec-head reveal"><h2>Publications</h2></div>
<div class="filters reveal" role="group" aria-label="Filter publications">{filters}</div>
<div class="pubs">{"".join(pubs)}</div></section>

<section class="block" id="experience"><div class="sec-head reveal"><h2>Experience &amp; Education</h2></div>
<div class="two-col">
  <div><h3 class="sub-h">Work</h3><ul class="tl">{exp}</ul><h3 class="sub-h">Education</h3><ul class="tl">{edu}</ul></div>
  <div><h3 class="sub-h">Honors &amp; Awards</h3><ul class="honors">{honors}</ul>
  <h3 class="sub-h" style="margin-top:34px">Service</h3><dl class="svc" style="margin:0">{svc}</dl></div>
</div></section>
</div>
</main>
{footer()}
<script src="assets/js/site.js" defer></script>
</body>
</html>
"""


# ---------------------------------------------------------------- project pages
def bibtex(p):
    last = lambda n: n.split()[-1].lower()
    key = f"{last(p['authors'][0]['name'])}{p['year']}{p['slug'].split('-')[0]}"
    names = " and ".join(a["name"] for a in p["authors"])
    if p["type"] == "journal":
        body = f"  journal   = {{{p['venue']}}},"
        kind = "article"
    elif p["type"] == "conference":
        body = f"  booktitle = {{{p['venue']}}},"
        kind = "inproceedings"
    else:
        body = f"  journal   = {{arXiv preprint}},"
        kind = "article"
    return (f"@{kind}{{{key},\n  title     = {{{p['title']}}},\n  author    = {{{names}}},\n"
            f"{body}\n  year      = {{{p['year']}}},\n}}")


def load_content(slug):
    f = ROOT / "data" / "content" / f"{slug}.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else None


def _fig(b, base):
    cap = f'<figcaption>{b["caption"]}</figcaption>' if b.get("caption") else ""
    cls = "fig narrow" if b.get("size") == "narrow" else "fig"
    return (f'<figure class="{cls}"><div class="fig-img"><img src="{base}{e(b["src"])}" alt="{e(b.get("alt", ""))}" loading="lazy"></div>{cap}</figure>')


def render_block(b, base):
    t = b["type"]
    if t == "p":
        return f'<p>{b["html"]}</p>'
    if t == "bullets":
        return "<ul>" + "".join(f"<li>{i}</li>" for i in b["items"]) + "</ul>"
    if t == "h3":
        return f'<h3>{e(b["text"])}</h3>'
    if t == "callout":
        return f'<div class="callout inline">{b["html"]}</div>'
    if t == "figure":
        return _fig(b, base)
    if t == "figures":
        items = b["items"]
        return f'<div class="figs n{len(items)}">' + "".join(_fig(i, base) for i in items) + "</div>"
    if t == "table":
        hl = set(b.get("highlight_rows", []))
        head = "".join(f"<th>{c}</th>" for c in b["columns"])
        rows = "".join(
            f'<tr{" class=hl" if i in hl else ""}>' + "".join(f"<td>{c}</td>" for c in r) + "</tr>"
            for i, r in enumerate(b["rows"]))
        cap = f'<figcaption>{b["caption"]}</figcaption>' if b.get("caption") else ""
        note = f'<div class="tnote">{b["note"]}</div>' if b.get("note") else ""
        return f'<figure class="tbl"><div class="tscroll"><table><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div>{note}{cap}</figure>'
    raise ValueError(f"unknown block type {t}")


def render_sections(content, base):
    out = []
    for sec in content.get("sections", []):
        blocks = "\n".join(render_block(b, base) for b in sec["blocks"])
        out.append(f'<section class="psec"><h2>{e(sec["title"])}</h2>\n{blocks}\n</section>')
    return "\n".join(out)


def build_project(i, p):
    base = "../../"
    eq = '<p class="note">* equal contribution</p>' if has_equal(p) else ""
    media = ""
    if p.get("video") or p.get("thumb"):
        media = f'<div class="media">{thumb(p, base, bare=True)}</div>'
    content = load_content(p["slug"]) or {}
    tl = content.get("tldr") or p.get("tldr") or ""
    p = {**p, "tldr": tl}
    tldr = f'<div class="callout"><b>TL;DR</b>{tl}</div>' if tl else ""
    sections = render_sections(content, base) if content else ""
    abstract = f"<h2>Abstract</h2><p>{e(p['abstract'])}</p>" if p.get("abstract") else ""
    tags = "".join(f'<span class="badge">{e(t)}</span> ' for t in p.get("tags", []))
    desc = re.sub(r"<[^>]+>", "", p["tldr"]) or f"{p['title']} — {p['venue']}, {p['year']}. {site['name']}."
    return f"""{head(f"{p['title']} | {site['name']}", desc, base, f"projects/{p['slug']}/", p.get("thumb"))}
<body>
{nav(base, False)}
<main id="main" class="wrap">
<div class="proj-hero">
  <a class="back" href="{base}#publications">← All publications</a>
  <div class="venue">{venue_line(p)}</div>
  <h1>{e(p['title'])}</h1>
  <div class="authors">{authors_html(p)}</div>{eq}
  <div class="plinks">{plinks(p)}</div>
</div>
{media}
<div class="proj-body">
  {tldr}
  {abstract}
  {sections}
  <h2>Topics</h2><p>{tags}</p>
  <h2>BibTeX</h2>
  <div class="bib"><button type="button">Copy</button><pre>{e(bibtex(p))}</pre></div>
</div>
</main>
{footer()}
<script src="{base}assets/js/site.js" defer></script>
</body>
</html>
"""


def main():
    (ROOT / "index.html").write_text(build_home(), encoding="utf-8")
    out = ROOT / "projects"
    if out.exists():
        shutil.rmtree(out)
    for i, p in enumerate(papers):
        d = out / p["slug"]
        d.mkdir(parents=True)
        (d / "index.html").write_text(build_project(i, p), encoding="utf-8")
    print(f"built index.html + {len(papers)} project pages")


if __name__ == "__main__":
    main()
