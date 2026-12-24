# Working on this project

**Clone to `/home/user/tanksforthat-website`.** The scripts use that absolute path. `work/` is git-ignored scratch space for renders,
screenshots and original uploads; the owner's original photos and videos are not in the repository.

## Build
`python3 model/build.py && node --check site/assets/app.js`. It splices `model/` into `original/`, a compiled React bundle: there is no
npm build. `dashes.py` fails the build on an em or en dash in visible text. In spliced code: `b` React, `u` jsx, `Tt()` gives `e(en,zh)`,
`aa()` is true in Chinese, `Fe` image map, `$r(img)` image address, `TfIco` icons, `e0(url)` navigate.
Every visible string needs English and Chinese: `e("English","中文")`. Form questions live in `model/forms/forms.json` + `forms.zh.json`:
`showIf` shows a question, `hide` drops an answer, `cap` limits a number, each from earlier answers. Ask only what Tanks-Alot needs to reply with a price and a date.

`build.py` moves every `:hover` rule inside `@media (hover:hover)`, because phones keep a hover after a tap. Write `:active` for touch.

## Publish the preview
Artifact slug `18a006e7-9769-4335-9c65-7c4388b795d8`, title "Tanks For That website preview", public, one artifact only: always republish it,
never make a second. Use `publish_files` with the live version as `base_version`, `shared_live: "public"`, and only the changed files
(`site/x` is served as `x`). Then `list_files`, save the answer and run `python3 tests/diff_live.py <file>` to compare hashes.
Limit 512 files (507 now, so only 5 more: reuse names or drop unused files first). For its own domain: `python3 model/host.py https://tanksforthat.co.uk/ out.zip` packs it for Netlify;
`host_enquiries.mjs` emails enquiries straight to Tanks-Alot and stores nothing (keys are Netlify settings, never in this repository).

## Tests
Run from `work/` (make `work/fs work/rev work/film` first): `node ../tests/NAME.js`. Good to run 3 or 4 at once; the ports of `serve2.js`
suites can clash, so rerun a surprise failure alone.
- Forms: `S=weddings,proms PORT=9101 node ../tests/forms.js` (all 20 slugs, English and Chinese), `logic` (no question contradicts an earlier answer), `send`, `est`, `chips`, `glide`, `PART=form|access|route|stage rev`
- Lane and hangar: `r6`, `find` (`SIZES=phone,desk`), `chief2`, `dbl`, `film`, `tac_roof`, `bride`, `flash`, `fire`, `drag`, `pace`, `soft`, `fit`, `pair` (photo and words slide together)
- Pages: `ux`, `menu`, `hero`, `legal`, `orbit`, `getin`, `pages`, `r3`, `wide`; `host` needs the Netlify zip unpacked in `work/host`
- `safari` (iPhone: shrunk address bar, fleet swipe, no stuck highlights). `python3 ../tests/webkit.py` takes screenshots in WebKit, Safari's engine
  (`apt-get install webkit2gtk-driver xvfb`; `100svh`/`100lvh` and touch still need a real iPhone)
- `drift` (everything fades in as it is reached, nothing stays hidden; `DRIFT` in `tfBoot` lists what does)
- `skip` (Skip to prices link, reviews, questions on the vehicle pages; screenshots go in `work/rec`)
- `cubes` (three cube walls, orange Abbot, For Sale tag, picker tiles). The last stop has an extra half stop (`TK_TAIL`), so tests divide the lane by 11.5
- Heavy background renders make `find`, `tac_roof` and `soft` fail: rerun them alone.
- `rev PART=stage` "land: no cut-off service text" fails by design.

## 3D models
Blender as a Python module (`pip install bpy`). `abbot.py`, `chieftain.py`, `limo.py`, `tactica.py`, `kettenkrad.py`, `zombies.py` are the models.
`kett_field.py` renders the Kettenkrad turning in the owner's field (72 frames), `hero_media.py DIR kett` packs them.
`sprites*.py` render the top-down lane sprites into `work/spr`, `assets*.py` turn them into `site/tank/`. `finale.py` renders the hangar film
(100 frames, `finale_pack.py` packs it; `FIN` in `stage.js` must match).

`sharpen.py` makes the two scroll films: the Chieftain from the owner's 1080p clip, the rest restored from compressed copies (`pack_orbit`, `pack_yard`).

## Services
`TF_GROUPS` in `estimate.js` is the one list of services. The picker, both menus and the All services page read it, and every entry has its own page
at `/services/NAME` (`/vouchers` for vouchers). Add a service there, in `forms.json` and in `TILE` in `forms_data.py`.

## House rules
- Wording: short and plain, no em dashes, nothing invented. Military details are read by experts: check every fact.
- Prices match Tanks-Alot's published prices and include VAT. Vehicles belong to Tanks-Alot.
- The sand-coloured Kettenkrad is not one of the vehicles: only the camouflaged one is shown.
- No recognisable children, no legible civilian number plates, no third-party logos added, no film footage.
- Glows only where they mean something: a tile under the pointer, the Send button once the form is complete.
- This repository is public: no keys, no private notes, no personal details.

## Open
- `yard_photos.py` makes the field, yard and drone photos and the Tank Tours and Team Building clips; `assets2d.py tanks` packs only the Abbot sprites.
