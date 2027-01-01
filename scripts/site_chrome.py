#!/usr/bin/env python3
"""site_chrome.py — the one header and footer every page carries.

header(active) and footer() return the markup; apply(html, path) swaps them into a page that
has an old or new header/footer block. scripts/apply_chrome.py runs apply() over the whole site
as the last build step, so generators and the translation template never drift apart."""
import re

NAV = [
    ("atlas", "/atlas/", "Atlas"),
    ("timeline", "/timeline/", "Timeline"),
    ("library", "/library/", "Library"),
    ("paths", "/paths/", "Paths"),
    ("compare", "/compare/", "Compare"),
    ("passages", "/quotes/", "Passages"),
    ("sources", "/sources/", "Sources"),
    ("about", "/about", "About"),
]

BRAND_FONT = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
              '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IM+Fell+English+SC&display=swap&text=THEOSILBRAYtheosilbray%20">')

# the free phone app: Safari on iPhone and iPad shows its own install banner from this tag
APP_IOS = "https://apps.apple.com/us/app/id6851944651"
APP_ANDROID = "https://play.google.com/store/apps/details?id=com.theosislibrary.app"
APP_META = '<meta name="apple-itunes-app" content="app-id=6851944651">'

# first focusable thing on every page: keyboard and screen-reader users jump past the navigation (shown on focus only)
SKIP = '<a class="tl-skip" href="#main">Skip to content</a>'

MARK = ('<svg class="tl-mark" viewBox="0 0 32 32" aria-hidden="true">'
        '<path d="M5 29V14.5a11 11 0 0 1 22 0V29" fill="none" stroke="currentColor" stroke-width="1.7"/>'
        '<path d="M9.5 29V15.5a6.5 6.5 0 0 1 13 0V29" fill="none" stroke="currentColor" stroke-width="1" opacity=".55"/>'
        '<path d="M16 16.6c-2.2 2.4-2.9 4.1-2.9 5.5a2.9 2.9 0 0 0 5.8 0c0-1.4-.7-3.1-2.9-5.5z" fill="currentColor"/>'
        '<path d="M2.5 29h27" stroke="currentColor" stroke-width="1.7"/></svg>')


def active_for(path):
    """Which nav item a site path belongs to."""
    p = "/" + path.lstrip("/")
    for key, prefix in (("atlas", "/atlas"), ("timeline", "/timeline"), ("library", "/library"), ("library", "/collections"),
                        ("paths", "/paths"), ("compare", "/compare"), ("passages", "/quotes"), ("sources", "/sources"),
                        ("about", "/about"), ("library", "/coverage")):
        if p.startswith(prefix):
            return key
    return None


def header(active=None):
    cur = ' aria-current="page"'
    links = "".join(f'<a href="{href}"{cur if key == active else ""}>{label}</a>' for key, href, label in NAV)
    return (f'<header class="tl-header">\n    {SKIP}\n    <div class="tl-header-in">\n'
            f'      <a class="tl-brand" href="/" aria-label="Theosis Library, home">{MARK}<span class="tl-brand-name">Theosis Library</span></a>\n'
            f'      <nav class="tl-nav" aria-label="Main">{links}</nav>\n'
            f'    </div>\n  </header>')


def footer():
    return ('<footer class="tl-footer">\n    <div class="tl-footer-in">\n'
            '      <div class="tl-footer-brand">' + MARK +
            '<p class="tl-footer-name">Theosis Library</p>'
            '<p class="tl-footer-rule">Every passage beside a photograph of the original document, the verbatim original language and a named English translation.</p></div>\n'
            '      <nav class="tl-footer-nav" aria-label="Explore"><p class="tl-footer-h">Explore</p>'
            '<a href="/atlas/">Atlas</a><a href="/timeline/">Timeline</a><a href="/library/">Library</a><a href="/paths/">Reading paths</a>'
            '<a href="/compare/">Compare manuscripts</a><a href="/quotes/">Passages</a></nav>\n'
            '      <nav class="tl-footer-nav" aria-label="About"><p class="tl-footer-h">About</p>'
            '<a href="/coverage/">Coverage: what is in and what is not</a><a href="/sources/">Sources and licences</a><a href="/about">About the library</a>'
            '<a href="mailto:contact@theosislibrary.com">contact@theosislibrary.com</a></nav>\n'
            f'      <nav class="tl-footer-nav" aria-label="Free app"><p class="tl-footer-h">Free app</p>'
            f'<a href="{APP_IOS}">iPhone and iPad</a><a href="{APP_ANDROID}">Android</a></nav>\n'
            '    </div>\n'
            '    <div class="tl-footer-base"><img src="/assets/hyperborean-press-logo-s.webp" alt="Hyperborean Press" width="44" height="44" loading="lazy">'
            '<p>&copy; Hyperborean Press 2026</p><p class="ng-credit">Built by <a href="https://noblegrowth.co" rel="author">Noble Growth</a></p></div>\n'
            '  </footer>')


_HEAD_RE = re.compile(r'<header class="(?:site-header|tl-header)">.*?</header>', re.S)
_FOOT_RE = re.compile(r'<footer class="(?:site-footer|tl-footer)">.*?</footer>', re.S)
_MAIN_RE = re.compile(r"<main(?![^>]*\bid=)")   # the skip link's target
_FONT_RE = re.compile(r'<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2\?family=IM\+Fell\+English\+SC&display=swap&text=[^"]*">')


def apply(html, path):
    out = _HEAD_RE.sub(lambda m: header(active_for(path)), html, count=1)
    out = _FOOT_RE.sub(lambda m: footer(), out, count=1)
    if 'class="tl-skip"' in out:
        out = _MAIN_RE.sub('<main id="main"', out, count=1)
    if 'class="tl-header"' in out and "family=IM+Fell+English+SC" not in out and 'href="/css/fonts.css"' not in out:
        out = out.replace("</head>", BRAND_FONT + "\n</head>", 1)
    if 'class="tl-footer"' in out and 'name="apple-itunes-app"' not in out:
        out = out.replace("</head>", APP_META + "\n</head>", 1)
    return out
