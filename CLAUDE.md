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

`fixes.py` runs last and corrects text that still comes from `original/` (facts, Chinese terms). Each line must match or the build stops.
Do not search and replace inside `access_text.py`, `prices.py` or `review_fixes.py`: their left-hand strings must match `original/`.

## Speed
The first screen is in the page itself: `build.py` puts `first.html` (English, and Chinese by script) into `site/index.html`, and React draws the real one in its place. Change the top bar or the top
heading in `ui.js` and `first.html` together; the `first` test compares the two pictures. Fonts are files in `site/assets/fonts` with a mark of their contents in the name: publish the new ones and remove the old ones.
A photo shown as a tile or card uses `tfPic(src, sizes)`, not `$r`; `python3 model/sizes.py NAME` makes its small copies. The top film waits for the page to finish loading (`tkLoaded`).

## Publish the preview
Artifact slug `18a006e7-9769-4335-9c65-7c4388b795d8`, title "Tanks For That website preview", public, one artifact only: always republish it,
never make a second. Use `publish_files` with the live version as `base_version`, `shared_live: "public"`, and only the changed files
(`site/x` is served as `x`). Then `list_files`, save the answer and run `python3 tests/diff_live.py <file>` to compare hashes.
Limit 512 files (512 now, so a new film or photo set needs something else to go; `sizes.py` copies are the first to trim). For its own domain: `python3 model/host.py https://tanksforthat.co.uk/ out.zip` packs it for Netlify;
every page becomes its own file with its own title, description and text (`prerender.js`), plus `sitemap.xml` and `robots.txt`; addresses are real (`/services/weddings`) there and `#/services/weddings` in the preview (`TF_PATHS` in `ui.js`).
`host_enquiries.mjs` emails enquiries straight to Tanks-Alot and stores nothing (keys are Netlify settings, never in this repository).

## Tests
Run from `work/` (make `work/fs work/rev work/film` first): `node ../tests/NAME.js`. Good to run 3 or 4 at once; the ports of `serve2.js`
suites can clash, so rerun a surprise failure alone.
- Forms: `S=weddings,proms PORT=9101 node ../tests/forms.js` (all 22 slugs, English and Chinese), `logic` (no question contradicts an earlier answer), `send`, `est`, `chips`, `glide`, `PART=form|access|route|stage rev`
- Lane and hangar: `r6`, `find` (`SIZES=phone,desk`), `chief2`, `dbl`, `film`, `tac_roof`, `bride`, `flash`, `fire`, `drag`, `pace`, `soft`, `fit`, `pair` (photo and words slide together)
- Pages: `ux`, `menu`, `hero`, `legal`, `orbit`, `getin`, `pages`, `r3`, `wide`; `host` and `search` need the Netlify zip unpacked in `work/host` (`search`: titles, descriptions, sitemap, dead links, real addresses, guide pages and their prices)
- `safari` (iPhone: shrunk address bar, fleet swipe, no stuck highlights). `python3 ../tests/webkit.py` takes screenshots in WebKit, Safari's engine
  (`apt-get install webkit2gtk-driver xvfb`; `100svh`/`100lvh` and touch still need a real iPhone)
- `drift` (everything fades in as it is reached, nothing stays hidden; `DRIFT` in `tfBoot` lists what does)
- `smooth` (steady scroll at Pixel, iPhone and iPad sizes: script time per frame, layout shift, page width). Run it alone
- `crush` (top film: picture changes on nearly every scroll step, the scene eases out, the next heading is not covered)
- `story` (the scene that opens each service page: `K=slugs V=phone,small,side,tab,ipad,desk,low ZH=1`)
- `zh` (what Chinese visitors see: 8 stops, nothing hidden is linked, hidden pages open, language switch keeps its place)
- `resto` (restoration stop: all four steps finish and get their stamp while on screen; `slide` in `stage.js` gives that stop a longer hold)
- `shell` (the gun at Questions fires as you scroll to it and the shell uncovers the words; the fleet film stops before the drone flies away (`ORBIT.near`); footer and map buttons fill a phone)
- `first` (the ready-made first screen matches the real one, fonts load as files, tiles get small photos)
- `skip` (Skip to prices link, reviews, questions on the vehicle pages; screenshots go in `work/rec`)
- `cubes` (three cube walls, orange Abbot, For Sale tag, picker tiles). The last stop has an extra half stop (`TK_TAIL`), so tests divide the lane by 11.5 (7.5 in Chinese)
- Heavy background renders make `find`, `tac_roof` and `soft` fail: rerun them alone.
- `rev PART=stage` "land: no cut-off service text" fails by design.

## 3D models
Blender as a Python module (`pip install bpy`). `abbot.py`, `chieftain.py`, `limo.py`, `tactica.py`, `kettenkrad.py`, `zombies.py` are the models.
`kett_field.py` renders the Kettenkrad turning in the owner's field (72 frames), `hero_media.py DIR kett` packs them.
`sprites*.py` render the top-down lane sprites into `work/spr`, `assets*.py` turn them into `site/tank/`. All four road vehicles share one light, `sprite_light.py`: a low, small sun from the upper left and a dim sky, so fittings throw crisp shadows and the vehicles read as solid from above (the old high soft sun left them flat).
Ground shadows are true cast shadows of the hull, rendered under that sun on a shadow catcher (`sprites_chief.py cast` and the like, `sprites_cast.py` for the Abbot; `cast()` in `assets_chief.py` packs them): pictures twice the vehicle's width and one and a half times its height, clipped each frame to the road's edges (`road()` in `stage.js`). The turret keeps its own small offset shadow, because it turns.
The hangar film opens under the same sun (`finale.py`, `E0`, `B0`), tuned so its floor keeps the tone of the road's workshop tile; the Abbot's `fresh` finish in `assets2d.py` (`G`) is graded against the film's first frame, because that is where the road hands over to the film.
Over the last stretch the Abbot's short soft shadow cross-fades to its true long one (`sprites_cast.py` renders it, `tank-cast.webp`, `CAST` in `assets2d.py` sets its darkness), because the film opens on that shadow.
Phones load smaller copies of the vehicle pictures with firmer edges (`small()` in `assets_chief.py` writes `NAME-s.webp`, `TK_SMALL` in `stage.js` picks them; the finish that grows into the film stays full size).
As a car goes under, the road and everything on it tip toward the camera (`[data-tilt]`, `TK_DIP` degrees): the words, the photo and the readout stay flat. Tests find the lane with `document.querySelector('[data-tilt]').parentElement`, never by measuring the tilting sheet itself. The tank also pitches and lifts over the car (`nose`, the `pitch.style.transform` line); `chief2` fails if the lift pushes the Chieftain under the readout bar.
Change the light and the film's frames 0 to 80 must be rendered again (frames 81 on have no daylight in them). `finale.py` renders the hangar film
(100 frames, `finale_pack.py` packs it; `FIN` in `stage.js` must match).

`hero_pack.py NAME CLIP` makes the scroll films kept as single frames: `hero` (the top film; `HERO_N`, `HERO_PER` in `ui.js` must match) and
`roll`, `team`, `drone`, `tiger`, `mud` for the service pages (`ST_FILM` in `story.js` must match). Films that move less than one frame per 10 px of scroll look choppy.
`sharpen.py` makes the two scroll films: the Chieftain from the owner's 1080p clip, the rest restored from compressed copies (`pack_orbit`, `pack_yard`).

## Scanned Chieftain
`model/scan/scan.sh` rebuilds the Fast & Furious Chieftain as a 3D model from the owner's own footage (photogrammetry: COLMAP for the camera path, OpenMVS for the surface), into `work/scan/v4.blend`.
The right side and rear are the real tank from the drone orbit; the nose and front tracks are from the ground-level walk clip; the left side is the right side mirrored (no footage of it exists);
the gun, the canvas boot, the belly and the gap-filling surfaces on the roof are built. The drone's lens has to be solved as a fisheye or the tank comes out bowed. `scan.sh` lists the steps in order but has only been run a step at a time.
Not on the site. `model/scan/turn_chief.py` can render it turning on a plain dark floor (72 frames), made for a star-vehicle section that was dropped: the owner wants better vehicles on the scrolling road, which are seen from above, and the roof is this scan's weakest side.
A yard photo as its backdrop was tried and dropped too: scale, camera height and what stands in front of what could not be made to agree.
Gap-filling surfaces must sit behind the scan (`Hlow` in `build4.py`), or they cover real detail as pale blotches. A full circle of the tank on film, plus one pass from above, would replace the mirrored and filled parts with real ones.

## Services
`TF_GROUPS` in `estimate.js` is the one list of services. The picker, both menus and the All services page read it, and every entry has its own page
at `/services/NAME` (`/vouchers` for vouchers). `story.js` is the scene every one of them opens with: a film from `ST_FILM`, or the photos of its steps. Add a service there, in `forms.json` and in `TILE` in `forms_data.py`.
In Chinese the home page shows one day out (`TfVip`) in place of the picker; the full list stays on All services.
Chinese visitors are not shown stag and hen, proms, category H, restoration, vehicle sales or wedding arrivals (`TF_ZH_OFF`): they are missing from the lane, menus, lists, contact form, footer
guides and fleet cards, but every page still opens from its address. `wedding-photos` is the opposite, listed in Chinese only (`TF_EN_OFF`), so `prerender.js` names it by hand. Use `tfGroups(zh)` / `tfSlugs(zh)` for anything visitors see, `TF_SLUGS` only to test an address.
The lane (`TkLane`) has 12 stops in English and 8 in Chinese (`TK_ZH`: ends on the VIP day, because the orange Abbot needs one more stop to turn green). Place things on the road with `at("slug")`, never by number. Changing language keeps the visitor's place (`TfLang`). `TfShare` in `enquire.js` is the share box on every service page:
in the preview it shares the preview link, on the real domain the page itself. `TF_PACK` lists set-price packages that fill in the form. Each step in `forms.json` `process` needs a photo at the same place in `PHOTOS`.
The header Quote button goes to the page's own form on a service, and to the matching form on a guide.

## Search
`guides.js` holds the search title and description of every service (`SEO`) and the guide pages at `/guides/NAME` (`GUIDES`; `GD_FOR` links them from services, the footer lists them all).
One guide answers one question people search for. No copies of a page for other towns: Google treats those as spam. A page that nothing links to in English does not reach the launch version, unless `prerender.js` names it.

## House rules
- Wording: short and plain, no em dashes, nothing invented. Military details are read by experts: check every fact.
- Prices match Tanks-Alot's published prices and include VAT. Vehicles belong to Tanks-Alot.
- Checked facts to keep: 55 t is a standard Chieftain (the film one is heavier); the Fury stunt Sherman is about 12 t; category H training and tests use a tracked farm tractor,
  never a military vehicle; only "weapons on the vehicles you drive are deactivated"; no "in service with 30 countries".
- Chinese: 你 not 您, 教练 not 教官, 风暴者, 虎式坦克复制品, 坦克礼车, 僵尸应急车, 毕业舞会, 24-hour times, phone as +44, no white confetti.
- The sand-coloured Kettenkrad is not one of the vehicles: only the camouflaged one is shown.
- No recognisable children, no legible civilian number plates (blanked on the black FV432 and the Tank Limo; the car in the top film stays), no third-party logos added, no film footage.
- Glows only where they mean something: a tile under the pointer, the Send button once the form is complete.
- This repository is public: no keys, no private notes, no personal details.

## Open
- `yard_photos.py` makes the field, yard and drone photos; `assets2d.py tanks` packs only the Abbot sprites.

## Publishing and the owner's PC
- Netlify (`tanksforthat`, site id `81fd8de5-dffb-4624-b190-9f9ab2ca7cdb`) is on the free plan: about 20 uploads a month. Upload only when the owner asks, once, with everything batched. Never use Netlify to move files around.
- The owner's PC has an RTX 5070 Ti. `TF_GPU=1` renders on it (`tfgpu.py`), `TF_SS=2` renders sprites at double size (the `assets*.py` scripts shrink them), `TF_SPP` multiplies samples. Scripts reach the PC from the public repository; renders come back as one zip the owner drops into the chat.
- `ruts.py` makes the track ruts, `mud_spray.py` the looping mud film, and the `lights` mode of `sprites_tactica.py` / `sprites_chief.py` renders the vehicle lit by one passing light (beacons, muzzle flash, camera flash) for the page to fade in on top.
