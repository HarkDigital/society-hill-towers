# Philly3D: the working plan

This is the plan the project is working from now, and where it stands. Any session (any model) picking the work up
should read this file first, then `CLAUDE.md` for the rules and `devlog.md` for the round it is about to touch. Keep
this file current: when a round ships, move its line from "in flight" to "shipped" and correct anything it changed.

Last updated: Dec 5, 2026, after Round 284 (buildings hide a pin only within a tenth of a mile, Mike's call after Round 282's whole gate; Round 283, the support page's address, is another session's and held; Round 281 the App Store pack, F7, built and waiting on Mike's answers and go).

## The work in front: the phone-and-profit plan (approved Dec 2, 2026)

Mike, Nov 30, 2026: "Take a look at this app. Plan a bunch of items that can make it look sharper and more realistic
on a phone. Also give me a separate breakdown of things we could add or do with this that would make it marketable. I
would like to come up with some strategy to make this profitable." He approved the plan on Dec 2. The six-stage plan
of Nov 10 (below) is not replaced: its Stage 4 and 5 work is what put the phone on the full city, and its rules still
bind.

**Where its record is** (an ignored folder, on disk only): `.audit/2026-12-01-phone-and-profit/`. `PLAN.md` there is
the plan as approved (every item's cost, hatch and reason); `verdicts.json` is ten skeptics' corrected spec for each
item (**read an item's verdict before building it**); `phone-proposals.json` and `market-research.json` are the 19
research agents' output; the capture sheets and the reduced beacons are beside them.

**His decisions** (Nov 30 to Dec 2): a side business (a few thousand dollars a month, several hours a week of his own
time); all four ways of earning are acceptable (people pay in the app, businesses pay, sponsors pay, goods and
commissions); everything the app does today stays free; up to about $100 a month before revenue; warm leads in all
four groups (a residential building, real estate agents, architects or developers, city or district groups); he is the
public face, name and face. Approved with the plan as its defaults, and his to change: an email is a free membership
required for the new extras and never a wall in the app (Apple's review rules 5.1.1 (v) and 5.1.2 (ii); the sign-up
wording names future projects, since he wants the list for a later, similar project); a quiet App Store listing in
mid-December with the press push later; the non-commercial feeds swapped for about $80 a month with every layer kept.

**What his iPhone said** (the app's beacons, Nov 26 to 30): the full city (tier 0) since Round 271 with no death; 661
MB at Ready, 777 to 792 in flight (the real ceiling unknown); Auto rests at ratio 1.6, which is 1529 by 704, 28% of
the screen's own pixels; a frame of 33 to 58 ms at the median, set by the scene and not the pixel count. Public: about
one outside visitor a day, and all three iPhone Safari visitors failed.

**Rules it adds to the ones below:** no megabytes for the lighter phone tiers while website iPhones run out of memory;
an item that adds triangles or a pass stays on only after the cost trial (`?abtrial=`, a long press on the word
Graphics in the app) has priced it on the iPhone; the non-commercial feeds and other parties' marks bind the whole
product, a free tier included, so the clean feed profile (F1) comes before any revenue, sponsor or mailing list (Round
279 took out Blitzortung, aisstream, SEPTA's logo, ESPN's logos and the CORS proxies; adsb.fi, keyless Open-Meteo and
ESPN's scoreboard wait for their paid swaps); server changes are asked one at a time.

### The phone plan: where it stands

| Part | Items (the approved plan's numbers) | Status |
|---|---|---|
| Step 0, read before spending | Beacon fields (`cap`, `tf`, `tt`, `cv`, `pl`); the cost trial; one Sharper session; a jetsam report | Fields and trial shipped (Round 277). The long press, the Sharper session and the jetsam file wait on Mike. |
| Batch 1, first deploy (free items) | 1 the ladder at night; 3 anisotropy; 4 Save a Picture in tiles; 8 no cloud shadow under a clear sky; 9 the shadow grid and radius; 11 lamps on the live buses (the lamp pools at 512 px built and left off); 12 shop-name boards at 512 by 64 (full tier); 15 the HUD, finger slop and launch colour | Shipped (Round 277). The anisotropy's cost on the iPhone is owed by the first trial. |
| Batch 1, second deploy | 2 a sharper picture when held still (needs the Sharper reading); 5 tree cards from a baked compressed atlas; 6 every street tree on a phone (trial first); 7 parapet lips and rooftop units; 10 haze and horizon in the city's grade; 12 the people's atlas compressed; 13 a street pace; 14 the people's feet and reach; 16 the pins' depth image every second frame above 150 m (trial first, and only if `pin_through` stays 0) | 6, 7, 10, 12 (with website phones on the twins), 13 and 14 shipped (Round 278), on by default; 6 and 7 stay on only once the long press's trial (`forest`, `lips`, first in its queue) prices them on the iPhone. Left: 2 waits for the Sharper reading; 5 goes with the shader train (the atlas's sizes are baked into the cards' shader text); 16 waits for the trial's `pinmove` reading. |
| Batch 2, programs only a phone compiles | A sharpening pass at the present; alpha to coverage on cutouts and pins; the building shadows finished (applied to the sun's light; read by fronts, skins, town strips, glass and street floors); a filtered shadow edge; night lights that keep their colour; Society Hill's trees casting real shade; tighter street names and art clarity | Not started. |
| Batch 3, the one wide train (every phone program recompiles once) | The phone's tone chunk rewritten once (the grade by uniforms, the straighter day toe, a hue-keeping shoulder, a dither); fog mixed in linear light; a metre of shade inside each flat roof's edge; then, only if their readings hold, contact and canyon shade, lane detail, front glass through the shared optics | Not started. |
| Spend after the readings (his picks) | Auto's top rung at 2.0 (+29 MB); fronts, shopfronts and the town atlas at full size as 6x6 (+9.3 MB, needs ARM's astcenc as a bake tool); mid-rise skins on a phone; rooftop units and longer reaches; party walls nobody sees left out at pack time; the far city as a cached picture | Waits on the readings. |

### Making it pay: where it stands

The foundation, in order:

| # | Do | Status |
|---|---|---|
| F1 | A clean feed profile for the whole product: paid weather through the server, a licensed aircraft feed, licensed scores, our own bus badge, Indego from its official feed, ships hidden until permission or our own receiver, lightning from the weather service's cue with drawn bolts | The free half shipped (Round 279): the lightning from the weather's own storm cue (no Blitzortung), the live ships hidden behind `SHIP_FEED` (no aisstream socket or key; Round 280 put them back on our own relay at Mike's word, Dec 3, "I do not want them removed unless something else is already in place for them", until a receiver feeding AISHub replaces it, before anything is sold), our own bus and trolley badge (no SEPTA logo), no ESPN logo, no public CORS proxy. The lightning relay is retired from the server (Round 280, Mike's go, Dec 3); the AIS relay stays, it feeds the ships again. Waiting on Mike: a fresh aisstream key for the server's `ais.env`, then the old one revoked; where a receiver could stand (a riverside roof or window with power, about $100 to $150); the accounts for the paid swaps (Open-Meteo's API Standard plan, a licensed aircraft key, licensed scores); Indego's written permission (the F8 emails); the subway bullets on SEPTA navy for the lawyer's hour. |
| F2 | A corner credit that folds away after 5 s; an ODbL offer line in About; `DATA-LICENSE.md` corrected | Shipped (Round 277). Open: a contact address for the offer line. |
| F3 | A light landing page for phones (under 3 MB: a flyover video and the App Store button); website phones that enter get the compressed art | The compressed art half shipped (Round 278: every twin but the storefronts' pair); a slow first visit reaches Ready about twice as late; nginx gzips `.astc` since Round 278's coda (Mike's go, Dec 2: 77.5 to 46.9 MB on the wire). The landing page is built (Round 279), routing OFF: `landing.html` (70 KB), a 25 s portrait flyover (2.25 MB) and its poster (131 KB), 2.45 MB of `LANDING_MAX` 2.85 MB, live at philly3d.com/landing.html. It goes on with two lines on the day the App Store listing exists (`LANDING_ON = true` in template.html, `APP_STORE_URL` in landing.html). Waiting on Mike: the listing, and whether Google's smartphone crawler should be sent too. |
| F4 | Measurement inside the policy: share, screenshot, card and store-click events; tagged links; App Store analytics | Shipped (Round 279): eight GA4 events on the website (share_open, share, screenshot, card_open, search, select_content, locate, layer_toggle), tagged share links, click identifiers off the address before GA reads it, links followed from the model kept from GA, the visit bucket on the ready beacon (`vc`). Waiting on Mike: the GA custom definitions (`result`, `layer`, `state`, the landing page's `store`), the Enhanced measurement switches as a second guard (outbound clicks, file downloads, form interactions, site search off; history page views stay off), the stores' own analytics, and the channel tags on his own posts (the table is in devlog Round 279). |
| F5 | A preview picture per shared link (`/at/<neighbourhood>#view` for 158 neighbourhoods), then about 60 hand-written place pages and a sitemap | Not started. |
| F6 | The privacy policy rewritten for membership email, orders and sponsored tags | Not started (his read). |
| F7 | The App Store pack: screenshots from Save a Picture, review notes and a recording, privacy labels; no team names, SEPTA or Rocky in the listing | Built (Round 281, Dec 4): `app/store/` holds the listing, six screenshots each for the 6.9-inch iPhone and the 13-inch iPad, the App Privacy and age-rating answers; https://philly3d.com/support.html is live; the review recording is in the `.audit` folder. Fixed on the way: every bus listed twice on the near me card, the privacy policy's near me sentence, Crash Data in the privacy manifest, "Downloading" and "uploading" in the app's loading line, the guide's building claim. Mike's picks (Dec 4): the United States only (no EU storefront, so no DSA trader declaration); the copyright line 2026 QuincySoft LLC; Navigation, then Travel. Waiting on Mike: the content-rights answer, the review contact, privacy@ or a support@ mailbox, then his go to write the listing, upload, answer App Privacy and submit (target about Dec 11). The real app checked on the iPad Pro 13-inch simulator (full-screen landscape, the picker and the bar fit). |
| F8 | Permission emails (the City's open data office, SEPTA, DRPA, BOMA, Ticketmaster) and one hour with an IP lawyer | Drafts to write; his to send. |
| F9 | A bandwidth check before any push (20,000 visits is about 290 GB) | Not started. |

What to sell, ranked (year one, verified down from the first estimates: consumer lines together $1,000 to $10,000,
business lines $4,000 to $35,000, so the business deliverables lead): 1 the development-review pack ($750 to $2,500 a
project: a proposed building's massing in the measured city, street views, solstice and equinox shadows, a link for
neighbours; it needs a massing tool from a footprint and height with `hitNote`, lot clearing and a print export); 2
the view from a floor and a sun study for condo sales and agents; 3 the living-skyline lobby display (`?kiosk=1` and a
72 h soak); 4 prints and digital renders of any shared view; 5 Plus in the app (new extras only: saved places, alerts,
an hours-of-sun card, large renders); 6 grants and pilots when a call fits. Every deliverable is labelled
illustrative, not a certified study.

**Order of work:** Step 0 and Batch 1 in two deploys (Rounds 277 and 278); the Foundation's F1 to F4 alongside,
then F5 to F7 and the iOS submission; phone Batch 2, the massing tool, the showcase and kiosk mode; phone Batch 3 and
the spend choices once the readings are in; prints, then Plus.

Open notes from Round 279: the lightning relay was retired from the server in Round 280 (pages and app builds before Round 279 now find `/lightning.json` answering 404 and draw no strikes); the AIS relay feeds the ships again since Round 280, and the old aisstream key, which every page before Round 279 carries, needs a fresh key in the server's `ais.env` and then revoking in its account. Nothing drawn changed but the vehicles' badge and the El stations' signs (the ships, hidden in Round 279, are back since Round 280). The landing page is live at its own address and reached by nothing until the switch.

Open notes from Round 278: nothing in it has run on a real iPhone either. For Mike's review in the app: the roof lips' one neutral grey (by day a light stroke on a dark tar roof; a computer's is its wall's colour), the walkers on their compressed atlas (faint colour blotches on clothes at 2x), the air in ground fog (7 to 9 levels brighter than a computer's), the reach factor (1.6 times the eye's height changes nothing visible under 60 m; 3 to 4 would show), and the street pace (shift near the ground is scaled too: 41 m/s at 1.7 m). The far city 2 to 4 km out is still darker and warmer than a computer's until Batch 3 mixes the fog in linear light. nginx gzips `.astc` since the round's coda (Mike's go, Dec 2).

Open notes from Round 277: nothing in it has run on a real iPhone or in a WKWebView yet (the anisotropy's cost, the
pins' fence in WebKit, the wake lock's answer and Save a Picture's share sheet all come from his phone). The ladder
has no smoothness floor (sharpness over smoothness, as he chose): if a night stutters for it, that is the knob. One
reviewer saw a GL error (1282) pending on the headless phone path of the build BEFORE the round, in Society Hill, and
could not make it recur; none was pending in any of the merged build's runs. If a phone-path capture ever misbehaves
there, read `gl.getError()` in a probe first.

## The ask (the Nov 10 plan)

Mike, Nov 9, 2026: "I want you to come up with ways to improve the performance and loading of this app. I also want you
to delve into how to make it more realistic looking. I am open to all ideas." He approved a six-stage roadmap on Nov 10.

His decisions on Nov 9, which shape every stage:
1. Priority: the public's first visit, ahead of his own Mac and iPhone.
2. Realism: all four areas are wanted (light and shadow, the aerial view, street life, landmarks and night).
3. Four standing rules may be reopened where the numbers justify it, each still his own decision before it ships: files
   beside the page, a patch to three.js r149, entering before everything is built, and slow public PCs shedding distant
   detail (never resolution, never on his Mac or in Sharper).
4. People on the sidewalks: yes, walking. On Nov 10 he moved them to the front: "People next".

## Where the research is

The plan came from eleven research lenses (79 proposals, each read against the code by two adversarial verifiers), two
ranked syntheses and a critique. That record is NOT in git (the folder is ignored); it is in the checkout on disk:

`.audit/2026-11-10-performance-and-realism/`
- `PLAN.md`: the approved plan as written on Nov 10 (the measured table, every stage's items, what still needs Mike).
- `lens-*.md`: every proposal with both verdicts. **Read the lens file before building its item: the verifiers'
  amendments are the spec.** Its app.js line numbers are stale by a few thousand lines now; grep for names.
- `synthesis-performance.md`, `synthesis-realism.md`, `critique.md`.

## What the real devices said (measured from the site's own beacons, Oct 26 to Nov 9)

- Public Windows PCs reach Ready in 66 to 103 s. 12 to 57 s of that is compiling shaders one program at a time; 40 to
  50 s is JavaScript; 9 to 21 s is unexplained between steps.
- Apple devices with an empty shader cache: 45 to 59 s, 32 to 34 s of it compiling 138 programs. Warm, the same work
  is about 1 s.
- Mike's iPhone app, warm: 11.2 to 12.6 s. It lives on tier 1 (822 to 858 MB of GPU memory after its first frames);
  tier 0 died about 6 s after Enter from 871 MB.
- Mike's Mac: 26.9 s in October; no pass timings from it yet (he has been asked for a three-minute flight).
- Headline: on a first visit, and whenever a device's shader cache is empty, compiling shaders is the largest single
  cost on every platform.

## The rules the plan runs by

- **One shader train.** A release that changes shared shader text makes every device compile those programs again
  once (30 to 57 s on a cold public PC). Stage 1 changes no shader text. Every shader edit after it ships in ONE batched
  deploy (Stage 2), with new looks behind uniforms or flags. A NEW program under a flag (the people's two) is fine.
- **Two ledgers.** Every item carries its measured frame milliseconds (Mac and iPhone) and phone megabytes before it is
  on by default. The ASTC saving is spent once, on memory or on sharpness, as Mike picks.
- **One vertex layout.** The roofs' new bits (Stage 2) and the walls' records (Stage 4) are laid out together.
- **Every look change** ships on by default, live on the site and in the app, with a flag that keeps the old look; Mike
  reviews it in the app and says what to change (Nov 19, Round 265: "Stop making things live at another URL"). No
  side-by-side pages, bench pages or review links.
- **How a round is built** (this worked for Rounds 225 to 231): a git worktree outside Dropbox per item, an implementer,
  an adversarial reviewer, a fix, a second reviewer; then the lead merges, builds, runs the whole suite, compares
  captures against main himself (`render.mjs --png` and a pixel compare, traffic off; twice on Nov 10 this caught what
  both reviewers missed: a tree renumbering and the dark glass), writes the devlog, commits the built
  page, pushes with `git push gh-ssh main` and runs `3d-model/deploy_philly3d.sh` (which also ships a TestFlight
  build). Commit from worktrees with `git -c gc.auto=0 -c maintenance.auto=false` (two automatic repacks raced in the
  Dropbox-hosted object store on Nov 10). Server config edits need Mike's explicit go, each time.

## Status at a glance

| Stage | What | Status |
|---|---|---|
| 1 | Free seconds, missing numbers, no dead button (JavaScript and data only) | Batches one and two shipped (Rounds 225, 229, and Camden's heights as 231). Remainder below. |
| 2 | The shader train: program diet, roofs by photograph, lit floors, floodlights, snow that stays, the light | Shipped as Round 252 (Nov 13), with Mike's picks from both pages. Left for a later train: the straighter day toe (the phone plan's Batch 3 carries it). The lit street floors are the default since Round 265 and the buses' lamps shipped in Round 277. |
| 3 | Link ahead (the cold load's main fix) | Not started. Built only for an engine where Round 229's probe shows batched linking under half of serial. |
| 4 | The phone holds the whole city (walls as instance records, ASTC, building shadows) | Started Nov 18: Round 255's probe (ASTC upload, IndexedDB survival) on every phone's beacons. |
| 5 | Repeat launches, and Ready on the near city | The lettering's fit trimmed and kept (Rounds 275, 276). Next: Ready on the near city (computers). |
| 6 | The Mac's frame | Waits on Mike's flight on the Mac, then once with `?dpr=1`. |
| Picks | People walking, canopy, junctions, street pace, the Art Museum, twenty towers, tree heights, the Schuylkill's pool | People: on by default since Round 265. The street pace is in the phone plan's Batch 1 (second deploy). The rest not started. |
| Phone and profit | The Dec 2 plan (above): the phone's look in three batches, then the foundation for selling and six products | Round 277 shipped Step 0, the free half of Batch 1 and F2. |

## What has shipped under this plan

- **Round 225** (Stage 1, batch one): the river's edge search gated (`schEdges`), the roof-kit masks by scanline, the
  traffic's once-a-second stall gone, the Art Museum and Liberty Place solid to the flight, the deploy sends art once,
  the app carries only the art a phone can ask for. Headless on an M2 Max: Ready 35 s to 26 s. Coda: the server caches
  art for a year and gives the gzip page to visitors behind a proxy.
- **Round 226**: the pins draw from half a mile again (Mike's call; not part of the plan).
- **Round 227** (the people, a first look): three test figures walking, OFF by default. `?people=1`. Round 237 gave
  them four poses a step; Round 242 thirty figures, eight pictures a step, dressed by the temperature. See "The people"
  below.
- **Round 228**: the Vine Street Expressway's cut carried to the tunnel under 20th Street and the Parkway, a portal at
  each mouth (Mike's bug report; not part of the plan).
- **Round 230**: the last see-through slivers beside the expressway's west approach cuts closed (a floor and risers
  under the lawn laid over opened ground, `lawnUnder`; a pier at each end of each headwall).

- **Round 229** (Stage 1, batch two, without Camden): no program compiles twice (`wxHookAll` before the first compile);
  Enter lights only after the first drawn frame; `?veilcity=1` (off) lets a computer's veil show the city rising;
  measurement round two in the beacons; `?cold=<n>` and the link probe. The merge found and fixed a Round 192 bug the
  batch exposed (the city probe's second cube wiped a pending request: dark glass towers in any capture after dark).

- **Round 231** (Stage 1, the batch's fourth package): Camden at its measured heights, shipped at Mike's word after
  the before and after.

- **Round 232** (Mike's ask, outside the stages): the green berm on the Society Hill Towers' north lawn by Dock Street is
  no longer drawn; its spot still keeps the trees off, so no tree moved.
- **Round 233** (Mike's ask, outside the stages: "parked cars clogging up many streets ... cars need to be scaled down
  in size a bit"): every car drawn at 88% of its real size (`CAR_K`, `?carscale`), and the parking rules redone (PARK2,
  `?parked=old` keeps Round 188's): each car its own flank off the kerb, a moving van always 0.3 m clear of a parked one,
  a fill per block side, a 6.5 m pitch. Mike picked the fuller column of his side-by-side page
  (https://claude.ai/artifact/Ubu7Mfhyobf1cTi4McvbBy): every narrow block on both kerbs and the fills 1.25 times the
  plan's means, about 82% of the cars there were. JavaScript only; no shader text changed.
- **Round 236** (Mike's ask, outside the stages: "Parked cars in the middle of city streets is not [natural]"): the
  two one-way halves of a divided street no longer park their inner kerbs (Columbus Boulevard, Girard Avenue, South
  Broad Street, Spring Garden Street): 272 km of the city's 5,309 km of parking kerb, `?parkmid=1` the old rows.
  JavaScript only; no shader text changed. Traffic queueing at junctions stays as it is (Mike: natural).
- **Round 238** (Mike: "Draw the median on South Broad so the cars come back"): from Washington to Oregon the two
  halves of South Broad are painted from a flush median between two double yellows, laid as its own strip broken at
  all 21 crossing streets, with a row of about 300 slots parked down it at the kerbs' fills. `?broadmed=0` draws the
  stretch as Round 236 did. JavaScript only; no shader text, no new mesh.
- **Round 239** (Mike: "The traffic lights look really bad. Can we remodel those to be the ones that hang over the
  street"): every signalised junction is one record (OSM's approach nodes merged), its streets strips at their drawn
  widths (a divided street one wide street), a black mast pole on each approach's far right corner with its arm and a
  yellow head over each moving lane, one on the pole, a post on the other corners and pedestrian heads on all. No pole on
  a drawn street or median anywhere in the city (surveyed: `__dbg.signals('survey')`). `?signals=old` keeps the old
  poles. Phone: +3 draw calls, +0.2k to 2.4k triangles, +0.1 MB GPU, frame time in the noise. JavaScript only; no
  shader text, no new program.
- **Round 240** (Mike: "I am still seeing lots of parked cars blocking intersections"): a parked row was kept off a
  junction only at its traffic run's listed ends, so it ran through every crossing a run is not cut at (37,190 slots
  in a junction box or on a zebra citywide, 86% in a run's middle). Each run now finds the drawn streets that cross it
  and parks 6 m clear of their kerb lines, with a per-car backstop for the streets that never meet its centre line:
  9 left citywide, 7% of the slots gone, about 0.8 ms more a fresh lay on a computer. `?parkjx=0` the old rows.
  JavaScript only.
- **Round 241** (Mike: "the street names are now intersecting in the intersection. i dont want that to happen in any
  intersection"): 1,832 of 3,774 baked names crossed a junction box or a zebra. The bake now slides each along its
  street to a block it fits in, else letters it at 0.75, 0.6 or 0.45 of its height: none in a junction, 3,655 names,
  fifteen tiny streets without one. Data and twelve text heights in the page; the atlas unchanged.
- **Round 243** (Mike: "I see this texture a lot on the ground floor of large buildings. It is not good"): the street
  floors' window masks were salt and pepper on nine of sixteen pictures, so lobby glass drew as patches of reflection
  and matte black (14,293 street floors laid, 1,573 under the big buildings). Behind `?streetfloor=`, off by default:
  `clean` (the masks as whole panes, data only) and `lit` (and four big-building lobbies made again with clear glass onto
  a lit lobby, a shader variant only under the flag). Side by side sent to Mike.
- **Round 244** (Mike: "turn it on by default"): `clean` street floors are the default (data only). `lit` waits behind
  `?streetfloor=lit` for the Stage 2 shader train (listed there).
- **Round 245** (Stage 1's close): Enter lights after the first frame that compiles nothing (at most the fifth), so a
  computer's later compiles are no longer under a lit button; the deploy checks the server's art caching and proxy gzip;
  the beacon reducer's engine line counts the probes it leaves out; the entry orbit and day reference set retaken; the
  service worker's reload not confirmed, so left alone; the real beacons read.
- **Round 251** (Mike's ask, outside the stages: buses in parked cars, and grass through the sidewalks): a bus near the eye
  takes the traffic run's own lanes, the one nearest its fix, clear of the parked rows, with a last check against the cars
  as drawn; a street with a stop parks no car a bus would hit round a bend, and no car parks inside a street meeting its
  own at a slant (0.4% of slots). On the bus streets of six districts the old rule touched a parked car along 9 to 56 km
  each, the new at 0 to 3 places of about 100,000. Grass tufts keep off every drawn street, walk, path and sidewalk ring.
  About 1 ms more a fresh lay. `?buslane=old`, `?parkslant=0`, `?grasswalk=0`. JavaScript only.
- **Round 252** (Stage 2, the shader train): see the Stage 2 section below.
- **Round 253** (Mike: the lights bunch up white on a phone at night): far lamp glow fades by its dot's size on touch only
  (`GLOW_FALL` 1.2, `?glowfall=0`); the horizon's clipped share 8.5 to 16% down to 0.2 to 1.1%. A computer unchanged.
- **Round 254** (Mike's pick, Nov 18: "New cards everywhere"): Round 246's concert and game placards are the default on
  every device; `?placards=old` keeps the old ones. JavaScript only.
- **Round 255** (Stage 4's probe): `ix` and `ax` on every phone's beacons (see Stage 4 below). JavaScript only.
- **Round 256** (Stage 4): the house fronts as ASTC twins behind `?astc=h4|h8|f8`, phones only, off; Mike's side by side
  sent. See Stage 4 below.
- **Round 284** (Mike, Dec 5: "It is still having pins show up and disappear too quickly. Only hide the pins behind
  buildings when they are within .1 miles"; not part of the plan): a building hides a pin only while the pin stands within
  `PIN_HIDE_R` 160.934 m of the eye; past it every pin shows, in the gate, the CPU's state, the placards and the taps, and the
  pins' images are drawn only while a tip within 300 m is in view. `?pinline=0` keeps Round 282's rule. Round 202 did this
  on Oct 15 and Round 204 reversed it at his word on Oct 16; this is his call again. Phone flights: flashes, size pulses and show-and-hide toggles 0, 0 and 1 on the four high flights (Round 282: 5, 72 and 564) and every clear pin shown; a new 60 m flight over Old City 13, 114 and 478 to 4, 10 and 68, all inside the line; no CPU saved at these heights. The pins'
  vertex programs compile once more on every device. Judged in the app.
- **Round 282** (Mike, Dec 4, an iPhone recording: the pins "still showing up and disappearing rapidly"; not part of the
  plan): the whole pin gate is the default, `?pinwhole=0` the soft one. A pin is drawn whole or not at all: the shader hides
  only a tip deep behind a building, the CPU hides and shows a tip at an edge only when two images in a row agree. Three
  phone flights: flashes 44 to 4, size pulses 2,611 to 72; pins drawn over half size through an edge 74 to 210 pin-frames
  (the soft gate's shrunk pins never counted), deep 0 to 4 of 24,000 (a frame's lag each). The pins' vertex programs
  compile once more on every device. Judged in the app.
- **Round 263** (Mike's pick, Nov 19: "Yes, make it default"): the soft pin gate is the default, `?pinsoft=0` the old one.
  The pins' vertex programs compile once more on every device; nothing else's text changed.
- **Round 262** (Mike, Nov 19, a phone recording: pins flash as structures pass in front of them): the soft pin gate behind
  `?pinsoft=1` (page "Steadier Pins", https://claude.ai/artifact/9rDk4o3Z36d1LdboTubPtz). Flashes 92 to 98% fewer on
  three scripted flights, phone and computer; nothing deep behind a building shown; edge pins drawn smaller.
- **Round 264** (Mike: "Start the walls"): the benchmark the plan asks for first, at philly3d.com/bench/walls.html. On the
  Mac the proposal's instanced 40-byte records fail (up to 69% slower in the depth pass); an indexed pull from a float
  texture with no vertex stream passes (60 B a wall against 140, the same picture, faster lit, level in depth). Mike will
  not run a separate page (Nov 19): the indexed pull is built straight into the app, phone first, with `?walls=quads`
  keeping today's walls, and judged on the phone's own beacons.
- **Round 265** (Mike, Nov 19: "Stop making things live at another URL. Make them live on the app and I will tell you
  what to change. Incorporate walkers and all other changes you keep asking me for review on"): the walking people on
  by default (`?people=0` off, still refused at tier 2) and the lit lobbies on the street floors (`?streetfloor=clean`
  Round 244's), their pictures as 4x4 twins in the app. Looks now ship on by default with a hatch; no review pages.
- **Rounds 266 to 269** (Mike's asks, outside the stages): SEPTA buses no longer start a turn they do not take; every
  underground L, B and PATCO station with its entrances, pins and timetable card; Bookbinders' blade sign and its lobster.
- **Round 277** (the Dec 2 plan's first deploy; JavaScript, CSS and data only, no shader text): the instruments (the
  beacons' `cap` letters and anisotropy, `tf` a frame's triangles by family, `tt` and `cv` the largest textures and
  kept canvases, the pins' fence in `pl`; the cost trial behind `?abtrial=` and a 1.5 s press on Graphics); a paced
  phone keeps its sharper rung where the lower one cannot reach the pace either (`?dprnight=old`); anisotropy as
  sampler state (`?aniso=old`); no cloud shadow under a clear sky, the shadow grid on the collision cells, a softer
  near-shadow edge, larger shop-name slots at the full tier; the phone HUD's 10 px type floor, 44 px targets,
  hairlines and finger slop (`?hud=old`, `?pinslop=0`); the OpenStreetMap credit on the screen at Enter, folding after
  5 s (`?credit=0`), with `DATA-LICENSE.md` corrected; Save a Picture as 2 by 2 tiles, 3058 by 1408 on his iPhone
  (`?shot=1x`); head and tail lamps on the live buses and trolleys (`?buslamps=0`). With every hatch on the build is
  main's picture on both paths, and the linked programs are main's by text. Nothing in it has run on a real iPhone
  yet: his next beacons and one long press judge it.
- **Round 276** (Stage 5, Mike: "Yes, go ahead"): the lettering's fit kept in IndexedDB per build, device kind, tier and
  Graphics choice, 74 names refitted and checked to the bit on each reuse; the fit 445 to 13 ms on a reuse. `?memo=0`.
- **Round 275** (Stage 5, the lettering's first step): two exact shortcuts in the street lettering's fit, the same geometry
  to the bit; the fit 830 to 442 ms on the Mac's phone path (the iPhone's `lf` was 1.2 to 1.84 s). `?labelfit=old`.
- **Round 274** (Stage 4, Mike: "Yes, both"): the buildings' shadows on a phone, swept on the CPU from the flight's walls
  into the canopy map's blue channel; streets, lots, parks, roofs and sun-facing walls take them. +2.3 MB GPU, one program,
  a 3 ms slice a frame for about ten frames a sweep. `?bshadow=0`. Judged in the app.
- **Round 273** (a visitor's beacons): no `setPointerCapture` error on a press under pointer lock. JavaScript only.
- **Round 272** (Stage 4, Mike: "Yes, start it"): the lots, yards, parks, plazas, water sheets and decks welded
  (`weldGeometry`): one copy of each shared vertex through an index, nothing on screen moved; the phone path's GPU after the
  first frames 827 to 786 MB. The masks' item dropped: the app's ASTC twins already hold them at a byte a pixel.
- **Round 271** (Stage 4, Mike: "Yes, do it"): the tier rules' version 3 forgets every crash tier saved before the pulled
  walls (his iPhone's one session after Round 270 still built tier 2, `lr` 'tsr'), so the next launch tries the full city;
  a death after it is saved as before. Judged on his phone's next beacons (`tier` 0, `gb`, `wp`).
- **Round 270** (Stage 4, Mike: "Start the walls"): the walls of the outer districts, far ring and towns as 48-byte
  records in a float texture, drawn by one shared index with no vertex stream, on by default on a touch device with WebGL 2
  (`?walls=quads` today's walls, `?walls=pull` on a computer). Headless phone path: 158.5 MB of wall buffers to 55.9 MB,
  the GPU total 996 to 893 MB, the picture the same bit for bit at the vertex, pins and the main render's CPU as before.
  `wp` on the run beacons. Judged next on Mike's phone (tier 0's memory and whether it lives).
- **Round 261** (Mike: "The shopfronts"): the shopfronts' atlas and mask as 4x4 twins (14 MB to 3.5); Round 260's street
  textures mended on every device (a comment had swallowed their wrap and encoding). Still pictures: the Comcast strip and glass
  frames (array textures), the trees, signs, snow, land mask and people.
- **Round 260** (Mike: "Yes, keep going"): every other direct loader as a 4x4 twin (ground, vegetation, vehicles,
  streets, City Hall, the ships, the stadiums and the other landmarks), the ground measured as before, the tile masks' alpha
  back (Round 259 had flattened it): 272 to 173 MB of textures in five phone views. Still pictures: the shopfronts, the
  Comcast strip and glass frames, the trees, signs, snow, land mask and people.
- **Round 259** (Mike: "Next art kinds"): the tower tiles, street floors, City Hall's neighbours and the roofs' atlas as 4x4
  twins in the app (`artPic`): 255 to 193 MB of textures in three phone views. Next: the ground (means baked first), the
  vehicles, the shopfronts and the landmarks.
- **Round 258** (found in Round 257's Simulator run): the search field was 12px on a phone, so iOS zoomed in on it and the
  app's canvas kept the zoomed size after a search; it is 16px again. CSS only.
- **Round 257** (Mike's pick, "4x4, half size"): the app draws the house fronts from their 4x4 twins by default (1.92 MB a
  set on the GPU against 7.67); a website phone only with `?astc=1`. The app's art grows 30.7 MB.

## In flight (finish these first)

1. **The first side-by-side page has his picks** (https://claude.ai/artifact/RKJaq5QkvXZt11PkuWnMdX, private): the clear
   sky's fill at 1.2 (said in chat) and the city behind the loading screen (saved on the page) shipped as Round 234. He
   made no pick on the roofs' sheen or the far-map switch, so both stay as they were. Still to do from it: the light's
   other half (the straighter day toe, shader text, Stage 2), shown on a test build first; the yellow-green haze toward a
   low sun at 16:10, seen in every variant, not yet looked into. (The glass calibration it moved was re-measured as
   Round 235.)
2. **The people, after Mike's second look.** He found the walk disjointed (Nov 11; Round 237, four poses a step) and then
   asked for smoother still, many more people and clothes for the season (Nov 12): Round 242 made thirty figures, eight
   pictures a step, in three wardrobes chosen by the temperature. He is to fly `philly3d.com/?people=1` on the Mac and the
   iPhone and say what is next (see "The people" below).
3. ~~Read the next real beacons~~ Read in Round 245 (Nov 10 to 13; nearly all of them this Mac's and Mike's iPhone,
   almost no public loads): warm Ready on the Mac 20.2 s median (26.9 in October), the iPhone app 10.0 to 10.9 s (12.5);
   the first frame on a cold Apple device 1.5 s (8.5 to 9.1 before Round 229), 0.2 to 0.4 s warm on the Mac; two link
   probes (Chromium Mac 0.44, WebKit iOS 0.99): nothing is decided for Stage 3 until public cold loads come in.

## Stage 1: what is left

- ~~The entry orbit captures and a retake of the day set~~ Done in Round 245: the eight azimuths by day and at 21:30 and
  the six day poses, clear weather, Nov 12, on Round 245's build. The poses are the capture skill's
  `references/reference-set.json`; the pictures are in `.audit/2026-11-10-performance-and-realism/captures/round-245/`.
- **Mike's first side-by-side page** (published Nov 11, picked; Round 234 shipped his picks), on a staged copy, never the live site: the light at fill 1.0, 1.2 and 1.8
  (`__dbg.keyLight`), roofs at roughness 0.65 toward the sun, the entry orbit's shadows with the far-map switch at
  360 m; and the `?veilcity=1` veil. This page decides what Stage 2 turns on.
- ~~The service worker and the reload~~ Not confirmed, so `sw.js` stays as it is (Round 245). The only loads under the
  worker since Round 229 are this Mac's (Chrome): every full download in nginx's log follows a new build or a new query
  string (`?people=1`, `?dpr=1`: the browser keys its cache by the whole URL), while plain reloads of an unchanged build
  answered 304 five times (Nov 10 to 12). One full download of an unchanged build (Nov 12, 3.5 h after the last) is
  unexplained (an evicted cache entry would do it). Read again when public loads under the worker exist.
- ~~The glass calibration had drifted on main~~ Re-measured as Round 235 (Nov 11): nothing in the glass broke. The Oct 14
  merge brought in the Liberty remodel (both towers about 5 levels brighter, within bounds) and Round 198's One Parkway,
  which stood in front of pose `twopenn-50` (moved 70 m west); Round 234's fill lifted every glass 1 to 3 L*. The file
  is current on Round 234's page, DiBona (1901 Market) joins the open towers and Two Penn left the swatches (not glass
  since Round 198). The calibration's fingerprint sees only the glass's shaders and systems, so re-run
  `glass_calibrate.py` after any change to the towers round the swatched ones too, or to the light.
- ~~The deploy's two verify lines~~ Done in Round 245 (warnings: the art's year of caching, gzip through a `Via` header).
- ~~Round 229's open findings~~ Done in Round 245: Enter lights at the end of the first frame that links no program (at
  most the fifth), so the computer's second and third frames and tier 2's weather programs are behind the unlit button;
  three programs still link 0.1 to 0.5 s after it lights (spawned objects' first draws: COMPILE-4); `beacons.py`'s engine
  line now counts the probes it leaves out, by state. Still open from that list, none of them Stage 1's: the probe's
  `LP_ONE_MS` line and its end date (after a week of public cold loads), the fence trip, the iOS crumb's focus gate,
  Camden's three port structures, the storefront bake.

**Stage 1 is done** with Round 245, but for Mike's two flights on the Mac (above) and the side-by-side items Stage 2 carries.

## Stage 2: the shader train (one deploy; each look behind a flag or at zero strength)

**Shipped as Round 252 (Nov 13)**, built on the branch `stage2` and merged as one deploy (devlog Round 252). The record
below is how it was built. Batch 1 is on it (commit 39132c8): one facade program for the city and the core (gains as
uniforms), the El stations, lamp lenses and roof kit merged (195 programs to 184 after the first frames), the sky and
the apron drawn last with a 'sceneB' A/B in the GPU timer (`?backdrop=first`), the cloud shadow's gate; parity within
the noise on the computer, `?real=0` and phone paths. Left: the rebuilds' family (the largest cut, about 19 programs),
then the looks behind flags for the two side-by-side pages, then the light. The water's three keys differ by
structure (river, basin, pool), not by numbers: no merge.

- The lit lobbies (Round 243, `?streetfloor=lit`): four big-building street floors with clear glass onto a lit lobby;
  one program's text changes (the street floors', its own cache key under the flag). Mike asked for the fix by default and
  got `clean` (Round 244); offer `lit` with the train.

Performance, no look change: the program diet (about 31 fewer of about 140: one facade program with its gains in a
uniform, the Fishtown stations' four identical hooks under one key, venue boards, lamp lenses, water, the roof kit 8 to
2, the rebuilds folded into one family); the sky dome and apron drawn last; the cloud shadow's gate.
The first view by day (side-by-side page one): each flat roof takes its kind from its own photograph; the far ring keeps
its measured roof forms; crisp shadows in the entry orbit.
On the stage2 branch (Nov 13, not deployed): batch 1 (the program diet's first cuts, the backdrops last, the cloud
gate), batch 2 (the landmark rebuilds in one program family: 40 programs to 8 at their poses), batch 3 (page one's
three looks, on by default since Mike's pick on Nov 13: roofs from the photographs held to today's brightness,
the entry orbit's sharp shadows, the far ring's measured forms; `?roofpick=0`, `?orbitsh=0`, `?farforms=0` refuse; city.b64 changed in
roof words only, through `pack_city.py --against`). Page one is published for his picks:
https://claude.ai/artifact/GBT1hC4E3sCetyGoQQ5ZpR (private). Batch 4 (Nov 13): page two's four looks behind flags, off by
default: `?litfloors=1`, `?frontclock=1`, `?snowlies=1` (with `?wx=snowday`), `?floods=1` (the museum, Independence Hall,
Founder's Hall). Page two is published for his picks: https://claude.ai/artifact/9ZXdfhaYjJmJGvNS3BfiB1 (private).
His picks (Nov 13): the fronts' clock, the floods and the lying snow on by default; the lit floors kept off.
The pins (Nov 13, Mike: flashing when flying): a pin comes back 0.1 s after a cover with a 0.12 s fade (it took about half
a second), and a phone draws the pins' occlusion image every frame while it moves; in scripted flights no pin shows through a
building on either path (a phone showed 62 to 98 pin-frames before). The phone's GPU cost of the every-frame image is to be
read from the beacons after the deploy (`fg`, `gt`).
The loading screen says Philly3D, with the facts row gone (Mike, Nov 13).
Page two's last two looks, on by default since his picks (Nov 13): door lamps and shop light (`?doorlamps=0`), weathered
tile-skin towers (`?skinwx=0`). The bus lamps STREET-6 named are not built. Then the one deploy.
Left of page two: door lamps and light from shops (STREET-6), the skins' weathering (ART-5 c). Then the straighter day toe
and `?streetfloor=lit`, and the one deploy.
The night and winter (page two): lit floors on masonry and skinned towers; floodlights on the Art Museum, Independence
Hall and Founder's Hall; generated fronts and skins answering the clock and the weather; door lamps and light out of
open shops; snow that lies as long as the real snow.
The light: the clear-sky fill is already 1.2 (Round 234, his pick); what is left is the straighter day toe, shown on a
test build first. Materials that answer the sun: he made no pick on the first page, where the sheen washed out South
Philadelphia's roofs toward the sun; not on the train unless he asks again.

## Stage 4: where it stands (Nov 18)

Dec 2: it worked. Since Round 271's reset the iPhone app has run the full city (tier 0) in six sessions, Nov 26 to 30,
with no death: 661 MB at Ready, 708 to 720 after Enter, 777 to 792 in flight. The real ceiling is still unknown (the
JetsamEvent file below), and the phone plan above spends from here.

The beacons already answer two of the probe's four questions (Mike's iPhone app, Nov 10 to 18):
- The web view offers ASTC (`cap` absre1pk on every iPhone load).
- The art is larger than the plan assumed. Tier 1: textures 165 MB at Ready, 232 to 292 MB after a flight (of 787 to
  856 MB in all; buffers 483 to 511). Tier 0 at Ready: buffers 655 MB, textures 177 (865 in all); one tier 0 session
  stood at 939 MB at its perf beacon (Nov 10) before a later death. So ASTC is the larger saving on tier 1 and the walls
  as instance records on tier 0.
Round 255 asks the other two on every phone (the Simulator, a real WebKit web view, already answers yes to both: ASTC
decodes right in linear and sRGB, and the record survived a kill and reinstall): `ax`, whether an ASTC texture uploads and samples right (linear and sRGB,
4x4 and 6x6), and `ix`, whether an IndexedDB record survives a relaunch. Still needed from Mike: one JetsamEvent report
from the iPhone (Settings, Privacy and Security, Analytics and Improvements, Analytics Data) for the real ceiling.
Round 256 built the first kind, the house fronts, behind `?astc=` with macOS's own encoder (4x4 and 8x8 blocks only):
7.67 MB a front set on the GPU today, 1.92 at 4x4 half or 8x8 full, 0.77 at 8x8 half; the download twelve times today's.
Mike picked 4x4, half size (Round 257: on in the app, a website phone only with `?astc=1`). Next: the same twins for the storefronts, tower tiles, town atlas,
ground (its tone means baked into the manifest: linMean reads pixels), vehicles and the landmark atlases; then
`KEEP_ASTC` for the app, and whether website phones take them at all.
Earlier plan: the ASTC twins (an encoder in the pipeline, the container, the loader, the ground's baked means,
GPUMEM's format table; Mike's side by side at 4x4 and 6x6 on the phone, then memory or sharpness), then the walls.

## Stages 3 to 6, in one line each

- **3, link ahead:** issue every new material's program early and never wait on one link at a time (a shim on r149's
  program list, or three build-time substitutions to the inlined copy, which is the reopened three.js rule and goes to
  Mike with the probe's numbers). A Windows first visit from about 100 s toward 40 to 60 s. The least-checked large
  number in the plan.
- **4, the phone holds the whole city:** the merged flats welded (Round 272; the masks' item dropped, ASTC holds them), the walls pulled from a
  float texture (Round 270, shipped on phones: 48 B a wall against 140; the 40-byte instance records were refused by
  Round 264's benchmark), ASTC art in the app, the tier reset (Round 271), building shadows on a phone from the
  collision columns (Round 274); left: sidewalks back on tiers 1 and 2, once the phone's beacons show whether it still
  falls to them.
- **5, repeat launches and entering sooner:** the street lettering's fit trimmed (Round 275) and kept on the device (Round 276); Ready on
  the near city on computers, with far buildings arriving after, nearest first (his side by side of the interim look).
- **6, the Mac's frame:** one unbroken multisampled pass, four hardware shadow lookups for sixteen, the cloud deck's
  pre-march, pin reads spaced, and for slow public machines only the pieces that touch no rule.

## The people (Rounds 227, 237, 242): where it stands and what is next

Shipped, on by default since Round 265 (Mike, Nov 19: "Incorporate walkers"), `?people=0` off, refused at tier 2:
- Walkers are slots on their own block graph, placed by `people_walk.b64` (the centreline-to-wall distance per way
  side), about 83% of ordinary-street kerb length walkable; a card, the figure's own sun shadow and a contact blob; two
  new programs made only under the flag.
- Round 242: thirty figures (gpt-image-2.6 strips, eight pictures of a step in each of three views), ten a wardrobe
  (cold, cool, warm) by the live temperature or the date's normal, one atlas on the GPU at a time: 50.1 MB on a
  computer, 12.5 MB on a phone (7.5 and 1.9 before).
- Standing cost with the flag off: about 92 KB of the page's gzip (the walk-line blob).

Known in the first look (devlog Round 227 has the detail):
- The walk: eight pictures a step since Round 242 (about fourteen a second at a walk), the body held still on its card.
  Feet still slide a little within a picture. Figures walking toward the eye face the lens.
- From 25 to 55 m up the 150 m reach shows: people stop at the first crossing while cars run on.
- Narrow rowhouse streets carry nobody (drawn 7 m wide between rows 8 to 9 m apart: no room for a walk line).
- Walkers pass through each other, low tree crowns and poles; some feet float 10 to 17 cm; a walker turns round in one
  frame at a trail's end.
- Nobody has watched it on a real phone.

The next pass, once Mike has looked:
1. Done in Round 242 (thirty figures, three wardrobes). Open: rain gear and umbrellas (not mirror-safe as drawn), and a
   phone memory check of the 12.5 MB atlas on the real device.
2. A real height for the walk surface (the lift is a bias today), and a reach that grows with eye height.
3. Standers at SEPTA stops, shop doors, open markets and a short list of crowd points; tier 2 gets standers only.
4. The storefront density hook (`PEOPLE.boost`), dodging trees and poles.
5. Crossing at corners only after the junctions pick (signals) exists.

His decisions for the people: whether they stay at all after the first look; the narrow streets (draw them narrower, or
let people use the road's edge); walkers on bare ground where no sidewalk is drawn; an About line saying the people
are invented; a layer switch; the wardrobe hand-overs (50 and 70 F today).

## Realism picks still to come (each its own round, in the order Mike chooses)

| Pick | What | Cost and effort |
|---|---|---|
| The city's real canopy | The land mask's two invented channels from measured 1 m land cover | Art +0.4 to 2.3 MB; medium to large; a citywide side by side |
| Junctions that work | The City's 16,992 intersection controls: stop signs and queues (the signals' look is Round 239's mast arms) | +45 to 90 KB; 6 to 9 days |
| A street pace | The flight slows in its last 12 m and comes down to eye level (the Dec 2 plan's Batch 1 item 13, second deploy) | Small; Mike's feel on the phone |
| The Art Museum's massing | A kit rebuild, then its walls and Rocky | Large, three to four review rounds |
| Twenty stone towers | Round 198's pipeline again in a second atlas | +55.9 MB on a computer; phones after ASTC |
| Street trees at measured height | The median tree is drawn 1.27 times too short | 0 bytes; the frame cost read first |
| The Schuylkill's pool | The river above Fairmount Dam at its surveyed level | Large; changes the river invariant's reference level |

## What is waiting on Mike

From the Dec 2 plan (the first five each take a minute or two on the phone, on the TestFlight build of Round 278 or later):
- A long press (1.5 s) on the word Graphics in the Layers panel, then the phone left still about two minutes until it
  says "Measured, thank you" (about two and a half minutes since Round 278). It prices Round 278's every street tree and
  roof lips (first in the queue, best begun where big flat roofs are near, as the entry orbit is), Round 277's sampler
  change, the pins' image, the building shadows, the people and the traffic on his own phone, and tells us whether the
  app can keep the screen awake.
- One Sharper session: pick Sharper, fly 10 minutes with one 60 s still view over Center City, then back to Auto. It
  is the only reading at ratio 2.0 and decides the still rung and Auto's top rung.
- One JetsamEvent file from the iPhone (Settings, Privacy and Security, Analytics and Improvements, Analytics Data):
  the real memory ceiling.
- One tap on Save a Picture: is the saved picture 3058 by 1408, and does the share sheet come up promptly?
- A night flight on Auto: does the picture still drop in sharpness now and then?
- OK to add ARM's astcenc as a bake-time tool (6x6 blocks: full-size fronts, shopfronts and town atlas for 9.3 MB)?
- A contact address for the About panel's Open Database License sentence.
- The three defaults approved with the plan, his to change: email as a free membership for new extras; a quiet App
  Store listing in mid-December; the feeds swapped for about $80 a month.
- Accounts when their step arrives: Stripe, a print lab, RevenueCat, the lawyer's hour, an insurance quote. Each
  server change (the landing route, proxies, bakers) is asked for on its own.

From the Nov 10 plan:
1. The people (on by default since Round 265): what to change, from the app.
2. Three minutes of flying the site on his Mac, then once with `?dpr=1` (Stage 6 cannot be planned without it).
3. May the beacon name the graphics chip on website computers (one sentence in the privacy policy)?
4. The veil: a computer's veil shows the city rising since Round 234 (his pick). Still his: may it name the compile wait,
   may the bar stand for time, and should it be drawn from the first view's camera so the view does not jump at Ready?
5. Any look shipped on by default since Round 265: what to change, from the app.
6. May the model stage dated scenes (a game crowd, the holiday tree, fireworks)?
7. Other people's weak GPUs: does "never resolution" bind strangers' machines? It holds one measured 4K Windows laptop
   at 20 fps.
8. Camden (shipped, Round 231): three port structures nobody has checked against imagery, Camden City Hall's shape
   (still a 13 m box), and whether to stream the LiDAR tiles east of the river for the 420 buildings still at 10.5 m.
9. Housekeeping: about 59 MB of orphaned pack files in `.git/objects/pack` from the Nov 10 repack race (nothing lost;
   left for his say).
Later, each with its evidence in hand: the three.js substitutions (Stage 3); ASTC spent on memory or sharpness; sidewalks
on tiers 1 and 2; far streets and towns arriving after Enter; the El; sound; the river's pool level.

## Declined or refuted (do not re-propose without a new reason)

Entering on stand-in materials while programs link; web workers for the build loops; the page split into a shell and
files, binary blobs or brotli (about 1 s on any measured visit); a compact vertex that moves a building's base height; the
far ring back on the lite tiers before Stage 4; a physically based sky table; the orthophoto as far-field colour;
street-level culling from the collision columns; painted parked cars at distance; a three.js upgrade; a warmer, paler low
haze (dropped by Mike on Oct 25).

## Verification, every round

```bash
cd 3d-model
node --check app.js && python3 build.py && python3 -m unittest discover -s tests && python3 docs_check.py
```

Then the capture skill (`.claude/skills/philly3d-capture/`): headless captures from a worktree outside Dropbox at the
day, night and entry-orbit poses on the computer and phone paths; pixel parity against main for every no-look item;
the memory tool at tiers 0, 1 and 2; `__dbg.riverCheck()`, `bankCheck()` and `collide()` reading as before. The suite
carries wall-clock assertions: rerun a failing test alone before believing it, and do not run two suites at once.
