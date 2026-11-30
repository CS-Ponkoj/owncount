"""Write the shared parts of every page: <head> links, header, footer, the guide list and the guide pager.

Run from the site folder after changing a page or the guide list:  python tools/layout.py
Each page marks the shared parts with comments, e.g. <!-- site:header --> ... <!-- /site:header -->;
everything between a pair is replaced. Pages are plain HTML, so GitHub Pages serves them as they are.
"""
import os, re, html

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# (file, title in the guide list, one-line description for the guides page)
GUIDES = [
    ("guides/getting-started.html", "Getting started", "Install OwnCount, create your shop and choose where your data is kept."),
    ("guides/daily-close.html", "Close the day", "Enter each location's card, cash and other sales, then close the day."),
    ("guides/expenses-suppliers.html", "Expenses and suppliers", "Record rent, parts and wages, and keep track of what you owe suppliers."),
    ("guides/dashboard-reports.html", "Dashboard and reports", "Read your profit by day, month and location, and export to Excel."),
    ("guides/activity.html", "Fix or undo an entry", "Change, delete and bring back entries from the Activity timeline."),
    ("guides/backup-devices.html", "Backup and a second device", "Google Drive backup, your phone and PC together, and a new phone."),
    ("guides/settings.html", "Settings and old records", "Locations, employees, appearance, importing past months, updating the app."),
    ("guides/user-guide.html", "Complete user guide", "Every screen, field, button and message in one page, to read through or search."),
]
PAGES = ["index.html", "guides/index.html", "faq.html", "privacy.html", "404.html"] + [g[0] for g in GUIDES]
NAV = [("guides/index.html", "Guides"), ("faq.html", "FAQ"), ("privacy.html", "Privacy")]
SECTION = {"guides": "guides/index.html"}
CUR = ' aria-current="page"'


def rel(frm, to):
    return os.path.relpath(to, os.path.dirname(frm) or ".").replace("\\", "/")


def head(page):
    r = lambda p: rel(page, p)
    return (f'<link rel="stylesheet" href="{r("style.css")}">\n'
            f'<link rel="icon" type="image/png" sizes="32x32" href="{r("img/favicon-32.png")}">\n'
            f'<link rel="apple-touch-icon" href="{r("img/apple-touch-icon.png")}">\n'
            '<meta name="theme-color" content="#f5f6fa" media="(prefers-color-scheme: light)">\n'
            '<meta name="theme-color" content="#0d0f15" media="(prefers-color-scheme: dark)">\n'
            f'<script src="{r("site.js")}" defer></script>')


def header(page):
    r = lambda p: rel(page, p)
    current = SECTION.get(page.split("/")[0]) if "/" in page else page
    links = "".join(f'<a href="{r(p)}"{CUR if p == current else ""}>{t}</a>' for p, t in NAV)
    return ('<a class="skip" href="#main">Skip to content</a>\n'
            '<header class="site-head"><div class="wrap">\n'
            f'  <a class="brand" href="{r("index.html")}"><img src="{r("img/logo-64.png")}" alt="" width="34" height="34"><span>OwnCount</span></a>\n'
            f'  <nav class="site-nav" aria-label="Main">{links}</nav>\n'
            '</div></header>')


def footer(page):
    r = lambda p: rel(page, p)
    return ('<footer class="site-foot"><div class="wrap">\n'
            '  <p>OwnCount, made by <a href="https://ponkoj.com">Ponkoj Shill</a>. Questions: <a href="mailto:owncount.app@gmail.com">owncount.app@gmail.com</a></p>\n'
            f'  <nav aria-label="Footer"><a href="{r("guides/index.html")}">Guides</a><a href="{r("faq.html")}">FAQ</a>'
            f'<a href="{r("privacy.html")}">Privacy policy</a><a href="https://github.com/CS-Ponkoj/owncount/releases">Releases</a></nav>\n'
            '</div></footer>')


def guides_nav(page):
    r = lambda p: rel(page, p)
    items = "".join(f'<li><a href="{r(f)}"{CUR if f == page else ""}>{html.escape(t)}</a></li>' for f, t, _ in GUIDES)
    return ('<nav class="docs-nav" aria-label="Guides"><details open><summary>All guides</summary><div>\n'
            f'  <p class="label">Guides</p><ol>{items}</ol>\n'
            f'  <ol class="more"><li><a href="{r("faq.html")}"{CUR if page == "faq.html" else ""}>FAQ</a></li>'
            f'<li><a href="{r("privacy.html")}"{CUR if page == "privacy.html" else ""}>Privacy policy</a></li></ol>\n'
            '</div></details></nav>')


def pager(page):
    files = [g[0] for g in GUIDES]
    if page not in files:
        return ""
    i = files.index(page)
    out = []
    if i > 0:
        out.append(f'<a class="prev" href="{rel(page, files[i-1])}"><small>Previous</small>{html.escape(GUIDES[i-1][1])}</a>')
    if i < len(files) - 1:
        out.append(f'<a class="next" href="{rel(page, files[i+1])}"><small>Next</small>{html.escape(GUIDES[i+1][1])}</a>')
    return '<nav class="pager" aria-label="More guides">' + "".join(out) + "</nav>"


def guide_list(page):
    r = lambda p: rel(page, p)
    return '<ul class="guide-list">' + "".join(
        f'<li><a href="{r(f)}"><h3>{html.escape(t)}</h3><p>{html.escape(d)}</p></a></li>' for f, t, d in GUIDES) + "</ul>"


PARTS = {"head": head, "header": header, "footer": footer, "guides-nav": guides_nav, "pager": pager, "guide-list": guide_list}

for page in PAGES:
    path = os.path.join(SITE, page)
    text = open(path, encoding="utf-8").read()
    for name, fn in PARTS.items():
        pat = re.compile(r"(<!-- site:%s -->).*?(<!-- /site:%s -->)" % (name, name), re.S)
        text = pat.sub(lambda m: m.group(1) + "\n" + fn(page) + "\n" + m.group(2), text)
    open(path, "w", encoding="utf-8", newline="\n").write(text)
    print("ok", page)
