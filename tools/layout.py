"""Write the shared parts of every page: <head> links, header, footer, the quick-start list and the pager.

Run from the site folder after changing a page or the guide list:  python tools/layout.py
Each page marks the shared parts with comments, e.g. <!-- site:header --> ... <!-- /site:header -->;
everything between a pair is replaced. Pages are plain HTML, so GitHub Pages serves them as they are.
"""
import os, re, html

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

USER_GUIDE = "guides/user-guide.html"   # the complete guide, made by tools/build-user-guide.py
# Quick start guides: (file, title, one-line description), in reading order
GUIDES = [
    ("guides/getting-started.html", "Getting started", "Install OwnCount, create your shop and choose where your data is kept."),
    ("guides/daily-close.html", "Close the day", "Enter each location's card, cash and other sales, then close the day."),
    ("guides/expenses-suppliers.html", "Expenses and suppliers", "Record rent, parts and wages, and keep track of what you owe suppliers."),
    ("guides/dashboard-reports.html", "Dashboard and reports", "Read your profit by day, month and location, and export to Excel."),
    ("guides/activity.html", "Fix or undo an entry", "Change, delete and bring back entries from the Activity timeline."),
    ("guides/backup-devices.html", "Backup and a second device", "Google Drive backup, your phone and PC together, and a new phone."),
    ("guides/settings.html", "Settings and old records", "Locations, employees, appearance, importing past months, updating the app."),
]
PAGES = ["index.html", "guides/index.html", USER_GUIDE, "faq.html", "privacy.html", "404.html"] + [g[0] for g in GUIDES]
CUR = ' aria-current="page"'

ICON_MENU = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>'


def rel(frm, to):
    return os.path.relpath(to.split("#")[0], os.path.dirname(frm) or ".").replace("\\", "/") + (("#" + to.split("#")[1]) if "#" in to else "")


def head(page):
    r = lambda p: rel(page, p)
    return (f'<link rel="stylesheet" href="{r("style.css")}">\n'
            f'<link rel="icon" type="image/png" sizes="32x32" href="{r("img/favicon-32.png")}">\n'
            f'<link rel="apple-touch-icon" href="{r("img/apple-touch-icon.png")}">\n'
            '<meta name="theme-color" content="#ffffff" media="(prefers-color-scheme: light)">\n'
            '<meta name="theme-color" content="#0d0f15" media="(prefers-color-scheme: dark)">\n'
            f'<script src="{r("site.js")}" defer></script>')


def section_of(page):
    if page == USER_GUIDE:
        return "guide"
    if page.startswith("guides/"):
        return "quick"
    return {"faq.html": "faq", "index.html": "home"}.get(page, "")


def header(page):
    r = lambda p: rel(page, p)
    sec = section_of(page)
    items = [("index.html#features", "Features", "features"), (USER_GUIDE, "User guide", "guide"),
             ("guides/index.html", "Quick start", "quick"), ("faq.html", "FAQ", "faq")]
    links = "".join(f'<a href="{r(p)}"{CUR if s == sec else ""}>{t}</a>' for p, t, s in items)
    return ('<a class="skip" href="#main">Skip to content</a>\n'
            '<header class="site-head"><div class="wrap head-row">\n'
            f'  <a class="brand" href="{r("index.html")}"><img src="{r("img/logo-64.png")}" alt="" width="32" height="32"><span>OwnCount</span></a>\n'
            f'  <button class="menu-btn" type="button" aria-expanded="false" aria-controls="site-menu" aria-label="Menu">{ICON_MENU}</button>\n'
            f'  <nav class="site-nav" id="site-menu" aria-label="Main">{links}'
            f'<a class="btn btn-primary btn-sm" href="{r("index.html#get")}">Download</a></nav>\n'
            '</div></header>')


def footer(page):
    r = lambda p: rel(page, p)
    return ('<footer class="site-foot"><div class="wrap foot-grid">\n'
            f'  <div class="foot-brand"><a class="brand" href="{r("index.html")}"><img src="{r("img/logo-64.png")}" alt="" width="28" height="28"><span>OwnCount</span></a>'
            '<p>Daily sales, expenses and profit for shops with several locations. Your numbers stay on your device and in your own Google Drive.</p></div>\n'
            f'  <nav aria-label="Product"><h2>Product</h2><a href="{r("index.html#features")}">Features</a><a href="{r("index.html#get")}">Download</a>'
            '<a href="https://github.com/CS-Ponkoj/owncount/releases">All releases</a></nav>\n'
            f'  <nav aria-label="Help"><h2>Help</h2><a href="{r(USER_GUIDE)}">User guide</a><a href="{r("guides/index.html")}">Quick start</a>'
            f'<a href="{r("faq.html")}">FAQ</a><a href="mailto:owncount.app@gmail.com">owncount.app@gmail.com</a></nav>\n'
            f'  <nav aria-label="Legal"><h2>Legal</h2><a href="{r("privacy.html")}">Privacy policy</a></nav>\n'
            '</div><div class="wrap foot-bottom"><p>© 2026 OwnCount. Made by <a href="https://ponkoj.com">Ponkoj Shill</a>.</p></div></footer>')


def guides_nav(page):
    r = lambda p: rel(page, p)
    items = "".join(f'<li><a href="{r(f)}"{CUR if f == page else ""}>{html.escape(t)}</a></li>' for f, t, _ in GUIDES)
    return ('<nav class="docs-nav" aria-label="Guides"><details open><summary>All guides</summary><div>\n'
            f'  <a class="docs-nav-guide" href="{r(USER_GUIDE)}">Complete user guide</a>\n'
            f'  <p class="label">Quick start</p><ol>{items}</ol>\n'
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
    else:
        out.append(f'<a class="next" href="{rel(page, USER_GUIDE)}"><small>Every detail</small>Complete user guide</a>')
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
