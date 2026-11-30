"""Write guides/user-guide.html from the app's Feature Guide source, so the web page and the PDF say the same thing.

Run from the site folder:  python tools/build-user-guide.py [path to the shopledger checkout]   (default ../shopledger)
Then run tools/layout.py and tools/check.py.

What it takes from docs/design/tools/build_feature_guide.py:
  sections 1 to 9 (the user guide) and section 10 (every message, as a reference).
What it leaves out:
  section 11 (business rules, written for developers), the feature checklist and the test plan;
  "Features: F1.x" tags; screenshots from the old prototype (anything not named app-* or pc-app-*),
  because they show older wording and the prototype's location names. Notes that only explain
  prototype screenshots are left out too.
The screenshots it uses are copied into img/.
"""
import os, re, sys, shutil, html

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(SITE, "..", "shopledger"))
SRC = os.path.join(APP, "docs", "design", "tools", "build_feature_guide.py")
SHOTS = os.path.join(APP, "docs", "design", "screens")
OUT = os.path.join(SITE, "guides", "user-guide.html")

source = open(SRC, encoding="utf-8").read()
start = source.index("# ======================= 1. BASICS")
end = source.index("# ======================= 10. BUSINESS RULES")
body_src = source[start:end]
version = re.search(r"App ([0-9.]+) \(beta\)", source)
version = version.group(1) if version else ""

out = []          # HTML pieces in order
toc = []          # (level, id, text)
used_imgs = set()


def slug(t):
    return re.sub(r"[^a-z0-9]+", "-", re.sub(r"<[^>]+>", "", t).lower()).strip("-")


def md(t):
    """reportlab paragraph markup to HTML: keep <b>, <i>, <br/>; drop <font> wrappers; fix arrows."""
    t = str(t)
    t = re.sub(r"<font[^>]*>", "", t).replace("</font>", "")
    t = t.replace("<br/>", "<br>")
    return t


def clean_heading(t):
    return html.unescape(re.sub(r"<[^>]+>", "", t))


NUM = {}   # "3.7" -> id, for links from "see 3.7" in the text


def remember(title, i):
    m = re.match(r"^(\d+(?:\.\d+)?)\.?\s", title)
    if m:
        NUM[m.group(1)] = i


def h1(t, need=0):
    num = re.match(r"^(\d+)\.", t)
    title = clean_heading(t)
    if "all messages" in title.lower():
        title = title.split(" ")[0] + " Every message and warning"
    i = slug(re.sub(r"^[\d.]+\s+", "", title))
    remember(title, i)
    toc.append((1, i, title))
    out.append(f'<h2 id="{i}">{html.escape(title)}</h2>')


def h2(t, need=0):
    title = clean_heading(t)
    i = slug(re.sub(r"^[\d.]+\s+", "", title))
    remember(title, i)
    toc.append((2, i, title))
    out.append(f'<h3 id="{i}">{html.escape(title)}</h3>')


def h3(t):
    out.append(f"<h4>{md(t)}</h4>")


def tag(*ids):
    pass


def para(t):
    out.append(f"<p>{md(t)}</p>")


def bullets(items):
    out.append("<ul>" + "".join(f"<li>{md(i)}</li>" for i in items) + "</ul>")


def P(t, s="b"):
    return t


def E(t):
    return html.escape(t, quote=False)


def Q(t):
    return "“" + E(t) + "”"


def keep(f):
    return f.startswith("app-") or f.startswith("pc-app-")


def figure(f, cap, desc, cls="phone"):
    used_imgs.add(f)
    alt = html.escape(f"{cap}: {desc}")
    if f.startswith("pc-"):
        img = (f'<div class="pc"><div class="pc-bar" aria-hidden="true"><i></i><i></i><i></i></div>'
               f'<img src="../img/{f}.png" alt="{alt}" width="1280" height="860" loading="lazy"></div>')
    else:
        img = f'<div class="phone"><img src="../img/{f}.png" alt="{alt}" width="412" height="915" loading="lazy"></div>'
    return f'<figure>{img}<figcaption><b>{html.escape(cap)}</b>{html.escape(desc)}</figcaption></figure>'


def shots(items, per_row=3):
    items = [x for x in items if keep(x[0])]
    if items:
        out.append('<div class="shot-row">' + "".join(figure(*x) for x in items) + "</div>")


def wide(f, cap, desc):
    if keep(f):
        out.append('<figure class="wide">' + figure(f, cap, desc)[len("<figure>"):])


def table(header, rows, widths=None, zebra=True, first_bold=False):
    th = "".join(f"<th>{html.escape(h)}</th>" for h in header)
    trs = ""
    for r in rows:
        cells = [md(c) for c in r]
        if first_bold:
            cells[0] = f"<b>{cells[0]}</b>"
        trs += "<tr>" + "".join(f"<td>{c}</td>" for c in cells) + "</tr>"
    out.append(f'<div class="table-scroll"><table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>')


def msgs(rows):
    table(["What it says", "When", "Type"], [[Q(m), E(w), E(k)] for m, w, k in rows])


def note(t, bg=None):
    if "screenshot" in t.lower() and "prototype" in t.lower():
        return
    cls = "note warn" if bg == "warn" else "note"
    out.append(f'<div class="{cls}"><p>{md(t)}</p></div>')


class _Story(list):
    def append(self, x):
        pass


ns = dict(h1=h1, h2=h2, h3=h3, tag=tag, para=para, bullets=bullets, P=P, E=E, Q=Q, shots=shots, wide=wide,
          table=table, msgs=msgs, note=note, story=_Story(), CondPageBreak=lambda *a, **k: None,
          inch=72, WARN_SOFT="warn", ACC_SOFT="acc", chr=chr)
exec(compile(body_src, SRC, "exec"), ns)

# Prototype-era sentences that only make sense next to the left-out screenshots.
page_body = "\n".join(out)
page_body = page_body.replace(" (prototype screenshot)", "").replace(" (prototype)", "")
for old, new in [("Plaza Kiosk", "Repair Desk"),
                 ("Every message the prototype can show, for review and testing.", "Every message OwnCount can show, word for word.")]:
    page_body = page_body.replace(old, new)


def link_ref(m):
    n = m.group(2)
    return f'{m.group(1)}<a href="#{NUM[n]}">{n}</a>{m.group(3)}' if n in NUM else m.group(0)


# "(3.7)", "See 2.2", "section 9.5", "(9.6 Every file at a glance)" -> links to that section
page_body = re.sub(r"(\(|[Ss]ee |[Ss]ection |<b>)(\d+\.\d+)(\)|\b)", link_ref, page_body)

# Contents
toc_html, open_sub = "<ol>", False
for lvl, i, t in toc:
    if lvl == 1:
        if open_sub:
            toc_html += "</ol>"
            open_sub = False
        toc_html += ("</li>" if toc_html != "<ol>" else "") + f'<li><a href="#{i}">{html.escape(t)}</a>'
    else:
        if not open_sub:
            toc_html += "<ol>"
            open_sub = True
        toc_html += f'<li><a href="#{i}">{html.escape(t)}</a></li>'
toc_html += ("</ol>" if open_sub else "") + "</li></ol>"

ids = [i for _, i, _ in toc]
dups = {i for i in ids if ids.count(i) > 1}
if dups:
    sys.exit("duplicate section ids: " + ", ".join(sorted(dups)))

for f in sorted(used_imgs):
    shutil.copyfile(os.path.join(SHOTS, f + ".png"), os.path.join(SITE, "img", f + ".png"))

page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>OwnCount complete user guide</title>
<meta name="description" content="Every OwnCount screen, field, button and message in one page: dashboard, daily close, expenses, activity, reports, suppliers, settings and where your data is kept.">
<!-- site:head -->
<!-- /site:head -->
</head>
<body>
<!-- site:header -->
<!-- /site:header -->

<!-- Made by tools/build-user-guide.py from the app's docs/design/tools/build_feature_guide.py. Don't edit by hand: change the Feature Guide and run the script again. -->
<main id="main" class="wrap docs">
<!-- site:guides-nav -->
<!-- /site:guides-nav -->
<article class="doc full-guide">
  <header>
    <h1>Complete user guide</h1>
    <p>Every screen, field, button and message in OwnCount{(" " + version) if version else ""}, in one page. For a quicker start, read the short guides, beginning with <a href="getting-started.html">Getting started</a>.</p>
  </header>
  <nav class="contents" aria-label="Contents"><p class="label">Contents</p>{toc_html}</nav>
  <p class="muted-note">Pictures show the app with a sample shop and made-up numbers.</p>
{page_body}
  <!-- site:pager -->
  <!-- /site:pager -->
</article>
</main>

<!-- site:footer -->
<!-- /site:footer -->
</body>
</html>
"""
open(OUT, "w", encoding="utf-8", newline="\n").write(page)
print(f"wrote {os.path.relpath(OUT, SITE)}: {len(toc)} sections, {len(used_imgs)} screenshots, version {version or '?'}")
