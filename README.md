# OwnCount website

The public site for OwnCount: https://cs-ponkoj.github.io/owncount/ (GitHub Pages, branch `main`, folder `/`).

Plain HTML and CSS with no build step, so GitHub serves the files as they are. The Google sign-in consent screen links to `index.html` (home page) and `privacy.html`, so keep both at these addresses.

This repo's **Releases** are what the app's *Update app* button reads. Website changes never touch releases or tags.

**The live site (main) always matches the public release.** Changes for the next version wait on a branch named after the version and the build under QA, e.g. `release-0.3.0-build180` (renamed or re-made when QA moves to a newer build). On release day that branch is merged into main. Owner's rule, Nov 30, 2026.

## Pages

| File | What it is |
|---|---|
| `index.html` | Home: hero with the app on PC and phone, key facts, features (each links to its user guide section), where data is kept, help, download |
| `guides/index.html`, `guides/*.html` | Quick start: seven short guides (the list and order are in `tools/layout.py`) |
| `guides/user-guide.html` | **User guide** (main menu), laid out like the Feature Guide PDF: cover, contents sidebar, numbered sections, Print or save as PDF. **Made by `tools/build-user-guide.py`** from the app's Feature Guide source. Don't edit by hand |
| `whats-new.html` | What's new per release, **made by `tools/build-whats-new.py`** from the app's `docs/records/changelog.md` (`--upto <version>`: the public release on main, the version under QA on its release branch). Don't edit by hand |
| `faq.html` | Questions and answers |
| `privacy.html` | Privacy policy (linked from Google's consent screen) |
| `404.html` | Page not found |

## Editing

1. Edit the page's own content. Shared parts sit between comments like `<!-- site:header -->` and `<!-- /site:header -->`. Don't edit inside those.
2. `python tools/layout.py` writes the shared parts (head links, header, footer, guide list, previous/next links) into every page. Run it after adding or renaming a guide in `tools/layout.py`.
   It also writes link-preview tags and a canonical link on every page (from each page's own title and description), `sitemap.xml` and `robots.txt`. Search engines read robots.txt only at the domain root, so submit the sitemap in Google Search Console.
3. `python tools/check.py` checks every link, image and `#anchor`, and that nothing loads from another server. The privacy policy promises no tracking, so fonts are served from this site.
4. `python tools/make-assets.py ../shopledger` copies the fonts, logo and screenshots from the app repo. Screenshots come from `docs/design/screens` (the sample shop "Demo Phones" with made-up numbers). Never put a real shop's names or numbers on the site.

Preview locally from a folder that holds this repo as `owncount/` (so paths match GitHub Pages), e.g. `python -m http.server`, then open `http://127.0.0.1:8000/owncount/`.

5. `python tools/build-user-guide.py ../shopledger` rebuilds the complete user guide from `docs/design/tools/build_feature_guide.py` (sections 1 to 10: the user guide and every message). It leaves out the business rules, the feature checklist, the `F1.x` feature tags, and the old prototype screenshots (only `app-*` and `pc-app-*` pictures are used). Run it whenever the Feature Guide PDF is rebuilt, then `tools/layout.py` and `tools/check.py`.

The short guides follow the app's Feature Guide (`docs/design/tools/build_feature_guide.py` in the app repo). When a screen or button name changes in the app, update both.
