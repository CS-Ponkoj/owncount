"""Check the site before pushing: every local link, image and #anchor exists, and no page loads
anything from another server (the privacy policy promises no tracking).

Run from the site folder:  python tools/check.py
"""
import os, re, sys
from html.parser import HTMLParser
from urllib.parse import urlparse

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pages = []
for root, dirs, files in os.walk(SITE):
    dirs[:] = [d for d in dirs if not d.startswith(".") and d != "tools"]
    pages += [os.path.relpath(os.path.join(root, f), SITE).replace("\\", "/") for f in files if f.endswith(".html")]


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.refs, self.loads, self.base = set(), [], [], None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.add(a["id"])
        if tag == "base":
            self.base = a.get("href")
        if tag == "a" and a.get("href"):
            self.refs.append(a["href"])
        if tag == "link" and a.get("rel") == "canonical":   # names the page's address; loads nothing
            return
        for key in ("src",) if tag in ("img", "script") else ("href",) if tag == "link" else ():
            if a.get(key):
                self.loads.append(a[key])
                self.refs.append(a[key])


parsed = {}
for p in pages:
    parser = Page()
    parser.feed(open(os.path.join(SITE, p), encoding="utf-8").read())
    parsed[p] = parser

problems = []
for p, info in parsed.items():
    for u in info.loads:
        if urlparse(u).scheme in ("http", "https") or u.startswith("//"):
            problems.append(f"{p}: loads from another server: {u}")
    for ref in info.refs:
        url = urlparse(ref)
        if url.scheme or ref.startswith("//"):
            continue
        base_dir = os.path.dirname(p)
        if info.base == "/owncount/":
            base_dir = ""
        target = os.path.normpath(os.path.join(base_dir, url.path)).replace("\\", "/") if url.path else p
        if not os.path.exists(os.path.join(SITE, target)):
            problems.append(f"{p}: missing {ref}")
            continue
        if url.fragment and target.endswith(".html") and url.fragment not in parsed[target].ids:
            problems.append(f"{p}: no #{url.fragment} in {target}")

css = open(os.path.join(SITE, "style.css"), encoding="utf-8").read()
for u in re.findall(r"url\(\"?([^\")]+)", css):
    if not os.path.exists(os.path.join(SITE, u)):
        problems.append(f"style.css: missing {u}")

print(f"{len(pages)} pages checked")
for x in problems:
    print("PROBLEM", x)
sys.exit(1 if problems else 0)
