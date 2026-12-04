#!/usr/bin/env python3
"""Assemble the single-file Philly3D page (society-hill-towers.html).

Everything the page needs — Three.js, the app, the styles, every packed data
blob — is inlined so one file serves philly3d.com with no assets beside it.
"""
import argparse, base64, json, os, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).parent
# SHT_BUILD_OUT puts the page (and its manifest) somewhere else: a scratch test build that never touches the committed page
OUT = pathlib.Path(os.environ["SHT_BUILD_OUT"]).resolve() if os.environ.get("SHT_BUILD_OUT") else ROOT / "society-hill-towers.html"

ap = argparse.ArgumentParser()
ap.add_argument("--allow-missing", action="store_true", help="ship without an input instead of aborting")
args = ap.parse_args()

# Every data input with a byte floor (~80% of its Sep 2026 size). An interrupted
# pack or a moved file used to ship a city missing 180k buildings behind a
# cheerful "wrote N MB" and a clean "Ready"; now the build refuses.
REQUIRED = {
    "scene.json": 550_000, "meta.json": 10_000, "about_body.html": 3_000,
    "dem.json": 120_000, "dem_wide.json": 350_000, "dem_south.json": 120_000, "dem_city.json": 620_000,
    "dem_nw.json": 140_000, "wwb.json": 250, "wide_walls.b64": 100_000, "city_limit.json": 2_500, "wide_names.json": 3_000, "facade_palette.json": 300,
    "wide.b64": 4_800_000, "city.b64": 8_200_000, "outskirts.b64": 1_640_000, "storefronts.b64": 40_000, "trees.b64": 420_000, "poles.b64": 1_300_000, "paved.b64": 250_000, "traffic.b64": 100_000, "people_walk.b64": 98_000,
    "street_labels.json": 70_000, "street_sdf.json": 1_200_000, "tree_names.json": 8_000, "places.json": 12_000,
    "overpasses.json": 80_000, "nw_parks.json": 45_000, "nw_water.json": 55_000, "parking_south.json": 9_000, "septa_stops.json": 340_000, "civic.json": 12_000,
    "towers.json": 4_000, "schuylkill.json": 8_000, "delaware.json": 8_000, "markets.json": 3_000, "markers.json": 120_000, "landmarks.json": 100_000, "rail_amtrak.json": 30_000, "patco.json": 7_500, "subway.json": 40_000,
    "lights.json": 500, "boathouses.json": 2000,
}
MAX_HTML = 75_000_000   # runaway-growth tripwire, raised from 25 MB on 2026-09-02 for the roof, colour and storefront passes (the page was ~25 MB; the old 16 MB artifact cap is long moot)
# Packed int16 blobs are stored byte-planar (header, all low bytes, all high
# bytes): DEFLATE then sees two smooth streams instead of one interleaved mess,
# 22% off the gzipped page with no packer change. app.js's unb64() re-interleaves.
# traffic.b64 grows 5% shuffled (short deltas), so it stays interleaved.
PLANAR = {"wide.b64": "WIDE", "city.b64": "CITY", "outskirts.b64": "OUTSKIRTS", "trees.b64": "TREES", "poles.b64": "POLES", "storefronts.b64": "STOREFRONTS",
          "paved.b64": "PAVED"}   # paved.b64's header is 8 bytes, not 16: the shuffle keeps the first 16 verbatim either way and unb64 undoes it byte for byte
SIZES = []   # (label, bytes) for the report

def path_of(name):
    p = ROOT / name
    if not p.exists():
        if args.allow_missing:
            print(f"WARNING: {name} missing, shipping without it")
            return None
        sys.exit(f"FATAL: missing input {p} (pass --allow-missing to ship without it)")
    n = p.stat().st_size
    floor = REQUIRED.get(name, 0)
    if n < floor and not args.allow_missing:
        sys.exit(f"FATAL: {name} is {n:,} bytes, below its {floor:,}-byte floor: half-written pack? (--allow-missing overrides)")
    return p

def text_of(name, default):
    p = path_of(name)
    return p.read_text(encoding="utf-8").strip() if p else default

def dem_of(name, ndigits):
    """DEM grids: rounded (10 cm is invisible on a 25-150 m grid) and compact."""
    p = path_of(name)
    if not p:
        return "null"
    d = json.loads(p.read_text(encoding="utf-8"))
    d["rows"] = [[None if v is None else round(v, ndigits) for v in row] for row in d["rows"]]
    return json.dumps(d, separators=(",", ":"))

def blob_of(name):
    """A packed base64 blob, byte-plane shuffled when PLANAR says so."""
    text = text_of(name, "")
    if text and name in PLANAR:
        raw = base64.b64decode(text)
        if len(raw) < 16 or (len(raw) - 16) % 2:
            sys.exit(f"FATAL: {name} body is not a 16-byte header + int16 body")
        body = raw[16:]
        text = base64.b64encode(raw[:16] + body[0::2] + body[1::2]).decode("ascii")
    return text

# Every data const ships as its own <script>, so the veil can count the bytes as
# they land (the PG block below); the split is only ever at a const boundary,
# never inside a base64 string. Top-level const/let in classic scripts share one
# global lexical scope, so app.js sees them exactly as it did from the single tag.
DATA_PARTS = []   # (label, js) in page order

def part(label, js):
    DATA_PARTS.append((label, js))

def const(label, js):
    SIZES.append((label, len(js)))
    part(label, f"const {label} = {js};\n")

def let_blob(label, name):
    b64 = blob_of(name)
    SIZES.append((label, len(b64)))
    part(label, f'let {label} = "{b64}";\n')

template = (ROOT / "template.html").read_text(encoding="utf-8")
css = (ROOT / "style.css").read_text(encoding="utf-8")
three = (ROOT / "three.min.js").read_text(encoding="utf-8")
# Three.js is pinned: r152+ removed outputEncoding/sRGBEncoding and turned on
# colour management, and app.js's ~250 colour constants are tuned to r149's
# legacy pipeline. A drop-in upgrade throws or repaints the city; see the note
# beside renderer.outputEncoding in app.js before changing this.
THREE_REV = "149"
m = re.search(r'"use strict";const e="(\d+)"', three)
if not m or m.group(1) != THREE_REV:
    sys.exit(f"FATAL: three.min.js is r{m.group(1) if m else '?'}, expected r{THREE_REV} (see the pin note in build.py)")
app = (ROOT / "app.js").read_text(encoding="utf-8")

# The landmark rebuilds (Round 161): rebuilds/_kit.js (the modelling kit) and one file per rebuilt building, inlined as
# one script ahead of app.js. Each building file calls RB.add({ id, name, center, skip, views, build(api) }); app.js
# skips the generic footprints under each `skip` ring in the wide loop and builds the rest in 'Rebuilding the landmarks'.
# SHT_REBUILDS=t30,gc keeps only those (a scratch test build); SHT_REBUILDS=none keeps none.
RB_DIR = ROOT / "rebuilds"
rb_only = os.environ.get("SHT_REBUILDS")
rb_files = sorted(p for p in RB_DIR.glob("*.js") if p.name != "_kit.js")
if rb_only:
    keep = {s.strip() for s in rb_only.split(",") if s.strip()}
    unknown = keep - {p.stem for p in rb_files} - {"none"}
    if unknown:
        sys.exit(f"FATAL: SHT_REBUILDS names unknown rebuilds: {sorted(unknown)}")
    rb_files = [p for p in rb_files if p.stem in keep]
    print("rebuilds kept: " + (", ".join(p.stem for p in rb_files) or "none"))
if not (RB_DIR / "_kit.js").exists():
    sys.exit("FATAL: rebuilds/_kit.js is missing")
rebuilds = ("const RB = { defs: [], kit: null, add(def) { RB.defs.push(def); } };\n"
            + (RB_DIR / "_kit.js").read_text(encoding="utf-8") + "\n")
for p in rb_files:
    src = p.read_text(encoding="utf-8")
    if "RB.add(" not in src:
        sys.exit(f"FATAL: rebuilds/{p.name} never calls RB.add(")
    rebuilds += f"// ---- rebuilds/{p.name}\n" + src + "\n"

scene = json.loads(path_of("scene.json").read_text(encoding="utf-8"))   # through the floor check like every other input
meta_path = path_of("meta.json")   # tower facts + landmark research, written by hand after workflow
meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path else {}
about_path = path_of("about_body.html")
about_body = about_path.read_text(encoding="utf-8") if about_path else "<p>Model of the towers and surrounding blocks.</p>"

part("B64_PLANAR", "const B64_PLANAR = " + json.dumps({v: 1 for v in PLANAR.values()} | {"TRAFFIC": 0}, separators=(",", ":")) + ";\n")
const("SCENE_DATA", json.dumps(scene, separators=(",", ":")))
const("META", json.dumps(meta, separators=(",", ":")))
const("DEM", dem_of("dem.json", 2))            # USGS NED 10 m grid, meters ASL, local 25 m cells
const("DEM_WIDE", dem_of("dem_wide.json", 1))
let_blob("WIDE_B64", "wide.b64")
let_blob("WIDE_WALLS_B64", "wide_walls.b64")
const("DEM_SOUTH", dem_of("dem_south.json", 1))
const("WWB_PTS", text_of("wwb.json", "null"))
const("WIDE_NAMES", text_of("wide_names.json", "null"))
# far ring: the rest of Philadelphia (city.b64 at 0.7 m units + 150 m DEM)
const("DEM_CITY", dem_of("dem_city.json", 1))
let_blob("CITY_B64", "city.b64")
# the towns across the city line (outskirts.b64 at 1.0 m units, pack_outskirts.py) and the
# flight limit (city_limit.json: the city line buffered 2 km, fetch_boundary.py)
let_blob("OUTSKIRTS_B64", "outskirts.b64")
# the storefronts (bake_storefronts.py): OSM shops on the facade edges that face the street
let_blob("STOREFRONTS_B64", "storefronts.b64")
const("STOREFRONT_INFO", text_of("storefront_info.json", "null"))   # each storefront's name, trade, hours and place on its wall, in storefronts.b64's order (bake_storefronts.py), Round 189
const("CITY_LIMIT", text_of("city_limit.json", "null"))
# Tier-1 facade pass: sampled roof-color palette (raw sRGB; app divides for the legacy color pipeline)
const("FACADE_PAL", text_of("facade_palette.json", "null"))
# street-name labels (bake_street_labels.py — the packed road formats carry no names)
const("ST_LABELS", text_of("street_labels.json", "null"))
# real street trees (PPR Tree Inventory via fetch_trees.py / pack_trees.py)
let_blob("TREES_B64", "trees.b64")
const("TREE_NAMES", text_of("tree_names.json", "null"))
# historic districts + neighborhood labels (fetch_places.py / bake_places.py)
const("PLACES", text_of("places.json", "null"))
const("MARKETS", text_of("markets.json", "null"))   # the farmers' markets on the clock (fetch_markets.py / bake_markets.py, Round 76)
const("MARKERS", text_of("markers.json", "null"))   # the PHMC historical markers and the Percent for Art works (fetch_markers.py / bake_markers.py, Round 77)
const("LIGHTS_CAL", text_of("lights.json", "null"))   # the BOMA building illumination calendar (fetch_lights.py / bake_lights.py, Round 81)
const("LANDMARKS", text_of("landmarks.json", "null"))   # the city basemap's named places for the search index (fetch_landmarks.py / bake_landmarks.py, Round 78)
# street-name SDF atlas (bake_street_sdf.py — crisp lettering at any zoom)
sdf = text_of("street_sdf.json", "null")
SIZES.append(("ST_SDF", len(sdf)))
part("ST_SDF", "let ST_SDF = " + sdf + ";\n")
# elevated roads + the Vine Street cut (bake_overpasses.py from the raw OSM dumps)
const("OVERPASSES", text_of("overpasses.json", "null"))
# typical traffic volumes (fetch_traffic.py / bake_traffic.py — PennDOT AADT on OSM ways)
let_blob("TRAFFIC_B64", "traffic.b64")
# the walls beside those ways (bake_people_walk.py, Round 227): how far the nearest wall stands from each way's centreline, read only
# under ?people=1. Its body is already laid in byte planes, so it is not in PLANAR
let_blob("PEOPLE_WALK_B64", "people_walk.b64")
# NW hills patch: 50 m DEM (fetch_dem_nw.py, border pre-feathered to dem_city),
# PPR parkland boundaries and full-fidelity creek/canal rings (fetch_nw_parks.py / fetch_nw_water.py)
const("DEM_NW", dem_of("dem_nw.json", 1))
const("NW_PARKS", text_of("nw_parks.json", "null"))
# the sports complex's surface lots (fetch_parking.py), asphalt flats under the outer districts
const("PARKING_SOUTH", text_of("parking_south.json", "null"))
const("SEPTA_STOPS", text_of("septa_stops.json", "null"))   # SEPTA bus stops and Regional Rail stations (bake_septa_stops.py, Round 133)
const("CIVIC_DATA", text_of("civic.json", "null"))   # the Free Library branches and the PPR centers (bake_civic.py, Round 134)
# the Center City towers' facade archetypes, crowns and night accents (bake_towers.py), joined by position
const("TOWERS", text_of("towers.json", "null"))
const("SCHUYLKILL_DATA", text_of("schuylkill.json", "null"))
const("DELAWARE_DATA", text_of("delaware.json", "null"))   # the tidal Delaware's outline (bake_delaware.py): the shoreline past the DEM and the sheets past the ground box
const("BOATHOUSES", text_of("boathouses.json", "null"))
const("RAIL_AMTRAK", text_of("rail_amtrak.json", "null"))   # Amtrak's tracks through the city (bake_rail.py, Round 80): the live trains ride them
const("PATCO_DATA", text_of("patco.json", "null"))   # PATCO's track and timetable over the Ben Franklin Bridge (bake_patco.py, Round 141): scheduled trains, not live
const("SUBWAY", text_of("subway.json", "null"))   # the underground L, B and PATCO stations, their entrances and timetables (bake_subway.py, Round 267)
const("VEHICLE_ART", text_of("vehicle_art.json", "null"))   # the vehicles' generated atlases and profiles (bake_vehicle_art.py), the realism pass
const("STREET_FURN", text_of("street_furniture.json", "null"))   # signals, stop signs, hydrants, benches, bins from OSM (bake_street_furniture.py), the realism pass
const("I95_DATA", text_of("i95.json", "null"))   # I-95's carriageways for its highway lamps, in the city and past it (bake_i95.py, Round 148)
const("CLOUDS_DATA", text_of("clouds.json", "null"))   # the low-poly cloud models (pack_clouds.py): the cloud field of Round 67
const("TREE_ART", text_of("tree_art.json", "null"))   # the trees' species images (bake_tree_art.py): side and top cards by season, Oct 12
const("GROUND_ART", text_of("ground_art.json", "null"))   # the generated lawn, verge and street textures (bake_ground_art.py), Round 183
const("WALL_ART", text_of("wall_art.json", "null"))   # the walls' and pitched roofs' generated materials and the roofs' snow (bake_wall_art.py), the realism pass
const("LAND_MASK", text_of("land_mask.json", "null"))   # the ground's land mask: built up, woods, river bank (bake_landmask.py), the realism pass
const("WATER_ART", text_of("water_art.json", "null"))   # the realism pass's pier deck and white water (bake_water_art.py), Oct 12
const("FRONTS_DATA", text_of("fronts.json", "null"))   # the house fronts' atlases and the towers' tiles (bake_fronts.py), Round 175 on
const("STREET_FLOOR_ART", text_of("street_floor_art.json", "null"))   # the street floors made again, clean masks and four lit lobbies over FRONTS_DATA.bases, read under ?streetfloor= (bake_street_floors.py), Round 243
const("STREET_ART", text_of("street_art.json", "null"))   # the streets' generated textures (bake_street_art.py), the realism pass
const("STOREFRONT_ART", text_of("storefront_art.json", "null"))   # the storefronts' generated shopfronts (bake_storefront_art.py), Round 189
const("BLADE_ART", text_of("blade_art.json", "null"))   # the blade signs' six generated blanks on one sheet (bake_blade_art.py), the realism round two
const("CITYHALL_ART", text_of("cityhall_art.json", "null"))   # City Hall's generated facades (bake_cityhall_art.py), Round 191
const("GLORY_ART", text_of("glory_art.json", "null"))   # Glory Beer Bar & Kitchen's elevations, swatches and rooms (bake_glory_art.py), Round 191
const("GLASS_ART", text_of("glass_art.json", "null"))   # the glass towers' curtain-wall systems, frame and room atlases (bake_glass_art.py over glass_systems.json), Round 192
const("TAVERN_ART", text_of("tavern_art.json", "null"))   # A Man Full of Trouble's atlas: its brick, shingles, paint, marble and openings (bake_tavern_art.py), Round 199
const("INDHALL_ART", text_of("indhall_art.json", "null"))   # Independence Hall's atlas: its brick, shingles, paint, marble and openings (bake_indhall_art.py), Round 210
const("TOWER_ART", text_of("tower_art.json", "null"))   # the buildings round City Hall in their own facades: the atlas and each building's cells (bake_tower_art.py), Round 198
const("SHT_ART", text_of("sht_art.json", "null"))   # the Society Hill Towers' concrete (bake_sht_art.py), Round 195
const("LIBERTY_ART", text_of("liberty_art.json", "null"))   # One and Two Liberty Place's granite base and crown glazing (bake_liberty_art.py), Round 195
const("COMCAST_ART", text_of("comcast_art.json", "null"))   # the Comcast Technology Center's cladding strip (bake_comcast_art.py), Round 195
const("STADIUM_ART", text_of("stadium_art.json", "null"))   # the sports complex's generated walls, seat rows, turf and clay (bake_stadium_art.py), Round 195
const("NJ_ART", text_of("nj_art.json", "null"))   # the USS New Jersey's plating, bulkhead, deck and teak atlas (bake_nj_art.py), Round 195
const("MOSHULU_ART", text_of("moshulu_art.json", "null"))   # the Moshulu's hull plating and teak deck (bake_moshulu_art.py), Round 195
const("OLYMPIA_ART", text_of("olympia_art.json", "null"))   # the cruiser Olympia's plating, superstructure, deck and buff atlas (bake_olympia_art.py), Round 215
const("BRIDGE_ART", text_of("bridge_art.json", "null"))   # the Delaware bridges' steel, granite and concrete and the Ben Franklin's anchorage elevations (bake_bridge_art.py), Round 195
const("ASTC_ART", text_of("astc_art.json", "null"))   # the phone art's ASTC twins (bake_astc.py, Round 256): read on every touch device on WebGL 2 with the extension, the website as the app since Round 278 (?astc=0 refuses)
const("PEOPLE_ART", text_of("people_art.json", "null"))   # the walking people's atlases: thirty figures, ten a wardrobe (cold, cool, warm), eight pictures a step in three views (bake_people_art.py), Rounds 227 and 242; read by the walkers' drawing under ?people=1 (app.js, peopleCells)


def art_paths(o):
    """Every art/ path a manifest names (Round 184: the generated images are files beside the page, art_files.py)."""
    if isinstance(o, str):
        return [o] if o.startswith("art/") else []
    if isinstance(o, dict):
        return [p for v in o.values() for p in art_paths(v)]
    if isinstance(o, list):
        return [p for v in o for p in art_paths(v)]
    return []


# the art the page will ask for must all be there: deploy_philly3d.sh ships art/ beside the page, the app copies it in
ART_FILES = []
for name in ("tree_art.json", "ground_art.json", "fronts.json", "street_floor_art.json", "wall_art.json", "land_mask.json", "water_art.json", "cityhall_art.json",
             "glory_art.json", "storefront_art.json", "blade_art.json", "glass_art.json", "tavern_art.json", "indhall_art.json", "tower_art.json", "sht_art.json", "liberty_art.json", "comcast_art.json", "stadium_art.json", "nj_art.json", "moshulu_art.json", "olympia_art.json", "bridge_art.json", "people_art.json", "astc_art.json"):
    if (ROOT / name).exists():
        man = json.loads((ROOT / name).read_text())
        if re.search(r'"data:image/', (ROOT / name).read_text()):
            sys.exit(f"FATAL: {name} still inlines data URLs; re-run its bake (Round 184 writes the images to art/)")
        ART_FILES += art_paths(man)
if (ROOT / "street_art.json").exists():   # the streets' own manifest (the realism pass)
    ART_FILES += art_paths(json.loads((ROOT / "street_art.json").read_text()))
missing = [p for p in ART_FILES if not (ROOT / p).exists()]
if missing:
    sys.exit(f"FATAL: {len(missing)} art file(s) the manifests name are missing, first {missing[0]}")
ART_BYTES = sum((ROOT / p).stat().st_size for p in ART_FILES)
# the vehicles' manifest (the realism pass), held to the same two rules
if (ROOT / "vehicle_art.json").exists():
    _veh_text = (ROOT / "vehicle_art.json").read_text()
    if re.search(r'"data:image/', _veh_text):
        sys.exit("FATAL: vehicle_art.json still inlines data URLs; re-run bake_vehicle_art.py")
    _veh_art = art_paths(json.loads(_veh_text))
    _veh_missing = [p for p in _veh_art if not (ROOT / p).exists()]
    if _veh_missing:
        sys.exit(f"FATAL: {len(_veh_missing)} art file(s) the manifests name are missing, first {_veh_missing[0]}")
    ART_FILES += _veh_art
    ART_BYTES += sum((ROOT / p).stat().st_size for p in _veh_art)
const("NW_WATER", text_of("nw_water.json", "null"))
# streetlights (Streets Department pole inventory, fetch_poles.py / pack_poles.py)
let_blob("POLES_B64", "poles.b64")
const("POLE_FAMILIES", text_of("pole_families.json", "null"))   # the realism round: each pole's family, 2 bits in poles.b64's order (bake_pole_families.py)
# the paved ground (fetch_paved.py / pack_paved.py): surface lots, industrial and port yards,
# rail yards and aprons, laid by the app under the parks and streets so the meadow stops
# showing where the city is asphalt in life
let_blob("PAVED_B64", "paved.b64")
# the outer districts' sidewalks (bake_sidewalks.py, the realism pass), laid on the drawn ground between the kerbs and the facades
let_blob("SIDEWALKS_B64", "sidewalks.b64")

# Download progress. Nothing used to move on the veil until the whole page had
# arrived and parsed. PG() rewrites the veil's load line, and a PG(i, n) tick
# follows every data chunk, running as the parser reaches it, so the line
# advances with the bytes. The transfer maps to 0-70%; app.js's build steps take
# the line from there.
# Round 276: the build's own id, for what a device keeps between launches (the street lettering's fit, LMEMO in app.js): a
# hash of everything inlined that shapes the city, so no build ever reads another build's record
import hashlib
_bid = hashlib.sha256()
for _blob in (three, app, rebuilds, *(js for _, js in DATA_PARTS)):
    _bid.update(_blob.encode("utf-8"))
const("BUILD_ID", json.dumps(_bid.hexdigest()[:16]))

# Round 281: in the app the city is in the bundle, read from the device, so it says Unpacking there (app.js's IN_APP rule)
PG_JS = ("window.PG = function (i, n) { var l = document.getElementById('loadmsg'); "
         "var app = /Philly3DApp/.test(navigator.userAgent) || location.protocol === 'capacitor:' || "
         "(location.protocol === 'https:' && location.hostname === 'localhost'); "
         "if (l) l.textContent = (app ? 'Unpacking' : 'Downloading') + ' Philadelphia, ' + Math.round(i / n * 70) + '%'; "
         "var p = document.getElementById('loadProgress'); if (p) p.value = i / n * 70; };")
data_total = sum(len(js.encode("utf-8")) for _, js in DATA_PARTS)
data_html, done = [], 0
for label, js in DATA_PARTS:
    done += len(js.encode("utf-8"))
    # data-blob: the page removes these once its build is done (Round 153: their 27 MB of text outlived their values)
    data_html.append(f"<script data-blob>\n{js}</script>\n<script data-blob>PG({done}, {data_total})</script>")
data_js = "\n".join(data_html)

# brand icons inlined as data: URIs in the head (brand/make_brand.py fills dist/)
BRAND = ROOT / "brand" / "dist"
def brand_b64(name):
    p = BRAND / name
    if not p.exists():
        sys.exit(f"FATAL: missing {p} (run brand/make_brand.py)")
    return base64.b64encode(p.read_bytes()).decode("ascii")
fav_svg_b64 = brand_b64("favicon.svg")
fav_32_b64 = brand_b64("favicon-32.png")
touch_b64 = brand_b64("apple-touch-icon.png")

# the installable app's manifest, written beside the page (manifest.webmanifest, linked from
# the template with a relative href so it works at philly3d.com/ and under Pages' 3d-model/).
# start_url and scope are "./": the page is index.html on the VPS, and 3d-model/index.html
# on Pages is a redirect to the page. Icons ride as data URLs (brand/make_pwa_icons.py), so
# the one manifest needs no icon path that differs between the two homes
MANIFEST = OUT.parent / "manifest.webmanifest"   # beside the page (the scratch build keeps its own)
def icon(name, size, purpose):
    return {"src": "data:image/png;base64," + brand_b64(name), "sizes": f"{size}x{size}", "type": "image/png", "purpose": purpose}
manifest = {
    "name": "Philly3D: A Living Model of Philadelphia",
    "short_name": "Philly3D",
    "description": "Fly a living 3D model of Philadelphia: more than a quarter million buildings, most at their measured height, with live buses, trolleys, trains and flights, under the real sun and weather.",   # Round 279: no ships, no agency named as a claim
    "id": "./",
    "start_url": "./",
    "scope": "./",
    "display": "standalone",
    "orientation": "any",
    "background_color": "#161a1e",
    "theme_color": "#161a1e",
    "icons": [icon("icon-192.png", 192, "any"), icon("icon-512.png", 512, "any"), icon("icon-512-maskable.png", 512, "maskable")],
}
MANIFEST.write_text(json.dumps(manifest, indent=1), encoding="utf-8")

# Round 279 (the phone plan's F3): the light landing page a phone is sent to (template.html's first script, LANDING_ON). It is
# no part of this page: a static file deployed beside it as privacy.html is, with its flyover and poster under art/landing/
# named by their hash (bake_landing.py). Held to the art's rule (every file it names is there) and to its budget: the page,
# the video and the poster under LANDING_MAX, which is the plan's 3 MB less what Google's tag adds on the site. Every
# art/landing/ reference counts, quoted or not and whatever its extension, and each must be named by its hash, which is
# exactly the set the deploy's grep (LANDING_ART in deploy_philly3d.sh) checks live. tests/test_landing.py runs this block
# alone, from LANDING_MAX to the </script> check, against pages of its own: it reads only re, sys, ROOT and path_of.
LANDING_MAX = 2_850_000
_landing_p = path_of("landing.html")
if _landing_p:
    _landing = _landing_p.read_text(encoding="utf-8")
    _landing_art = sorted(set(re.findall(r"art/landing/[^\s\"'<>()]+", _landing)))
    _landing_odd = [p for p in _landing_art if not re.fullmatch(r"art/landing/[a-z0-9-]+\.[0-9a-f]{10}\.[a-z0-9]+", p)]
    if _landing_odd:
        sys.exit(f"FATAL: landing.html names {_landing_odd[0]}, which is not an art file named by its hash (run bake_landing.py)")
    _landing_missing = [p for p in _landing_art if not (ROOT / p).exists()]
    if _landing_missing:
        sys.exit(f"FATAL: landing.html names {len(_landing_missing)} missing file(s), first {_landing_missing[0]} (run bake_landing.py)")
    if not any(p.endswith(".mp4") for p in _landing_art):
        sys.exit("FATAL: landing.html names no flyover under art/landing/ (run bake_landing.py)")
    if re.search(r"\{\{[A-Z_0-9]+\}\}", _landing):
        sys.exit("FATAL: landing.html carries a {{PLACEHOLDER}}: it is served as it is, never filled in")
    LANDING_BYTES = _landing_p.stat().st_size + sum((ROOT / p).stat().st_size for p in _landing_art)
    if LANDING_BYTES > LANDING_MAX:
        sys.exit(f"FATAL: the landing page is {LANDING_BYTES:,} bytes with its video and poster, over LANDING_MAX {LANDING_MAX:,} (bake_landing.py --kbps lower)")

# </script> inside embedded JS strings would terminate the tag early
for name, blob in (("three", three), ("pg", PG_JS), ("app", app), ("rebuilds", rebuilds), ("css", css), ("about", about_body),
                   ("favicon_svg_b64", fav_svg_b64), ("favicon_32_b64", fav_32_b64), ("apple_icon_b64", touch_b64),
                   *(("data:" + label, js) for label, js in DATA_PARTS)):
    if re.search(r"</script", blob, re.I):
        sys.exit(f"FATAL: '</script' found inside {name} blob")

page = (template
        .replace("{{CSS}}", css)
        .replace("{{ABOUT_BODY}}", about_body)
        .replace("{{THREE}}", three)
        .replace("{{PG}}", "<script>" + PG_JS + "</script>")
        .replace("{{DATA}}", data_js)
        .replace("{{REBUILDS}}", rebuilds)
        .replace("{{APP}}", app)
        .replace("{{FAVICON_SVG_B64}}", fav_svg_b64)
        .replace("{{FAVICON_32_B64}}", fav_32_b64)
        .replace("{{APPLE_ICON_B64}}", touch_b64))

left = re.search(r"\{\{[A-Z_0-9]+\}\}", page)
if left:
    sys.exit(f"FATAL: unsubstituted placeholder {left.group(0)} in the page")
if len(page.encode("utf-8")) > MAX_HTML:
    sys.exit(f"FATAL: page is {len(page.encode('utf-8')):,} bytes, over the {MAX_HTML:,} tripwire (raise MAX_HTML if this growth is intended)")

OUT.write_text(page, encoding="utf-8")
size = OUT.stat().st_size

# the report: what went in, and how the page moved against the committed build
SIZES += [("three.min.js", len(three)), ("app.js", len(app)), ("rebuilds", len(rebuilds)), ("style.css", len(css))]
for label, n in sorted(SIZES, key=lambda t: -t[1]):
    if n >= 50_000:
        print(f"  {label:14s} {n:>12,d}")
try:
    prev = int(subprocess.run(["git", "cat-file", "-s", "HEAD:3d-model/society-hill-towers.html"], cwd=ROOT,
                              capture_output=True, text=True, check=True).stdout.strip())
    delta = f" ({size - prev:+,d} bytes vs HEAD)"
except Exception:
    delta = ""
print(f"wrote {OUT} ({size/1e6:.2f} MB){delta}")
print(f"art: {len(ART_FILES)} files, {ART_BYTES/1e6:.1f} MB under art/ (loaded on demand)")
if _landing_p:
    print(f"landing: landing.html with {len(_landing_art)} art file(s), {LANDING_BYTES:,} bytes of LANDING_MAX {LANDING_MAX:,}")
