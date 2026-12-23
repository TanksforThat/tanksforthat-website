# Tanks For That website

Source for the Tanks For That site, an introducer for Tanks-Alot. The preview is published at
https://claude.ai/artifact/43NJ74TSKvEF5yaoMWTCby

    python3 model/build.py          # needs Python 3 and Pillow; writes site/assets/app.js and app.css
    cd site && python3 -m http.server 8000

- `site/` the site as served: page, photos, film frames, sprites. The two built files in `assets/` are not committed.
- `original/` the compiled bundle the site was first imported from. Every build starts from it.
- `model/` what the build adds: `stage.js` (tank lane and hangar), `ui.js` (home page, menus, footer), `hero.js`, `film.js`,
  `estimate.js` (picker), `enquire.js` (forms), `legal.js`, their CSS, `forms/` (every question, price and translation),
  the text replacements (`ui_text.py`, `prices.py`, `access_text.py`, `review_fixes.py`) and the Blender scripts for the 3D models.
- `tests/` Playwright checks. See `CLAUDE.md`.
