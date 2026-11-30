"""Write guides/user-guide.html from the app's Feature Guide source, so the web page and the PDF say the same thing
and look alike (cover, numbered sections, indigo sub-headings, screenshots three to a row, the same tables and notes).

Run from the site folder:  python tools/build-user-guide.py [path to the shopledger checkout] [--upcoming]   (default ../shopledger)
Add --upcoming while the guide describes a version that is not released yet; drop it on release day.
Then run tools/layout.py and tools/check.py.

What it takes from docs/design/tools/build_feature_guide.py:
  sections 1 to 9 (the user guide) and section 10 (every message, as a reference).
What it leaves out:
  section 11 (business rules, written for developers), the feature checklist and the test plan;
  "Features: F1.x" tags; screenshots from the old prototype (anything not named app-* or pc-app-*),
  because they show older wording and the prototype's location names; notes that only explain those pictures.
The screenshots it uses are copied into img/.
"""
import os, re, sys, shutil, html

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# --upcoming: the guide describes a version that isn't released yet; the cover says so
UPCOMING = "--upcoming" in sys.argv
args = [a for a in sys.argv[1:] if not a.startswith("--")]
APP = os.path.abspath(args[0] if args else os.path.join(SITE, "..", "shopledger"))
SRC = os.path.join(APP, "docs", "design", "tools", "build_feature_guide.py")
SHOTS = os.path.join(APP, "docs", "design", "screens")
OUT = os.path.join(SITE, "guides", "user-guide.html")

source = open(SRC, encoding="utf-8").read()
body_src = source[source.index("# ======================= 1. BASICS"):source.index("# ======================= 10. BUSINESS RULES")]
m = re.search(r'App ([0-9.]+) \(beta\) \\u00b7 ([A-Z][a-z]{2} \d{1,2}, \d{4})', source)
VERSION, DATE = (m.group(1), m.group(2)) if m else ("", "")

out, toc, used_imgs, NUM = [], [], set(), {}
state = {"open": False}


def slug(t):
    return re.sub(r"[^a-z0-9]+", "-", re.sub(r"<[^>]+>", "", t).lower()).strip("-")


def md(t):
    """reportlab paragraph markup to HTML: keep <b>, <i>, <br/>; drop <font> wrappers."""
    t = re.sub(r"<font[^>]*>", "", str(t)).replace("</font>", "")
    return t.replace("<br/>", "<br>")


def heading(t):
    title = html.unescape(re.sub(r"<[^>]+>", "", t))
    i = slug(re.sub(r"^[\d.]+\s+", "", title))
    n = re.match(r"^(\d+(?:\.\d+)?)\.?\s", title)
    if n:
        NUM[n.group(1)] = i
    return title, i


def h1(t, need=0):
    title, i = heading(t)
    if "all messages" in title.lower():
        title = title.split(" ")[0] + " Every message and warning"
        i = "every-message-and-warning"
    if state["open"]:
        out.append("</section>")
    state["open"] = True
    toc.append((1, i, title))
    out.append(f'<section aria-labelledby="{i}"><h2 class="sec" id="{i}">{html.escape(title)}</h2>')


def h2(t, need=0):
    title, i = heading(t)
    toc.append((2, i, title))
    out.append(f'<h3 class="sub" id="{i}">{html.escape(title)}</h3>')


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


def fig(f, cap, desc, cls=""):
    used_imgs.add(f)
    w, h = (1280, 860) if f.startswith("pc-") else (412, 915)
    return (f'<figure{cls}><img src="../img/{f}.png" alt="{html.escape(cap)}: {html.escape(desc)}" width="{w}" height="{h}" loading="lazy">'
            f'<figcaption><b>{html.escape(cap)}</b>{html.escape(desc)}</figcaption></figure>')


def shots(items, per_row=3):
    items = [x for x in items if keep(x[0])]
    if items:
        out.append('<div class="shots3">' + "".join(fig(*x) for x in items) + "</div>")


def wide(f, cap, desc):
    if keep(f):
        out.append(fig(f, cap, desc, ' class="full"'))


def table(header, rows, widths=None, zebra=True, first_bold=False):
    cols = ""
    if widths:
        cols = "<colgroup>" + "".join(f'<col style="width:{round(w * 100)}%">' for w in widths) + "</colgroup>"
    th = "".join(f"<th>{html.escape(h)}</th>" for h in header)
    trs = ""
    for r in rows:
        cells = [md(c) for c in r]
        if first_bold:
            cells[0] = f"<b>{cells[0]}</b>"
        trs += "<tr>" + "".join(f"<td>{c}</td>" for c in cells) + "</tr>"
    out.append(f'<div class="table-scroll"><table>{cols}<thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>')


def msgs(rows):
    table(["Exact text on screen", "When it shows", "Type"], [[Q(m), E(w), E(k)] for m, w, k in rows], [0.46, 0.39, 0.15])


def note(t, bg=None):
    if "screenshot" in t.lower() and "prototype" in t.lower():
        return
    out.append(f'<div class="note{" warn" if bg == "warn" else ""}"><p>{md(t)}</p></div>')


class _Story(list):
    def append(self, x):
        pass


ns = dict(h1=h1, h2=h2, h3=h3, tag=tag, para=para, bullets=bullets, P=P, E=E, Q=Q, shots=shots, wide=wide,
          table=table, msgs=msgs, note=note, story=_Story(), CondPageBreak=lambda *a, **k: None,
          inch=72, WARN_SOFT="warn", ACC_SOFT="acc", BG2="acc", chr=chr)
exec(compile(body_src, SRC, "exec"), ns)
if state["open"]:
    out.append("</section>")

body = "\n".join(out).replace(" (prototype screenshot)", "").replace(" (prototype)", "")
for old, new in [("Plaza Kiosk", "Repair Desk"),
                 ("Every message the prototype can show, for review and testing.", "Every message OwnCount can show, word for word.")]:
    body = body.replace(old, new)


def link_ref(m):
    n = m.group(2)
    return f'{m.group(1)}<a href="#{NUM[n]}">{n}</a>{m.group(3)}' if n in NUM else m.group(0)


# "(3.7)", "See 2.2", "section 9.5", "<b>9.6 Every file" -> links to that section
body = re.sub(r"(\(|[Ss]ee |[Ss]ection |<b>)(\d+\.\d+)(\)|\b)", link_ref, body)

ids = [i for _, i, _ in toc]
dups = sorted({i for i in ids if ids.count(i) > 1})
if dups:
    sys.exit("duplicate section ids: " + ", ".join(dups))

# Contents for the sidebar
toc_html, sub_open = "<ol>", False
for lvl, i, t in toc:
    a = f'<a href="#{i}">{html.escape(t)}</a>'
    if lvl == 1:
        toc_html += ("</ol>" if sub_open else "") + ("</li>" if toc_html != "<ol>" else "") + f"<li>{a}"
        sub_open = False
    else:
        toc_html += ("" if sub_open else "<ol>") + f"<li>{a}</li>"
        sub_open = True
toc_html += ("</ol>" if sub_open else "") + "</li></ol>"

for f in sorted(used_imgs):
    shutil.copyfile(os.path.join(SHOTS, f + ".png"), os.path.join(SITE, "img", f + ".png"))

UPCOMING_NOTE = ("" if not UPCOMING else
    f'\n      <div class="note warn"><p><b>This guide describes OwnCount {VERSION}, which is coming soon.</b> Until it is released, '
    f'the download is the current version, and the parts marked <b>New in {VERSION}</b> are not in it yet.</p></div>')
page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>OwnCount user guide</title>
<meta name="description" content="The OwnCount user guide: every screen, field, button and message, with pictures. Dashboard, daily close, expenses, activity, reports, suppliers, settings and where your data is kept.">
<!-- site:head -->
<!-- /site:head -->
</head>
<body>
<!-- site:header -->
<!-- /site:header -->

<!-- Made by tools/build-user-guide.py from the app's docs/design/tools/build_feature_guide.py. Don't edit by hand: change the Feature Guide and run the script again. -->
<main id="main" class="manual">
<div class="wrap manual-grid">
  <aside class="manual-toc" aria-label="Contents">
    <div class="manual-tools"><button type="button" data-print>Print or save as PDF</button></div>
    <details open><summary>Contents</summary><nav>{toc_html}</nav></details>
  </aside>
  <article class="sheet">
    <header class="cover">
      <h1>OwnCount</h1>
      <p class="sub">User guide</p>
      <div class="howto">
        <p><b>How to use this guide</b></p>
        <p><b>User guide</b> (sections 1 to 9): every screen with pictures and step-by-step instructions: what each field, button and option does.</p>
        <p><b>Reference</b> (section 10): every message and warning, word for word.</p>
        <p>New to OwnCount? The <a href="index.html">quick start guides</a> are shorter.</p>
      </div>{UPCOMING_NOTE}
      <div class="table-scroll"><table class="info"><thead><tr><th>Item</th><th>Detail</th></tr></thead><tbody>
        <tr><td>Product</td><td>OwnCount: daily sales, expenses and reports for shops with several locations</td></tr>
        <tr><td>Version covered</td><td>OwnCount {VERSION} (beta) on Android{" (coming soon)" if UPCOMING else ""}. A Windows app is coming later</td></tr>
        <tr><td>Date</td><td>{DATE}</td></tr>
        <tr><td>Pictures</td><td><b>Sample data only, made-up numbers.</b> Taken from the app's sample shop, Demo Phones, with the locations Mall North, Mall South, Repair Desk and Supercenter Kiosk.</td></tr>
      </tbody></table></div>
    </header>
{body}
    <footer class="page-foot"><span>OwnCount user guide. App {VERSION} (beta), {DATE}.</span><a href="#main">Back to the top</a></footer>
  </article>
</div>
</main>

<!-- site:footer -->
<!-- /site:footer -->
</body>
</html>
"""
open(OUT, "w", encoding="utf-8", newline="\n").write(page)
print(f"wrote {os.path.relpath(OUT, SITE)}: {len(toc)} sections, {len(used_imgs)} screenshots, app {VERSION or '?'}, {DATE or '?'}")
