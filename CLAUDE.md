# CLAUDE.md

Philly3D (repo `HarkDigital/society-hill-towers`) is a living, single-file Three.js model of
Philadelphia: a detailed Society Hill core, the wide Center City / South Philly set, and a far
ring covering the whole city, on USGS terrain, with live SEPTA / Indego / flights / ships (the ships
on our own relay of an unlicensed feed until a licensed one replaces it, Round 280), typical traffic, a solar clock and live weather. Live at https://philly3d.com/ (the VPS, and the
only home since Mike retired the GitHub Pages copy on Sep 17, 2026). Everything is in `3d-model/`;
`app.js` (~60,600 lines, one IIFE) is the application and `rebuilds/` the landmark rebuilds (seven in Round 161, nine files now),
`build.py` inlines them with the data into `society-hill-towers.html` (34.8 MB raw / 14.59 MB gzip at Round 278, Dec 2, 2026; the generated art, 982 files and 127.8 MB, is files under `art/` since Round 184). The old claude.ai
artifact copy is retired (over the 16 MB cap); never republish there.

## Coordinate frame

x = east, z = south, y = up, metres. Origin = the towers' centroid, 39.94547 N, 75.14475 W
(`x = (lon − lon0)·111320·cos(lat0)`, `z = −(lat − lat0)·110574`). City Hall is at
(−1603, −802). Every scene json, packed blob and hard-coded position uses this frame. The
street grid is ~10° off the axes: use the fitted Front St line (`fl`/`ryG`), never raw x.
`siteY(x, z, 'ground'|'road')` is the one function that puts anything on the terrain. The
flight limit is the city line buffered 2 km (`city_limit.json`, `insideLimit`/`clampLimit`):
the camera never leaves it, the towns beyond it are scenery.

The iOS and Android apps are `app/` (Capacitor 8, Round 156; `IN_APP` in app.js since Round 155). After a page build,
`cd app && npm run sync` puts it in both apps; `npm run bump` before each store upload; `app/README.md` has the
TestFlight steps (Round 163: landscape only, the privacy manifest, one location prompt through `@capacitor/geolocation`).
The app signs automatically as Mike's team, QuincySoft LLC (`DEVELOPMENT_TEAM` 72U2ZL3GVM, never the Personal Team).
Since Round 170 the app keeps the person's choices (`philly3d.prefs`, `.gfx`, `.hiddenEvents`, `.guide`) in `@capacitor/preferences`
too: write them only through `keepSet` / `keepRemove`, never `localStorage.setItem` (`tests/test_kept.py`); localStorage stays the
working copy, and a launch that finds it cleared writes the native copy back and reloads once while the city builds.

## Commands

```bash
cd 3d-model
python3 build.py                         # build the page; prints a per-blob size table
python3 -m http.server 8917              # preview at http://localhost:8917/society-hill-towers.html
python3 -m unittest discover -s tests    # tests
python3 pipeline.py --graph              # the data pipeline (fetch -> process -> pack -> bake -> build)
python3 docs_check.py                    # handoff.md's file table covers every input and script
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt   # pipeline deps only
```

Laptop caveat: the Browser pane's dev server cannot `getcwd()` inside CloudStorage, so serve
the built page from a scratch copy (the `sht-*-scratch` entries in `.claude/launch.json`),
not from the checkout. The pane runs no rAF: drive frames with `__dbg.frameOnce()`.
The whole verification loop is the `philly3d-capture` skill (`.claude/skills/philly3d-capture/`,
the one part of `.claude/` that is committed): the staging and before/after steps, the capture
sink and `__cap` helper, the day and night pose tables and the `__dbg` probe list, and the pane
gotchas that cost the most time (the hidden tab's throttling, the reload that does not reload,
`document.hidden` never clearing, the uniforms `applyLighting` overwrites every frame). Read it
before any visual round rather than rediscovering it.

## Hard constraints

- No npm, no bundler, no framework: plain Python 3 build, vendored `three.min.js` (r149,
  pinned; see handoff gotcha 11 before touching it), one self-contained HTML that any static
  host can serve as a file. Every asset is inlined (fonts, icons, data), except the AI-generated art (Round 184, Mike's
  call: load it on demand): the house fronts, tower tiles, tree and ground images (and since Round 279 the landing page's
  flyover and poster, `art/landing/`, the website's alone) are files under `3d-model/art/<kind>/`
  named by their content's hash (`art_files.py`), the page loads them by relative path from the small manifests it
  inlines (`artImage`, `artSrc` takes a phone's half copy), `build.py` refuses a manifest naming a missing file,
  `deploy_philly3d.sh` ships `art/` before the page and never deletes there (since Round 225 it sends only the files the
  server lacks), and `app/scripts/copy-web.mjs` copies into `www/art` only the art a phone can ask for (Round 225). Never inline those images again: they were 8 MB of the page's gzip.
- `build.py` must keep its guards: missing/undersized input, leftover `{{PLACEHOLDER}}`,
  `</script` inside a blob, page over `MAX_HTML` (75 MB since Sep 2, a runaway tripwire, not a
  target; the binding constraints are load time and phone memory).
- The OpenStreetMap credit must be on the screen when the city opens, and its link reachable in the page always
  (Round 277, approved with the Dec 2 plan: OpenStreetMap's attribution guideline wants the credit on the map without a
  tap, and lets it fold after five seconds or at the first interaction). `#creditchip` shows from Enter in the bottom
  left corner: above the hint on a computer, beside the Move pad on a touch device (`.touch`), never under a thumb's
  home, inside the safe areas. It reads "Map data © OpenStreetMap" with the name linked as the About panel links it,
  "Trains: Amtraker" only while the Trains layer is on (`creditSync`, from `syncAmtrakBtn`), and a Credits word that
  opens the About panel. It folds five seconds after the veil's fade (`CREDIT_MS`, `CREDIT_VEIL_MS`) or at the first
  touch, click, scroll or key; Tab, the bare modifiers, a held key, a tap on its own links and anything in the 0.7 s a
  view takes to open do not fold it; behind the first-run guide it waits, and `closeGuide` starts its five seconds
  (`creditResume`). It takes no tap but its links', leaves the tab order when it folds, and is never in Save a Picture
  (the canvas alone is saved). Never fold it sooner without an input, never put a link where a thumb rests, and never
  let a copied link carry `?credit=0`. Round 87's bottom line (`#osmcredit`) stays gone; the About panel still names
  every source and says the OpenStreetMap-derived databases are available under the Open Database License on request
  (`#aboutOdbl`), and is reached by the chip's Credits word, the guide's Credits link (`#guideCredits`) and the `i` key;
  the `i` button stays hidden. Data terms are in `DATA-LICENSE.md` (corrected in Round 277: the City's open data is
  under the City's own terms of use, dataset by dataset, not CC-BY; the neighbourhood boundaries are Robert Cheetham's,
  CC BY 4.0, and the About panel credits him); code is MIT (`LICENSE`).
- No em dashes or middot separators in any user-facing string (veil, hints, cards, panels,
  tooltips, loading messages). Commas, colons, sentences. Docs and code comments are exempt.
- Owner decisions that stand until Mike says otherwise: landmark labels OFF by default (the
  citywide tier is behind the L key); the About panel stays out of the bar (the guide's "Credits" link opens it); the bar carries a share
  button (Round 89, Mike: a share button that creates a share card for users to send links to exact coordinates):
  `#btnShare` opens `#sharepanel` on the same strip as layers, search and time, one panel at a time, and the card
  names the place from `PLACES.nb`, gives the latitude and longitude through the scene frame's inverse with the eye
  height and a sixteen-point heading, and carries `viewState(true)` in a read-only field with Copy Link and, where
  the platform has it, `navigator.share`; it refreshes on `updateHash`'s 500 ms cadence while open; the bar also carries a
  location button (Round 125, Mike: put users right where they actually are; `#btnLocate`, `locateMe`): one browser fix on the
  tap, tested against the REAL city line `CITY_LIMIT.city` (not the flight buffer, so Camden is not Philadelphia), inside it a
  search-style glide and circle under a "You are here" mark, outside it or with no fix the City Hall viewpoint and a `#notice`
  line under the bar ("You are not located in Philadelphia. Here is City Hall instead."), the fix kept nowhere; `__dbg.locateAt`
  drives it, and inside the city it opens the near me card (Round 135: stops with their live buses, the nearest
  station's departures, Indego, closures, open markets, a library, an alert's centers); a tap on a building
  opens its property card (Round 132, a one-pixel depth render finds it, phl.carto.com fills it, no owners or
  values; since Round 136 never for water, a bridge or a deck, never on the click that takes pointer lock, the permits by the
  parcel's own OPA account, and every async card result checks `oldPick()` so it cannot overwrite a newer card); weather alerts show in `#notice` and on the time panel (Round 131); fly is the only mode
  (orbit is the attract loop, walk is `__dbg.goWalk` only); the flight cannot pass through a building (Round 214, Mike: "add building collision detection so people cannot just fly through buildings"): every building loop calls `hitNote(poly, top)` beside its `roofNote`, into 4 m columns packed to runs (7.1 MB for the city; never hold it dense, 42 MB), and `applyFly` moves through `hitFly` (3 m steps, pushed off walls, set down on roofs, lifted out if it starts inside); a new building loop or landmark must note its footprint too, `?collide=0`, `__dbg.collide()`, `__dbg.collideFly()`, `tests/test_collide.py`; everything that stands on the ground draws only within half a mile of the eye (Round 82, Mike: `NEAR_R` 804.67 m, the straight-line distance, so the circle tightens with height; the SEPTA vehicles and badges, the Indego docks, the Amtrak trains, the closures' drums, cones and pins, the marker posts, the plinths and the market tents; the pins over them draw within the same half mile again since Round 226 (Mike: "it almost looks like nothing is happening. set it back to what it was"; Round 204's 0.2 mile is gone), `PIN_R` 804.67 m through `pinNear` (the SEPTA and Indego badges, the Amtrak and PATCO pins, the closures', markers' and art's pins, the stops and stations, the libraries and rec centres), what they stand over keeping `NEAR_R`; flights keep their range, and since Round 202 a ship's anchor pin (and the ferry's) shows within a mile, `SHIP_PIN_R` 1609.34 m, its hull as far as ever (Round 279 drew no live ship or ferry; Round 280 brought them back); the score bubbles are building-anchored events and keep theirs, and since Round 214 a concert placard (and since Round 217 a score bubble) shows only within a mile, `EVENT_PIN_R` 1609.34 m, Mike: "make it so concert pins only pop up within 1 mile of the user"); every street outside the core is painted ON the drawn ground (Round 88, Mike: "if the elevation is going to cause clipping the road needs to be painted just above that elevation": `drapeConvex` cuts each strip and bend disc against the registered ground's cells so it sits exactly its lift above the mesh everywhere, `roadStrip` / `roadFan` in both loops, the decks and the bank roads keep the flat quad, `__dbg.roads()` counts them), the elevated decks are lifted over the drawn ground with a 7% grade limiter and `ovpIndex()` rebuilt after them, the far ring cedes a road in the wide box's 200 m margin only where `wideOwned` finds a wide segment along it (the wide extract holds only ways that enter its box, and `pack_city.py` cuts a local way out of the 150 m band only when the way has a node inside the box), and `schEdges` reads to 80 m (at 40 the Round 87 bank blend in `groundMeshLandY` handed every road in the city the DEM); the wide loop routes a building to the curtain-wall glass only for `isGlassStyle` (20 to 31: the style word carries variant flags at 32 and up, and `style >= 20` drew 70,000 rowhouses as glass from Sep 2 to Round 88, which was the pink inner tier); the lamps light the ground and the lower storeys since Round 140 (every pole and lot mast splatted as a soft pool into `LAMPMAP`, a render target re-centred ahead of the eye and drawn only at night, read by `lampLightPatch` in `surfTexPatch` and the facade hook; never lay a light decal over a surface, the log depth buffer ignores a polygon offset and Round 130's lot pools flickered black specks), the lamps are a photocell (`lampUniform`: first light 1.5 degrees over the horizon, full at -3, the cloud deck bringing it 3.5 degrees forward and storm gloom 2 more; the windows take the same advance), the moon takes the sun's deck term and `glintK` kills the water's sparkle under a deck, the cloud deck is the low and mid cloud with the high layer taken out of the total's 0.45 share (`WX.high`) and a METAR layer based at 6 km or more not counted; the skyline theme's gain is saturation-aware (a saturated hue takes 0.42 of a white's) and a themed part's diffuse goes to a tenth after dark (an LED emits, it does not reflect the sky), so the red is the Phillies' own 0xe81828 on the bands, measured (234, 29, 48) against the P's (232, 24, 40); a partial closure carries no pin (its cones and card stay), the art pin wears a painter's palette, and every pin eases in over 550 ms (`pinRise`, keyed on the record); every pin's size goes through `pinScaleAt` (Round 190, Mike: "Pins need to scale down in size as you get closer to them", then "Their minimum size should be how they look at a half mile away": a pin holds its half-mile size on the screen, distance / 135, all the way in, smaller in the world as the eye comes on, never on the screen; never the old distance / 135 held at 2.2, which stood a 10 by 12.6 m pin over the sidewalk, nor the first cut's 0.6 close in; since Round 221 a phone, `isTouch`, draws every pin at twice that, `PIN_TOUCH_K` inside `pinScaleAt` and nowhere else, the caps' knees unmoved, Mike: "The pins need to be 2x as large on mobile"); a car, a bus or a drum on a street rides the street's OWN deck (`ovpDeckY`: the nearest aligned chain within `OVP_OWN_R` 4 m, never the highest deck nearby, which flew cars at every braid and fork), a car spawns where the eye is not looking (`carSpotRank` since Round 89: off the screen beats merely far beats in view, and the NEAREST spot of the best rank wins so the car drives into view instead of waiting at the far edge to be culled), and a sloped crown is cut from the footprint itself, never from its bounding box (Cira's parallelogram), the stadiums' night sheets are neutral white, and the Walt Whitman carries the Ben Franklin's lamp standard every 36 m a side with no LED strings; no pole stands in a deck and every elevated deck carries its own 12 m standards every 42 m (Round 144, `DECK_LAMPS`, `__dbg.PERF.lampsDeck`); the paved kinds that overlap never share a lift (`PAVED_UP`, Round 144); the closed blocks, the historical markers and the public art carry pins since Round 82 (the aircraft badge's casing in the layer's colours: orange or gold with a drum, PHMC blue with the keystone, gold with a plinth; `pinTexture` / `pinMesh`), the trains had theirs from Round 80; SEPTA/Indego markers and the ground pins are occluded
  by buildings only within a tenth of a mile of the eye since Round 284 (Mike, Dec 5, the day after Round 282's whole gate: "It is still having pins show up and disappear too quickly. Only hide the pins behind buildings when they are within .1 miles": `PIN_HIDE_R` 160.934 m, the straight line, `PIN_LINE`, `?pinline=0` keeps every distance; Round 202 did the same at his word on Oct 15 and Round 204 took it back at his word on Oct 16, "Lets go back to buildings hiding pins", so this is his call again and is not reversed without him), and so are the concert placards and score bubbles (Round 62: a roof-grid line of sight, `losClear`, which only `?pinline=0` still asks,
  their pins depth-tested), neighborhood names and the search pin are not; every pin is shown or hidden WHOLE (Rounds 126
  and 127, Mike: farther pins painted over nearer ones, buildings cut them): each flat pin carries its ANCHOR's depth
  (`PIN_ANCHOR_GLSL`) and the pins draw after `pinDepthClear` wipes the depth buffer, so nothing cuts one and they sort
  among themselves; a small depth image of the city (`pinOccCapture`, packed to 30 km, the sky and every non-depth-writing mesh hidden, since Round 143
  1.5 times the screen each way through its own camera; since Round 167 read back on WebGL 2 through a pixel pack buffer behind a fence and installed with its own
  matrices once the fence passes, `PIN_ASYNC`, the first image, a resize, a jump of the eye over `PIN_JUMP` and any failure reading synchronously) decides per tip
  whether a building hides it (`aPinVis`; a tap picks a pin by the same flag since Round 136, and since Round 169 only when the gate's own images, read back
  at the tap, show it too: `pinGateShows`; the same images refuse whatever else a tap finds, a post, a plinth, a bus or a tree, with a building in front of it,
  `pinGateCovers` in `pickOccluded`, whose ray knows only the core's buildings). Since Round 169 (Mike, from the phone: pins through buildings when he
  first turned to look at them, "avoid this at all costs") nothing shows that an image has not cleared and hiding waits for nothing: every instanced pin's vertex
  shader reads the latest images itself (`PIN_GATE`, `PIN_GATE_GLSL`: the packed depth, NEAREST, with each image's own view and projection, the CPU's 3 by 3 rule
  and need exactly) and collapses a pin whose tip is covered, outside the image, past its reach or with no image yet, so no readback latency applies to hiding;
  the CPU's state (`pinOccStep`, `pinOccJudge`) hides at once on a covered answer (no fade, hold or dwell), takes unknown as hidden (a pin coming into view,
  `pinZone`, waits for an image drawn after its arrival) and shows with a guard (one image after an unknown; one image or `PIN_HOLD` 0.45 s, and
  `PIN_DWELL` 0.1 s since the last covered answer, after a covered one) and the 0.12 s fade in (`PIN_FADE`; Round 252, Mike: "The pins appear to be flashing when flying": a flight's covers are mostly three frames or fewer, and Round 169's two images, 0.3 s and 0.2 s fade turned each into half a second off; `?pinshow=old` keeps them); Round 143's 5 by 5 stay-visible test is gone (it
  showed pins whose own 3 by 3 was covered); drawing an image is apart from reading it back: while the eye moves an image every drawn frame (`PIN_OCC_MOVE_EVERY`; a phone's every 2nd until Round 252 put every pin it showed through a building in a scripted flight on an image a frame old, `?pinmove=2` keeps it), and at once when the newest no longer holds the screen widened 1.25 times (`pinOccCovers`), a still eye that
  has moved since the newest image drawing one at once, one a stop (the review: a phone stops on a frame that drew none as often as not, and waiting for the
  still cadence showed a fading-in pin through an edge for up to 0.3 s); a pin the half-mile reconcile only moved to another slot keeps its own state
  (`pinOccCarry`: the nearest tip of the frame before within `PIN_CARRY` 30 m, the distance that makes a slot new; the review found up to twenty pins at once
  blinking out and fading back every 0.8 s of a flight); two targets per kind take turns, never the one a read is in flight from, and the newest unread image is read when none is in flight, at
  most every 4th frame on a phone and every 2nd on a computer (`PIN_OCC_READ_EVERY`: a read's landing, getBufferSubData, is a synchronous call that waits
  while the GPU process catches up, 4 to 5 ms a landing headless);
  an image reaches only as far as the farthest tip in view (10% and 50 m on, never under `PIN_REACH_MIN` 300 m: a third of the triangles for the ground pins),
  and a phone with a flight, a ship or a placard in view draws a near image (945 m, every ground pin) between complete ones every 10 drawn frames
  (`PIN_OCC_FULL_EVERY`), a far tip reading the near image for what stands within it and the complete one for the rest (`occImgBoth`); the concert placards and
  score bubbles keep the same state per tip (`pinBlocked`, `PIN_TIPS`) and, having no gate, once the eye has moved or turned are judged on the samples an image
  drawn now would take, carried back and clear along the whole slide a nearer building could have made (`pinOccTipAnswer`); `__dbg.pinOcc()`, `__dbg.pinGate()`,
  `tests/test_pins.py`, `tests/test_pin_fade.py`, `tests/test_pin_gate.py`, `tests/pin_gate_gpu.html`; the storefront pass skips
  every researched custom footprint (Round 127); a demolished house is skipped at run time by a scene point in `DEMOLISHED` (Round 139, 207 E Wildey St: never repack wide.b64 to drop one, the record number seeds every later building's look, and the skip still counts `wideColK`), and a `GROUND_PITS` ring is cut out of the drawn ground by `elPortalClipGround` with a closed pit, the neighbours' bare foundations and blank party-wall skins built in 'Digging on East Wildey Street'; the Marriott Old City's porte-cochere
  stands in the L's inner corner beside the circular drive (Round 126), found as the reflex vertex, never a min-x vertex; roof forms come from the LiDAR
  streaming pass, then OSM roof:shape, then the lottery, packed in the roof word (see
  pack_city.py); storefronts come from `storefronts.b64`, and the outer districts' wall colours
  from Mapillary block faces (`wide_walls.b64`, colour byte plus a trim/window hint byte, 21.9% of the tier
  photographed; a dry-run bake never ships; the far ring and the towns draw their low walls from a
  1,024-colour reservoir of the outer districts' final wall colours (Round 57) at `FAR_LIGHT` 1.0, an exact
  statistical match, with only the roof caps lifted (`FAR_CAP_LIGHT` 1.23, matching the two tiers' cap means):
  Round 68's 1.8 gain was compensating a structural difference with a colour error and clipped 81.8% of the
  far ring's red channels at 1.0, which is the pale salmon Mike called out in Round 87, so it went and
  `farGain` keeps a monotone soft knee in place of the clamp; within the outer districts `wallInv`'s
  `WALL_LIFT` 0.45, `WALL_FOLD_MAX` 0.6 and `WALL_WARM` 1.3 hold the photographed and invented populations
  within 4% of each other, from 94.5% (measure with `__dbg.colStats()` across the York Street band before
  touching any of them), and since Round 65 every merged far-ring strip carries its own members'
  roof colour and OPA word instead of its 400 m cell's mode, so no tier reads darker past the outer districts' edge);
  the far ring draws the same road classes as the wide tier since Round 87 (`fetch_city_streets.py` supplements
  `fetch_city.py`'s query with `unclassified`, `living_street` and `pedestrian`, which is what Fairmount Park's
  drives are tagged, and `pack_city.py`'s `LOCAL_CLASSES` cuts all of them out of the wide box so the two tiers
  never pave one street twice; `service` stays out of both, so a park drive can still end where a service road
  meets it); facades come from the 19-style vocabulary in `fabricStyle`/`towerStyle` (app.js) and the
  Center City towers from `towers.json` (research-derived facade archetype, crown, tint); the
  Schuylkill's course and its park reach's water come from `schuylkill.json` (OSM waterway ways. THE invariant, and
  the one Mike reported eight times before it was found: the DRAWN ground down the river's centreline must stay under
  the water sheet at `TERRAIN.water + 0.5`, or it rides up through the water as a strip of land. Check it with ONE
  call, `__dbg.riverCheck()`, which walks the centreline at 10 m and reports every sample above the sheet; do not
  hand-roll it, because every hand-rolled check before it measured the wrong thing (a per-row minimum, which finds
  the carved trough and hides the ridge beside it, or a guessed water level: the sheet is at -7.34 in model units,
  not near zero). The far strips are `FAR_CELL` 50 m for this reason (100 m let a single triangle span the 120 m
  channel with all three corners on land, since `riverCarve` only pulls down grid NODES inside the river and a 150 m
  DEM does not know the channel is there: the bed dipped to -10.9 either side and ridged back to -6.2 in the middle,
  1.1 m over the water), and `riverCarve`'s eased band runs to 60 m with its floor a metre UNDER the sheet, not the
  0.4 m OVER it that it was. Its water rings
  must also be SIMPLE polygons, guarded by `tests/test_schuylkill.py`, because the page triangulates them with earcut and
  an invalid ring leaves pockets untriangulated: from Round 85 to Round 89 the sheet had holes in it and the carved
  channel showed through them as strips of land lying in the river. The cause was not the geometry but the 0.1 m
  rounding at emit closing zero-width spikes in the ring, so `bake_schuylkill.py` despikes before it rounds and
  refuses to write a ring that is not simple),
  and the packers inset any record whose wall shares a plane with a larger one facing the same way (`pack_common.py`, Round 71: the far ring
  and the towns too, over their own coordinate grids) while the facade shader fades a floor pattern under 1.5 render pixels a floor (`rowPx`) rather than alias it, by day only: after dark the
  lit windows stand to the distances they always did (Round 73 coda); the look leans toward realism since Round 185 (Mike: it
  "still looks very much like minecraft, or a kid's game"; he chose lighting, shading and colour, then roof and ground textures,
  then facades everywhere: `REAL`, ambient occlusion from the city's own depth on the desktop post pipeline, copied at
  `pinDepthClear` before the pins wipe it (`aoCopyDepth`, `AO`), a filmic grade in the composite (`gradeU`: saturation 0.84,
  contrast 1.05, warm lights and cool shadows), a quieter lawn and a warm night bounce on every device; `?real=0` is the old
  palette below; step 2: an unresolved row takes a gable by its kind, `roofLot`, rarely for a row, and every flat roof one of
  four generated surfaces dealt per house by its base, `roofArtU`; step 3: `midSkinNote` clads the 9 to 35 m buildings no front
  dresses on a computer; Round 189, Mike: "Do the storefront boxes on Broad Street too": the OSM storefronts and the painted
  style-5 shop floors wear generated photographic shopfronts, `STOREFRONT_ART` from `bake_storefront_art.py` with the shop's real OSM
  name drawn by the page on its board and its interior lit by its hours, `storefront_info.json` beside `storefronts.b64`, which is
  never repacked), and before that leaned toward
  Cities: Skylines 2 (reflective tinted window glass with sun-aware reveals, one glass tint per building carried
  as the `aTint` vertex byte (never a world-position hash), brick, stone, panel and stucco textures in the facade
  shader with every joint in anti-aliased relief, cornice and wall-end shading, limestone trim and mortar, seamed
  roof membranes (Round 54), a deep-blue sky with a ray-marched cumulus deck (a 720 m slab from 1,900 m,
  `CLOUD_STEPS` samples, sunlit tops and self-shaded bellies; Round 67's field of Mike's nine low-poly cloud models from `3d assets/Clouds`
  (`CLOUDS_DATA`, `CLOUD_FIELD`) was reverted the same day at his call and is built only behind `?clouds=lowpoly`) whose shadows slant by the
  sun, the real Moon (Round 64: `lunar()` checks against JPL DE421 within 0.06 degrees; drawn `MOON_SCALE` 2.0 times its
  true size with the near side's maria in a celestial-north frame, only its lit part ever drawn, by day washed by
  the sky, never through the sun's glare, its halo 0.06 by the square of the lit fraction since Round 73), clear air 8 to 40 km by day (the whole city stands clear from any height) and about 3 to 16 km by night, both scaled by the city's live PM2.5 since Round 75 (Air Management Services' hourly core-site readings, `AQI`/`WXFX.haze`: 22 ug/m3 keeps the full distance, an Unhealthy day is 0.28 of it with a tan smoke tint on the sky, fog and sun, the AQI on the time panel), slate-teal body-colour water (`COLORS.water` 0x163038, Round 54) as a moving noise field with calm
  ripples and only a restrained shoreline lift (no foam line, no lit floor), a painted olive meadow on every green AND on all bare ground (Round 52: `groundSurfMat`, the
  same meadow and the same darker-blotch mottle as the parks, parks and ground are one surface; no park
  shade spread, no ground retint), an instanced tuft field near the camera on parks and bare ground, lumpy
  flat-shaded low-poly crowns with no leaf cards on any device (Round 58; `CARDS` above 0 brings them back); the PPR tree
  survey is citywide since Round 87 (150,887 packed, 106,887 drawn against 40,982: West Fairmount Park held zero trees
  before it), the wide box keeping the 80-face crown on its 3x3 chunk grid while the 101,849 trees beyond it take the
  phone's 20-face crown on an 8x8 city grid (the 80-face crown on all of them measured 18.0 M triangles a frame against
  13.4 M; since Round 167 every tree mesh frustum-culls on `fitInstSphere`'s sphere round its instances as the crown shader
  draws them, and the El's and PATCO's ties are runs of up to 500 m, `tieRuns`, culled by the frustum and never by distance: a hide past 700 m changed pixels and came out on review), `boleH` capped at 9 m so a 60-inch park oak carries its crown clear of the grass, and the woodland tint from
  PPR's parkland rings on all four far ground strips, not only the NW patch; wind in the crowns and blades, saturated palettes, rooftop
  clutter on desktop, awnings, lane paint on every road (`aLane` + `lanePatch`: a double yellow centre from
  6.5 m wide, white dashes by width, edge lines on the divided highways, nothing on service and footways),
  the typical traffic is born and retired out of sight (Round 89, Mike: the cars pop up and disappear):
  `carSpotRank` ranks a spot off the screen, merely far, or in view, `carSpawn` takes the NEAREST spot of the best
  rank so a car drives into view rather than sitting at the far edge waiting to be culled, the reconcile keeps a
  one-car deadband on BOTH sides of a run's target (the cars move between runs while the population is regulated per
  run, so every junction crossing used to cost a birth and a death, about 230 a second), retires by rank before
  distance and spends a car in view only when a run is more than four over, `CAR_MIN_LIFE` 16 s (4 s in Round 89, raised in Rounds 91 to 119) keeps a newborn off
  the retire list, and a car at a dead end turns round while it is in view instead of fading out where you can see
  it; measure with `__dbg.trafficChurn(reset)`, which counts births and deaths by cause, the age at death and how
  many of each the viewer could see;
  stored-dark asphalt lots (`LOT_COL`) with stall stripes that fade past 500 m, and every surface lot, industrial and retail yard, rail yard and apron in the city paved from `paved.b64` (`fetch_paved.py` / `pack_paved.py`, the 'Paving the lots and yards' step, `conformDrape` under the parks), and on desktop WebGL2 an HDR
  post pipeline: half-float target, ACES + sRGB composite, bloom on the sun, the glints and the cloud rims
  with the markers and labels masked out of it (`postRaw(mat, { mask: true })`), `?bloom=0` off), never its
  assets; every flat outside the core (parks, lots, aprons) is laid with `conformDrape` on the drawn ground
  mesh (`groundGrids`/`groundMeshY`), never with `drapedPoly`; since Round 167 the city-wide flats (the far ring's and the towns' roads and areas, the far ground strips, the outer districts' streets, the lots and yards, the overpass decks) go in through `addTiles`, which cuts them into `TILE_CELL` grid tiles by triangle centroid before their first upload (`tileGeometry`: every attribute, interleaved stride and upload hook kept, so no 1- or 3-byte stream and no second CPU copy), each tile frustum-culled after one unculled draw behind the veil, a run of one mesh's tiles counting once toward `flushUploads`' dozen (its point cap put big sheets at 36 to 61 m
  against a 25 m mesh and the ground rose through them); the Round 54
  key-to-fill ratio (sun 1.85, hemi 0.12 + 0.42 dayF, the Sep 8 rebalance of Round 50's 2.0 / 0.10 + 0.36) and the deep-blue zenith stand;
  the outer curtain wall uploads with `geometry(true)` (aStyle, aBase, aTint; `tests/test_vbuf.py` guards it) and reads
  terrain-relative floor datums, the Comcast towers have their own rhythms (styles 24 / 25) and the CTC a `blade` crown,
  researched landmarks never take the random penthouse or mast; the HUD is slate panels with limestone lines
  (`--panel`, `--line`, `--limestone` in style.css, the manifest and theme-color follow `--ink` 0x161a1e); a search result glides in and
  circles its spot until the first input takes flight (live buses are followed, not circled).
  The clock is never remembered: every load is Philadelphia's own time, and only a copied
  link carries a pinned clock. The two stadiums are built after the wide loop from
  `south_geometry_research.json` and light up at night; the sports complex is asphalt with
  striped stalls (`parking_south.json`), and ESPN scoreboards put a score bubble over a venue (no team logo since Round
  279: the team in words, `?placards=old` included)
  on the day of a Philadelphia game, home or away (Round 90, Mike: have the sporting events act like
  the concerts for the day of). The bubble rises at 9 am Philadelphia time on the day of the game
  (`scoreDayStart`, the same instant `ops/concerts_bake.py` bakes for a show) and stands until an
  hour past the final; before the first pitch it reads "PHI vs NYM" or "PHI at NYM" with the start
  time and wears a still bronze dot (`.lbl.score.pre`), and the banner carries Home or Away
  capitalised. Judged against REAL time, never the pinned model clock, like the concerts. A
  postponed or canceled game gets no bubble, though ESPN reports it in the same `pre` state. Ticketmaster's listings (Round 56: `ops/concerts_bake.py` bakes them
  to concerts.json on the VPS every 15 minutes, the key only ever in `/etc/philly3d/concerts.env`) put a
  concert placard over its venue from 9 am Philadelphia time on the day of the show until the show ends,
  judged by real time, never the pinned clock (the farmers' markets are the opposite, Round 76: `markets.json` from `fetch_markets.py` / `bake_markets.py`, the 34 city markets pitch striped tents in four colourways only while the MODEL clock says they are open, a pinned clock included, `marketOpenAt` in app.js, tap a tent for the card, search by name; and Round 77's `markers.json` from `fetch_markers.py` / `bake_markers.py`: the 348 PHMC historical markers as blue-and-gold posts on the sidewalk facing their street with the full text on a wide card, the 224 active Percent for Art works as plinths, both in the search index, each behind its own layer since Round 83 (Historical Markers on J, bit 4096; Public Art on O, bit 8192; `LAYER_MASK_V4` 16384 marked a fourteen-bit link; since Round 133 Bus Stops, bit 16384, off by default, Rail Stations, bit 32768, on, and Libraries and Rec Centers, bit 65536 (Round 134), off; since Round 136 the stops are Y, the stations Z and the libraries have no letter, because C is and stays descend, and a held key toggles a layer once; `LAYER_MASK_V5` 131072 marks a seventeen-bit link read first, `parseHash` keeps 262143); and Round 78's `landmarks.json` from `fetch_landmarks.py` / `bake_landmarks.py`, the city basemap's 5,932 named places in the search index only, fifteen kinds through `LM_KIND`, labels still off; and Round 79's live street closures: `ops/closures_bake.py` on the VPS trims the Streets Department's StreetSmartPHL permits and paving status to `closures.json` every 30 minutes, the page posts drums across a closed block and cones along a partial or footway closure, lays fresh asphalt strips on the season's paved blocks, empties typical traffic on a closed block (`CLOSE_TRAFFIC`), the U key and the twelfth layer bit 2048 with `LAYER_MASK_V3` 4096 marking a twelve-bit link; and Round 80's Amtrak trains on the eleventh bit 1024 and the K key: `bake_rail.py` bakes the Amtrak-operated OSM rail ways to `rail_amtrak.json`, the page draws the corridor and rides the trains along it (`railSnap`, `railWalk`, consists by route; since Round 85 the ways are stitched into chains by their shared nodes before anything is drawn, one height profile per chain with the chain ends pinned to shared node heights, a bridge-tagged or over-water run ramped between its abutments with a steel deck and piers and floored 9 m over the water only where it crosses the Schuylkill's outline, the ballast a continuous skirted ribbon on the drawn ground, and 30th Street Station's covered lower level held 7 m under the concourse plateau and reached through two open portal cuts, `RAIL_CUTS` / `railCut`, headwalls with dark mouths, the trains riding through under them; Round 87: a chain carries its tunnel and bridge flags PER SEGMENT from the way each belongs to, never combined from the endpoints of a simplified chord (the old OR turned six tunnels of 32 to 223 m in Fairmount Park into 1,130 m of undrawn holes and an AND surfaced the station's lower level mid-concourse), the shed window is `RAIL_STATION` and contains both cuts whole (the hand-typed z band cut through them and left 889 m undrawn with all eight tracks stopping 7 to 36 m short of the mouth), and `RAIL_LIFT` 0.75 stands the ballast proud of the ground instead of flush with it), `ops/amtrak_bake.py` writes `amtrak.json` every 30 s from Amtraker with the page pulling Amtraker itself when the file is stale, Amtraker credited under ODC-By; the reckoning is Round 87's: `AMTRAK_RUN` 480 s must cover the measured fix lag plus interval (at 240 the head parked for 169 s of every 224 and then teleported by 169 times its speed, which is what Mike saw), `AMTRAK_SNAP` 400 m, `adv` signed and rate-limited, the trains integrating REAL elapsed time rather than the render loop's clamped dt, the direction a world unit vector re-derived against each chain's tangent (a sign is meaningless across chains stored in opposite order), `railSnap` taking a `prefer` chain with a 1.5 m margin and `RAIL_STEP` 6 m so a consist cannot hop the parallel track 4 m away (12 to 22 per cent of a curving consist's cars did), and the direct fallback carrying the clock offset the baked path learns; Mike removed SEPTA rail in Round 20 as underground, and Amtrak is on the surface (Round 85 dropped Norfolk Southern's Harrisburg Line, 36 freight ways up the Schuylkill's east bank the name clause had matched); since Round 141 PATCO's trains cross the Ben Franklin Bridge on the same K layer, SCHEDULED, never live (PATCO publishes no positions): `patco.json` from `fetch_patco.py` / `bake_patco.py` (GTFS plus OSM track, the swap-day calendar repair), `patcoTracks()` re-seats the tracks at 17.75 m either side on the span under the walkways (raised 1.5 m for them), 'Laying the PATCO tracks' draws the approaches, the 5th Street cut and the Camden portal boxes, `updatePatco` runs each trip between its scheduled minutes, drawn only between the mouths, and the card says Timetable Position, Not Live; and Round 81's skyline lights: after dark the researched crowns flagged `theme` in `towers.json`, One and Two Liberty Place's chevron trim, City Hall's floodlit tower and the Ben Franklin Bridge's cable strings, deck nodes and tower wash glow in the night's colour, a Philadelphia game day's team colour first (Eagles, Phillies, Flyers, Sixers, regular season and postseason, home or away, ESPN's scoreboard for the day viewed), else the cause on BOMA Philadelphia's Building Illumination Calendar (`lights.json` from `fetch_lights.py` / `bake_lights.py`, inlined at build and re-baked twice a day on the VPS, the served copy taken when newer), else every element's own white; the theme follows the MODEL date like the markets, several colours are dealt across the buildings and run in bands along the bridge, every change eases 20 s, no layer bit, `?lights=<team|colour|hex|off>` pins it, the PSFS sign never takes it, and the bridge's walkways carry a lamp a panel a side on the streetlamps' material; five windows of the South Tower's south face that Mike picked (Round 137: floor index 16, bays 5 to 9 from the west, `SHT_THEMED`) glow in the night's colours dealt across them in order, the white on a plain night, through the tower glass's own room shader (`THEMED_ROOMS`, `shtWinU`, `THEME.wtgt`/`wcur`), never extra geometry, and are plain glass by day; Round 84, Mike with four photos: the Xfinity Mobile Arena lights with the skyline (a band under the roof edge, a wash on the upper wall), One and Two Liberty Place carry the neon along the sloping edges of every gable end (the nested chevrons; the eave trim unlit; One Liberty's spire white every night with a red beacon, its central bays proud of each face), the whole of City Hall is washed (the block, the mansards, every pavilion), William Penn is rebuilt from the postcard and floodlit warm, Rocky stands on the upper landing's octagonal pedestal facing Eakins Oval (Round 113, at Mike's request; Round 84 stood him at the foot of the steps), the Comcast Center's crown floors (20 m) and the top third of the CTC's blade (48 m) light in four stacked bands that take a night's several colours (the flag on a red, white and blue night; the blade's length stays white), and every tower of 120 m or more without a night accent gets one (`TALL_LIT_H` in `bake_towers.py`: a `band` on a flat parapet, a strip on a notch, 37 themed towers); Round 85, Mike with two more photos: the FMC Tower carries a light line on every floor edge of its real footprint (`led` in `towers.json`, `ledRing`), the Comcast Center's crown is an LED line proud of every crown floor on the style's own pitch over a dim wash, the CTC's fin is slender with a ladder of light bars, every one in the night's colour and the top third cycling a many-colour night, thin LED parts carry `aGain` 1.6 on the theme mesh and, on a team night, the team's stripe pair (`stripes` in `LIGHT_TEAMS`: green and white, red and white, orange and white, blue, red and white) through a second uniform bank (`uStripe0..3`, slots of 4 and up are stripe indices) while the skyline keeps the one team colour; and the river bank: a road within the Schuylkill's 40 m bank carve reads the DEM, never the carved slope (`groundMeshLandY`), no roadway sits under 1.2 m over the water, the tunnel-tagged Expressway chains draw only where they stand clear of the ground, and `bake_overpasses.py` decides over-water from the river's outline so the crossings stand 13 to 20 m up); one placard per building, the venues within 130 m each under their own
  heading (the Fillmore, the Foundry and Brooklyn Bowl are one building); the M key and the tenth layer bit; the pin lands on the roof
  from the build's `ROOF_GRID`, or on the score venues' roofs, stacking over a game there; a venue the page knows by name stands at its
  building whatever point the feed carries (`VENUE_NAMED`, Round 66: Ticketmaster's geocoder misses half the halls by up to 1.2 km).
  Every score bubble and concert placard carries an X in its upper right corner (Round 167, Mike: "The pin should not come
  back unless someone taps on the building those events are happening in"): `eventHide` keeps the event's own id in
  `localStorage philly3d.hiddenEvents` (id to the end of its day), so the bubble, tether and ball stay down through polls,
  re-renders and reloads, a dismissed game leaves no gap in the arena's stack, and a new event at the building is a new id;
  `bldgPick` asks `eventTapRestore` first (the tap's point within `EVENT_TAP_R` 60 m of a placard's spot, or a score venue's
  own `r`, at any distance a placard shows), and a tap that restores opens no property card; `__dbg.events()`.
  The Ben Franklin Bridge is Round 66's: Ben Franklin blue measured through the pipeline, the trusses over the roadway, granite portals.
  Phones: portrait shows the turn-sideways gate, the Move and Look thumb pads stay faintly
  visible in flight, and `detFarUniform` keeps lit windows alive to desktop distances, and under the resolved rooms both facade shaders draw
  `FAR_LIT_GLSL`'s room blocks at the rooms' own mean, weighted by the desktop's resolve at `FAR_K` 2.4 times the pixels (Round 157, touch only); Round 158 (Mike: the PWA still failing on load; the iPhone had not finished a session since Sep 19): WebGL memory is charged to the page on iOS, and WebKit's ANGLE Metal backend keeps a padded copy of every vertex stream whose stride or offset is not a multiple of 4 bytes, so NEVER upload a 3-byte or 1-byte stream (the chunks' normals and colours ride stride-4 interleaved buffers, style, floor and tint one `aSFT` word, road colours `rgbStride4`); measure with the WebGL audit and a GC-normalised headless run against the Sep 17 build that last worked (981 MB GPU plus copies), never Chrome's pane heap, which is mostly garbage; a touch load that finds a death waits behind a gate ('Load the City', the build held until 32 s after load so WebKit's crash window has passed) and climbs `TIER` 1 (LITE) then 2 (far ring 5 km, no far trees, traffic or roof kit); since Round 168 a Graphics strip tops the Layers panel (Smoother, Auto, Sharper; `GFX`, `gfxSet`, `GFX.hooks`, localStorage `philly3d.gfx`, never in the prefs or a link, `?gfx=` pins it): Smoother builds tier 1 at least, Sharper always tier 0 (a death in its build hands the pick back to Auto), and under Auto a death while running makes the next loads one tier lighter only until a session stands 180 s after Enter (`philly3d.tiersoft`, `philly3d.tierok`), sticky only for a second running death at that tier within 14 days (`tests/test_gfx.py`); a phone also runs the plain shadow filter, redraws
  the buses' depth pass every 12th frame, caps its pixel ratio at 1.25 with a floor of 1.0 since Round 204 (0.72 before; Rounds 72 and 74; Round 149's 2.0 / 1.0 was blamed for breaking phones and Round 153 put these back, though Round 158 later found the deaths were vertex padding and heap, not the ratio: any raise of the cap still needs a real-device test first), judged every 15 frames
  (Rounds 72 and 74) and, since Round 166 (Mike, from the TestFlight app: pixelated), lowered only where lowering buys time:
  every phone had been ending at the floor while geometry-bound (29 ms at 0.72 on his iPhone), so `dprJudge` makes each step
  (Round 204, Mike: "when flying around at night there is a sharp decline in image quality occasionally": his night beacons showed
  the one floor probe jumping 1.6 to 0.72 in a frame for 68 ms against 60 to 74 above; a phone never probes the floor, its floor is
  1.0 on every Graphics choice, and `DEV_DPR` reads the display's ratio once at boot, because the iOS app's web view reports the
  render ratio as `window.devicePixelRatio` after the page sets it)
  an A-B-A trial from Enter on (`DPR.live`), on each window's mean without its slowest fifth: three windows over 22 ms try a
  rung down, kept only if every trial window beats the lightest look at the rung before by `DPR_GAIN` 12% and, since Round 277
  on a paced phone, only if the trial rung's mean is inside `DPR_BUDGET.slow` as well (`DPR_REACH`, `?dprnight=old`: where
  neither rung reaches the pace the sharper one stays); headroom against
  the display's own interval (snapped to 60, 90, 120, 144 Hz, or 30 in Low Power Mode) or 10 s stood tries a rung up, kept
  inside 85% of the budget or at most `DPR_COST` 8% dearer; a refused step is retried only on a changed load (20%) or after
  `DPR_HOLD_MAX`, trials are `DPR_GAP` 20 s apart unless urgent (over 40 ms), a kept step holds the reverse at least 30 s,
  doubling as steps keep reversing, the first refusal from the cap probes the floor once, and a gap over 250 ms (the app in
  the background) abandons a trial; so a geometry-bound phone rests at 1.25 (three times the drawing-buffer pixels it rested
  at before, about 15 MB). The `perf` and `settled` beacons carry `dpt`, `dpm`, `dpl`, `dpv` and `dpf`; `__dbg.dpr()`;
  `tests/test_dpr_controller.py` runs the real hook against modelled devices, aims its shadow box at the camera in 300 m steps and freezes it above 600 m (Round 74). The first visit
  meets the guide (Round 60: `#guide`, eight cards on dots from `GUIDE_SLIDES`, computer and phone copy by
  `isTouch`, `localStorage philly3d.guide`), since Round 162 opened on a layer picker (Mike: users select the filters they
  want first, then the how-to: `PICK_GROUPS`, every layer once through the panel's own `layerToggles()`, saved in
  `philly3d.prefs`), and the ? button beside the camera brings the how-to back without it; every card has two type sizes,
  the title and the rest (`-webkit-text-size-adjust: 100%`, or iOS inflates the long rows in landscape), a long card
  scrolls with a fade at its foot, and the app (`IN_APP`) never shows the Install row; the touch
  primer that followed the first touch is gone. Since Round 168 (Mike, iPhone 18 Pro Max, Low Power Mode off: "blurry, pixelated, and had framerate drops") a phone
  draws at a steady pace after Enter (`PACE`: at most 30 frames a second while anything moves, 60 in Smoother, 12 once nothing
  has moved or been touched for 2.5 s; a skipped refresh makes no GL call), the resolution trials judge against that pace
  (`dprPace`) and climb a ladder from the load's 1.25 up to the Graphics choice's top (`GFX_PERF`: Auto to 1.6, Sharper 1.6 to 2.0,
  Smoother 1.0 with a 9 km haze), the far facades past max(300 m, 8 times a mesh's longest edge) write their log depth from the
  vertex stage (`VDEPTH`, touch only; overlay hosts keep fragment depth), every mesh stops receiving the key light's shadow once it is the moon's
  (Mike's call: moon shadows off after dusk, phones; `moonShadowsOff` through r149's per-object `receiveShadow` uniform, never
  `castShadow`, whose toggle recompiled every lit program: a 1 to 2 s freeze and both program sets kept), and only buildings hide pins (Mike's call: the pins' capture leaves out
  every instanced mesh, trees included, and the flats from 20 m up); the perf, settled and ten-minute late beacons carry where a
  phone's frame goes (`jp`, `jr`, `fg`, `fg95`, `sk`, `idl`, `gx`). Every card on an anchor is placed by `vehinfoAt` (Round 165, the first run in the iOS
  Simulator: the near me card lost its top in landscape), which keeps it inside the window and the safe area; the card
  scrolls past the window's height. Never write `vehinfoEl.style.transform` anywhere else.
- The page is an installable app (Round 53): `build.py` writes `manifest.webmanifest` beside it,
  `sw.js` is the network-only worker (registered over https only, caches nothing), both deploy to
  the site root, `3d-model/index.html` is the Pages redirect for `start_url` `./`, and `fitView()`
  refits the canvas from every frame (the installed window resizes during the build).
- Commit the built page with the source, then push and run `deploy_philly3d.sh` after every
  verified update without asking (Mike, Sep 5, 2026: no permission needed to deploy from here on).

## URL flags

`?dev=1` exposes `window.__dbg` (camera/fly/scene/renderer handles, `dpr()` (Round 166: the resolution ladder, the open trial, the beacon fields), `wx('storm')`, `bolt()`,
`flightTest()`, `shipTest()`, `frameOnce()`, `goFly(...)`, `goWalk(...)`, `post`, `postMats()`, `skyMat`,
`cloudDeck`, `sunLight`, `hemi`, `refreshEnv()`, `railWalk(x, z, dx, dz, dist, chain)` (Round 87: pass a chain in and read `[6]` out to prove a consist stays on one track), `trafficChurn(reset)` (Round 89: car births and deaths a second by cause, the mean and youngest age at death, and how many of each were in view), `riverCheck(step)` (Round 89: the Schuylkill's centreline against the water sheet, the one call that settles whether there are strips of land in the river), `colStats()` (per-tier means of the wall and roof colours handed to the
chunk builders, styles, OPA words and roof forms, whole tier and a band either side of York Street), `perf()` with
per-step build timings, frame-time p50/p95, `renderer.info` and heap) plus an on-screen perf
readout. `?dpr=N` pins the adaptive pixel ratio. `?wx=<preset>` pins weather
(clear, overcast, fog, drizzle, rain, downpour, storm, hail, snow, blizzard, sleet) and, alone,
pins the air at Good. `?aqi=<n|good|moderate|usg|unhealthy|veryunhealthy|hazardous>` pins the
air quality (Round 75: the live PM2.5 scales the clear-air distances and tints a smoke day;
`__dbg.aqi(n)`, `__dbg.aqiState()`).
`?real=0` is the Cities: Skylines palette Round 185 replaced (and with it the old 0.8 gable lottery, the flat roofs' generated surfaces, the yards and the mid-rise walls), `?ao=0` the realistic look without its occlusion, `?ao=show` the occlusion alone, `?midskin=0` the mid-rise walls off (`__dbg.real()` holds the uniforms; `roof.uRoofDbg` paints the roof kinds). `?sfart=0` keeps the old storefront boxes and the painted shop floors under the realistic look (Round 189), `?signs=0` blanks the storefronts' name boards (`__dbg.sf()`, `__dbg.sf(r)` the panels within r metres). `?townart=0` puts the buildings round City Hall back on the cladding lottery (Round 198: their own facades from `tower_art.json`, `__dbg.towerArt()`; the research's towers.json fixes stay under REAL). `?streetpush=0` leaves the trees and poles where the surveys put them, on the drawn asphalt as often as not (Round 206: `streetPush` moves them to their kerb; `__dbg.streetCheck()` counts what stands on a street, by tier). `?busyield=0` puts the buses back on the centreline with no traffic yielding to them (Round 207: `__dbg.busClips()` counts the cars inside a bus, `__dbg.closedCars()` the cars on a closed run, `__dbg.perf().capPortals` the clearance under the I-95 deck). `?buslane=old` keeps Round 207's bus offset (Round 251, Mike: "is it possible to not have the busses clip parked cars? Can the bus always stay in the lane closest to it's real world position?": a bus within `NEAR_R` + 200 m snaps to the traffic run's own lanes, `busRunSnap` over a typed index built behind the veil, `busLaneOf` the lane nearest its fix with a hold, a two-way street's own side, clear of a parked row by the widest car and `BUS_LANE_AIR`, then `busLaneDodge` against the cars as drawn, `PARKED_HIT`; and a street with a SEPTA stop parks no car a bus would touch round a bend, `parkedBusClear`); `?parkslant=0` parks the cars inside a street that meets theirs at under 30 degrees again (`parkedInSlant`, its candidates from `parkedJunctions`' own scan); `__dbg.busLanes()`, `__dbg.busParkSurvey({ x, z, r, step, jit, busOnly })`, `__dbg.busAt(x, z, heading)`, `__dbg.parkSlant()`. `?grasswalk=0` lets the grass tufts back onto the paving (Round 251, Mike: "grass is coming through the sidewalk. Can we clean that up everywhere?": every sample asks `grassPaved`, a drawn street of any tier to its edge, a walk or path, `walkAt` over the core's sidewalks, footways and pedestrian streets and the outer tiers' class 6, or an outer sidewalk ring; `__dbg.grassCheck()`). Without the planar mirror (a phone) the river's night lights are streaks laid on the water (Round 208, `MIRL`, `__dbg.mirLights()`). `?logdepth=0` is the depth-buffer escape hatch. `?tiles=0` draws the Round 167 tiled flats whole (the A/B for a seam or a draw-call question). `?vdepth=0` keeps every facade on fragment depth and `?vdepth=<m>` sets the near line on any device (Round 168; `__dbg.vdepth()`); `?gfx=smoother|auto|sharper` pins the Graphics choice without saving it (Round 168).
The realism pass (Round 188) adds: `?ap=0` (no aerial perspective), `?clouds3d=0|1` (the desktop cloud volumes refused or
forced), `?refl=0` (no planar river mirror), `?shadowwide=0` (no far shadow map), `?bloomwide=0` (the old tight bloom),
`?walls=plain` / `?pitched=plain` (no generated wall or pitched-roof materials), `?streets=plain` (no generated street
textures), `?vart=0` (the old box vehicles), `?parked=0`, `?furniture=0`, `?carpools=0`, `?woods=0`, `?vegtex=<n>` (pins the
texture-unit limit) and `?canopy=show`; probes `__dbg.gpu()`, `pickAt(px, py)`, `keyLight(f)`, `clouds3d()`, `facade()`,
`fronts()`, `veg()`, `water()`, `vehicles()`, `lampNear()`, `lampReal(k)`, `lampAt(x, z)`, and after the first frame
`wxTune({...})` and `wxFx()`.
`?gpumem=0` turns the page's GPU-byte accounting off (Round 220 gave it to every phone and to a computer behind `?gpumem=1`; since Round 229 it is on for every device: `gb`, `gbp`, `gbw`, `gbm` on every beacon with `gbs`, the buffers, textures, renderbuffers and attached textures apart, and `gbf`, the geometry by family; `__dbg.gpuMem()`, `__dbg.PERF.families()`, `__dbg.PERF.gpuAtt()`, a floor), `?gput=0` turns the GPU pass timer off (on by default in a desktop post-pipeline session, sampled 30 frames in 300, continuous under `?dev`; `gt` and the pass counters on the perf beacons, `__dbg.PERF.gput()`); `__dbg.beaconQuery(st)` previews a beacon's URL, `__dbg.stepExtra(name)` a step's phases, `__dbg.staged()` what is still staged for the first frame.
`?banks=0` puts the Schuylkill's banks back as they were before Round 222 (the Delaware's quad over the corridor, the old floor, every tree, pole, post, stop and dock on the DEM); `__dbg.bankCheck(step)` counts the bank drawn as water and anything off the drawn ground or in the river (all 0 since Round 222).
The realism round two (Round 223) adds, each on by default under REAL: `?roofs16=0` (the flat roofs' sixteen surfaces back to Round 185's four; `__dbg.PERF.roofs(2)` paints the variants), `?cirrus=0` (no cirrus from `WX.high`; `?wx=cirrus` pins a clear deck under 60% high cloud, `__dbg.cirrus(k)` pins the amount), `?rivercity=0` (a phone's river back to the sky alone; `__dbg.riverCity()`), `?shadowbias=0` (the old fixed shadow biases; `__dbg.shadowBias(d, n)`), `?wind1=0` (the fixed sway in place of the live wind; `__dbg.wind(spd)`), `?snow2=0` (no ruts, caps or snow picture), `?wear=0` (no worn earth or kerb dust) and `?blades=0` (no blade signs; `?signs=0` blanks them with the boards).
`?moshulu=0` draws the old Moshulu and her old berth (Round 195: the remodel, her slip open to the river and the promenade strip
broken there); `__dbg.moshulu()` reports her level, triangles, ribbons, bulbs and art, `__dbg.moshuluU` holds her uniforms.
`?rkcheck=0` leaves out the `?dev` roof-mask self-check for a timing run (Round 225; see The staged plan).
`?carscale=<k>` draws every car at k of its real size (Round 233: `CAR_K`, 0.88 under REAL, 1 the real sizes, `?real=0` keeps them), `?parked=old` keeps Round 188's parking rules, `?parkboth=<0..1>` (the share of narrow one-way blocks that park both kerbs, 1 by Mike's pick) and `?parkfill=<k>` (the block fills' multiplier, 1.25 by his pick; `?parkboth=0.6&parkfill=1` is the plan's lighter column) are the knobs, never saved; `__dbg.parkedAt(x, z, r)` lists the streets round a point and how each parks (since Round 236 with `med`, each kerb's share a median takes and its nearest gap), `__dbg.vehicles()` carries `carK` and `park2`. `?parkmid=1` parks the inner kerbs of divided streets again (Round 236, Mike: "Parked cars in the middle of city streets is not [natural]": `parkedOnMedian` takes a kerb with another drawn street, never a motorway, alongside it within 6 m, or a one-way street's left kerb with one of its class or bigger within 14 m); `__dbg.parkMedian(step)` surveys every kerb that parks. `?parkjx=0` parks through junctions again (Round 240, Mike: "I am still seeing lots of parked cars blocking intersections": `parkedJunctions` finds the drawn streets that cross a run, its middle included, and a car parks only 6 m clear of their kerb lines, `parkedCarClear` the backstop for a street that never meets the run's centre line; `__dbg.parkJunctions()` counts the slots in a junction or on its zebra citywide with and without, `__dbg.parkJxRun(ri)` one run's crossings). No street name lies in a junction (Round 241, Mike: "i dont want that to happen in any intersection"): `bake_street_labels.py` slides each along its street, else letters it at 0.75, 0.6 or 0.45 of its height (label classes + 3, + 6, + 9, `STREET_TEXT_HEIGHT`), else drops it, and keeps the names in their shipped order so `street_sdf.json` stays aligned; `test_audits.test_street_labels_keep_out_of_junctions`. `?broadmed=0` draws South Broad from Washington to Oregon as Round 236 left it (Round 238, Mike: "Draw the median on South Broad so the cars come back": `broadMedianFit` finds its two carriageways by place, `broadMedLane` paints each from a flush median's double yellow, `broadMedianDraw` lays the median as its own strip in the wide streets' mesh, nose to nose at every crossing, and `BROAD_SLOTS` parks a row down it; `?parkmid=1` turns it off too); `__dbg.PERF.broadMed` reports the fit.
`?signals=old` keeps the old signal poles (Round 239, Mike: "remodel those to be the ones that hang over the street"):
the signals are Philadelphia mast arms from `furnJunctions` / `furnJunction` (the approach nodes merged into one junction,
each street a strip at its DRAWN width from the road grid, a divided street's other carriageway found as its twin), every
pole checked by `streetPush` and `furnMedian` (no pole on a street or a median: `__dbg.signals('survey')` must read
`inRoad` 0 and `inMed` 0); a new kind of furniture goes on the END of `FURN_KINDS`, whose index is each row's kind.
`?streetfloor=clean|old` (Round 243, Mike: the ground floor of large buildings "is not good"; never saved): the street floors made again; `clean` (Round 244's default): the ragged window masks as whole panes, data only; `lit`, the default since Round 265: clean plus four big-building floors with clear glass onto a lit lobby and a shader variant (their phone twins in `art/astc-floors/`); `old` the speckled masks (`street_floor_art.json`, `bake_street_floors.py`, `streetFloorBases`; `__dbg.fronts().streetFloor`, `__dbg.fronts().floorsNear(x, z, r, base)`).
Round 246's concert and game placards (a scoreboard card with the team's colour, a status pill, a roof ring and a live ripple; no new program, every rule under `.pn`; `tests/test_placards_new.py`) are the default since Round 254 (Mike's pick from the side by side, Nov 18: "New cards everywhere"); `?placards=old` keeps the old bubbles and placards.
Stage 2's first view by day (Round 252), on by default since Mike's pick (Nov 13: "The shader updates look great, wrap that into the next deploy"): each flat roof whose colour is the orthophoto's sample takes its kind (tar, gravel, silver, white) by that sample and every unsampled roof is dealt at the photographs' shares (the cap's floor byte carries the mark, `ROOF_SAMPLED`, 2 after the far ring's lift; `uRoofPick`), each tier's kinds held to the old mean (`uRoofHold`, per tier: one scale would open a seam at York Street); `?roofpick=photo` the paler pick without the hold, `?roofpick=0` the old lottery. The far ring's merged strips take their measured forms (`pack_city.py`'s `strip_form` packs them as 5, 6, 7, the page's `FAR_FORM_OF`; `?farforms=0` reads them as the lottery's 0; the inputs have drifted since the Sep 17 pack, so city.b64 took them through `pack_city.py --against <the old city.b64>`, which writes the old file again with only matched strips' roof words changed: never a plain repack). The far map's switch is at 360 m so the entry orbit's shadows are the near map's (`?orbitsh=0` the old 250).
Stage 2's night and winter (Round 252), Mike's picks from page two (Nov 13, https://claude.ai/artifact/9ZXdfhaYjJmJGvNS3BfiB1): the house fronts' rooms follow the clock (`frOccU`, `?frontclock=0` the old fixed 0.36), the snow lies while the feed's `snow_depth` says it does (`WX.snowDepth`; the crowns, cards, sky and fog take the falling term, `wxSurfU.uSnowFall`; `?wx=snowday` is the day after a storm, `?snowlies=0` melts it at once), and the Art Museum (wash sheets in their own colour, slot -1, which takes no theme slot), Independence Hall (`uTvFlood` in tvMat) and Founder's Hall (the family part `gc-flood`) are floodlit (`?floods=0` dark). He kept the offices' scattered rooms: `?litfloors=1` lights them by the floor (`uLitFl` in roomLight; the fronts, skins and town strips bind it through `occFixBind`), off. Two more on page two, on by default since his pick (Nov 13): door lamps and shop light (`?doorlamps=0` refuses: a lamp's pool at about three doors in five of the house fronts whose picture has a door, and a pool before every storefront open by its own hours, `sfOpenAt`; one small Points of their own on the splats' material, `LAMPDYN`, drawn into the near lamp map only, never the far one, and no point of light; `__dbg.doorLamps()`) and the weathered tile skins (`?skinwx=0` refuses: the tile skins' wall share weathered, every term about zero mean, faded by the footprint; `SKIN_WX_U`; the town strips untouched). A test harness that cuts app.js into Node must stub each switch it meets.
`?glowfall=<p>` sets the power a phone's far lamp glow fades by past its point size's floor (Round 253, Mike: "The lights all bunch up on mobile to just look white": 1.2 by default on a touch device, `GLOW_FALL`, `uGlowFall`; `?glowfall=0` the old law, where every far lamp kept its whole light and the far city summed to a clipped white band on a phone; a computer is untouched).
The soft pin gate is the default since Round 263 (Round 262, Mike: "pins can flash based upon showing them or not when structures are in their way"; his pick, Nov 19: "Yes, make it default"; `?pinsoft=0` keeps Round 252's gate and its shader text): the gate draws each instanced pin at the share of a tent two image pixels each way round its tip that lies behind it (`pinOccSoftOne`), averaged with the image before when that one is at most two frames older (`uPinOccPrev`, `pinGateSync`), eased through a ramp (`PIN_GATE.soft`: foot 0.02, head 0.35, blend 0 both ways, half width 2); a tip covered over the whole tent still hides at once and a tip past the near image keeps the two-image rule; the CPU reads the same measure with a dead zone (`pinOccAnswerSoft`, `PIN_SOFT_CPU` hide 0.1, show 0.6; 2 in between changes nothing in `pinOccStep`); `__dbg.pinSoft({ lo, hi, blend, r, hide, show })` tunes it live with no compile, `__dbg.pinGate().soft` names the blended image; measure with the capture skill's `pin_flash.mjs` (flashes, jolts, through, throughDeep) and check the shader with `tests/pin_gate_gpu.html` (`?pinsoft=0` runs the old gate's checks).
Buildings hide a pin only within a tenth of a mile since Round 284 (Mike, Dec 5: "It is still having pins show up and disappear too quickly. Only hide the pins behind buildings when they are within .1 miles"; `?pinline=0` keeps Round 282's rule at every distance; Round 202 did this on Oct 15 and Round 204 reversed it at his word on Oct 16, so it stays until he says otherwise). `PIN_HIDE_R` 160.934 m from the eye, the straight line. Past it the gate draws the pin (`pinOccPast` at the top of every gate's `pinOccGate()`, the line in `uPinOccReach.w`, 0 under the hatch: the eye-space tip through `modelViewMatrix`, since r149 hands a MeshBasicMaterial no `cameraPosition`), the CPU's judge shows it at once and at full (`pinOccJudge`'s far branch through `pinPast`; one hidden up close that the eye backs away from eases in over `PIN_FADE`; crossing in, a pin keeps its state until Round 282's rules hide it), a placard or a score bubble shows (`pinBlocked`) and a tap takes it (`pinGateShows`). The images are drawn only while a placard asks or a tip in view stands within `PIN_OCC_PREP` 300 m (`PIN_OCC.close`, so an image already holds a pin when it crosses the line) and reach only those tips (the first image included, which reached 30 km); a tap on a thing with no gate (a bus, a post, a tree) that the images cannot answer asks the building tap's one-pixel render at the thing's OWN pixel, never the tap's (`bldgCovers`; a tap beside a bus finds the road in front of it), through `pinGateCovers(x, y, z, null)`. `__dbg.pinGate().line`, `__dbg.pinOcc()` (`line`, `prep`, `close`); `pin_flash.mjs` splits its counts at the tenth of a mile on every build (`throughNear`, `farThrough`, `flashNear`, `pulsesNear`, `togglesNear`, `throughDeepNear`, `placardThroughNear`) and carries `cpuMs`; `tests/test_pin_fade.py`'s `PinPolicyLine` runs every flight under it, `tests/pin_gate_gpu.html` checks the line in every gate.
The whole pin gate is the default since Round 282 (Mike, Dec 4, an iPhone recording of a slow night flight: the pins "still showing up and disappearing rapidly"; `?pinwhole=0` keeps Round 263's soft gate, its shader text and its CPU rules, `?pinsoft=0` Round 252's): the soft gate's drawn size followed a share that differs in every image at a roofline, so a pin by an edge shrank and grew several times a second, which reads as flashing. Now no pin is ever drawn at a part of its size. The gate (`PIN_GATE_WHOLE_GLSL`, `pinOccDeepOne`) hides a tip at once only when every image pixel whose centre lies within `uPinOccWhole.x` (2) of its exact point is covered, and, while an image of its kind a frame or two older is bound (`uPinOccPrev`), only when that one has no clear pixel within `uPinOccWhole.z` (1.5) either (`uPinOccWhole.y` 1 asks it); a tip past the near image keeps the two-image rule. A tip at an edge is the CPU's alone: `pinOccStep` under `PIN_WHOLE` hides a shown pin on `PIN_WHOLE_CPU.hide` (2) covered images in a row or once its covered answers have stood `hold` 0.25 s, shows a pin hidden as covered on `show` (2) clear images in a row past `dwell` 0.2 s since its last covered one (a dead-zone answer resets that run), shows a pin new in view on its first clear image, and still hides unknown at once; the answers come from the soft measure with a wider dead zone (`PIN_WHOLE_SOFT` hide 0.35, show 0.95; `PIN_SOFT_CPU` takes them only under `PIN_WHOLE`). The state's two new arrays (`cov`, `covT`) ride `PIN_CARRY_KEYS`. `__dbg.pinWhole({ r, confirm, rp, hide, hold, show, dwell })` tunes it live with no compile, `__dbg.pinGate().whole` reads it; `pin_flash.mjs` now prints `pulses` (a drawn size reversing by 0.2 or more), `toggles` and `tdWhy` beside flashes, jolts, through and throughDeep, and `tests/pin_gate_gpu.html` checks the gate against a twin of its deep test, alone and with the image before (`tests/test_pin_gate.py`, `tests/test_pin_fade.py`'s `PinPolicyWhole`).
`?walls=quads` keeps today's walls (Round 270, Stage 4, Mike: "Start the walls": on a touch device with WebGL 2 every wall of the outer districts, the far ring and the towns is a 48-byte record in an RGBA32F texture beside its chunk, `WallRecs`, drawn by one shared index with no vertex stream through `WALLS.mat`, cityMat's twin; `?walls=pull` on a computer): an attribute the facade's vertex stage reads must be made by `wallPullText` too, bytes become floats only through its tables (`uWpUn`, `uWpSn`: a shader's own division is a float step off GL's conversion, and the facade hashes its inputs into per-building looks), a wall written into a cityMat chunk goes through `ch.wr`, an override that draws the city takes `wallPullOvU` and `WALL_PULL_OV` (the pins' and the tap's `pinOccMat`, pickAt), a mesh holds at most 16,383 walls (the restart index), and no outer mesh is disposed (the index is shared); `__dbg.wallPull()`, `?wallcheck=1` with `__dbg.wallPullCheck(i)` (the attributes pulled against quads on the GPU), `wp` on the run beacons, `tests/test_wall_pull.py`. Since Round 271 the tier rules are at version 3 (`TIER_VER_KEY`): its first load forgot every crash tier saved before the pulled walls; a later change that makes the full city lighter again may bump it the same way, and `tests/test_recovery.py`'s current device carries the version. Since Round 272 the flats go to the GPU welded (`weldGeometry`, opt in after mergeColored or mergeWater: the lots, yards, both tiers' areas, the sports complex's sheets, the water sheets, the decks keyed on their packed normal bytes): only vertices identical to the bit share, so a welded mesh draws what its soup drew; never weld inside mergeColored itself (a few callers walk its output as triples), and a new big soup of flats should take the weld too; `__dbg.PERF.weld`, `tests/test_weld.py`. Since Round 274 a phone
takes the buildings' shadows outside the core with no depth pass (`BSH`, `?bshadow=0`, `__dbg.bshadow(x, z)`): the CPU sweeps a
6 km window of the flight's walls along the sun in 3 ms slices, each cell's incoming shadow ceiling in HIT's byte scale, into
one R8 texture drawn into the canopy map's blue channel (the trees keep red and green under their MAX blend: never write blue
there for anything else), read by every flat through `canopyPatch` and by the facade program through `bshFacadePatch` (a roof
over itself, a sun-facing wall 2.5 m in front); a computer's shader text is untouched (`tests/test_bshadow.py`), and a new
building loop's `hitNote` is also its shadow. Since Round 275 the street lettering's fit skips a ground drape or a pavement
intersection only where an exact bound says it cannot lift the label (`groundMaxIn`, `LF_EPS`; never where the drape could
fall back, whose float noise the fit's `lift > 0` turns into its 5 mm nudge): `?labelfit=old` runs every walk, and under `?dev`
`PERF.streetLabels.hash` must read the same both ways on both paths (`tests/test_label_fit.py`). Since Round 276 the fit is kept in
IndexedDB ('philly3d' 'kv' 'labels', `LMEMO`, keyed by build.py's `BUILD_ID`, the device kind, `TIER` and `GFX.pick`) and
reused with every 50th name refitted and checked to the bit; a query flag that shapes the city must stay off its allow-list,
`?memo=0` refuses, and anything else a device keeps goes into privacy.html's "What stays on your device" (`tests/test_label_memo.py`).
A hatch that shapes nothing a label is fitted to goes ON that list (`LMEMO_ON`; Round 277 put its own there: `credit`, `abtrial`,
`aniso`, `bshgrid`, `buslamps`, `cloudsh`, `dprnight`, `hud`, `lampnear`, `pinslop`, `sfslot`, `shot`, `shradius`; Round 282 `pinwhole`; Round 284 `pinline`; Round 279 a link's
campaign tags, `utm_*`, which stand on the site's address while the list is read, and the click identifiers `CLICK_ID` names,
both on a second, case-blind test of their own), or a load with the hatch loses its kept fit (`lm` 0) and no longer gives back
the page as it was; the test pins the list.
The walking people are on by default since Round 265 (Mike: "Incorporate walkers"), refused at tier 2; `?people=0` turns them off, `?people=1` and `?people=sharp` read as on; `__dbg.people()`, `__dbg.people(false)`, `__dbg.peopleAt(t)`, `__dbg.peopleTune({...})` (`ward` pins a wardrobe).
`?busturn=old` faces a SEPTA bus along the nearest street whatever its way (Round 266: `septaSnapRoad` takes the fix's travel and tolls a street across it `SEPTA_SNAP_TURN` 8 m, so a bus driving straight through a junction no longer swings toward the cross street; every other caller passes no heading, `tests/test_bus_turn.py`). `?subway=0` builds no subway station (Round 267, Mike: every underground L, B and PATCO station: `subway.json` from `bake_subway.py`, the entrances as stair wells on the sidewalk with line signs, a pin a station on the Rail Stations layer, the card's next trains from the timetable by the model clock, never live; `__dbg.subway()`). `?bbsign=0` hangs no Bookbinders blade sign (Round 268: 125 Walnut's east corner, lit with the lamps; Round 269 models its lobster, `bbLobsterGeom`).
Stage 1's second batch (Round 229) adds: `?veilcity=1` (on by default on a computer since Round 234, Mike's pick; `?veilcity=0` turns it off and a touch device takes it only with `?veilcity=1`: every flush behind the veil is presented, so the veil shows the city rising; `__dbg.PERF.veilCity`), `?cold=<n>` (a cold load on demand, n of 1 or more, without `?dev` too: every fragment shader is salted so the browser's and the system's shader caches miss; take a new n for each cold run, since the same n twice is a cold then a warm load of the same programs; each run leaves about 200 programs in those caches; it beacons `cs`; `__dbg.PERF.salt`), `?coldms=<n>` (the median program's ms over which a load reads cold, 60 by default; 0 reads every load cold, which keeps the link timers through the first frame and runs the link probe) and `?probe=1|0` (the link probe forced on any load, or refused; left alone it runs on a load that reads cold, once a device and build, once a week in the app; `pp` and `ppk` on the ready beacon, `__dbg.PERF.linkProbe(o)`, `__dbg.PERF.lp.last`). None of the three is saved and Copy Link strips them. `tests/prelink_gpu.html?n=8` (add `&ext=1` for the extension's rows) is the scratch page that runs the same probe over eight programs on a built page staged outside Dropbox and prints the table. Probes: `__dbg.PERF.wxHook` (`over` must read 0) and `PERF.prog` (`f1`; under `?dev` `lost`, which must be empty), `PERF.lit`, `PERF.enterBy` and `PERF.enterTimer` (the Enter button), `PERF.link`, `PERF.meas` and `PERF.programs()` (the link timers and round two's facts), `__dbg.colStats().wideColK` (111,992, the count a repack of wide.b64 must leave as it was).

Round 277 (Dec 2: the phone plan's Step 0, the free half of its Batch 1 and the Foundation's F2; JavaScript, CSS and data only, no shader text, hook or program key) adds the flags below. None is saved, and each look is on by default with the flag as its hatch. A parity capture against a build from before Round 277 needs `aniso=old&bshgrid=old&shradius=1&sfslot=half&cloudsh=old&buslamps=0&credit=0&hud=old` on a phone and `aniso=old&cloudsh=old&buslamps=0&credit=0` on a computer.
- `?dprnight=old` keeps a paced phone's step down on its 12% alone (Mike in Round 204: "when flying around at night there is a sharp decline in image quality occasionally"; his night beacons read 74 ms at 1.6 and 60 at 1.25, a step that bought 19% of the frame, cost 39% of the pixels and left neither rung at 30 frames a second). `dprJudge` keeps a step down on a paced phone only when the trial rung's mean also reaches the pace (`DPR_BUDGET.slow`, 43.3 ms at a 30 pace; `DPR_REACH`, whose `paced` is set by `dprPace`, which is `PACE.on`): where both rungs miss it the sharper one stays, the refusal held as any refused step down's (`holdDn`, `rejBase`), and a computer is judged as before. `__dbg.PERF.dprReach` reads `{ on, paced, n }` (n: the steps only this rule refused); on the device `dpt`'s first number, `dpm`, `dpl` and `dpf` show it (`tests/test_dpr_controller.py`). The step up's rule is unchanged, so a phone that enters at night stays on Auto's 1.25, and a phone goes one rung at a time, so a rung between that misses the pace holds it above a floor that would reach it. There is no smoothness floor under it: a phone no rung of which reaches the pace keeps the rung it stands on.
- `?aniso=old` puts every texture's anisotropy back to Round 276's (sampler state alone, 0 MB): a phone's water (the wave slopes, the pier deck, the foam), venue art and shopfront picture and mask go to 8 (4 before, the venues' 2; a computer keeps its own); on every device each facade mask takes its picture's 8 (the house fronts', the tower tiles', the street floors', the town atlas's: 1 before, so at a slant the lit rooms bled round each pane) and the ground plane goes to 16 (`streetTex`, the ground art, `vegTex`, the flat and the pitched roofs' atlases: 8 before; the hardware's limit clamps it). Set these levels only through `anisoSet(tex, name, now, was)`, and before the texture's first upload: three hands a sampler its anisotropy at upload, and a render target's when it first binds it. The lamps' near pools are the case that shows it: their level is set after the status check that binds the half-float target, so the GPU has never had it; the review left that as it was (their 8 moved 54 to 211 of a phone's 1.08 million pixels at night), and `?aniso=pools` sets it before the bind. `anisoLive('old' | 'new' | 'pools'[, a RegExp on the names])` sets the GPU's levels on a running page, each arm the GPU as that boot leaves it, by one `texParameterf` a texture through three's own binding: no upload, no compile, nothing that waits, so it is the switch the cost trial takes (`aniso`, first in the long press's queue; `?abtrial=anisopools` prices the pools). Its cost on an iPhone is not known until that trial reports; on the Mac it is not resolvable from zero. `__dbg.aniso()` lists each texture's level, its old one and what three last gave the GPU, and `__dbg.aniso('old')`, `('new')` and `('pools')` set an arm first; `tests/test_aniso.py`. The trees', the people's and the pins' atlases and City Hall's own mask (it cuts the balustrade) are left as they were. By day the change is a few hundred pixels from Spruce Street; it shows after dark, in the lit windows of a wall seen at a slant.
- The constants (`__dbg.PERF.consts()` reports all five as the load holds them): `?cloudsh=old` puts the cloud shadows back under a cloudless sky (under REAL the shade's strength is times `cloudShRamp`, the live cover from 0.003 to 0.03, so a clear sky's is 0 and `cloudShade` returns before its noise; `?wx=clear` carries 8% cover and does not change; `__dbg.PERF.cloudSh(k)` pins the ramp for an A/B, `null` lets it go); `?bshgrid=old` keeps a phone's canopy map at 4000 m (4096 m since: 4 m a texel, HIT's own cell, so the swept building shadows land cell for texel, and `__dbg.PERF.bshGrid()` must read `exact` equal to `n` and `worst` 0); `?shradius=1` keeps a phone's near shadow filter at three's radius (1.25 since, `SH_RADIUS`; `?shradius=<n>` tries another; a computer's soft filter and `?real=0` keep 1; it shows only where a phone's surfaces take the real map, the core under Auto); `?sfslot=half` keeps a full-tier phone's shop-name slots at 256 by 32 (512 by 64 since, in its four rows, 0.5 MB more; tiers 1 and 2 keep the half slots, `SF_SLOT_HALF`, because the plan adds no megabytes to the lighter tiers). The fifth was tried and left off: a phone's near lamp map stays 256 px over 400 m, because at 512 px (`?lampnear=512`, 2.0 MB more) the night captures moved by a level or two and by nothing an eye finds, a lantern's pool being four texels across already. Do not raise it without a device reading that shows a gain, and never by tier (Round 218: no tier word in the lamp maps' constants, `tests/test_phone_lamps.py`; `tests/test_r277_consts.py`).
- `?hud=old` is the phone's HUD as it was. The type floor, the 44 px targets and the hairlines are one block at the foot of style.css under `@media (pointer: coarse)` and `body.hud2`, a class template.html's second script sets before the first paint unless the flag is there (the first is Round 279's landing routing) (app.js reads the same flag once, `HUD_NEW`, and keeps the class true); nothing above that block changed. What a placard says and every numeral stand at 10 px at least, tracked capitals at 9, the bar's buttons and the Layers panel's foot buttons at 44 px, an unseen 44 by 44 box on the card's X and a placard's X, and the panels' edges and the rules between rows at `0.5px` (one device pixel on a phone; whatever is pressed keeps its 1px outline). The card's box lies 20 px into the text's column, so a link or a button in the card's body stands over it (`#vehinfoBody a, #vehinfoBody button`: `position: relative; z-index: 1`) and only bare text gives way to the X: never raise the X itself, its box rises with it. A font size under 10 px added to style.css must join `tests/test_hud_phone.py`'s table. On a touch device every DOM label and the card land on a whole device pixel (`lblAt`, `hudPx`, by `DEV_DPR`; a computer and the hatch keep the tenth of a pixel): place a label only through `lblAt` (it measures a label once, and one with no box again only every `LBL_AGAIN`-th placing), the card only through `vehinfoAt`. The app's launch screen and splash are the page's ink, `#161a1e` (`SPLASH_INK` in `app/scripts/make-assets.py`; the icons keep `#171512`). `render.mjs --dsf <k>` gives a capture the phone's own device ratio under `--touch` by starting Chrome at that scale (an emulated ratio computes a `0.5px` border as 1px).
- `?pinslop=0` takes away the finger slop (touch only): a tap the ray finds nothing under takes the nearest shown pin whose badge on the screen lies within `PIN_SLOP` 14 CSS px (`pinSlopHit`), asked before the forgiving reach, the forest and the building. Shown is exactly what a tap on the badge asks (`pickPinHit`): `aPinVis` at a half or more and `pinGateShows` at its tip, and never the tap's ray, because a pin carrying `aPinVis` is drawn whole over a nearer building on the gate's answer and the ray refuses pins that stand drawn. `__dbg.PERF.pinSlop(x, y)` lists the badges and the pin a tap there takes by slop, and the capture skill's `scripts/pin_taps.js` taps every shown marker pin on its badge and 8 px off it at 54 eyes: `refused` and `other` must read 0. The sheet follows the pointer (`pointer: coarse`) and the placement and the slop follow `isTouch`.
- `?credit=0` never shows the on-screen credit (`#creditchip`, the hard constraint above); the flag is read once at boot (`CREDIT_ON`) and Copy Link strips it. `__dbg.credit()` is the chip's state (hung on `__dbg` at Enter), `__dbg.credit('show', ms)` shows it again for a capture and `__dbg.credit('fold')` folds it; `tests/test_credit_chip.py`.
- `?shot=1x` saves the single frame as before: where no post pipeline composites the frame (every phone, a computer under `?bloom=0`) Save a Picture is 2 by 2 tiles of it, 3058 by 1408 from Mike's 1529 by 704 canvas. `shotPicture` draws the frame once as before, then `shotTiled` only DRAWS it again, once a tile, with the whole picture's viewport laid over the drawing buffer (`renderer.setViewport`, `shotTiles`) and once more to put the frame back; never `camera.setViewOffset` or a `frame()` a tile (tried: the pins' state read each part view as a turn of the eye, every pin of the skyline view went and one was cut in half at a tile's edge). Nothing is stepped between tiles. Tiles are asked for BEFORE the frame, by the hatch and the post pipeline alone and never by the size (a resize can land in that very frame: `fitView` is `frame()`'s first line), the frame so asked draws the pins a complete image at its own eye, and only a frame asked for tiles is tiled; `shotScale` makes every size held in pixels twice as large by value (the PointsMaterials' sizes, the drawing buffer's size as the programs hold it; `shotCloud` moves the cloud deck's aircraft rectangles), all put back: a new value handed to a program from the drawing buffer's size or the pixel ratio must join `shotScale`, and `shotDraw` must follow `frame()`'s draw lines (`tests/test_shot_tiles.py` fails otherwise). A computer's post pipeline keeps the single frame (its bloom and occlusion are made from each frame's own pixels), as does a picture over 3840 by 2160 pixels or wider or taller than the largest viewport the context takes (`SHOT_VP`: `MAX_VIEWPORT_DIMS`, asked once beside the renderer and never by a picture, because GL cuts a larger viewport down with no error). `__dbg.PERF.shot({ url, n, now })` makes a picture and reports it (`draws` must read 5); the capture skill's `shot.mjs` takes it three ways at one frame clock and `shot_seam.py` measures it.
- `?buslamps=0` takes the head and tail lamps off the live SEPTA buses and trolleys: two head and two tail points on every drawn vehicle's front and rear faces where its livery paints them (`BUS_LAMP_AT`, 5 cm proud of the face, each seen only from the side it faces, in the cars' lamp colours and sizes, lit by the lamps' photocell); a set of their own (`BUS_LAMPS`, `vLampPoints` in its small-lens mode, at every tier and never the cars' `CARLAMP`), made in 'Rolling out the SEPTA fleet' and drawn empty until Enter lights, so its program and the mirror's twin link behind the veil; only where the vehicles wear their liveries, so `?real=0` and `?vart=0` have none. `__dbg.busLamps()` gives count, cap, `off` (the farthest a lamp sits from its place on its own vehicle's matrix, 0) and `aim` (1); `__dbg.busAt(x, z, heading, route)` parks a test vehicle of its route's kind, 'G1' a trolley. `BUS_LAMP_AT` was measured on the transit atlas: a new livery picture means measuring it again (`tests/test_bus_lamps.py`).
- `?abtrial=<switch>[,<switch>]` runs an A-B-A cost trial of those switches (`ABTRIAL`, beside the pace in app.js; nothing on an iPhone can time the GPU, so a look's cost is read as the change in the frame interval). A queue waits for Enter plus 20 s and a still eye (3 s with no input and no motion), then pins the ratio (`DPR.pinned`), lifts the pace, asks for a screen wake lock and draws, per switch, a null pair and nine alternating windows of 40 frames with 4 more left out before each: today's state (A) against the switch's other state (B). Two things it changes are not put back: the attract circle (or a search result's) is ended as a first touch ends it, and an open panel is closed. The app's way in is a 1.5 s press on the word Graphics in the Layers panel, which closes the panel and runs `ABTRIAL_QUEUE` (null, forest, lips, aniso, pinmove, bsh, people, traffic since Round 278) under 'Measuring, hold still'; any touch, key or wheel ends it with the switch, the ratio's pin and the pace back ('Measurement stopped'), and a whole queue ends 'Measured, thank you'. Its frames reach no statistic (`ab` in `frame()`: not the pace's counters, `PERF.ring`, the resolution windows, `dpm`, `dpf`, the pace's medians, `js`, the stalls), and a crumb written while one runs ends `,ab1`, which the boot block reads as no death and no clean session either (`bootTrial`). It reports `ab` on the run beacons and on an `abtrial<n>` beacon sent as a queue ends, measured or stopped (`abSend`, the one sender; privacy.html names it): `switch.A.B.null.spread.jpA.jpB.jrA.jrB` in tenths of a ms, trials joined by underscores, `name.v` where there was nothing to switch, and `name.x<letter>.<seconds>` for a trial that did not finish (`abStop`, `AB_WHY`: t a touch, key or wheel, h a hidden page, m the eye moved, g a frame of 4 s, r a resize, f the Graphics choice, e the switch threw, d the probe, w a long press's queue that found no still eye in 90 s, b the tool's own fault). `wk` rides beside `ab`: how the screen wake lock answered the last queue (0 none in this browser, 1 no answer, 2 granted, 3 refused); what the app's web view answers is not known until a phone reports it, and a 3 or a 0 there means a native keep-awake or a shorter default queue. `beacons.py --all` decodes both, and a new reason to stop takes its letter in `AB_WHY` on both sides (a test holds the two together). `AB_SWITCH` is the registry, a name to `{ live, off, on, hold, move }` (null, bsh, people, pinmove, traffic, aniso, anisopools; Round 278's forest and lips are registered late beside their own code, each with a line that arms an address's queue again when it names them): a new switch is one line and must compile nothing and upload nothing, and one that hides a layer holds it through that layer's own step, never its flag (`TRAFFIC.hold`). `?abtrial=0` takes the long press and the flag away, a copied link never carries the flag, and `__dbg.PERF.abtrial()` reads the state (`('bsh,null', true)` arms without the waits, `(false)` stops; `.why` and `.wk`); `tests/test_abtrial.py`, whose harness cuts the pace block, frame()'s head and measFacts' `ab` line and needs a stub for any new global there.
- The instruments (fields, timers and the log reader only, no flag): the ready beacon's `cap` gains `f`, `h` and `l` (EXT_color_buffer_float, EXT_color_buffer_half_float, OES_texture_float_linear, read from the extension list and never asked for) and a fourth number, the most anisotropy; the perf, settled and late beacons gain `tf`, a drawn frame's calls and thousands of triangles by family (the chunks, the pulled walls, the flats and their tiles, the trees, the other instanced meshes, the pins' depth image, the rest, then three's own count of the main pass, then frames, walks that threw and a walk's microseconds), sampled one drawn frame in 31 after Enter by `tfSample`, which walks the main pass's render lists as three left them and makes no GL call. Every family is a mean over all the sampled frames. The walk's two sets rely on `outerMeshes` only ever being pushed to and `TREE_MESHES` being assigned whole, and `tests/test_measure_two.py` fails on a new writer of either. `__dbg.PERF.tf()` reads it, and `__dbg.PERF.tf(true).now.same` must read true after any change to how something is drawn; it misses the shadow, mirror, lamp, car and canopy passes and every `frameOnce` frame. The settled beacon gains `tt`, the five largest textures by GPUMEM's own records as name-WxH.tenths of a MB (`?gpumem=0` sends none), and `cv`, the canvases textures still hold with their MB in tenths and the walk's ms (a floor). `pl` gains the pins' fences, their fenceSync ms, their status polls' ms and their reads' ms: the pins' own fence is laid on every WebGL 2 device, a phone too (nothing like `FENCE_OK` gates `pinOccIssue`), and what WebKit's costs is for the next beacons to say. All six of `pl`'s numbers are sums since the load, never one beacon's own window: read a window with `beacons.py --all`, which prints `pl in its own window` under each run beacon, and name any new field of sums in its `SUMS`. `__dbg.PERF.textures()` lists every texture by name; a mesh whose texture sits on one of three's own slots (`map`, `alphaMap`) should carry a `name`, or `tt` shows its program's tag.

Round 278 (Dec 2: the rest of the phone plan's Batch 1 that needed no reading first, items 6, 7, 10, 12, 13 and 14; JavaScript and data only, no shader text, hook or program key: the program fingerprint is main's on both paths) adds the hatches below. Each is read once at boot, none is saved, and all six are on the label memo's allow-list (`LMEMO_ON`), since none shapes what a street's lettering is fitted to. A parity capture against a build from before Round 278 needs `forest=half&roofkit=old&airgrade=0&streetpace=0&peoplefeet=old&peoplereach=old` on a phone (with the walkers off, or `astc=0` on both arms, since the people's atlas now has a twin) and `roofkit=old&streetpace=0&peoplefeet=old` on a computer (`airgrade=0` too under `?bloom=0`). Two of its looks add triangles and stay on only once the cost trial has priced them on the iPhone: `forest` and `lips` stand first after `null` in `ABTRIAL_QUEUE`. Both are registered late, beside their own code, after the address's queue is armed, so each carries a line that arms again an `?abtrial=` that names it (a long press arms after the build and finds them).
- `?forest=half` keeps a phone's old half forest. A full-tier phone plants every street tree a computer plants, with the computer's kept list and numbering (109,273 against 55,582), so every tree's dealt look is the computer's and a phone that changes tier is re-dealt each time; a lighter tier's phone (`LITE`) and the hatch skip every odd inventory index outside the core as since Round 87 (`FOREST_HALF`; keepTree untouched). The trees the old skip dropped are marked by kept index (`FOREST.half`) and laid last in every tree mesh (`halfLast`, a stable partition before any instance is written; `userData.forest` holds each mesh's two counts), so the trial's `forest` switch is `InstancedMesh.count` alone (`forestCut`; a tap under B passes over the undrawn trees, `treeInv.cut`). In both arms the culling spheres, the canopy map and the worn earth keep every tree: the trial prices the drawing, not the canopy map's re-renders. The tree cards' matrices and `aLS` leave the CPU at upload on every device (`dropUploadedArray`): never read or write a card's instance arrays after the step, and write any new per-instance stream on the tree meshes in the partitioned order. A full-tier phone pays +2.5 MB (GPU +4.5, heap +1.6, array stores 3.6 less; the trees alone are +6.3 against a build with the drop), a lighter tier and the hatch hold 3.8 MB less and a computer 7.4 MB less; the step takes about 107 ms more behind the veil. `__dbg.PERF.forest()`, `('half')`, `('all')`; `tests/test_forest.py`.
- `?roofkit=old` keeps the rooftop kit exactly as it was on every device (no lip kind, no growing in, the whole instance buffers sent at every lay). Without it a full-tier phone under REAL (`ROOF_LIPS`) lays a parapet lip, kit kind 8 (cap 2,500), along each wall of a big flat roof by a computer's own rule (5 m up at least, its footprint over 400 m2, 24 corners at most, never the far ring or the towns, where a computer bakes none) and the lay's (no row, a box over 400 m2, the bigger-roof branch); the mask is not asked. The lips follow the footprint's own walls, never the note's box (whose edges stood outside a wall on nine roofs in ten), each held clear of every wall of its ring and its holes (`roofLipClear`), its outer face 5 mm inside the wall and its foot 2 cm into the roof. The store keeps each lip roof's ring from its note's centre and a bit per lipped wall (`roofLipTake`, `LIPS`, `roofLipFind`, trimmed by `roofLipTrim`), and the lay draws the lips again from it (`roofLipRing`): 180 KB on a full-tier phone (19,672 lips on 2,090 roofs, 8,024 far roofs left out), nothing elsewhere. The lip is one neutral grey and shares the kit's program: never give kind 8 a `kitDetail` branch (a colour per lip would be `instanceColor`, a new program). Every unit of the kit, on every device, is laid at `kitGrowAt` = 1 - smoothstep(0.85 R, R, d) of its size (`put` whole, `putL` in height and thickness, its length kept; under a hundredth it is not laid), and each lay sends only the instances it laid (`flushInst`). `__dbg.PERF.roofLips()`, `(x, z, r)`; `tests/test_roof_lips.py`.
- `?airgrade=0` keeps the air's colours. Where the tone chunk does the grade (`!POST.on && REAL`: every phone, a computer under `?bloom=0`; `AIRG.on`), applyLighting grades the air every frame as the chunk grades a surface, in its own space (`AIR_SAT` 0.84, `AIR_CON` 1.05 about 0.18, the split tone): the dome's horizon, `scene.fog.color`, `fogAPAnti`, `fogAPSunC` and `uSkyFogC` take the whole grade; the skyglow and the lamps' veil (`uSkyGlowC`, `fogAPGlow`) the saturation alone, in display colour (`airGradeAdd`); the zenith, the twilight's shift and the sun's glow none, since the dome draws them from `cZenith` and `cSun`. The rain's grey is left ungraded by choice (grading its share in the fog, the anti-sun air and the sun air alike would open no seam: a level at most). `airBase` keeps the base's grade and `airGradeFrame` carries it through realSky's mixes by the shares realSky records (`AIRG.r`, `AIRG.t`): a new lerp of the fog's colour in realSky records its share. The probes take the raw colours (`AIRG.h`, `.f`, `.a`, `.s`, `.k`, `.q`, `.g`: refreshEnv's envSky, cityEnvBake and cityEnvTick through `airLend` from outside, so the bake's text stays the glass calibration's fingerprint, and the wet film's `uWxSkyH`); a new probe or tone-mapped reader of the sky's colours takes them raw. It brings the phone's sky within a level of a computer's at all eight orbit azimuths (the mean gap 5.45 to 0.25 in Y); it does not fix the far city 2 to 4 km out, which stays 20 to 50 levels darker than a computer's by day and moves about 0.1 C* and 0.4 b* warmer, away from the computer's grey-blue air, until the fog is mixed in linear light (Batch 3, a shader edit). In ground fog the air stands 7 to 9 levels brighter than a computer's (the chunk's contrast on a bright grey; easing `AIR_CON` toward 1 by `WXFX.fog` is the JavaScript follow-up, Mike's call). `__dbg.airGrade()`; `tests/test_air_grade.py`.
- The ASTC twins are the pick on every touch device on WebGL 2 with the extension, the website as the app (`ASTC_PICK` 'h4'; `?astc=0` refuses, `?astc=1` reads as on; read `__dbg.astc().on`, never `pick`, which reads 'h4' on a computer too). The one exception is the one twin pair a build step waits for with a deadline, the storefronts' (`sfArtPrefetch`, `SF_ART_WAIT`): a twin only where it is local or asked for (`ASTC_SF`: `IN_APP` or `?astc=1|h4`), because at 1 Mbps its 3.5 MB came 41.5 s after the request and the step dressed the old boxes for the session; any new build-awaited art with a deadline follows the same rule. The walking people's three half atlases are twins too (`art/astc-people/`, 4x4, linear, premultiplied on every level, `P3DA` flag 2, through `artPic(artSrc(A.img, A.imgHalf))`): a twin takes no `premultiplyAlpha` or `generateMipmaps`, and `bake_astc.py` refuses a premultiplied sRGB or alpha-less picture. A website phone's first visit on a slow link reaches Ready about twice as late ('Cladding the towers' waits for its tile twins while every other twin shares the link: 106 s became 198 s at 1.6 Mbps, 44 s became 73 s at 5 Mbps), and since Round 278's coda (Mike's go, Dec 2) nginx gzips `.astc` (`gzip_types application/octet-stream` under `/art/`, level 1: all 167 twins 77.5 to 46.9 MB on the wire, the tower tiles 52% smaller; the review measured 43 s off at 1.6 Mbps). The page reads a twin with `fetch` and `arrayBuffer`, never by its Content-Length or a byte range, which a gzipped answer does not carry. A build that lays no sidewalks (LITE, `?real=0`) lets `SIDEWALKS_B64` go at the head of 'Paving the sidewalks'. `tests/test_astc.py`, `tests/test_people_draw.py`.
- `?streetpace=0` keeps the old flight near the ground. Under 12 m over the drawn ground the stick's 0.3 floor and the keyboard's base are scaled by k = clamp(h / 12, 0.1, 1) (a full stick, the wheel and `flyAltK` untouched; shift multiplies the scaled base, so it gives 41 m/s at 1.7 m). The floor is the drawn ground plus `STREET_EYE` 1.7 m, never under the water plus 2 (`flyFloorY`, `eyeGround`, read once a frame through `eyeGroundAt`): the mesh or the core's `siteY`, eased to `siteY` over the mesh's last 2 m above the water, the bank roads' `groundMeshLandY` where `schNear` finds a Schuylkill edge, and every floor noted by `eyeDeckNote` (the piers, the Art Museum's terrace, court, pedestal and steps): a new pier, deck or terrace the eye can stand on calls `eyeDeckNote`. A moving car within reach of the eye fades through `car.alpha` and comes back (`carEyeK`); a SEPTA vehicle does not. A parked row lifts the floor (`parkEyeLift`, a van's 1.43 m at most), asked only under `STREET_EYE + parkLiftTop().top + STREET_LIFT_AIR` (so it follows `?carscale`) and eased in time by `liftEase` (it falls at once, rises at once only as far as the eye stands or stood a frame before, and past that by the eye's own move times the hump's steepest slope plus `PARK_LIFT_RATE` 1.5 m/s), so a re-lay under a still eye raises it over about a second. The flight has no gravity: beside a parked row on a narrow street the eye rests at 2.0 to 2.2 m. The car constants cover the 0.75 m near plane, not `?logdepth=0`'s 1.0 m. `sl` on the perf, settled and late beacons is the seconds under 30 m and the mean ground speed there in tenths of a m/s (held to 9999), sums since the load counted on live frames in `measFrame`, named in `beacons.py`'s RUN2 and SUMS. The share card's height is over the ground under the eye since this round (`eyeGround`), never the model's y. `__dbg.PERF.streetPace()`; `tests/test_street_pace.py`.
- `?peoplefeet=old` and `?peoplereach=old` keep Round 227's walker heights and a phone's fixed 80 m reach. The feet read the drawn surface (`surfTopY`: the highest of `groundDrawnY`, a conformed flat's lift through the `FLATS` registry that `conformDrape` fills with `flatNote`, an outer sidewalk ring's own triangles through `sidewalkTopY` with a 128-ring cache, a core walk's lift `walkLift`), read every 2 m along each walk line with the walkers' sideways spread, refined at folds and kerbs and thinned (`peopleKnots`); a walker stands `PPL.feetUp` 1 cm over it (2 cm on LITE, which keeps no flats registry and thins more loosely). The flats grid is built once at the end of 'Paving the lots and yards', behind the veil; a flat laid after that step is found only by `flatUpAt`'s fallback rebuild, and a trace that built the grid stays out of `traceAvg`. A boot flag in the stretch the Node harnesses cut (`groundGrids` to `offsetPolyline`) reads `location`, `TIER2`, `LITE` and `PERF` through `typeof`, as `LF_QUICK` does. Known: walkers float up to 19 cm where a sidewalk ring folds inside their spread, and the core's trench edge (x 164 to 180) stands some 0.3 to 0.7 m under a deck `siteY` does not report, as before. On a phone the reach is min(220, max(80, 1.6 h)) with a nearest-first heap where the cap bites; it changes nothing visible under about 60 m (a factor of 3 to 4 would show: Mike's call). `__dbg.people().feet`, `.reach`, `__dbg.PERF.surfTop(x, z)`, `__dbg.PERF.peopleReach(k, max)`; `tests/test_people_feet.py`.

## The landmark rounds (Rounds 195 to 200)

Rebuilt from photographs, each with a near and a cheap far level, its own art under `art/<kind>/` and an escape hatch
that keeps the old model: One and Two Liberty Place (`__dbg.liberty()`), the stadiums and arena (`?venues=0`), both
Comcast towers (`?comcast=0`, `__dbg.comcast()`), Citizens Bank Park again (Round 217, `?cbp=0` keeps Round 195's: the field 7 m under the street in a hole `GROUND_CUTS` cuts from the ground, the river's sheet and the complex's lot sheet, so a new flat over that ground must take the cut too; stepped rows, `K.rows`; three more atlas strips), Battleship New Jersey (`?nj=0`, `?njart=0`, `__dbg.nj()`), the Moshulu
(`?moshulu=0`; her hull is navy with a red boot-top, as she is today), the Delaware bridges (`?bridges=0`,
`__dbg.bridges()`), the Society Hill Towers (`?sht=0`: one tower modelled, placed three times; the five themed windows of
Round 137 kept), the buildings round City Hall in their own facades (`?townart=0`; `towers.json` corrections apply under
REAL only), the Irish Famine Memorial and its tricolour, A Man Full of Trouble (`?tavern=0`), Independence Hall (Round 210, `?indhall=0`, `__dbg.indhall()`: on the tavern's
material, `tvMat`), the Liberty Bell in its glass chamber at the Liberty Bell Center's south end (Round 211, `?bell=0`,
`__dbg.lbell()`: the footprint split before the core loop, `lbellSplit`), the Fishtown El stations, Girard and Berks (Round 213, `rebuilds/elst.js` on the El's
own profile through `api.elAt`; the Frankford leg's steel light blue, `?elblue=0` the old dark), City Hall and Glory (Round
191), the cruiser Olympia and the submarine Becuna beside her (Round 215, Mike: "Whatever boat this is next to the moshulu
needs to be remodeled with the Chat GPT API"; `?olympia=0`, `?olart=0`, `__dbg.olympia()`: both bows downriver, as the
2024 orthophoto's anchors and the Becuna's sail show). `?real=0` keeps every old model. Round 203: a Round 198 cornice runs only where open air stands outside its wall at its head (`townNear`, `townOpen`), its corners decided by one walk round the outside, its coping 3 cm over the head: never lay a ledge or cap in a roof's plane. Every round's art manifest is listed in build.py's art file list, and the tests read
that list by membership, never by position.

## The realism pass (Round 188)

Ten workstreams (fronts and skins, post and shadows, sky and air, the facade shader, ground and vegetation, streets,
water, vehicles, night lamps, weather) merged on Oct 13; devlog Round 188 has each one's decisions and handoff.md its
files. The rules that keep it standing:
- A WebGL program has sixteen texture units, on an iPhone too, and the ground's program sits at fifteen. A sampler over
  the limit fails the link and the surface draws nothing (Round 188's merge lost every road, lot and deck that way). A
  paved surface (surfTexPatch's `paved`) takes no grass or vegetation maps; vegBudget, last in surfTexPatch, drops the
  pass's extra pictures by #define while a ground program would sample more than the GPU has; never declare a new ground
  sampler in a comma list or read it outside its #ifndef; never give an existing texture a second sampler name (the wet
  streets read the lamp map through LAMP_WX_DECL). Check every merge for link failures: the capture skill's `render.mjs`
  prints the page's console errors.
- The lamps: one gain (`uLampBox.w`) every far-map reader shares; the realistic strength goes in only through
  `uLampReal.y` (LAMP_REAL_K), and anything lit by the pools (vehLampPatch included) takes it. Lights in wet air (halos,
  the wet grade and bloom) are the weather's alone (wxHaloMesh, wxGrade).
- keyWeather is handed `sunDeckK` (the deck's share only) and owns the fog and rain terms and the clear sky's fill; read
  `hemi.intensity` after it. A phone's fog colour is display colour: never give it an exposure pre-image.
- The sun stays directionalLights[0] and the far map's black light index 1, both there before the first compile; never
  add a directional light later. Nothing that moves casts into the depth pass under REAL.
- A house front lies on its wall's own fitted line (FRONTS.fit) at its image's proportions; the fronts, skins and street
  floors compile one program each, every set's numbers in uniforms; their masks are opaque RGB, never RGBA.
- The land mask (bake_landmask.py) must be re-baked after any repack of the tiers, the trees, the water or the rail; its
  woods channel is exactly 0 on water and open track.
- Under REAL the water is its own Fresnel against its own sky probe (Round 54's slate-teal stays under ?real=0), and a
  ring on high ground is levelled only through waterRingGate.
- ?real=0 keeps every one of these looks as it was before the pass.
- The storefronts (Round 189): the OSM records and the style-5 painted shop floors wear one generated shopfront atlas
  (storefront_art.json, art/storefronts/), every record's trade, width class, hours and OSM name in storefront_info.json
  (bake_storefronts.py's sidecar in storefronts.b64's order; hours entries carry 7 values, the 7th the closed weekdays,
  Monday first); `?sfart=0` keeps the old boxes, `?signs=0` blanks the boards. A phone never decodes the art before its
  step (sfArtPrefetch keeps only the bytes); a computer takes ImageBitmaps only where SF_BITMAP allows, closed after
  upload. A panel on a style-5 wall is snapped to the shader's units (sfHostNote, sfPartTop, sfSnapRun port the facade
  shader's unit and storey rule: change one, change the other). No two panels within SF_NEIGH_R 30 m wear one cell.
  Names are drawn by the page, never by the art, within 160 m (90 m on a phone), and a panel under a generated house
  front never shows its name (whether the fronts' boards should carry it is Mike's call).

- Depth (Round 192, the 60 fps plan's first phase): reversed-Z float depth through EXT_clip_control is the default wherever a
  throwaway WebGL 2 context reports the extension, a complete 4x DEPTH32F_STENCIL8 framebuffer and a clip that works, and the
  real context agrees; otherwise r149's log depth (also for an Android phone until one is measured, a fortnight after a failed
  float depth via the `philly3d.zbuf` crumb, and `?zbuf=log`; `?zbuf=rev` forces it). Inside `renderer.render` a perspective
  camera's z row is reversed, depth clears to 0 and the depth functions flip (`zrevInstall`); outside, `camera.projectionMatrix`
  is three's own. Never write gl_FragDepth in a new program (the cloud deck's depth-writing program and the mirror's point
  twins excepted; `tests/test_zbuf.py` counts them); give any target a perspective camera draws into a float depth
  (`zrevFloatDepth`); a lost context is never a float-depth failure (`zrevLost`). The beacons carry `zc`. A computer's Auto
  and Sharper hold full resolution (Mike: sharpness always); a phone keeps 30 fps sharper.

## The staged plan (Round 225 on)

**`PLAN.md` at the repo's root is the working plan: what has shipped, what is in flight, each stage's items, the
people's next pass and what is waiting on Mike. Read it before starting a round and update it when one ships.**

Since Dec 2, 2026 the work in front is the phone-and-profit plan (Mike, Nov 30: sharper and more realistic on a phone, and a
strategy to make it profitable; approved Dec 2): its record is the ignored folder `.audit/2026-12-01-phone-and-profit/`
(`PLAN.md` as approved; `verdicts.json`, the skeptics' corrected spec for every item: read an item's verdict before building
it; `phone-proposals.json`, `market-research.json`), and the root `PLAN.md` carries its status. Round 277 is its first
deploy. Its standing choices: everything the app does today stays free; an email is a free membership for new extras and
never a wall in the app; the non-commercial feeds and other parties' marks bind the whole product, so the clean feed
profile comes before any revenue: Round 279 took out its free half (Blitzortung's strikes, aisstream's ships (back on our own relay since Round 280: Mike, Dec 3, "I do not want them removed unless something else is already in place for them"), SEPTA's
logo, ESPN's team logos, the public CORS proxies), and adsb.fi, keyless Open-Meteo and ESPN's scoreboard wait for their
paid swaps; no megabytes are added to the lighter phone tiers;
a look's cost on the iPhone is read with the cost trial (`?abtrial=`) before a triangle-adding item stays on.

Mike approved a six-stage performance and realism plan on Nov 10, 2026 (his ask, Nov 9: improve the performance and loading,
and make it more realistic looking). The plan and its whole record are in the checkout's ignored folder
`.audit/2026-11-10-performance-and-realism/`: its own `PLAN.md` (the plan as approved on Nov 10: the beacons' table, the
stages, what still needs Mike; the root `PLAN.md` is the one kept current), eleven `lens-*.md` files (79 proposals, each with two verifiers' verdicts), `synthesis-performance.md`,
`synthesis-realism.md`, `critique.md`. Devlog Round 225 has what shipped and what is left of Stage 1. Its rules:
- One shader train. A change to shared shader text makes every device compile those programs again once (30 to 57 s on a
  cold public PC): Stage 1 changes no shader text, and every shader edit after it ships in one batched deploy, new looks
  behind uniforms or flags.
- Two ledgers. Every item carries its measured frame ms (Mac and iPhone) and phone megabytes before it is on by default; the
  ASTC saving is spent once, on memory or on sharpness, as Mike picks.
- One vertex layout. The roofs' new bits (Stage 2) and the walls' records (Stage 4) are laid out together.
- Every look change ships ON by default, live on the site and in the app (TestFlight), with an escape hatch flag that
  keeps the old look; Mike reviews it in the app and says what to change (Nov 19, Round 265: "Stop making things live at
  another URL. Make them live on the app and I will tell you what to change"). No side-by-side pages, bench pages or
  review links. Captures stay the lead's own check before a deploy.

What Round 225 added (Stage 1's first batch: JavaScript and data only, nothing drawn changed):
- `schEdges` answers `[80, 0]` from `schNear` where no edge is in reach, and `streetTriNear` reads `.bits` on its two Maps
  (`cellBits`): a new writer to either Map must rebuild its bits (`tests/test_river_gate.py`).
- The roof notes' masks come from `roofKitScan`, with `roofKitMask` the exact fallback and the reference
  (`tests/test_roof_kit_scan.py`). Under `?dev` every scanned mask is checked against it: `__dbg.PERF.roofKitMask` must read
  `differ` 0, and `?rkcheck=0` leaves the check out, so never compare a `?dev` load's `rk` with a beacon's.
- `ROOF_KIT_ON` (`!TIER2`) is the one flag 'Fitting out the rooftops' and `roofClutter` read: no roof notes where no rooftop
  hardware is laid.
- `trafficReconcile` is one walk and the advance and the draw walk `trafficBusy` in run order, to the bit
  (`tests/test_traffic_reconcile.py` holds the old text by hash): anything that puts a car on a run calls `trafficHold`.
- A new building loop or landmark must call `hitNote`, as the Art Museum (`mass`) and One and Two Liberty Place now do; a
  roof rising more than `HIT_CLR` over its eave goes through `hitGable` (`tests/test_collide_museum.py`).
- nginx serves `/art/` as `immutable` for a year (no `always`) and gives the gzip twin to requests behind a proxy
  (`gzip_proxied any`, `gzip_vary on`): `ops/philly3d.vhost.live` is the installed file (Round 225 coda). Since Round 278's
  coda it gzips the `.astc` twins on the fly (the one type under `/art/` that is not already compressed).
- The deploy skips art the server has (`rsync --ignore-existing`, so no file is re-dated) and refuses a staged file not
  named by its content's hash (`python3 art_files.py check`); it never updates an art file in place.
- The app copies only what a touch device can ask for, keyed by kind (`app/scripts/art-touch.mjs`, `KEEP_FULL`): load art
  only as `artImage(artSrc(rec.x, rec.xHalf))` (`tests/test_app_art.py`).
- The new tests carry wall-clock assertions, and the deploy refuses on any failing test: rerun one alone before believing it.

What Round 229 added (Stage 1's second batch):
- The weather's hooks are laid only by `wxHookAll`, before each flush's render and once as `build()` ends, so no program
  compiles twice. Give a material its own `onBeforeCompile` where it is made, before the flush that first draws it; never
  chain a hook onto a material already in the scene, never dispose a material to re-key it, and read another material's
  hook through `wxOwnHook(m)`. Under `?dev`, `PERF.prog.lost` must be empty and `PERF.wxHook.over` must read 0
  (`tests/test_wx_hook.py`). Text inside a hook function is a cache key (`toString()`): do not tidy its comments.
- That ends the second compiles, not the first frames' first ones: tier 2 links about ten weather programs in its first
  frame and a computer about 21 more in its second and third, all behind the unlit button since Round 245; three more
  still link 0.1 to 0.5 s after it lights (first draws of things the running city spawns: a ShaderMaterial, a
  MeshBasicMaterial and a vehicle's ShadowMaterial), which only the plan's warm frame (COMPILE-4) can take out.
- The Enter button is lit only by `enterLight`, through `enterTick` at the end of the first drawn frame that linked no
  program (`renderer.info.programs` did not grow across it), at the latest the `ENTER_FRAMES`-th (5) (Round 245;
  Round 229 lit it as the first frame ended); `build()` never touches it. `enterArm` is the first statement of the block
  after `build()`, reads the programs at Ready, and its timer (`ENTER_WAIT`, 1,500 ms) draws those frames through the
  once path for a page that gets no animation frame (and does nothing once one has drawn). A click before the button
  lights is lost: every tool waits for the lit button, not only for `__dbg`, and a tool that lights it with
  `__dbg.frameOnce()` calls it until it is lit (`tests/test_enter_lit.py`; the capture skill's step 4).
- The memory tools' "at ready" reading is now taken AFTER the first frame, so it does not compare with a round before
  229; a true one clears `__dbg.PERF.enterTimer` when `PERF.ready` appears, then calls `__dbg.frameOnce()`. A parity set
  across Round 229 drives the new page on the old sequence (clear the timer, enable the button, click, then frames), and
  two captures are compared only when rendered side by side.
- The city behind the veil is on by default on a computer since Round 234 (Mike's pick on the first side-by-side page; a
  touch device keeps the plain veil). `veilCityShow` adds no material and no shader text and never writes `uBloom`
  (`tests/test_veil_city.py`).
- Measurement round two's fields go out through `measFacts(st)`. A new field is named in `beacons.py`'s `READY2`,
  `ENTER2` or `RUN2` (a test fails otherwise), joins its lists with dots and underscores, carries no URL, GPU name or
  anything personal, and leaves the worst-case ready beacon under 3,200 bytes (3,145 since Round 277; `tests/test_measure_two.py`).
- The link timers are instance wraps on the context that `LINK.off` deletes: a warm load's at Ready, a cold load's after
  the one frame behind the unlit button. Never wrap a draw call, or any call a frame that compiles nothing makes. Raw GL
  on three's context calls the context prototype for anything the timers wrap and restores every binding it moves.
- Never make a synchronous GL call behind a flush or an upload on a path a phone or Safari runs: WebKit's `fenceSync`
  waits for the GPU process (0.3 to 2.7 s a load, measured). Fences are laid only where `FENCE_OK`, and a new timer that
  makes a synchronous GL call is measured in a real WKWebView before it ships: a Chrome-only proof cannot see the wait.
- The page never calls `getExtension('KHR_parallel_shader_compile')` (asking made a lone link 1.7 to 4.8 times slower in
  WebKit); only `tests/prelink_gpu.html` asks, on the page's own context.
- A load salted by `?cold` (`cs`) is never a visitor's cold load, and one `pp` decides nothing: Stage 3 is read from
  `beacons.py`'s ENGINE MEDIANS over many loads. The link probe is an instrument with an end: it, `pp` and `ppk` come out
  once Stage 3 is decided. `?cold`, `?coldms` and `?probe` never ride a copied link (`tests/test_cold_probe.py`).
- The city probe's two cubes (a computer's CITYENV) bake on consecutive frames, and a request raised between them is
  kept (`cityEnvTick`, `tests/test_cityenv_request.py`): Round 192's tick wiped it, which left Center City's glass
  mirroring the wrong half of the day for about two minutes whenever the first frame was drawn at one hour and the next
  under another (a background-tab load across dusk; every capture taken after dark). `cityEnvBake` itself is the glass
  calibration's fingerprint: do not edit it.
- The capture tool carries the first pose's clock in the link (`#t=`), so a capture no longer depends on the hour it is
  run; `--first-live` restores the old behaviour and `--prime <n>` draws n frames before the first pose (use 1 on a
  build before Round 229 when comparing across it). The first frame also seeds the skyline theme and the water's phase.
- The clear sky's fill (`KEYWX.fill`) is 1.2 since Round 234 (Mike's pick; Round 188's 1.8 before). It moves the glass:
  re-measure with `glass_calibrate.py` before any glass change. `tests/glass_calibration.json` was re-measured on it in
  Round 235; its fingerprint sees only the glass's shaders and systems, so a new building in front of a pose, a
  remodelled swatched tower or a change to the light passes the test unmeasured: re-run the calibration after any of
  them (devlog Round 235).
- Camden's measured heights (the batch's fourth package) shipped apart, as Round 231 (Nov 11, at Mike's "Ship Camden"
  after the before and after from Penn's Landing). Their rules:
- `wide.b64` is repacked only through `pack_wide.py --against <a copy of the one it replaces>`, which writes nothing
  unless height words alone differ (`tests/test_wide_repack.py`). The whole recipe: copy the committed blob aside,
  `lidar_join.py --skip-city`, `pack_wide.py --against <the copy>`, `bake_storefronts.py --host-heights`, `build.py`;
  commit `wide_repack.json`, `lidar_east_heights.json` and `storefront_info.json` and move the test's pins.
  `storefronts.b64` is still never repacked: the sidecar's host heights are the one part a heights-only repack must
  refresh. The land mask and `people_walk.b64` read no height word and need no re-bake for it.
- After such a repack `__dbg.colStats().wideColK` must read as before (111,992): a record lifted over 45 m of type 6 or
  under goes in `WIDE_COLK_KEEP` as a scene point inside its footprint, or the far ring's colours shift. A record lifted
  over 30 m takes the tower styles and is looked at in a capture before it joins the test's list. A way that is not a
  building (OSM's `bridge:support`, or one held by name) goes in `lidar_join.py`'s `ROOF_HELD`; never cure a raised bridge
  structure with a `BRIDGE_SKIP` entry alone, whose `continue` sits before the sampler and would move `wideColK`.

What Round 255 added (Stage 4's probe, the plan's 3.4; touch only, `?probe4=0` refuses, nothing drawn changes):
- `ix` on the ready beacon: an IndexedDB record ('philly3d', store 'kv', key 'probe', `{ t }` and nothing else) read at
  boot (`ixProbe`) and written again at the perf beacon's minute (`ixWrite`); `h`, `m` (written before and gone, the
  marker `philly3d.ixw` in localStorage and the app's native Preferences), `n`, `u`, `e`, each with the open's ms.
- `ax` on the perf beacon: four one-block ASTC textures (4x4 and 6x6, linear and sRGB) uploaded, sampled into a 1 by 1
  target and read back (`astcProbe`, raw GL, `renderer.resetState()` after; the codes, the sRGB red, then
  the whole, link and first-read ms; once a device and only while still, `astcProbeStart`, kept in `philly3d.axw`, .0 or .1).
  The privacy policy names the
  record. `__dbg.probe4()`, `tests/test_probe4.py`. Both fields come out once Stage 4 and Stage 5 have their answers.

What Rounds 256 and 257 added (Stage 4, the ASTC art; Mike picked "4x4, half size" on Nov 18: on in the app, a website phone
only with `?astc=1`, `?astc=0` refuses; a touch device with the extension on WebGL 2; since Round 278 a website phone takes
them too, all but the storefronts' pair, `ASTC_SF`, and the people's atlases have twins):
- The twins are baked by `bake_astc.py` with macOS's ImageIO encoder (`tools/astc_enc.swift`; 4x4 and 8x8 only) into
  `art/astc-<kind>/` as the page's own container (`P3DA`, every mip level baked, never flipped: ImageIO stores the block rows
  bottom first), named by hash; `astc_art.json` is inlined as `ASTC_ART`. `artAstc` fills an existing Texture in place
  and a failed twin falls back to the webp. The app carries an `astc-` kind only once `art-touch.mjs`'s `KEEP_ASTC` names it
  (`tests/test_app_art.py`, `tests/test_astc.py`). The house fronts (Round 257: two twins a set, the half picture and mask at
  4x4) and, since Round 259, the tower tiles, the street floors' pictures, the town atlas and the roofs' atlas, through
  `artPic(src)` (a twin keyed by the path the page asks for, `ASTC_ART.twins`, else the picture) and `picTex`. A site that
  takes a twin never generates its mips, never reads its pixels and sets its own encoding. Since Round 260 every other
  direct loader too (`artInto(src, tex)` fills a placeholder a site holds); a picture the page measures (the ground's six,
  `linMean`) is listed in `measured`, decoded beside its twin once and measured as it always was (a baked mean moved the
  lawn 4 to 6%). The bake keeps alpha: the tile masks' `a` places a window in its storey. Round 261: the shopfronts' twins are
  fetched at the top of the build in place of their bytes (`sfArtPrefetch`, `sfb` 2), never decoded pictures. Never put a
  comment in the middle of a line of code: twice it swallowed a texture's setup (`test_astc` reads the makers stripped).

## The Vine Street Expressway's cut (Round 228)

The cut runs from 10th Street to the tunnel under 20th Street and the Parkway, with a built portal at each mouth and
approach cuts west of it (`overpasses.json`: `cor`, `ce`, `por`, the `ap`, `rp`, `g` flags; `bake_overpasses.py`
reproduces it byte for byte; `tests/test_vine_portals.py`; `__dbg.ovp()`, `__dbg.ovpCars()`, `PERF.portals`). Its
comments say Round 226. The rules it leaves:
- Never leave a tree out of `keepTree` for a new reason: that renumbers every later tree in the city and re-deals its
  look. Hide it in its slot (`TREE_HIDE_Y`, `treeInv.hid`), as a pole is hidden at `y = -1000`.
- A covered run with mouths gets portals (`por`); an underpass the model cannot dig is flagged `g` and its packed road
  drawn through at grade. A road must never end at a bare edge on the lawn.
- The traffic's tunnels are bridged at run time (`trafficBridge`); traffic.b64 is untouched.
- The lawn put back over opened ground has no ground mesh under it: anything that trims it must leave a floor and
  risers (`lawnUnder`, Round 230). Known: a few specks under the north frontage road's sidewalk east of the east mouth,
  from a very low eye (devlog Round 230).

## The people (Round 227, on by default since Round 265, `?people=0` off)

Mike asked for people walking and, on Nov 19, for them live in the app. Devlog Round 227 has the measurements and what is
not built, Round 242 the thirty figures and the wardrobes. Its rules:
- With `?people=0` (or at tier 2) nothing exists: no mesh, material, program, texture or per-frame work (`tests/test_people_draw.py`),
  and no existing program's text may change for it.
- Walkers are slots on their own block graph (`peopleCross`, not the traffic's `conn`, which lets a walker cross 6,818
  intersections), placed by `people_walk.b64` (`bake_people_walk.py`, keyed by way index and distance along the way: the
  page's run order cannot be baked). Re-bake it after any change to traffic.b64 or the packed footprints; it stores
  centreline-to-wall, and the page subtracts its own drawn half width.
- Art (Round 242) is three strips a figure from gpt-image-2.6 (`fetch_people_art.py`): eight pictures of one step seen
  from the side (made from words), the front and the back (EDITS of the side strip, so one person), on transparency or a
  chroma green the bake keys. Thirty figures, ten a WARDROBE (cold, cool, warm), one atlas a wardrobe with its half
  (`bake_people_art.py`, `PEOPLE_ART.wardrobes`, no sharp atlas any more); the page draws one wardrobe at a time by the
  temperature (`peopleWardrobe`: the live reading on the model's today, PHL's normal for another date, hand-overs at 50
  and 70 F with 3 F of hysteresis, `__dbg.peopleTune({ ward })` pins one). Every figure is MIRROR-SAFE (hands empty or a
  backpack on both shoulders): the page mirrors the second step from the front and behind. The bake places each picture
  by its head and trunk (`BODY`), never by its whole mass. Look at every new strip before keeping it; gpt-image-1.5 could
  not hold a moment of the step (Rounds 227 and 237, devlog 242).
- Nothing that moves casts into the depth pass; the cards are left out of the mirror (`userData.reflK = 0`) and the pins'
  capture, and take Float32 streams only.
- Since Round 278 the feet stand on the drawn surface and a phone's reach climbs with the eye (`?peoplefeet=old`,
  `?peoplereach=old`; the Round 278 block under URL flags has the readers and their rules), and the three half atlases are
  4x4 ASTC twins on a phone (`art/astc-people/`, premultiplied on every level; a twin takes no `premultiplyAlpha`).

## The clean feed profile (Round 279)

The phone-and-profit plan's F1, its free half (Dec 2): nothing the page or the app runs contacts a feed whose terms bind
the product to personal or non-commercial use, and nothing it draws is another party's mark. `tests/test_feeds_clean.py`
guards every line of it; a comment may tell the history, code may not contact it.
- The lightning is the weather's. Bolts fall only for WMO 95 to 99, a thunder report in KPHL's or KPNE's latest
  observation (`tsObs`) or a severe thunderstorm or tornado warning (`tsWarn`), thick (`boltGap` 2.6 to 11.6 s); a
  severe thunderstorm or tornado watch, or a special weather statement naming thunder or lightning (`tsWatch`), brings
  them only over moderate or heavier rain (`rainI >= 0.6`, WMO 53, 55, 63, 65, 81, 82), sparse (7 to 25 s), and over
  lighter rain the storm's gloom and nothing more. The About panel says exactly this; change one, change the other. The
  NWS facts lapse after `NWS_TTL` (20 min) through `wxLapse`, which the frame calls (`updateWeatherFX`): the targets are
  made again when the facts go stale and once a minute besides, so a thunderstorm report never outlives a feed that
  stopped answering. `spawnBolt` strikes at a random bearing 1.3 to 4.1 km out, as `?wx=storm` always drew them. Rounds
  46 to 278 read Blitzortung.org's strikes (`ops/lightning_relay.py`, `lightning.json`; the relay retired from the server in Round 280), whose terms bar commercial use:
  never read strike data again without a licence that allows it. `?bolts=0`, `__dbg.bolt()`, `__dbg.boltHold(t)` and
  `__dbg.strike(lat, lon)` (a dev probe) stay; `__dbg.lightning()` reads `{ storm, code, tsObs, tsWarn, tsWatch, gap,
  off, drawn }`, `drawn` the bolts since load (`WXFX.boltN`). The time panel's strike count is gone.
- The live ships read our own relay. `SHIP_FEED` (a source constant beside `BEACON`) is the ONE switch: Round 279
  emptied it, which hid the layer, and Round 280 (Mike, Dec 3: "I do not want them removed unless something else is
  already in place for them") set it to `https://philly3d.com/ais.json`, written every 4 s by `ops/ais_relay.py` from
  aisstream.io with the key in `/etc/philly3d/ais.env` alone. A rule of Mike's for every layer: nothing is removed
  until its replacement is in place. aisstream.io publishes no terms, so the ships stay on it only until a licensed
  source (our own receiver feeding AISHub) writes the same record (`{ t, src, ships: [{ mmsi, lat, lon, sog, cog, hdg,
  nav, type, len, beam, name, dest, t }] }`), and before anything is sold they either have that source or the constant
  goes empty again. `SHIPS_LIVE = !!SHIP_FEED` gates the poll, the H key, `LAYER_DEFAULTS.ships`, `setLayerFlags`, the
  first-run picker's chip, the guide's copy and the Layers row. Never a URL flag. There is no socket path and no key in
  the page: aisstream.io's old key is out of the source (it stays in git history and every copy of the page before
  Round 279) and still needs revoking in its account. Empty, a link's ships bit (8) parses and does nothing and
  `writePrefs` leaves the ships flag out of `philly3d.prefs`; the RiverLink ferry rides the same feed; the museum ships
  stay; `__dbg.shipTest()` injects eight vessels; the About panel credits "AIS via aisstream.io" and the privacy
  policy names the ships while the constant is set (`tests/test_feeds_clean.py`).
- The product's descriptions (template.html's description, og and twitter lines, build.py's manifest) name no ships and
  no agency: "More than a quarter million buildings, most at their measured height, with live buses, trolleys, trains
  and flights, under the real sun and weather.", the landing page's words. The name SEPTA stays where it says what a
  thing is (the search placeholder, the Layers row's title, the credits and the non-affiliation notice).
- The vehicles' badge is our own (colours `BADGE_BLUE`, `BADGE_RED`, `BADGE_INK`, `BADGE_CREAM`): `septaBadgeTexture`
  draws a bus (cell 0) and a trolley under its wire (cell 1) in the layer's blue and red, each at half width in the old
  badge's 256 by 320 canvas (no megabyte on any tier), and `septaBadgeGeom` carries the trolley's cell on a quad back to
  back with the bus's; a trolley's instance is turned a half turn (`_sqBT`), so the face toward the eye is its own and
  the other is culled. No shader text, hook or key changed. Never draw SEPTA's mark (or any agency's or team's) on a
  pin, a sign or the HUD: the Layers row draws the same bus (`svg.ltransit`) and Girard and Berks stations' signs a rail
  car (`rebuilds/elst.js`). The word SEPTA in a card's text is fine. The subway entrances' line bullets on SEPTA navy
  (`subwaySignTex`, Round 267) are the agency's wayfinding, not its logo, and stay for Mike's hour with the lawyer.
- The score card draws no ESPN logo; ESPN's scoreboard fetch stays until its paid swap.
- No public CORS proxy, ever: the flights read `FLIGHT_PROXY` (philly3d.com/adsb) alone (`FLIGHT_GIVE` 9 misses before
  the 3-minute poll), and `flight-proxy-worker.js` is the self-hosted fallback.
- Indego stays on `INDEGO_URL`, the end of Indego's own published station feed (www.rideindego.com/stations/json/
  redirects 302 then 307 to it, and the redirects carry no CORS header, so the page keeps the end address). Its GBFS
  twin (gbfs.bcycle.com/bcycle_indego/gbfs.json, CORS-open, about a sixth of the bytes) states no licence either and
  lacks the e-bikes' batteries; the rideindego.com terms reserve commercial use of the Website to Bicycle Transit
  Systems' approval. A switch, or a licence, waits on Mike and Indego's written word.

## Measurement (Round 279)

The plan's F4, measurement inside the privacy policy as it stands (JavaScript and the policy's words, no shader text, hook
or program key, nothing new in the app; `tests/test_measure_events.py`).
- Google Analytics events on the website only. `gaEvent(name, params)` is the one sender, gated by `GA_EV.on` (`GA_ID &&
  ON_SITE`: never the app, never another host) or, on a local dev host under `?dev=1`, a `window.gtag` a test put there;
  nothing else ever sends. It takes only `GA_EVENTS` names and `GA_PARAMS` keys whose values are short lowercase words
  (`GA_WORD`), and every event's `page_location` is `GA_PAGE` (the address without its campaign tags, its click
  identifiers or its hash, the view's coordinates), so no free text, number, coordinate or name can ride one: never pass
  a search's words, a card's name or address, or a fix, and never anything that says where a person is. At most
  `GA_EV.max` (400) a load.
- The events: `share_open`, `share` (`method` copy or native), `screenshot` (`method` download or native), `card_open`
  (`content_type`, the card's kind, through `gaCard` at the top of every card renderer but the near me card's, which opens
  only inside the city and so would say where the person is; a card opened from one of its rows says nothing either,
  `gaQuiet` round the row's action, and keeps its record so its refreshes stay quiet; a refresh of the same record is no
  new card, `GA_EV.card`, which the observer on `vehinfoEl` clears when the card closes and `nearMeOpen` clears when the
  near me card replaces one; no kind names a single thing, so Glory's business card is a `building` and the RiverLink
  ferry a `ship`), `search` (no parameter), `select_content` (`content_type` a `KIND_LABEL` key, `route`, `address` or
  `destination`; `method` auto or tap: `gaPick`), `locate` (`result` found, declined or failed, never inside or outside
  the city: `gaLocate`) and `layer_toggle` (`layer` a `LAYER_KEYS` name, `state` on or off: `gaLayers` in `savePrefs`,
  counted from `GA_EV.layers`, taken as the city opens). A new event or parameter joins both sets,
  `tests/test_measure_events.py`'s table and privacy.html, and a new card renderer calls `gaCard` first.
- Tagged links. A shared link carries `utm_source=share&utm_medium=copy|native` (and `utm_content=app` from the app)
  through `shareTag`, never `shareQuery`, which the hatch tests pin; it strips any campaign tag or click identifier the
  query held, valued or bare, in any case. The click identifiers other services add (`CLICK_ID`: fbclid, gclid, dclid,
  gbraid, wbraid, msclkid, ttclid, twclid, igshid, yclid, mc_cid, mc_eid, _gl, any case) name one click or one
  subscriber and leave the address at once (`addrStrip`, the first thing the GA block does, before the loader). A link's
  campaign tags (`CAMPAIGN_TAG`, `utm_*`, any case) leave it through `campaignStrip`, once: on the site only after
  gtag.js has run the config call (the `get` call queued after it, the script's error, or `CAMPAIGN_WAIT` 20 s), because
  the automatic page view reads the address itself (measured: a `page_location` handed to config or set never reaches it,
  and `send_page_view: false` does not stop it, so a page view of our own is a second one); everywhere else at once.
  Never hand the loader an address and never send a page view of our own.
- No click on a link reaches gtag.js: the property's Enhanced measurement sends a followed link's whole address (outbound
  clicks, file downloads), and a card's links name what they are about (a parcel's property record names a home).
  `gaLinkQuiet` is the first listener on the window in the capture phase, registered before gtag.js can load wherever the
  analytics can run (the site, and a dev host under `?dev=1` so it can be checked); for a click or a middle click on any
  link but an in-page one (an href starting with `#`) it calls `stopImmediatePropagation` and leaves the default alone,
  so the browser opens the link as it always did. So nothing of the page's own may listen for a click on such a link: the
  credit chip's fold for its OpenStreetMap link is called from the guard.
- The visit count (`VISIT`, `visitCount`) is the website's only: `if (!ON_SITE) return ''`, so the app and every other
  host count nothing, keep nothing and send no `vc`. On the site it is `philly3d.visits` `{ n, t }` in plain
  localStorage (never `keepSet`, never `KEPT_KEYS`: it is no choice of the person's), a new visit a load 30 minutes or
  more after the counted one began (a fixed window, unlike a GA session's), counted at Ready, and goes out only as the
  ready beacon's bucket, `vc` 1, 2, 3, 6 or 21 (`visitBucket`), omitted when empty, never the count and never an id. The
  app's privacy manifest is unchanged. `__dbg.ga()` reads the state.
- The GA property's own switches are Mike's (Admin, Data streams, Enhanced measurement): history-based page views must
  stay off (the strip rewrites the address, and with them on it would count a second page view).

## The landing page (Round 279, built and shipped OFF)

The plan's F3 (the market review's first growth item): a light page a website phone lands on instead of the city it
cannot hold (website iPhones 0 for 3, out of memory) or the rotate gate. `tests/test_landing.py`.
- `landing.html` is a static page beside `privacy.html`, at https://philly3d.com/landing.html: a 25 s portrait flyover, a
  headline, one line of copy, the App Store button, "Open the 3D city", the OpenStreetMap credit and the privacy link.
  nginx's `location /` serves it as it is; `build.py` fills in nothing. Its copy names no agency and no ships, and its
  building claim was counted (devlog Round 279): keep it so.
- The phone routing is template.html's FIRST script, in the head right after the charset, ahead of the title, the styles,
  the icons and every blob; the hud2 class script (Round 277) is the SECOND. It sends a website phone (a coarse pointer, or
  the in-app browser of Instagram, Facebook, TikTok, LinkedIn or Snapchat with touch, and a screen whose short side is under
  600 CSS px) to the landing page: `window.stop()`, then `location.replace('landing.html' + the query less the flag + the
  hash)`, so a phone reads about 1.5 KB of the gzip page (the script ends at byte 3,200). It never sends the app (app.js's
  IN_APP rule), the installed web app (`navigator.standalone`, or `display-mode: standalone`: its start_url is `./`), a
  computer, a tablet, or another host unless previewed. Keep it first and keep it small: every byte before it is read by
  every phone it sends.
- `location.replace` hands the landing page the city's own address as its referrer, so the routing keeps the real
  referrer's origin and path (http and https only, never a query or a fragment, at most 512 characters) in sessionStorage
  `philly3d.ref` for that one step; landing.html reads and clears it on every load and gives it to Google's config as
  `page_referrer` only when the load did come from the city on its own host. privacy.html says so.
- `var LANDING_ON = false;` in template.html is the one switch (`tests/test_landing.py` counts it). Switching it on needs
  Mike's call on Google's smartphone crawler (it renders as a phone, so it would be sent and would index the landing page
  for mobile search, unless the routing skips a crawler's user agent) and, the same day, landing.html's `APP_STORE_URL`
  (until then the page says the iPhone app is coming soon and shows no button; `PLAY_URL` likewise). The exact change is
  in devlog Round 279. `?landing=1` previews the routing on a phone on any host; `?landing=0` is the bypass ("Open the 3D
  city" goes to `./?landing=0` with the query and the hash). Both are on `LMEMO_ON`'s allow-list and Copy Link strips them.
- The flyover and poster are the website's own art, under `art/landing/`, named by their hash and baked by
  `bake_landing.py` (about two minutes: `tools/landing_flyover.js` flies the city through render.mjs on the computer path at
  720 by 1280, `tools/frames_to_mp4.swift` encodes it with AVFoundation, since this Mac has no ffmpeg; it writes the new
  pair, rewrites landing.html whole through a temporary file, and only then prunes the old pair). Never inline them, and
  never let the app carry them (`SITE_ONLY` in `app/scripts/art-touch.mjs`; copy-web skips the kind).
- `build.py` refuses a landing page that names a missing art file (every `art/landing/` reference, quoted or not, whatever
  its extension, each named by its hash: exactly the set the deploy's `LANDING_ART` grep checks live) or one over
  `LANDING_MAX`, 2,850,000 bytes for the page, the video and the poster (the plan's 3 MB less Google's tag;
  `bake_landing.py --kbps` is the knob). The deploy ships it with `privacy.html` and checks the live page and both art
  files by sha256.
- Google's tag follows app.js's rule (`GA_ID && ON_SITE`) plus one of its own, never under `?dev=1`, and records
  `open_city`, `store_click` (`store`) and `video_play` (`start`: auto or tap, for a film that is shown only).
- The film plays muted, inline and looped from its poster and stays still for reduced motion or Save-Data. A small phone on
  its side (`(min-aspect-ratio: 1/1) and (max-height: 520px) and (max-width: 640px)`, the stylesheet's query and the
  script's `HIDE`, held equal by the test) hides it, and there it is never started, so never fetched. A refused autoplay
  (iOS in Low Power Mode) shows the big play button, the film's sibling in `main` at z 2, never covered. The small
  play/pause button is hidden in the markup until the script shows it and carries no `aria-pressed`.

## The App Store pack (Round 281, the phone plan's F7)

`app/store/` is the listing kept with the app: `listing.json` (every word App Store Connect takes, the review notes
included), six screenshots each for the 6.9-inch iPhone and the 13-inch iPad (`make_screenshots.py` makes them again from
a staged build), and a README with the App Privacy and age-rating answers and what waits on Mike. Nothing is written to
App Store Connect and nothing is submitted without his go.
- The listing's rules (`tests/test_store_listing.py`): Apple's limits; no team, agency's or company's mark, no Rocky, no
  ships; the counted claim only ("more than a quarter million buildings, most at their measured height", never every
  building), as the guide's first card, the landing page and the descriptions say it; the same location promise as
  privacy.html and Info.plist; no personal address anywhere in the repo (the review contact is typed into App Store Connect).
- App Privacy is Diagnostics only (Crash, Performance, Other Diagnostic Data), not linked, no tracking, matching
  `PrivacyInfo.xcprivacy` (`tests/test_app_ios.py`); location is not collected. A new beacon field or anything else that
  leaves the device must be checked against those answers, the manifest and privacy.html together.
- `support.html` is the Support URL, https://philly3d.com/support.html, shipped and checked by the deploy beside
  privacy.html, its address one the policy publishes (`tests/test_support.py`).
- In the app the loading line says Unpacking (the city is in the bundle; build.py's `PG_JS` uses app.js's IN_APP test),
  on the website Downloading, and no loading message says "uploading". The review recording (simulator, rotated with
  AVFoundation) lives in `.audit/2026-12-01-phone-and-profit/`, never the repo.
- `busComing` reads the newest GTFS release in force on the trips' service date and lists a trip once: SEPTA's `stops/`
  can answer with two releases at once (`tests/test_bus_coming.py`).

## Where things are

`app.js` reads top to bottom with `// ---- banner` comments (grep them): config, dom,
helpers, lighting & sky, data-driven build, overpasses, living water, terrain, ground/water/
roads/parks, the city fabric (facade shader), landmark spires, researched landmark models,
museum ships, the three towers, the outer districts (`wide.b64`), the far ring and the towns
across the city line (`city.b64` and `outskirts.b64`, one `raiseRing()` decoder), trees, labels, controls, modes & viewpoints, live SEPTA transit, layers panel, street names,
places, address search, live Indego, live flights, live ships (`SHIP_FEED`, our own relay since Round 280), live Amtrak trains (their tracks
sit before the SEPTA fleet step), traffic, streetlights, the skyline lights (Round 81: the theme resolver, the bridge's strings and lamps), the live street closures, farmers'
markets on the clock, the historical markers and public art,
solar clock + weather (and the air quality), build & loop; the post pipeline sits with the renderer near the top. Build steps are `step('Name', fn)` calls run in order by
`build()`. `rebuilds/<id>.js` over `rebuilds/_kit.js` are the landmark rebuilds (Round 161: 30th Street Station, the Fairmount
Water Works, Eastern State, the Divine Lorraine, Founder's Hall, the Reading Terminal, the Sparks Shot Tower), each
`RB.add({ id, skip, views, build(api) })`; the wide loop skips the generic footprints under a `skip` ring, 'Rebuilding
the landmarks' builds them right after the outer districts, and `REBUILD_OCC` keeps trees, packed poles and storefronts
off their ground (`__dbg.rebuilds()`; a scratch build: `SHT_BUILD_OUT=<path> SHT_REBUILDS=t30 python3 build.py`).
Since Stage 2 (Round 252) a rebuild material that needs shader code of its own joins the rebuilds' program family,
`K.fam(mat, { id, decl, uniforms, common, main, color, metal, light, emis }, own)` in `_kit.js`: its code sits behind a gate on
`uRbFx` in one program text, it reads the family's varyings (`vRbW`, `vRbN`, `vRbUv`) and never declares its own, and it never
sets an `onBeforeCompile` or a key of its own (`tests/test_stage2_perf.py` holds one key and one text for every member).
`template.html` is the chrome, `style.css` the HUD + embedded Montserrat,
`about_body.html` the hidden About panel. Pipeline scripts and data files are tabulated in
`handoff.md` ("What's in 3d-model/").

## Deploy

`3d-model/deploy_philly3d.sh` builds and rsyncs to the VPS, then (Round 204, Mike: every deploy goes to TestFlight too) runs
`app/scripts/testflight.sh` on a Mac with Xcode, a failed upload a warning and never a failed deploy (`--no-testflight` skips it); it (the `art/` folder first, Round 184) and verifies philly3d.com against
the local sha256 (stages + chmods 644 because this checkout's files are 0600). **philly3d.com is
the site.** Mike retired the GitHub Pages copy on Sep 17, 2026: do not deploy to it, wait on it
or verify it. `git push` is now only for the history, and the built page is still committed as
the artifact of record.

Pushing from this machine needs the `gh-ssh` remote, not `origin`. `origin` is HTTPS and the
keychain does not serve its credential to a non-interactive shell; `~/.ssh/harkdigital_laptop`
is the repo's `philly3d-laptop` deploy key (read/write since Aug 26) AND the VPS key, but
`~/.ssh/config`'s `Host github.com` block pins the unrelated Phade deploy key with
`IdentitiesOnly yes`, so ssh never offers it to github.com. The `github-sht` alias does, and
`gh-ssh` points at it: `git push gh-ssh main`. Two repo-scoped deploy keys cannot share one
`Host github.com` entry, which is why it is an alias. `origin` stays HTTPS on purpose: this
checkout lives in Dropbox, so a machine-local alias in `.git/config` would follow it to the
other Mac and break there.

## Read before changing anything

`handoff.md`: file table, build, architecture, and the "Hard-won gotchas" (winding, z-fight
layers, earcut orientation, the r149 colour pipeline, freeOnUpload vs frustum culling).
`devlog.md`: the full round-by-round log, Rounds 1–45 plus the VPS incident, with every
decision, reversal and measured fact. Find the entry for whatever you are touching first.
