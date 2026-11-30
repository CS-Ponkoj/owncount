# OwnCount website

The public site for OwnCount: https://cs-ponkoj.github.io/owncount/ (GitHub Pages, branch `main`, folder `/`).

Plain HTML and CSS with no build step, so GitHub serves the files as they are. The Google sign-in consent screen links to `index.html` (home page) and `privacy.html`, so keep both at these addresses.

This repo's **Releases** are what the app's *Update app* button reads. Website changes never touch releases or tags.

## Release rule (owner's standing instruction, Nov 30, 2026)

1. **The live site (main) always describes exactly the current public release**, never a private build: version numbers, download link, user guide, Getting started, FAQ, home page, What's new.
2. **The next version waits on a branch** named after the version and the build under QA: `release-<version>-build<N>` (e.g. `release-0.3.0-build180`). When QA moves to a newer build, make the branch for that build from its commit. Keep it **ready to merge straight into main**: every page updated, no "coming soon" wording, and built on top of the current main (when main changes, merge main into the branch; never force-push).
3. **On release day** `node tools/release.mjs public <build> --yes` (in the app repo) checks that the branch exists and merges it into main through the GitHub API. If that merge fails, or the build session says a release happened, publish it by hand right away (merge the branch into main, push) and confirm.
4. **After every release, check the live site against the released version** (version numbers, download link and size, What's new, screenshots, user guide version) and fix any gap the same day.

Regenerating for a version: `python tools/build-user-guide.py <app checkout at that build>` (no `--upcoming` on a release branch), `python tools/build-whats-new.py <app checkout> --upto <version>`, `python tools/make-assets.py <app checkout>`, then `tools/layout.py` and `tools/check.py`.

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
| `googled6f677256728a038.html` | Google Search Console ownership file (property owned by owncount.app@gmail.com). **Never remove or change it**, on main or a release branch, or the site loses its verification |

## Editing

1. Edit the page's own content. Shared parts sit between comments like `<!-- site:header -->` and `<!-- /site:header -->`. Don't edit inside those.
2. `python tools/layout.py` writes the shared parts (head links, header, footer, guide list, previous/next links) into every page. Run it after adding or renaming a guide in `tools/layout.py`.
   It also writes link-preview tags and a canonical link on every page (from each page's own title and description), `sitemap.xml` and `robots.txt`. Search engines read robots.txt only at the domain root, so submit the sitemap in Google Search Console.
3. `python tools/check.py` checks every link, image and `#anchor`, and that nothing loads from another server. The privacy policy promises no tracking, so fonts are served from this site.
4. `python tools/make-assets.py ../shopledger` copies the fonts, logo and screenshots from the app repo. Screenshots come from `docs/design/screens` (the sample shop "Demo Phones" with made-up numbers). Never put a real shop's names or numbers on the site.

Preview locally from a folder that holds this repo as `owncount/` (so paths match GitHub Pages), e.g. `python -m http.server`, then open `http://127.0.0.1:8000/owncount/`.

5. `python tools/build-user-guide.py ../shopledger` rebuilds the complete user guide from `docs/design/tools/build_feature_guide.py` (sections 1 to 10: the user guide and every message). It leaves out the business rules, the feature checklist, the `F1.x` feature tags, and the old prototype screenshots (only `app-*` and `pc-app-*` pictures are used). Run it whenever the Feature Guide PDF is rebuilt, then `tools/layout.py` and `tools/check.py`.

The short guides follow the app's Feature Guide (`docs/design/tools/build_feature_guide.py` in the app repo). When a screen or button name changes in the app, update both.
