# Data and font licenses

Philly3D's code is MIT (see `LICENSE`). The data the page embeds comes from several open
sources under their own terms. This file is a factual inventory of what came from where,
which scripts made each file, and what each source's license asks. It is not legal advice.

## OpenStreetMap (ODbL 1.0)

The following files in `3d-model/` are derivative databases of OpenStreetMap data,
© OpenStreetMap contributors, made available under the Open Database License 1.0
(https://opendatacommons.org/licenses/odbl/1-0/):

| File | Made by | From |
|---|---|---|
| `scene.json`, `scene_wide.json`, `scene_south.json` | `process_osm.py` (heights patched by `lidar_core.py` / `lidar_join.py`, attributes by `patch_scenes_facade.py`) | the raw Overpass dumps `osm_raw.json` / `osm_wide_raw.json` / `osm_south_raw.json` (not committed) |
| `parts_wide.json` | `process_osm.py` | OSM `building:part` ways in the wide dump |
| `wide.b64` | `pack_wide.py` | `scene_wide.json` + `scene_south.json` + `parts_wide.json` |
| `city.b64` | `pack_city.py` | `osm_city_raw.json` (not committed; fetched by `fetch_city.py`) |
| `street_labels.json`, `street_sdf.json` | `bake_street_labels.py`, `bake_street_sdf.py` | street names and geometry in the three scene files |
| `overpasses.json` | `bake_overpasses.py` | bridge / tunnel / layer tags and geometry in the raw dumps |
| `traffic.b64` (in part) | `bake_traffic.py` | OSM drivable-way geometry, oneway and tunnel tags; the traffic volumes themselves are PennDOT data (below) |
| `wwb.json` | `fetch_south.py` | the Walt Whitman Bridge motorway alignment |
| `wide_names.json` | hand-compiled from OSM names and tags plus `wide_landmarks_research.json` | OSM landmark names |
| `nw_water.json` | `fetch_nw_water.py` | Overpass water polygons over the NW hills box |
| `report_wide.json`, `report_south.json` | `process_osm.py` | summary statistics of the extracts |

`lidar_city_heights.json` is keyed by OSM way id; its height values are City of
Philadelphia data (below). The raw Overpass dumps and `city_tiles/` are OSM data too.

What ODbL asks: attribution wherever the data or works made from it are published, and
share-alike (the same license) for any derivative *database* that is publicly used. The
rendered page is a Produced Work under the license and carries the notice in two places. A
credit on the screen as the city opens reads "Map data © OpenStreetMap" (Round 277; it folds
away five seconds on, or at the first touch, click, scroll or key), and the About panel
(reached from that credit's Credits word, the guide's Credits link and the `i` key) names
every source. Both link to https://www.openstreetmap.org/copyright, and the About panel says
the OpenStreetMap-derived databases are available under the license on request. That link
must stay in any copy of the page, and the files above must keep this notice if they are
redistributed. (From Round 87 to Round 276 the notice stood in the About panel alone.
OpenStreetMap's attribution guideline asks for the credit on the map itself, readable
without a tap, so that was short of it.)

| `rail_amtrak.json` | `bake_rail.py` | Overpass: the `railway=rail` ways Amtrak operates over the far-ring box and the Northeast Corridor and Keystone Corridor ways by name (Round 80), the track the live trains ride and the drawn corridor |
| `patco.json` | `fetch_patco.py`, `bake_patco.py` | Overpass: the `railway=subway` ways PATCO operates between 8th and Market and Broadway (Round 141), the track its scheduled trains ride over the Ben Franklin Bridge |

## City of Philadelphia open data (each dataset under its own terms)

`septa_stops.json` (`fetch_septa_stops.py` → `bake_septa_stops.py`) is SEPTA's public GTFS release
(github.com/septadev/GTFS) and its Arrivals station list: stop ids, names, positions and the routes
serving them. SEPTA marks belong to SEPTA; the page is unaffiliated.

| File | Made by | Source |
|---|---|---|
| `places.json` | `fetch_places.py` → `bake_places.py` | Philadelphia Register historic districts (City of Philadelphia, phl.carto.com) and the Philadelphia Neighborhoods boundaries (OpenDataPhilly's own data storage). The neighborhoods' dataset page gives the license as Creative Commons 4.0 (CC BY 4.0) and asks that the data be attributed to Robert Cheetham, not to the City; the About panel does so since Round 277. |
| `civic.json` | `fetch_civic.py` → `bake_civic.py` | The Free Library's branch locations (`library_locations`) and Parks & Recreation's program sites (`PPR_Program_Sites`, the recreation and older adult centers), City of Philadelphia via the City ArcGIS: names, addresses, phone numbers and branch-page links on the Round 134 cards |
| `markets.json` | `fetch_markets.py` → `bake_markets.py` | Farmers' Market Locations (`Farmers_Markets`, City of Philadelphia via OpenDataPhilly / City ArcGIS): names, hours, season, payments and websites shown on the tents' cards |
| `landmarks.json` | `fetch_landmarks.py` → `bake_landmarks.py` | City Landmarks (`Landmark_Poly`, `Landmark_Points`, Office of Innovation and Technology via OpenDataPhilly / City ArcGIS): the names and positions of the city's schools, places of worship, parks, hospitals and other named places, for the search index |
| `markers.json`, the `a` rows | `fetch_markers.py` → `bake_markers.py` | Percent for Art (`Percent_for_Art_Public`, Office of Arts, Culture and the Creative Economy via OpenDataPhilly / City ArcGIS): titles, artists, dates, media and locations on the plinths' cards, with a link to the city's own image PDF (never copied) |
| `trees.b64`, `tree_names.json` | `fetch_trees.py` → `pack_trees.py` | Philadelphia Parks & Recreation Tree Inventory 2025 (OpenDataPhilly / City ArcGIS) |
| `poles.b64` | `fetch_poles.py` → `pack_poles.py` | Streets Department Street Poles inventory (OpenDataPhilly / City ArcGIS, 203,058 poles) |
| `nw_parks.json` | `fetch_nw_parks.py` | Parks & Recreation `PPR_Properties` parkland boundaries (OpenDataPhilly) |
| building heights: `lidar_city_heights.json`, the `h` / `roof` values in the scene files, `lidar_report.json` | `fetch_footprints.py` → `lidar_join.py`; `lidar_core.py` | `LI_BUILDING_FOOTPRINTS` (Licenses & Inspections / OIT) with 2022-LiDAR-derived maximum heights; the 2022 QL1 LiDAR point cloud of the City's survey (NOAA Digital Coast COPC tiles, cached in `lidar_cache/`, not committed) for the core roof forms |
| facade attributes: the `fa` values in the scene files and the packed `attr` word in `wide.b64` / `city.b64` | `fetch_opa.py` → `opa_join.py` → `patch_scenes_facade.py` | Office of Property Assessment property records (phl.carto.com) |
| roof colours: `facade_palette.json` and the `rp` / roof indices | `roof_colors.py` → `patch_scenes_facade.py` | `CityImagery_2024_3in` orthophoto tiles (City of Philadelphia ArcGIS Online) |

Corrected Dec 2, 2026 (Round 277). This section used to say the City's datasets are generally
CC-BY 4.0. They are not. Read on OpenDataPhilly that day, the Building Footprints page gives
its license as the "City of Philadelphia License", and the research for the Dec 2 plan found
the same label on most of the City's own datasets. That license is the City's Terms of Use
and Disclaimer (https://github.com/CityOfPhiladelphia/terms-of-use/blob/master/LICENSE.md).
It grants no explicit right to copy or republish and says nothing about commercial use either
way; the City keeps all its proprietary rights in the data, gives no warranty, may change the
terms without notice, has the user indemnify it, and names Pennsylvania law with the Eastern
District of Pennsylvania or the Philadelphia Court of Common Pleas as the forum. It asks for
no attribution; the About panel credits the City and the department for each dataset all the
same. Only some datasets on the portal are Creative Commons (the Neighborhoods boundaries
above). Not every dataset in the table was checked one by one: read a dataset's own page on
OpenDataPhilly before reusing a file, and before any paid use of the page ask the City's open
data office in writing (the Dec 2 plan's F8).

## Pennsylvania Historical and Museum Commission (public domain)

The `m` rows of `markers.json` (`fetch_markers.py` → `bake_markers.py`) are the Commission's
historical markers in Philadelphia County from the Pennsylvania open data portal
(https://data.pa.gov/resource/xt8f-pzzz.json, dataset "Pennsylvania Historical Markers,
Historical and Museum Commission", license Public Domain, attribution PHMC): each marker's
name, dedication date, type, location and the marker text itself, shown verbatim on the
card apart from the dash rule. The page credits the Commission.

## BOMA Philadelphia (the Building Illumination Calendar)

`lights.json` (`fetch_lights.py` → `bake_lights.py`) carries the dates, colours and cause names
of the requests listed on BOMA Philadelphia's public Building Illumination Calendar
(https://www.bomaphila.com/building-illumination-calendar), a public listing of the nights the
city's building owners are asked to light their crowns for a cause. Only the date range, the
colour words and a cleaned cause name are kept (no descriptions, no images, no links),
refreshed at each build and twice a day on philly3d.com. BOMA Philadelphia is credited on the
page and is not affiliated with it.

## USGS (public domain)

`dem.json`, `dem_wide.json`, `dem_south.json`, `dem_city.json`, `dem_nw.json` (written by
`fetch_wide.py`, `fetch_south.py`, `fetch_city.py`, `fetch_dem_nw.py`) are resampled from
the USGS National Elevation Dataset / 3DEP 10 m grid. USGS elevation data is a work of the
United States government and in the public domain.

## PennDOT (open data)

The traffic volumes in `traffic.b64` (`fetch_traffic.py` → `bake_traffic.py`) are annual
average daily traffic counts from PennDOT's Roadway Management System (RMSTRAFFIC), published
as open data on the Pennsylvania open-data portal. Attribution to PennDOT is carried in the
About panel.

## Live feeds (fetched by the page, not embedded)

Retired in Round 279 (the clean feed profile: each of these carried terms for personal or
non-commercial use only, or a mark the product may not carry): the Blitzortung.org lightning strikes
(the page no longer reads `lightning.json`), SEPTA's logo on the vehicles' badges (a bus and a trolley
drawn by the page) and on the El stations' signs, ESPN's team logos on the score cards, and the
public CORS proxies (allorigins, codetabs, corsproxy) the flights once fell back to.

SEPTA TransitView (SEPTA's public API; SEPTA marks belong to SEPTA and the page carries a
non-affiliation notice), Indego station status (Bicycle Transit Systems), adsb.fi community
ADS-B data through the philly3d.com `/adsb` proxy, aisstream.io AIS positions through the
philly3d.com relay (`ops/ais_relay.py` writes `ais.json`; the key stays on the server, and the page
opens no socket of its own; aisstream.io publishes no terms, so Round 279 hid the ships and Round 280
brought them back until a licensed source replaces it, our own receiver feeding AISHub, which must
happen before anything is sold), Open-Meteo
(CC-BY 4.0), the Ticketmaster Discovery API for concert listings (philly3d.com keeps a trimmed
copy of the city's music events for the next three days, refreshed every fifteen minutes, kept
across a failed refresh and dropped by the page once it is three hours old, holding nothing
outside that window; names, times, venues, one image link and the ticket link belong to Ticketmaster
and are shown with a link to the event page; the page is unaffiliated), the City of
Philadelphia's Air Management Services latest core-site readings (Department of Public Health,
ArcGIS Online, City of Philadelphia License; read by the page every fifteen minutes, nothing
stored: the PM2.5 sets the haze and the AQI line on the time panel), the Streets Department's
street closure permits and paving status (StreetSmartPHL and LaneClosure_Master on the City
ArcGIS, City of Philadelphia License; philly3d.com keeps a trimmed copy refreshed every thirty
minutes, the permits in force with their purpose, dates and the city's permit link, dropped by
the page once it is three hours old), Amtrak train positions through the Amtraker API
(https://amtraker.com, a community mirror of Amtrak's own tracker by piemadd, its data under
the Open Data Commons Attribution License, ODC-By 1.0, which asks for prominent attribution:
the credit shown as the city opens names Amtraker while the Trains layer is on (Round 277)
and the About panel names it always; philly3d.com keeps a copy of the trains
near the city refreshed every thirty seconds, the page pulls Amtraker itself when that copy
is stale; Amtrak is a registered service mark of the National Railroad Passenger Corporation
and the page is unaffiliated), PATCO's timetable from its public GTFS feed (the permalink its developer
page links, www.ridepatco.org/developers; no licence is stated there or in the Mobility Database's entry
mdb-3035; baked into the page at each build, the trains shown where the schedule puts them and labelled
scheduled, never live; PATCO is a service of the Delaware River Port Authority and the page is unaffiliated), ESPN's public team schedules for the four Philadelphia teams,
read by the page to know a game day (nothing stored; no team logo is drawn since Round 279; the page is unaffiliated), SEPTA's
live v2 trips, stops and elevator feeds and its Arrivals departure boards, read when a stop or
station card is open (nothing stored), the National Weather Service's active alerts and the latest
observations at Philadelphia International and Northeast Philadelphia airports (KPHL, KPNE; public
domain, api.weather.gov; read every five minutes, nothing stored: a thunderstorm reported there brings
the storm in, and the cloud cover feeds the deck; since Round 279 the lightning is drawn from that
thunderstorm alone, at places the model picks, and no strike data is read), the Office of Emergency Management's cooling and warming sites
(`Warming_Cooling_Sites_PUBLICVIEW` on the City ArcGIS) while a heat or cold alert stands, the City's
property records on phl.carto.com (the Office of Property Assessment, the Water Department's parcels,
the Historical Commission's register and local districts, Licenses and Inspections' permits, read only
when a building is tapped; no owner names or values are shown and nothing is stored), and
OpenStreetMap Nominatim for search (ODbL data; subject to the Nominatim usage policy). Each
feed has its own terms of use; the page credits them.

## Fonts (SIL Open Font License 1.1)

Montserrat (Julieta Ulanovsky and contributors) is used for all type: the embedded woff2
faces in `3d-model/style.css`, `3d-model/brand/Montserrat-SemiBold.ttf` (the wordmark) and
`3d-model/MontserratItalic.ttf` (the street-name SDF atlas). The license text is at
`3d-model/brand/OFL.txt`. The OFL permits embedding and redistribution; the font may not be
sold on its own and any modified version must carry a different name.

## Live scores and street imagery

Scores over the venues come from ESPN's public scoreboards at request time and are not
stored; the page credits ESPN and is unaffiliated. The wall-colour pass (`fetch_mapillary.py`,
`bake_wall_colors.py`) uses Mapillary street-level imagery, licensed CC BY-SA 4.0
(https://www.mapillary.com/terms): only derived block-face colours ship, never the images,
and the About panel names Mapillary. Overture Maps
buildings (`fetch_overture.py`, ODbL for its OSM-derived rows) were checked as a cross-check
only; nothing from them ships.

## Research and hand-written files

`meta.json`, `realism_research.json`, `headhouse_blocks_research.json`,
`fenestration_research.json`, `wide_landmarks_research.json`, `south_geometry_research.json`
and `geo_audit.json` are notes compiled from public sources (photographs, CTBUH, DRPA, OPA,
city LiDAR, OSM tags). They are covered by the repository's MIT license; facts drawn from
OSM or City data remain subject to the terms above.

## Three.js

`3d-model/three.min.js` is Three.js r149, MIT License, © 2010–2023 three.js authors.
