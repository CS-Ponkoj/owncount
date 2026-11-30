"""Copy the app's fonts, logo and screenshots into the site.

Run from the site folder:  python tools/make-assets.py [path to the shopledger checkout]
Default app path: ../shopledger. Fonts are cut down to Latin letters and saved as WOFF,
so the site loads nothing from other servers (no Google Fonts).
Screenshots come from docs/design/screens (the app's sample shop "Demo Phones", made-up numbers).
"""
import os, sys, shutil, glob
from fontTools import subset
from PIL import Image

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(SITE, "..", "shopledger"))

FONTS = {
    "inter-400": "inter/400Regular/Inter_400Regular.ttf",
    "inter-500": "inter/500Medium/Inter_500Medium.ttf",
    "inter-600": "inter/600SemiBold/Inter_600SemiBold.ttf",
    "space-grotesk-500": "space-grotesk/500Medium/SpaceGrotesk_500Medium.ttf",
    "space-grotesk-600": "space-grotesk/600SemiBold/SpaceGrotesk_600SemiBold.ttf",
}
UNICODES = "U+0020-007E,U+00A0-00FF,U+2013-2014,U+2018-201D,U+2022,U+2026,U+2190-2193,U+2212,U+00D7,U+25B2,U+25BC,U+2713"

SHOTS = ["app-home", "app-home-day", "app-home-location", "app-home-dates", "app-close", "app-expense-wages",
         "app-activity", "app-activity-actions", "app-activity-deleted", "app-reports", "app-reports-locations",
         "app-settings", "app-employees", "app-shop-settings", "app-import", "pc-app-home", "pc-app-reports"]


def find(pattern):
    hits = glob.glob(os.path.join(APP, "node_modules", ".pnpm", "**", pattern), recursive=True)
    if not hits:
        sys.exit("not found: " + pattern)
    return hits[0]


os.makedirs(os.path.join(SITE, "fonts"), exist_ok=True)
for name, rel in FONTS.items():
    src = find(os.path.join("@expo-google-fonts", rel).replace("\\", "/"))
    out = os.path.join(SITE, "fonts", name + ".woff")
    subset.main([src, "--unicodes=" + UNICODES, "--flavor=woff", "--layout-features=kern,liga,calt,tnum,ss01",
                 "--output-file=" + out])
    print("font", name, os.path.getsize(out) // 1024, "KB")

img = os.path.join(SITE, "img")
os.makedirs(img, exist_ok=True)
for s in SHOTS:
    shutil.copyfile(os.path.join(APP, "docs", "design", "screens", s + ".png"), os.path.join(img, s + ".png"))
print("screenshots", len(SHOTS))

icon = Image.open(os.path.join(APP, "apps", "app", "assets", "images", "icon.png")).convert("RGBA")
for size, name in [(64, "logo-64.png"), (180, "apple-touch-icon.png"), (512, "logo-512.png"), (32, "favicon-32.png")]:
    icon.resize((size, size), Image.LANCZOS).save(os.path.join(img, name), optimize=True)
print("logo from", icon.size)
