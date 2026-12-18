#!/usr/bin/env python3
"""
Static site generator for the portfolio.

    python tools/build.py            # writes _site/
    python -m http.server -d _site   # preview at http://localhost:8000

Content:
    site.yml                       name, about, experience, links
    projects/<slug>/index.md       front matter + Markdown body
    projects/<slug>/media/         images / animated WebP / MP4 (see tools/import_media.py)
    projects/<slug>/files/         downloadable artifacts (PDF, ZIP, STEP, Gerber, ...)

Turkish edition (served under /tr/, with an EN | TR switch in the header):
    site.tr.yml                    Turkish values for site.yml; keys left out stay English
    projects/<slug>/index.tr.md    Turkish front matter + body; keys left out stay English.
                                   Gallery captions, link labels and file labels are matched to the
                                   English entries by file / url, so order and media come from index.md.
"""
from __future__ import annotations

import hashlib
import html
import json
import shutil
from pathlib import Path

import markdown
import yaml
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "_site"
IMAGE_EXT = {".webp", ".jpg", ".jpeg", ".png", ".gif", ".avif"}
VIDEO_EXT = {".mp4", ".webm"}


def esc(value) -> str:
    return html.escape(str(value), quote=True)


# --------------------------------------------------------------------------- #
# Languages
# --------------------------------------------------------------------------- #
LANGS = ("en", "tr")                  # the first one is the default, served at /
PREFIX = {"en": "", "tr": "/tr"}
LOCALE = {"en": "en_US", "tr": "tr_TR"}
LANG_NAME = {"en": "English", "tr": "Türkçe"}

UI = {
    "en": {
        "skip": "Skip to content", "sections": "Sections", "language": "Language",
        "projects": "Projects", "experience": "Experience", "contact": "Contact",
        "get_in_touch": "Get in touch",
        "contact_text": "Open to conversations about embedded systems, motion control and hardware projects.",
        "linkedin_cta": "Connect on LinkedIn", "github_cta": "Follow on GitHub",
        "github_profile": "GitHub profile", "linkedin_profile": "LinkedIn profile",
        "theme": "Switch colour theme",
        "year": "Year", "role": "Role", "specs": "Specifications", "downloads": "Downloads", "links": "Links",
        "gallery": "Gallery", "all_projects": "All projects", "previous": "Previous", "next": "Next",
        "more_projects": "More projects", "open_viewer": "Open media viewer", "open": "Open {}",
        "viewer": "Media viewer", "close": "Close", "speed": "{}× speed",
        "image": ("image", "images"), "video": ("video", "videos"), "file": ("file", "files"),
        "nf_title": "Page not found", "nf_text": "The page you are looking for does not exist.",
        "nf_back": "Back to the portfolio",
    },
    "tr": {
        "skip": "İçeriğe geç", "sections": "Bölümler", "language": "Dil",
        "projects": "Projeler", "experience": "Deneyim", "contact": "İletişim",
        "get_in_touch": "İletişime geçin",
        "contact_text": "Gömülü sistemler, hareket kontrolü ve donanım projeleri üzerine konuşmaya açığım.",
        "linkedin_cta": "LinkedIn’de bağlantı kurun", "github_cta": "GitHub’da takip edin",
        "github_profile": "GitHub profili", "linkedin_profile": "LinkedIn profili",
        "theme": "Renk temasını değiştir",
        "year": "Yıl", "role": "Rol", "specs": "Özellikler", "downloads": "İndirmeler", "links": "Bağlantılar",
        "gallery": "Galeri", "all_projects": "Tüm projeler", "previous": "Önceki", "next": "Sonraki",
        "more_projects": "Diğer projeler", "open_viewer": "Medya görüntüleyiciyi aç", "open": "Aç: {}",
        "viewer": "Medya görüntüleyici", "close": "Kapat", "speed": "{}× hız",
        # Turkish nouns stay singular after a number
        "image": ("görsel", "görsel"), "video": ("video", "video"), "file": ("dosya", "dosya"),
        "nf_title": "Sayfa bulunamadı", "nf_text": "Aradığınız sayfa mevcut değil.",
        "nf_back": "Portfolyoya dön",
    },
}


def num(lang: str, value: float) -> str:
    """1.5 -> '1.5' in English, '1,5' in Turkish."""
    s = f"{value:g}"
    return s.replace(".", ",") if lang == "tr" else s


def counted(lang: str, n: int, key: str) -> str:
    one, many = UI[lang][key]
    return f"{n} {one if n == 1 else many}"


# --------------------------------------------------------------------------- #
# Icons (24x24 stroke unless noted)
# --------------------------------------------------------------------------- #
def _circle(cx, cy, r):
    return f"M{cx - r} {cy}a{r} {r} 0 1 0 {2 * r} 0a{r} {r} 0 1 0 {-2 * r} 0"


ICONS = {
    "chip": "M7 7h10v10H7zM9.5 3v4M14.5 3v4M9.5 17v4M14.5 17v4M3 9.5h4M3 14.5h4M17 9.5h4M17 14.5h4"
            "M10 10h4v4h-4z",
    "radio": _circle(12, 12, 1.6) + "M8.5 8.5a5 5 0 0 0 0 7M15.5 8.5a5 5 0 0 1 0 7"
             "M5.6 5.6a9 9 0 0 0 0 12.8M18.4 5.6a9 9 0 0 1 0 12.8",
    "air": "M3 9h10a2.5 2.5 0 1 0-2.5-2.5M3 13h14a2.5 2.5 0 1 1-2.5 2.5M3 17h6",
    "drop": "M12 3.5c-3.2 4.2-6 7.3-6 10.5a6 6 0 0 0 12 0c0-3.2-2.8-6.3-6-10.5z",
    "key": _circle(8, 15.5, 4) + "M11 12.5l8.5-8.5M16 8l2.5 2.5M18.5 5.5l2 2",
    "window": "M3 4.5h18v15H3zM3 8.5h18M6 6.5h.01M8.5 6.5h.01M11 6.5h.01M7 12.5h10M7 15.5h6",
    "network": "M9 3.5h6v5H9zM3 15.5h6v5H3zM15 15.5h6v5h-6zM12 8.5v3.5M6 15.5V12h12v3.5",
    "arrow": "M7 17L17 7M8.5 7H17v8.5",
    "back": "M19 12H5M11 6l-6 6 6 6",
    "prev": "M15 5l-7 7 7 7",
    "next": "M9 5l7 7-7 7",
    "close": "M6 6l12 12M18 6L6 18",
    "download": "M12 4v11M7 10.5l5 5 5-5M5 20h14",
    "file": "M14 3.5H7a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-10zM14 3.5v5h5",
    "link": "M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1",
    "play": "M8 5.5v13l10.5-6.5z",
    "sun": _circle(12, 12, 4) + "M12 2.5v2M12 19.5v2M4.6 4.6l1.4 1.4M18 18l1.4 1.4M2.5 12h2M19.5 12h2"
           "M4.6 19.4L6 18M18 6l1.4-1.4",
    "moon": "M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z",
    "linkedin": "M4 4h16v16H4zM8 10.5v6M8 7.5h.01M11.5 16.5v-6M11.5 13c0-1.6 1-2.5 2.3-2.5s2.2.9 2.2 2.5v3.5",
}
GITHUB_MARK = (
    "M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49"
    "-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23"
    ".82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82"
    "-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53"
    "-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95"
    ".29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42"
    "-3.58-8-8-8z"
)


def icon(name: str, size: int = 20, cls: str = "icon") -> str:
    if name == "github":
        return (f'<svg class="{cls}" width="{size}" height="{size}" viewBox="0 0 16 16" aria-hidden="true" '
                f'fill="currentColor"><path d="{GITHUB_MARK}"/></svg>')
    return (f'<svg class="{cls}" width="{size}" height="{size}" viewBox="0 0 24 24" aria-hidden="true" '
            f'fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" '
            f'stroke-linejoin="round"><path d="{ICONS.get(name, ICONS["chip"])}"/></svg>')


# --------------------------------------------------------------------------- #
# Content loading
# --------------------------------------------------------------------------- #
def read_front_matter(path: Path) -> tuple[dict, str]:
    text = path.read_text(encoding="utf-8")
    if text.startswith("---"):
        _, fm, body = text.split("---", 2)
        return yaml.safe_load(fm) or {}, body
    return {}, text


def human_size(n: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1024
    return ""


def media_item(project_dir: Path, slug: str, name: str, caption: str = "", speed: float = 1.0) -> dict | None:
    path = project_dir / "media" / name
    if not path.exists():
        print(f"  ! {slug}: media/{name} not found")
        return None
    url = f"/projects/{slug}/media/{name}"
    ext = path.suffix.lower()
    if ext in VIDEO_EXT:
        poster = path.with_name(path.stem + ".poster.webp")
        return {"type": "video", "src": url, "caption": caption, "speed": float(speed),
                "poster": f"/projects/{slug}/media/{poster.name}" if poster.exists() else ""}
    thumb = path.with_name(path.stem + ".thumb" + path.suffix)
    with Image.open(path) as im:
        w, h = im.size
        transparent = im.mode in ("RGBA", "LA") and im.getchannel("A").getextrema()[0] < 250
    return {"type": "image", "src": url, "caption": caption, "w": w, "h": h,
            "thumb": f"/projects/{slug}/media/{thumb.name}" if thumb.exists() else url,
            "fit": "contain" if transparent else "cover"}


def localise_meta(meta: dict, local: dict, slug: str, lang: str) -> dict:
    """English front matter with the translated values from index.<lang>.md laid over it."""
    out = dict(meta)
    for key in ("title", "summary", "category", "role", "status", "tags", "specs"):
        if key in local:
            out[key] = local[key]
    for key, ident, field in (("gallery", "file", "caption"), ("links", "url", "label"),
                              ("files", "file", "label")):
        if not meta.get(key) or not local.get(key):
            continue
        texts = {e[ident]: e.get(field, "") for e in local[key]}
        for e in meta[key]:
            if e.get(field) and e[ident] not in texts:
                print(f"  ! {slug}: no {lang} {field} for {key} entry {e[ident]}")
        out[key] = [dict(e, **{field: texts[e[ident]]}) if e[ident] in texts else e for e in meta[key]]
    return out


def load_project(project_dir: Path, lang: str = LANGS[0]) -> dict:
    meta, body = read_front_matter(project_dir / "index.md")
    slug = project_dir.name
    sort_title = meta["title"]       # every language lists the projects in the English order
    fallback = False
    if lang != LANGS[0]:
        local_file = project_dir / f"index.{lang}.md"
        if local_file.exists():
            local, body = read_front_matter(local_file)
            meta = localise_meta(meta, local, slug, lang)
        else:
            print(f"  ! {slug}: no index.{lang}.md, the {lang} page uses the English text")
            fallback = True
    media_dir = project_dir / "media"
    if meta.get("gallery"):
        entries = [(g["file"], g.get("caption", ""), g.get("speed", 1.0)) for g in meta["gallery"]]
    elif media_dir.exists():
        entries = [(p.name, "", 1.0) for p in sorted(media_dir.iterdir())
                   if p.suffix.lower() in IMAGE_EXT | VIDEO_EXT
                   and ".thumb." not in p.name and ".poster." not in p.name]
    else:
        entries = []
    media = [m for m in (media_item(project_dir, slug, f, c, s) for f, c, s in entries) if m]

    def find(name):
        return next((m for m in media if m["src"].endswith("/" + name)), None) \
            or media_item(project_dir, slug, name)

    cover = find(meta["cover"]) if meta.get("cover") else None
    cover = cover or next((m for m in media if m["type"] == "image"), None) or (media[0] if media else None)
    hero = find(meta["hero"]) if meta.get("hero") else None   # top of the project page; may be a video

    labels = {f["file"]: f.get("label", "") for f in meta.get("files", [])}
    files = []
    if (project_dir / "files").exists():
        for p in sorted((project_dir / "files").iterdir()):
            if p.is_file():
                files.append({"name": labels.get(p.name) or p.name, "url": f"/projects/{slug}/files/{p.name}",
                              "ext": p.suffix.lstrip(".").upper() or "FILE", "size": human_size(p.stat().st_size)})

    return {
        "slug": slug, "dir": project_dir, "title": meta["title"], "summary": meta.get("summary", ""),
        "year": meta.get("year", ""), "category": meta.get("category", ""), "role": meta.get("role", ""),
        "status": meta.get("status", ""), "icon": meta.get("icon", "chip"), "order": meta.get("order", 99),
        "tags": meta.get("tags", []), "specs": meta.get("specs", {}) or {}, "links": meta.get("links", []),
        "media": media, "cover": cover, "hero": hero or cover, "files": files, "fallback": fallback,
        "sort_title": sort_title,
        "body": markdown.markdown(body, extensions=["extra", "sane_lists", "smarty"]),
    }


def load_site(lang: str) -> dict:
    site = yaml.safe_load((ROOT / "site.yml").read_text(encoding="utf-8"))
    local_file = ROOT / f"site.{lang}.yml"
    if lang != LANGS[0] and local_file.exists():
        site.update(yaml.safe_load(local_file.read_text(encoding="utf-8")) or {})
    return site


# --------------------------------------------------------------------------- #
# Templates
# --------------------------------------------------------------------------- #
def page(site: dict, lang: str, title: str, description: str, body: str, path: str, image: str,
         css_v: str, alt: dict | None = None) -> str:
    """`path` is this page's site-relative URL; `alt` maps each language to the same page in that
    language (used for the language switch and hreflang links). Pages without one (404) get no
    canonical / hreflang links and switch to the home page of the other language."""
    full_title = title if title == site["name"] else f"{title} · {site['name']}"
    base = site["url"].rstrip("/")
    url = base + path
    img = base + image
    switch = alt or {l: PREFIX[l] + "/" for l in LANGS}
    links = ""
    if alt:
        links = f'<link rel="canonical" href="{esc(url)}">\n' + "".join(
            f'<link rel="alternate" hreflang="{l}" href="{esc(base + alt[l])}">\n' for l in LANGS) \
            + f'<link rel="alternate" hreflang="x-default" href="{esc(base + alt[LANGS[0]])}">\n'
    locales = f'<meta property="og:locale" content="{LOCALE[lang]}">\n' + "".join(
        f'<meta property="og:locale:alternate" content="{LOCALE[l]}">\n' for l in LANGS if l != lang)
    return f"""<!doctype html>
<html lang="{lang}" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full_title)}</title>
<meta name="description" content="{esc(description)}">
{links}<meta property="og:type" content="website">
<meta property="og:title" content="{esc(full_title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{esc(url)}">
<meta property="og:image" content="{esc(img)}">
{locales}<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0b1017">
<link rel="icon" href="/static/favicon.svg" type="image/svg+xml">
<link rel="preload" href="/static/fonts/inter-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/static/style.css?v={css_v}">
<script>(function(){{var t;try{{t=localStorage.getItem("theme")}}catch(e){{}}if(t!=="light"&&t!=="dark"){{t=window.matchMedia&&matchMedia("(prefers-color-scheme: light)").matches?"light":"dark"}}document.documentElement.setAttribute("data-theme",t)}})();</script>
</head>
<body>
<a class="skip" href="#main">{esc(UI[lang]['skip'])}</a>
{header(site, lang, switch)}
<main id="main">
{body}
</main>
{footer(site)}
<script src="/static/site.js?v={css_v}" defer></script>
</body>
</html>
"""


def lang_switch(lang: str, alt: dict) -> str:
    current = ' aria-current="page"'
    links = "".join(
        f'<a href="{esc(alt[l])}" hreflang="{l}" lang="{l}" title="{LANG_NAME[l]}"'
        f'{current if l == lang else ""}>{l.upper()}</a>' for l in LANGS)
    return f'<div class="lang" role="group" aria-label="{esc(UI[lang]["language"])}">{links}</div>'


def header(site: dict, lang: str, alt: dict) -> str:
    t, pre = UI[lang], PREFIX[lang]
    return f"""<header class="nav">
  <div class="wrap nav-in">
    <a class="brand" href="{pre}/"><span class="mark" aria-hidden="true">AÇ</span><span class="brand-name">{esc(site['name'])}</span></a>
    <nav class="nav-links" aria-label="{esc(t['sections'])}">
      <a href="{pre}/#projects">{esc(t['projects'])}</a><a href="{pre}/#experience">{esc(t['experience'])}</a><a href="{pre}/#contact">{esc(t['contact'])}</a>
    </nav>
    <div class="nav-actions">
      {lang_switch(lang, alt)}
      <a class="icon-btn" href="{esc(site['links']['github'])}" aria-label="{esc(t['github_profile'])}">{icon('github', 18)}</a>
      <a class="icon-btn" href="{esc(site['links']['linkedin'])}" aria-label="{esc(t['linkedin_profile'])}">{icon('linkedin', 18)}</a>
      <button class="icon-btn theme-toggle" type="button" aria-label="{esc(t['theme'])}">{icon('sun', 18, 'icon i-sun')}{icon('moon', 18, 'icon i-moon')}</button>
    </div>
  </div>
</header>"""


def footer(site: dict) -> str:
    return f"""<footer class="foot">
  <div class="wrap foot-in">
    <span>© {esc(site['name'])}</span>
    <span class="foot-links"><a href="{esc(site['links']['github'])}">GitHub</a><a href="{esc(site['links']['linkedin'])}">LinkedIn</a></span>
  </div>
</footer>"""


def section_title(idx: str, title: str, note: str = "") -> str:
    n = f'<span class="sec-note">{esc(note)}</span>' if note else ""
    return (f'<div class="sec-title"><span class="sec-idx">{idx}</span><h2>{esc(title)}</h2>'
            f'<span class="sec-rule"></span>{n}</div>')


def chips(tags, limit=None) -> str:
    tags = tags[:limit] if limit else tags
    return '<ul class="chips">' + "".join(f"<li>{esc(t)}</li>" for t in tags) + "</ul>"


def placeholder(project: dict, big: bool = False) -> str:
    return (f'<div class="ph{" ph-big" if big else ""}"><span class="ph-icon">'
            f'{icon(project["icon"], 34 if big else 28)}</span></div>')


def media_tag(m: dict, thumb: bool, alt: str, eager: bool = False) -> str:
    loading = "eager" if eager else "lazy"
    if m["type"] == "video":
        poster = f' poster="{esc(m["poster"])}"' if m["poster"] else ""
        speed = f' data-speed="{m["speed"]:g}"' if m.get("speed", 1) != 1 else ""
        return (f'<video class="fit-cover" src="{esc(m["src"])}#t=0.1"{poster}{speed} muted playsinline '
                f'preload="metadata" aria-label="{esc(alt)}"></video>'
                f'<span class="play-badge">{icon("play", 18)}</span>')
    src = m["thumb"] if thumb else m["src"]
    return (f'<img class="fit-{m["fit"]}" src="{esc(src)}" alt="{esc(alt)}" width="{m["w"]}" '
            f'height="{m["h"]}" loading="{loading}" decoding="async">')


def media_counts(project: dict, lang: str) -> str:
    n_img = sum(1 for m in project["media"] if m["type"] == "image")
    n_vid = sum(1 for m in project["media"] if m["type"] == "video")
    parts = []
    if n_img:
        parts.append(counted(lang, n_img, "image"))
    if n_vid:
        parts.append(counted(lang, n_vid, "video"))
    if project["files"]:
        parts.append(counted(lang, len(project["files"]), "file"))
    return " · ".join(parts)


def text_lang(p: dict) -> str:
    """Marks English text shown on a page of another language (project without a translation)."""
    return f' lang="{LANGS[0]}"' if p["fallback"] else ""


def card(p: dict, lang: str) -> str:
    stage = media_tag(p["cover"], True, p["title"]) if p["cover"] else placeholder(p)
    counts = media_counts(p, lang)
    badge = f'<span class="stage-badge">{esc(counts)}</span>' if counts else ""
    return f"""<a class="card" href="{PREFIX[lang]}/projects/{p['slug']}/">
  <div class="stage">{stage}{badge}</div>
  <div class="card-body"{text_lang(p)}>
    <div class="kicker"><span>{esc(p['category'])}</span><span>{esc(p['year'])}</span></div>
    <h3>{esc(p['title'])}</h3>
    <p>{esc(p['summary'])}</p>
    {chips(p['tags'], 4)}
  </div>
</a>"""


def timeline(site: dict) -> str:
    items = []
    for e in site["experience"]:
        cur = " is-current" if e.get("current") else ""
        d0, d1 = e["dates"]
        items.append(f"""<li class="tl-item{cur}">
  <div class="tl-date"><span>{esc(d0)}</span><span>{esc(d1)}</span></div>
  <div class="tl-dot" aria-hidden="true"></div>
  <div class="tl-body">
    <div class="tl-head"><h3>{esc(e['org'])}</h3><span class="tl-sector">{esc(e['sector'])}</span></div>
    <div class="tl-role">{esc(e['role'])}</div>
    <p>{esc(e['text'])}</p>
  </div>
</li>""")
    return '<ol class="timeline">' + "".join(items) + "</ol>"


def banner_src(lang: str, mode: str) -> str:
    """Banner artwork for a language (static/banner-<lang>-<mode>.svg), English if there is none."""
    name = f"banner-{lang}-{mode}.svg"
    return f"/static/{name}" if lang != LANGS[0] and (ROOT / "static" / name).exists() \
        else f"/static/banner-{mode}.svg"


def home(site: dict, projects: list[dict], lang: str) -> str:
    t = UI[lang]
    focus = "".join(f'<li><span class="focus-k">{esc(k)}</span><span>{esc(v)}</span></li>'
                    for k, v in site["focus"])
    cards = "\n".join(card(p, lang) for p in projects)
    return f"""<section class="wrap hero">
  <h1 class="sr-only">{esc(site['name'])}, {esc(site['role'])}</h1>
  <div class="banner">
    <img class="only-dark" src="{banner_src(lang, 'dark')}" alt="" width="840" height="240">
    <img class="only-light" src="{banner_src(lang, 'light')}" alt="" width="840" height="240">
  </div>
  <div class="intro">
    <p class="lead">{esc(site['about'])}</p>
    <ul class="focus">{focus}</ul>
  </div>
</section>
<section class="wrap section" id="projects">
  {section_title("01", t["projects"])}
  <div class="grid">
{cards}
  </div>
</section>
<section class="wrap section" id="experience">
  {section_title("02", t["experience"])}
  {timeline(site)}
</section>
<section class="wrap section" id="contact">
  {section_title("03", t["get_in_touch"])}
  <p class="contact-text">{esc(t["contact_text"])}</p>
  <div class="contact-btns">
    <a class="pill" href="{esc(site['links']['linkedin'])}">{icon('linkedin', 18)}<span>{esc(t["linkedin_cta"])}</span>{icon('arrow', 15, 'icon pill-arrow')}</a>
    <a class="pill" href="{esc(site['links']['github'])}">{icon('github', 18)}<span>{esc(t["github_cta"])}</span>{icon('arrow', 15, 'icon pill-arrow')}</a>
  </div>
</section>"""


def project_page(p: dict, prev: dict | None, nxt: dict | None, lang: str) -> str:
    t, pre = UI[lang], PREFIX[lang]
    status = f'<span class="status">{esc(p["status"])}</span>' if p["status"] else ""
    h = p["hero"]
    hero_idx = p["media"].index(h) if h in p["media"] else -1
    attrs = f' data-open="{hero_idx}" role="button" tabindex="0" aria-label="{esc(t["open_viewer"])}"' \
        if hero_idx >= 0 else ""
    if h and h["type"] == "video":
        # autoplays muted and looped (paused by site.js for prefers-reduced-motion)
        poster = f' poster="{esc(h["poster"])}"' if h["poster"] else ""
        speed = h.get("speed", 1)
        badge = f'<span class="speed-badge">{esc(t["speed"].format(num(lang, speed)))}</span>' \
            if speed != 1 else ""
        hero = (f'<figure class="stage stage-hero is-video"{attrs}>'
                f'<video class="fit-cover hero-video" src="{esc(h["src"])}"{poster} data-speed="{speed:g}" '
                f'autoplay muted loop playsinline preload="auto" aria-label="{esc(h["caption"] or p["title"])}">'
                f'</video><span class="play-badge">{icon("play", 18)}</span>{badge}</figure>')
    elif h:
        hero = f'<figure class="stage stage-hero"{attrs}>{media_tag(h, False, p["title"], True)}</figure>'
    else:
        hero = f'<figure class="stage stage-hero">{placeholder(p, True)}</figure>'

    facts = [(t["year"], p["year"]), (t["role"], p["role"])] + list(p["specs"].items())
    specs = "".join(f"<div><dt>{esc(k)}</dt><dd>{esc(v)}</dd></div>" for k, v in facts if v)
    side = [f'<div class="panel"{text_lang(p)}><h2 class="panel-t">{esc(t["specs"])}</h2>'
            f'<dl class="specs">{specs}</dl></div>']
    if p["files"]:
        rows = "".join(
            f'<li><a href="{esc(f["url"])}" download>{icon("file", 18)}<span class="f-name">{esc(f["name"])}</span>'
            f'<span class="f-meta">{esc(f["ext"])} · {esc(f["size"])}</span>{icon("download", 16, "icon f-dl")}</a></li>'
            for f in p["files"])
        side.append(f'<div class="panel"><h2 class="panel-t">{esc(t["downloads"])}</h2><ul class="files">{rows}</ul></div>')
    if p["links"]:
        rows = "".join(f'<li><a href="{esc(l["url"])}">{icon("link", 16)}<span>{esc(l["label"])}</span>'
                       f'{icon("arrow", 14, "icon pill-arrow")}</a></li>' for l in p["links"])
        side.append(f'<div class="panel"><h2 class="panel-t">{esc(t["links"])}</h2><ul class="links">{rows}</ul></div>')

    gallery = ""
    if len(p["media"]) > 1:
        tiles = "".join(
            f'<figure class="tile" data-open="{i}" role="button" tabindex="0" '
            f'aria-label="{esc(t["open"].format(m["caption"] or p["title"]))}">'
            f'<div class="stage">{media_tag(m, True, m["caption"] or p["title"])}</div>'
            + (f'<figcaption>{esc(m["caption"])}</figcaption>' if m["caption"] else "") + "</figure>"
            for i, m in enumerate(p["media"]))
        gallery = f'<section class="section">{section_title("", t["gallery"], media_counts(p, lang))}' \
                  f'<div class="gallery">{tiles}</div></section>'

    pager = f'<nav class="pager" aria-label="{esc(t["more_projects"])}">'
    pager += (f'<a class="pg prev" href="{pre}/projects/{prev["slug"]}/">{icon("prev", 18)}<span>'
              f'<small>{esc(t["previous"])}</small>{esc(prev["title"])}</span></a>' if prev else "<span></span>")
    pager += (f'<a class="pg next" href="{pre}/projects/{nxt["slug"]}/"><span><small>{esc(t["next"])}</small>'
              f'{esc(nxt["title"])}</span>{icon("next", 18)}</a>' if nxt else "<span></span>")
    pager += "</nav>"

    data = json.dumps([{k: m.get(k, "") for k in ("type", "src", "poster", "caption", "w", "h", "speed")}
                       for m in p["media"]], ensure_ascii=False).replace("</", "<\\/")
    return f"""<div class="wrap project">
  <a class="back" href="{pre}/#projects">{icon('back', 16)}<span>{esc(t['all_projects'])}</span></a>
  <header class="p-head"{text_lang(p)}>
    <div class="kicker"><span>{esc(p['category'])}</span><span>{esc(p['year'])}</span>{status}</div>
    <h1>{esc(p['title'])}</h1>
    <p class="lead">{esc(p['summary'])}</p>
    {chips(p['tags'])}
  </header>
  {hero}
  <div class="p-grid">
    <article class="prose"{text_lang(p)}>{p['body']}</article>
    <aside class="side">{''.join(side)}</aside>
  </div>
  {gallery}
  {pager}
</div>
<dialog class="lightbox" aria-label="{esc(t['viewer'])}">
  <div class="lb-top"><span class="lb-count"></span><button class="icon-btn lb-close" type="button" aria-label="{esc(t['close'])}">{icon('close', 20)}</button></div>
  <div class="lb-stage"></div>
  <p class="lb-cap"></p>
  <button class="icon-btn lb-nav lb-prev" type="button" aria-label="{esc(t['previous'])}">{icon('prev', 22)}</button>
  <button class="icon-btn lb-nav lb-next" type="button" aria-label="{esc(t['next'])}">{icon('next', 22)}</button>
</dialog>
<script type="application/json" id="media-data">{data}</script>"""


# --------------------------------------------------------------------------- #
def not_found(site: dict, v: str) -> str:
    """One 404 page serves every URL (GitHub Pages), so it carries both languages."""
    en, tr = UI["en"], UI["tr"]
    body = (f'<div class="wrap section notfound"><p class="kicker"><span>404</span></p>'
            f'<h1>{esc(en["nf_title"])}</h1><p class="lead">{esc(en["nf_text"])}</p>'
            f'<p class="lead" lang="tr">{esc(tr["nf_title"])}. {esc(tr["nf_text"])}</p>'
            f'<div class="contact-btns"><a class="pill" href="/">{esc(en["nf_back"])}</a>'
            f'<a class="pill" href="{PREFIX["tr"]}/" lang="tr">{esc(tr["nf_back"])}</a></div></div>')
    return page(site, "en", en["nf_title"], site["description"], body, "/404.html", "/static/og.png", v)


def main() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(ROOT / "static", OUT / "static")
    v = hashlib.sha1(b"".join((ROOT / "static" / f).read_bytes()
                              for f in ("style.css", "site.js"))).hexdigest()[:8]
    project_dirs = [d for d in sorted((ROOT / "projects").iterdir()) if (d / "index.md").exists()]

    for lang in LANGS:
        site = load_site(lang)
        projects = sorted((load_project(d, lang) for d in project_dirs), key=lambda p: (p["order"], p["sort_title"]))
        pre = PREFIX[lang]
        root = OUT / pre.strip("/")
        root.mkdir(parents=True, exist_ok=True)
        (root / "index.html").write_text(
            page(site, lang, site["name"], site["description"], home(site, projects, lang), f"{pre}/",
                 "/static/og.png", v, {l: f"{PREFIX[l]}/" for l in LANGS}),
            encoding="utf-8")
        for i, p in enumerate(projects):
            dest = root / "projects" / p["slug"]
            dest.mkdir(parents=True)
            if lang == LANGS[0]:            # media and files are shared by every language
                for sub in ("media", "files"):
                    if (p["dir"] / sub).exists():
                        shutil.copytree(p["dir"] / sub, dest / sub)
            og = p["cover"]["src"] if p["cover"] and p["cover"]["type"] == "image" else "/static/og.png"
            if p["hero"] and p["hero"]["type"] == "video" and p["hero"].get("poster") and og == "/static/og.png":
                og = p["hero"]["poster"]
            prev = projects[i - 1] if i > 0 else None
            nxt = projects[i + 1] if i + 1 < len(projects) else None
            alt = {l: f"{PREFIX[l]}/projects/{p['slug']}/" for l in LANGS}
            (dest / "index.html").write_text(
                page(site, lang, p["title"], p["summary"], project_page(p, prev, nxt, lang),
                     f"{pre}/projects/{p['slug']}/", og, v, alt),
                encoding="utf-8")
        print(f"built {len(projects)} projects ({lang}) -> {root.relative_to(ROOT)}/")
    (OUT / "404.html").write_text(not_found(load_site(LANGS[0]), v), encoding="utf-8")
    (OUT / ".nojekyll").write_text("")


if __name__ == "__main__":
    main()
