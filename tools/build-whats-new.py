"""Write whats-new.html from the app's change log (docs/records/changelog.md, the "What's new" lines).

Run from the site folder:  python tools/build-whats-new.py [path to the shopledger checkout] --upto 0.2.0
--upto is the newest version to show: the public release on main, the version under QA on a release branch.
The "Unreleased (x.y.z)" section counts as version x.y.z (shown without a date until release day).
Then run tools/layout.py and tools/check.py.
Stops if a line has a bug ID or a dash, so the page stays in plain words.
"""
import os, re, sys, html, datetime

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
args = [a for a in sys.argv[1:] if not a.startswith("--")]
APP = os.path.abspath(args[0] if args else os.path.join(SITE, "..", "shopledger"))
if "--upto" not in sys.argv:
    sys.exit("usage: build-whats-new.py [shopledger path] --upto <version>")
UPTO = sys.argv[sys.argv.index("--upto") + 1]
LOG = os.path.join(APP, "docs", "records", "changelog.md")


def vkey(v):
    return tuple(int(x) for x in v.split("."))


releases = []   # (version, date or None, [lines])
for block in re.split(r"^## ", open(LOG, encoding="utf-8").read(), flags=re.M)[1:]:
    head, _, rest = block.partition("\n")
    m = re.match(r"Unreleased \((\d+\.\d+\.\d+)\)", head) or re.match(r"(\d+\.\d+\.\d+)", head)
    if not m:
        continue
    version = m.group(1)
    d = re.search(r"(\d{4}-\d{2}-\d{2})", head)
    date = datetime.date.fromisoformat(d.group(1)) if d and not head.startswith("Unreleased") else None
    wn = re.search(r"^### What's new\n(.*?)(?=^### |\Z)", rest, re.S | re.M)
    lines = [l[2:].strip() for l in (wn.group(1) if wn else "").splitlines() if l.startswith("- ")]
    for l in lines:
        if re.search(r"\b[A-Z]{2,}-\d+\b", l) or re.search(r"[–—]| - ", l):
            sys.exit(f"{version}: not plain enough for the site (bug ID or dash): {l}")
    if lines and vkey(version) <= vkey(UPTO):
        releases.append((version, date, lines))

releases.sort(key=lambda r: vkey(r[0]), reverse=True)
if not releases or releases[0][0] != UPTO:
    sys.exit(f"no What's new lines for {UPTO} in {LOG}")

sections = ""
for i, (v, date, lines) in enumerate(releases):
    when = f'<p class="rel-date">{date.strftime("%B")} {date.day}, {date.year}</p>' if date else ""
    tag = '<span class="tag">Latest</span>' if i == 0 else ""
    items = "".join(f"<li>{html.escape(l)}</li>" for l in lines)
    sections += f'  <section class="release" id="v{v.replace(".", "-")}">\n    <h2>Version {v} {tag}</h2>{when}\n    <ul>{items}</ul>\n  </section>\n'

page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>What's new in OwnCount</title>
<meta name="description" content="What changed in each OwnCount release, in plain words. Latest: version {UPTO}.">
<!-- site:head -->
<!-- /site:head -->
</head>
<body>
<!-- site:header -->
<!-- /site:header -->

<!-- Made by tools/build-whats-new.py from the app's docs/records/changelog.md. Don't edit by hand. -->
<main id="main" class="wrap page-narrow">
  <header class="page-head">
    <h1>What's new</h1>
    <p>What changed in each version of OwnCount. To update the app on your phone: Settings, Update app.</p>
  </header>
{sections}  <p class="page-foot-note">Every version and its download: <a href="https://github.com/CS-Ponkoj/owncount/releases">all releases</a>.</p>
</main>

<!-- site:footer -->
<!-- /site:footer -->
</body>
</html>
"""
open(os.path.join(SITE, "whats-new.html"), "w", encoding="utf-8", newline="\n").write(page)
print("wrote whats-new.html:", ", ".join(f"{v} ({len(l)} lines)" for v, _, l in releases))
