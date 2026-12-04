# The App Store pack (Round 281, the phone plan's F7)

Everything the App Store listing needs, kept with the app so it can be checked, regenerated and changed in one commit.
Nothing here has been written to App Store Connect: the listing goes in, and the app is submitted, only on Mike's go.

| File | What it is |
|---|---|
| `listing.json` | The words: name, subtitle, promotional text, keywords, description, URLs, categories, copyright, review notes. `3d-model/tests/test_store_listing.py` holds every field to Apple's limits and the listing's rules. |
| `screenshots/iphone-6.9/` | Six screenshots for the 6.9-inch iPhone, 2868 by 1320, landscape. App Store Connect scales them down for every smaller iPhone. |
| `screenshots/ipad-13/` | The same six for the 13-inch iPad, 2752 by 2064, landscape. |
| `make_screenshots.py` | Makes both sets again from a built page (below). |

The review recording is not in the repo (about 40 MB of video): it is attached in App Store Connect, App Review
Information, Attachment. Make it again with the steps under "The review recording".

## The listing's rules (the plan, Dec 2)

- No team name, no agency's or company's mark, no Rocky, no ships in the words or the pictures. The word SEPTA stays in
  the app where it says what a thing is (the search box, a card), never in the listing.
- The same location promise everywhere: "Your location never leaves your device." (the description and the privacy
  policy), "never stored or sent anywhere" (Info.plist's prompt), "It is never stored or sent." (the review notes).
- The building claim is Round 279's counted one: more than a quarter million buildings, most at their measured height.
  The guide's first card says the same since Round 281.
- No em dash or middot, as in every string a person reads.

## The screenshots

| # | View | Why it is there |
|---|---|---|
| 01 | City Hall and Center City from the south-east, mid-afternoon, flights on | the first thing a person sees in the store: the whole city |
| 02 | The Ben Franklin Bridge at night, the skyline lit | the night and the lights |
| 03 | Spruce Street at eye level in Society Hill | the detail close up: house fronts, trees, lamps |
| 04 | The near me card over Old City | live buses and trains for where you stand |
| 05 | A historical marker's card ("Common Sense") | history on every corner |
| 06 | City Hall at night | the skyline lights again, a second angle |

Make them again (about four minutes, both devices at once):

```bash
cd 3d-model && python3 build.py
mkdir -p /tmp/p3d-store && cp society-hill-towers.html /tmp/p3d-store/ && ln -sfn "$PWD/art" /tmp/p3d-store/art
cd .. && python3 app/store/make_screenshots.py --dir /tmp/p3d-store
```

The page must be staged outside Dropbox (CLAUDE.md, the laptop caveat). Each picture is the page on its touch path at
the device's own pixel ratio, the city drawn at 1.6 (a phone's Auto rung), the weather pinned to cirrus, and saved as an
RGB JPEG (the store refuses an alpha channel). The Rail Stations layer is off in every view: an L station's pin wears
SEPTA Metro's line bullet, an agency's mark. The two night views go first so the page's first frame seeds the skyline
lights of their date. The near me card shows the live buses of the moment it runs: look at 04 before using it.

## App Store Connect: the answers

### App Privacy (entered on the web page; the API has no endpoint for it)

Data collection: **Yes, we collect data**, and only this:

| Type | Linked to the person | Tracking | Purpose |
|---|---|---|---|
| Diagnostics, Crash Data | No | No | App Functionality |
| Diagnostics, Performance Data | No | No | App Functionality |
| Diagnostics, Other Diagnostic Data | No | No | App Functionality |

Every other type: **not collected**. This matches `PrivacyInfo.xcprivacy` and the privacy policy:

- **Location is not collected.** The locate button reads one fix on the device and keeps it nowhere; Apple counts data
  as collected only when it leaves the device. The near me card asks SEPTA for routes by number and a station by name,
  never coordinates (`tests/test_bus_coming.py`, privacy.html).
- The load beacons (load times, frame times, memory, the device class, an error's message) carry no identifier, are
  not linked to a person and go only to philly3d.com: Performance Data, Other Diagnostic Data, and since Round 281
  Crash Data for the error beacon.
- A tapped building's card asks the City's property service about that building, not about the person.
- No account, contact details, purchases, advertising identifier, analytics SDK or tracking. Google Analytics runs on the
  website only (`GA_EV.on` needs `ON_SITE`), never in the app.

### Age rating (the questionnaire)

Every answer **None** or **No**: no parental controls or age assurance; no unrestricted web access (links open in
Safari, outside the app), no user-generated content, no messaging, no advertising; no profanity, horror, alcohol, tobacco
or drugs; no medical or wellness topics; no sexuality or nudity; no violence (the museum ships are scenery); no
simulated gambling, contests, gambling or loot boxes. That rates **4+**.

### Everything else

| Field | Answer |
|---|---|
| Price | Free. No in-app purchases. |
| Availability | Mike's call (below). |
| Category | Navigation, then Travel (Mike to confirm). |
| Copyright | `2026 QuincySoft LLC` (Mike to confirm). |
| Sign-in for review | Not required (`demoAccountRequired` false). |
| Review contact | Mike's name, phone and email, typed into App Store Connect only: never in this repo. |
| Export compliance | Answered by the build: `ITSAppUsesNonExemptEncryption` is false (HTTPS through the system only). |
| Content rights | Mike's attestation (below). |
| Version release | Manual, so the day it goes live is Mike's. |
| Support URL | https://philly3d.com/support.html (Round 281, shipped by the deploy) |
| Privacy policy URL | https://philly3d.com/privacy.html |
| Marketing URL | https://philly3d.com/ |

## What waits on Mike

1. **Availability.** Selling in the European Union needs the Digital Services Act trader declaration, and a trader's
   address, phone and email are shown on the EU storefronts. QuincySoft LLC is a trader. To keep those off the store,
   leave the 27 EU countries out for now; the United States alone is the smallest choice and fits a Philadelphia app.
2. **Content rights.** App Store Connect asks whether the app shows third-party content and whether we have the rights.
   It does (OpenStreetMap, the City's open data, SEPTA, Amtraker, Indego, Ticketmaster, the National Weather Service,
   Open-Meteo, adsb.fi, ESPN's scoreboard, aisstream.io). Guideline 5.2.2 asks for permission under each service's
   terms. Most are open with credit; ESPN's scoreboard, adsb.fi, keyless Open-Meteo and aisstream.io are the ones the plan
   swaps or licenses (F1's paid half) and the lawyer's hour (F8) covers. The answer is his.
3. **The review contact** and whether `privacy@philly3d.com` is the address he wants on the support page (a
   `support@` would need a mailbox first).
4. **The copyright line and the categories.**
5. **The go**: then the listing is written through the API (`app/scripts/asc.py`), the screenshots uploaded, App
   Privacy and the age rating answered on the web page, the build chosen, and the version submitted.

## The review recording

A short walkthrough of the real app in the iOS Simulator (the store's reviewers see the app is the city itself, not a
website): launch and build, Enter, the guide, a flight, Explore to a search, Layers, Sun & sky, the locate prompt and
the near me card. Build for the simulator with xcodebuild (the simulator tool hangs on a Dropbox checkout), then
record:

```bash
cd app && npm run sync && cd ios/App
xcodebuild -project App.xcodeproj -scheme App -configuration Debug -destination "platform=iOS Simulator,name=iPhone 18 Pro Max" -derivedDataPath /tmp/p3d-dd build
xcrun simctl location booted set 39.9496,-75.1503
xcrun simctl io booted recordVideo --codec=h264 /tmp/p3d-walk.mp4
```

`npm run sync` with a linked `node_modules` (a worktree) rewrites two generated native files' paths
(`android/capacitor.settings.gradle`, `ios/App/CapApp-SPM/Package.swift`): check them out again before committing.

## Before submitting

- [ ] `python3 -m unittest discover -s tests` passes, the page is deployed and TestFlight has its build.
- [ ] The build chosen for review is the deployed page's (`app/scripts/asc.py status`).
- [ ] Screenshots 01 to 06 uploaded for the 6.9-inch iPhone and the 13-inch iPad, in that order.
- [ ] The listing's words pasted or written from `listing.json`, the review notes included.
- [ ] App Privacy published, the age rating answered, the price and availability set.
- [ ] The recording attached under App Review Information.
- [ ] https://philly3d.com/support.html and privacy.html answer.
