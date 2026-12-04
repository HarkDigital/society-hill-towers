# Philly3D app (Capacitor)

The iOS and Android apps are a Capacitor 8 wrapper around the same single page the site serves. Nothing here changes the
page: `npm run sync` copies `../3d-model/society-hill-towers.html` (built by `python3 build.py`) into `www/index.html`
and from there into both native projects. The page's build stays plain Python with no npm; npm lives only in this folder.

## What the copy puts in the app (`scripts/copy-web.mjs`, Round 225)

The page, and the generated art it loads by relative path (Round 184), but only the art a phone can ask for. Inside the
app the page always takes the phone path, where `artSrc` answers a record's half copy wherever it has one, so a full-size
file with a half copy is never read there. The copy leaves those out: on Nov 10, 365 of the 782 files and 33.4 of the
43.6 MB, which takes `www` from 77.4 to 44.0 MB (the page is 33.8 of it). It prints both totals on every run.
Since Round 227 a file named `-sharp` (the walking people's computer-only atlas) is always left out too, whatever its
kind: no phone asks for one.

- The list is read from the page being copied (every art path it names), split by `scripts/art-touch.mjs`: a file is left
  out when its `-half` twin is named too. Every named file is checked before anything is written; a missing or empty one
  stops the sync with the file's name (a page older than its art: run `python3 build.py`), and `testflight.sh` stops with it.
- The page and its art folder must agree exactly. A file under `3d-model/art/` that the page's scan did not find stops
  the sync too (art newer than the page, or a path written in a way the scan cannot see): either way the app would be
  short of something its page asks for. The Finder's dotfiles are ignored.
- `www/art` is brought to the list by name, not deleted and recopied: a file already there with its source's bytes is
  left alone (each is read and compared, nothing is written), and only what changed is written inside Dropbox.
- `SHT_APP_SRC` and `SHT_APP_WWW` point the copy at another page folder and another `www` (the tests use them). The sync
  removes from `www/art` whatever is not on the list, so it refuses a `www` that is the source folder or whose `art`
  reaches the source's `art`, a link included.
- `KEEP_FULL` in `scripts/art-touch.mjs` is the table of art kinds (the folder under `art/`) whose full-size files ride
  along too. It is empty. To bring a kind's full-size pictures back to the app, say the house fronts if compressed
  textures are later spent on sharpness, add the kind there and change the page's `artSrc` call for it in the same commit.
- `3d-model/tests/test_app_art.py` is the guard: it runs the page's own `artSrc` line over every art manifest and holds
  the list to its answers, and it refuses an art request in app.js that does not go through `artSrc`. A file the app does
  not hold would not fail loudly: the page would draw the procedural look in its place. The test counts every mention of
  `artImage` and `artSrc`, every `fetch`, every image element and every loader in app.js, so a new way to a picture
  fails it until it is added there on purpose: load art as `artImage(artSrc(rec.x, rec.xHalf))` and nothing needs adding.

## What the page does differently inside the app (Round 155, `IN_APP` in app.js)

- Detects the app by the `Philly3DApp` user-agent marker (`appendUserAgent` in `capacitor.config.json`), by the
  `capacitor://` scheme on iOS, or by `https://localhost` on Android.
- Always builds the phone city (an iPad with a trackpad would otherwise build the desktop one).
- Reads every live feed from `https://philly3d.com` (the server allows the app's origins since Round 155), shares
  `https://philly3d.com/` links, draws the live ships from our own relay (Round 280: `SHIP_FEED`, until a licensed source replaces it), sends its load beacons to philly3d.com, and registers
  no service worker.
- Hides the screenshot button where the web view has no share sheet (Android's).
- Keeps the layers, the Graphics pick, the dismissed events and the guide's seen mark in `@capacitor/preferences` as well as
  localStorage (Round 170, `keepSet` in app.js): iOS may clear a web view's data under storage pressure, and a launch that
  finds them gone writes them back and reloads once.
- Recovers from memory trouble: a lost WebGL context reloads the page (lite only for a loss in front), and a kill during
  use leaves a breadcrumb so the next load builds the lighter city.

## What the native projects add

- **iOS** reloads the page by itself when the system kills the web content process (Capacitor's
  `WebViewDelegationHandler.webViewWebContentProcessDidTerminate` calls `webView.reload()`). Links to other sites and
  `window.open` open in Safari (Capacitor's navigation policy and `createWebViewWith`). `NSLocationWhenInUseUsageDescription`
  is in `ios/App/App/Info.plist` for the locate button. Since Round 163 (the TestFlight round): landscape only on iPhone
  and iPad (the page's rotate gate would face a portrait phone or a small iPad) with `UIRequiresFullScreen` (App Store
  validation wants every iPad orientation otherwise), `ITSAppUsesNonExemptEncryption` false (HTTPS only, exempt, so
  App Store Connect asks nothing about encryption), `arm64` in place of the template's `armv7`, the app target's own
  `PrivacyInfo.xcprivacy` (no tracking; the load beacon's Performance Data and Other Diagnostic Data, not linked, for app
  functionality; one required-reason API since Round 170, UserDefaults for the Preferences plugin, reason CA92.1), a launch screen in the splash's own ink (no white frame), and the locate
  button through `@capacitor/geolocation` (the page calls `Capacitor.Plugins.Geolocation` inside the app), so iOS asks
  for location once, in its own prompt, where the web view used to ask a second time naming "localhost".
- **Android**: Capacitor's default answer to a killed renderer is to crash the app, so
  `android/app/src/main/java/com/philly3d/app/MainActivity.java` answers true and recreates the activity with a fresh
  WebView. Outside links go to the browser through Capacitor's `launchIntent`. The manifest declares coarse and fine
  location (the geolocation plugin asks for both at run time; the person may grant approximate only).
- Icons and splash screens from the brand mark: `python3 scripts/make-assets.py` draws `assets/`, then
  `npx @capacitor/assets generate --iconBackgroundColor '#171512' --splashBackgroundColor '#161a1e'`. Since Round 277 the
  splash is on the page's own ink (`#161a1e`: style.css's `--ink`, `capacitor.config.json`'s `backgroundColor`, the launch
  storyboard's colour), so the launch screen hands over to the web view without the old step from warm to cool; the icons
  keep the brand plate's `#171512`. The launch screen is the splash image filling the screen, so the image's plate is what shows:
  `3d-model/tests/test_app_ios.py` holds the storyboard, the image set and the page's ink together.

## Building

You need, on this Mac:

1. **Xcode** from the App Store (the command-line tools alone cannot build an app), opened once to install its
   components, then `sudo xcode-select -s /Applications/Xcode.app`.
2. **Android Studio** (it brings its own JDK and the Android SDK).
3. An **Apple Developer Program** membership for signing and TestFlight, and a **Google Play Console** account.

Then, after every page build:

```bash
cd app
npm run sync
npm run open:ios        # Xcode: signs as QuincySoft LLC; Run on a phone or Archive
npm run open:android    # Android Studio: Run on a phone, or Build > Generate Signed App Bundle
```

The app id is `com.philly3d.app` (`capacitor.config.json`); change it before the first store upload if you want a
different one, since it cannot change afterwards.

## TestFlight, step by step (Round 163)

The code side is done (see the iOS notes above; `3d-model/tests/test_app_ios.py` guards it). What is left needs your
accounts and Xcode, and it is the same every upload after the first:

1. Install Xcode, open it once, run `sudo xcode-select -s /Applications/Xcode.app`, and add your Apple ID under Xcode >
   Settings > Accounts (the one in the Apple Developer Program). Accept the license (`sudo xcodebuild -license accept`) and install
   the first-launch components (`xcodebuild -runFirstLaunch`); until both, `xcodebuild` (and /usr/bin's git and python3)
   refuse to run. Sep 28: done, and the unsigned device build succeeds.
2. Build the page and put it in the app: `cd 3d-model && python3 build.py`, then `cd ../app && npm install && npm run sync`.
   `npm run sync` must run after every page build; the app ships whatever `ios/App/App/public` holds.
**Since Round 204 one command does all of it, and `3d-model/deploy_philly3d.sh` runs it after every verified deploy:**
   `app/scripts/testflight.sh` (sync, bump, archive, upload through Xcode's account, commit the bump; a failed upload puts the
   number back; `deploy_philly3d.sh --no-testflight` skips it). The steps it automates:
3. For every upload after the first: `npm run bump` (TestFlight refuses a build number it has seen; it raises iOS's
   `CURRENT_PROJECT_VERSION` and Android's `versionCode` together and leaves the version, 1.0, alone).
4. `npm run open:ios`. The App target signs automatically as QuincySoft LLC (team 72U2ZL3GVM, Mike's team for every app;
   set in the project since Sep 28). Opening its Signing & Capabilities tab, or the first device build, has Xcode register
   `com.philly3d.app` under that team, after which App Store Connect's New App list offers it. The first open resolves the Swift packages (Capacitor and
   `ion-ios-geolocation` from GitHub), which needs the network.
5. Run it once on your own iPhone (a cable, or Wi-Fi after the first time): the locate button should ask once.
6. In App Store Connect, create the app (Philly3D, bundle id `com.philly3d.app`, any SKU; done Sep 28). Under App Privacy,
   declare Diagnostics: Crash Data, Performance Data and Other Diagnostic Data, not linked to the user, not used for
   tracking, for app functionality, and nothing else (location never leaves the phone). The store listing, its answers
   and the screenshots are `app/store/` (Round 281, its README).
7. In Xcode choose Any iOS Device (arm64), then Product > Archive, and in the Organizer Distribute App > App Store Connect
   > Upload. The encryption question is already answered by the Info.plist.
   Or from the command line (how build 1.0 (1) went up on Sep 28), from `app/ios/App` after `npm run bump`:
   `xcodebuild -project App.xcodeproj -scheme App -destination 'generic/platform=iOS' -configuration Release
   -archivePath /tmp/Philly3D.xcarchive -allowProvisioningUpdates archive`, then
   `xcodebuild -exportArchive -archivePath /tmp/Philly3D.xcarchive -exportOptionsPlist ../UploadOptions.plist
   -exportPath /tmp/Philly3D-upload -allowProvisioningUpdates` (app-store-connect, upload, team 72U2ZL3GVM, automatic
   signing through the Xcode account, the build number left as the project has it).
   TestFlight chores go through the App Store Connect API: `python3 app/scripts/asc.py status` (every build's beta state
   and every group's testers) and `python3 app/scripts/asc.py invite <email>` (send or resend an invitation). It reads
   `~/.appstoreconnect/philly3d.json` and `~/.appstoreconnect/private_keys/AuthKey_<id>.p8` (App Manager, QuincySoft
   LLC), never anything in the repo. That key can archive, but it cannot export (Oct 16, build 10: App Manager has no access
   to cloud-managed distribution certificates, "Cloud signing permission error"), so the export runs without the
   `-authentication*` flags, through the Apple ID signed in to Xcode. An Admin-role key would export on its own.
8. When the build finishes processing (about 15 minutes), add yourself and your team as internal testers in TestFlight:
   they can install at once. External testers need Beta App Review: add review notes saying the city is bundled in the
   app (not loaded from the web) and is an interactive 3D model with live transit (guideline 4.2), with a short screen
   recording.

If Xcode trips over this Dropbox folder, copy `app/` outside Dropbox and build from the copy.

## Test on a real phone before submitting

Chrome's phone emulation does not reproduce WebKit's memory accounting. Run the app on an older iPhone and a mid-range
Android phone: first load, flying around for a few minutes, background and foreground, the locate button, an outside
link, sharing a view. In Safari's Develop menu (iOS) and chrome://inspect (Android) you can watch the page's memory and
console while it runs.

## Before submitting (from the Round 156 research: 14 agents, each answer checked against its primary source)

- **Privacy policy URL** (done): https://philly3d.com/privacy.html, linked from the About panel (`#aboutPrivacy`), as
  Apple wants it reachable inside the app (5.1.1(i)). The support page beside it is https://philly3d.com/support.html
  (Round 281).
- **App Privacy labels (Apple) and Data safety (Google)** (the app's privacy manifest is in, Round 163; the labels are
  filled in App Store Connect, step 6 above): location is used only on the device and is not "collected".
  The load beacons keep performance data and an error's message, so declare Diagnostics: Crash Data, Performance Data
  and Other Diagnostic Data, not linked to the user (`app/store/README.md` has every answer). No tracking, no identifiers. Capacitor 8.5.2 ships its own PrivacyInfo.xcprivacy with no
  required-reason APIs, and the page's localStorage is not a required-reason API.
- **Guideline 4.2 (minimum functionality)**: Apple rejects "a repackaged website". The page is bundled, not loaded from
  the web, and is an interactive 3D city with live data, which is the kind of app-like content 4.2 asks for; say so in
  the review notes and include a short screen recording (`app/store/listing.json`'s notes; the recording's steps are in
  `app/store/README.md`).
- **Location on iOS** (done, Round 163): it used to ask twice, iOS's own prompt and then WebKit's per-site prompt naming
  "localhost"; the locate button now goes through @capacitor/geolocation inside the app, so iOS asks once.
- **Downloads**: neither platform saves an `<a download>` in Capacitor, so the page shows its screenshot button in the
  app only where the share sheet takes an image file.
- **Google Play**: new apps must target API 36 from Aug 31, 2026 (the project does) and ship an App Bundle. A personal
  developer account created after Nov 13, 2023 must run a closed test with 12 testers for 14 days before production;
  registering as an organization is reported to avoid that (Google's page does not say either way).
- **Dropbox**: Xcode and Gradle may trip over this CloudStorage folder the way the dev server does. If the first build
  fails on paths, copy `app/` outside Dropbox (or clone the repo there) and build from that copy.
