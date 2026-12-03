// Which of the page's generated art the app carries (Round 225, Stage 1 of the Nov 10 plan: the app carries only the art
// a phone can ask for). Inside the app the page always takes the phone path (app.js: IN_APP forces isTouch), and its one
// selector, `artSrc = (full, half) => (isTouch && half ? half : full)`, answers the half copy wherever a record has one. So
// a full-size file that has a half copy is never requested by the app: measured on Nov 10, 365 of the 782 files the page
// names, 33,411,772 of 43,584,928 bytes, which copy-web.mjs used to put in the bundle all the same.
//
// The rule here works on the file names alone. The bakes (art_files.py) write a record's half copy as `<name>-half` beside
// `<name>` in the same art/<kind>/ folder, so a file is left out when its `-half` twin is named too. That this is artSrc's
// own rule, record by record over the shipped manifests, is what 3d-model/tests/test_app_art.py proves by running the page's
// artSrc line itself; the same test refuses an art request in app.js that does not go through artSrc. It is the guard: a
// phone path that asked for a file the app does not hold would fall silently to the procedural look (artImage answers null).

// The art kinds (the folder under art/) whose full-size files the app carries beside their half copies. Empty today, when
// no phone path reads a full-size file that has a half. It is keyed by kind so the full-size pictures can come back one
// kind at a time, 'fronts', 'storefronts', 'towers', 'tiles', if GPU-compressed textures are later spent on sharpness in
// the app (the plan's GEOMEM-2, policy ii). Adding a kind here only puts the files in the bundle: the page must also ask
// for them, which is a change to artSrc's call for that kind and to the test beside it.
export const KEEP_FULL = new Set([]);

// Round 256 (Stage 4, the ASTC twins, bake_astc.py): the GPU-ready twins live in their own kinds, art/astc-<kind>/. Since
// Mike's pick (Round 257, Nov 18: "4x4, half size") the app carries the kinds named here, and since Round 278 the page reads
// them on every touch device on WebGL 2 with the extension, the website as the app (a website phone fetches them, all but the
// storefronts' pair, ASTC_SF in app.js; ?astc=0 refuses them anywhere). A kind named here goes into the bundle; a kind left
// out stays on the server alone.
export const KEEP_ASTC = new Set(['astc-bridges', 'astc-cityhall', 'astc-floors', 'astc-fronts', 'astc-ground', 'astc-indhall', 'astc-liberty', 'astc-moshulu', 'astc-nj', 'astc-olympia', 'astc-people', 'astc-sht', 'astc-stadiums', 'astc-storefronts', 'astc-streets', 'astc-tavern', 'astc-tiles', 'astc-towers', 'astc-vehicles', 'astc-water']);   // Round 257: the house fronts at 4x4, Mike's pick (Nov 18); Rounds 259 and 260: every kind artPic and artInto read; Round 265: the lit street floors; Round 278: the walking people's three half atlases (9,403,860 bytes more in the bundle)
// Round 279 (the phone plan's F3): the kinds under art/ that are the website's own and never the city's, so the page the
// app carries names none of them and the app never carries them. 'landing': the landing page's flyover video and poster
// (bake_landing.py, landing.html), which the site sends a phone to and the app has no use for (2.3 MB it would only carry).
// copy-web.mjs leaves them out of its check that every file under art/ is one the page names.
export const SITE_ONLY = new Set(['landing']);
// 'art/<kind>/<name>.<hash>.<ext>': the kind, and the folder and name without the hash, which is what a twin shares
const artKind = (p) => p.split('/')[1];
const artStem = (p) => { const cut = p.lastIndexOf('/') + 1; return p.slice(0, cut) + p.slice(cut).split('.')[0]; };
// Round 227 (the walking people's atlas): a record may also carry a sharp copy, `<name>-sharp` beside `<name>` and
// `<name>-half`, twice the full size, for a computer to draw near figures from. It is asked for as
// artSrc(rec.xSharp, rec.xHalf), so a phone takes the half in its place, and the app never carries it: not even for a
// kind in KEEP_FULL, which brings back the full-size files and nothing larger.
const SHARP = '-sharp';

// Every art path a built page names, sorted: any quoted string that begins art/, which is build.py's own rule for the
// manifests it inlines (art_paths), so the list is what THIS page can ask for and nothing else
export function artNamed(page) {
  const set = new Set();
  for (const m of page.matchAll(/"(art\/[^"\\]+)"/g)) set.add(m[1]);
  return [...set].sort();
}

// The named files split into what the app carries and what it leaves out (and, apart, the ASTC twins it does not carry): a file is left out when its -half twin is named
// too and its kind keeps no full-size files; a -sharp copy, whose twin is its record's <name>-half, whatever its kind keeps
export function artTouch(named, keepFull = KEEP_FULL) {
  const stems = new Set(named.map(artStem));
  const carry = [], leave = [], twins = [];
  for (const p of named) {
    if (artKind(p).startsWith('astc-') && !KEEP_ASTC.has(artKind(p))) { twins.push(p); continue; }   // Round 256
    const stem = artStem(p), sharp = stem.endsWith(SHARP);
    const half = stems.has((sharp ? stem.slice(0, -SHARP.length) : stem) + '-half');
    (half && (sharp || !keepFull.has(artKind(p))) ? leave : carry).push(p);
  }
  return { carry, leave, twins };
}
