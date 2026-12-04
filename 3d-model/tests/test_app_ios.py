"""Round 163: the iOS app ready for TestFlight (the code side).

The Capacitor project in ../app: the app runs in landscape only (the page's rotate gate would face a portrait phone or a
small iPad), and so full screen on an iPad (App Store validation wants every orientation or UIRequiresFullScreen); export
compliance is answered in the plist (HTTPS only, exempt); the device requirement is arm64, not the template's armv7; the
app target ships its own privacy manifest (no tracking, the load beacon's performance and diagnostic data, not linked,
for app functionality; since Round 170 one required-reason API, UserDefaults for @capacitor/preferences, reason CA92.1) and the project really copies it; the launch screen has no white frame;
the asset catalog holds no stray files; the geolocation plugin is installed and registered, so iOS asks once, and the
page takes the fix from it inside the app; the build number has a one-command bump."""
import json
from pathlib import Path
import plistlib
import re
import struct
import unittest
import zlib

MODEL = Path(__file__).resolve().parents[1]
APP = MODEL.parent / 'app'
IOS = APP / 'ios' / 'App'


def png_first_pixel(path):
    """The top left pixel of an 8-bit RGB or RGBA PNG, with the standard library alone: the first scanline's filter
    byte and the bytes after it (no pixel to its left and no row above it, so every filter leaves that pixel as it is)."""
    b = path.read_bytes()
    assert b[:8] == b'\x89PNG\r\n\x1a\n', path
    i, head, data = 8, None, b''
    while i < len(b) and len(data) < 64:
        n, kind = struct.unpack('>I4s', b[i:i + 8])
        if kind == b'IHDR':
            head = struct.unpack('>IIBBBBB', b[i + 8:i + 21])
        elif kind == b'IDAT':
            data += b[i + 8:i + 8 + n]
        i += 12 + n
    assert head and head[2] == 8 and head[3] in (2, 6) and head[6] == 0, (path, head)
    row = zlib.decompressobj().decompress(data, 8)
    assert row[0] in (0, 1, 2, 3, 4), path
    return tuple(row[1:4])


@unittest.skipUnless(APP.exists(), 'no app/ project')
class AppIos(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.info = plistlib.loads((IOS / 'App' / 'Info.plist').read_bytes())
        cls.pbx = (IOS / 'App.xcodeproj' / 'project.pbxproj').read_text()

    def test_landscape_only_and_full_screen(self):
        land = ['UIInterfaceOrientationLandscapeLeft', 'UIInterfaceOrientationLandscapeRight']
        self.assertEqual(self.info['UISupportedInterfaceOrientations'], land)
        self.assertEqual(self.info['UISupportedInterfaceOrientations~ipad'], land)
        self.assertIs(self.info['UIRequiresFullScreen'], True)

    def test_export_compliance_device_and_location_string(self):
        self.assertIs(self.info['ITSAppUsesNonExemptEncryption'], False)
        self.assertEqual(self.info['UIRequiredDeviceCapabilities'], ['arm64'])
        self.assertIn('locate button', self.info['NSLocationWhenInUseUsageDescription'])
        # ITMS-90683 (build 1, Sep 28): ion-ios-geolocation compiles in a requestAlwaysAuthorization branch, so Apple's scan
        # wants the Always string too, though nothing calls it. The app still asks when in use only: the plugin requests
        # .whenInUse and nothing else, and there is no background location mode.
        self.assertIn('never uses your location in the background', self.info['NSLocationAlwaysAndWhenInUseUsageDescription'])
        self.assertNotIn('location', self.info.get('UIBackgroundModes', []))
        plug = APP / 'node_modules' / '@capacitor' / 'geolocation' / 'ios' / 'Sources' / 'GeolocationPlugin' / 'GeolocationPlugin.swift'
        if plug.exists():
            src = plug.read_text()
            self.assertIn('requestLocationAuthorisation(type: .whenInUse)', src)
            self.assertNotIn('type: .always', src)

    def test_the_privacy_manifest(self):
        pm = plistlib.loads((IOS / 'App' / 'PrivacyInfo.xcprivacy').read_bytes())
        self.assertIs(pm['NSPrivacyTracking'], False)
        self.assertEqual(pm['NSPrivacyTrackingDomains'], [])
        self.assertEqual(pm['NSPrivacyAccessedAPITypes'], [{'NSPrivacyAccessedAPIType': 'NSPrivacyAccessedAPICategoryUserDefaults', 'NSPrivacyAccessedAPITypeReasons': ['CA92.1']}])   # Round 170: @capacitor/preferences
        kinds = {d['NSPrivacyCollectedDataType']: d for d in pm['NSPrivacyCollectedDataTypes']}
        # Round 281: the error checkpoint ('err', a script error's first 80 characters) is Crash Data, as the App Store labels say
        self.assertEqual(set(kinds), {'NSPrivacyCollectedDataTypeCrashData', 'NSPrivacyCollectedDataTypePerformanceData', 'NSPrivacyCollectedDataTypeOtherDiagnosticData'})
        for d in kinds.values():
            self.assertIs(d['NSPrivacyCollectedDataTypeLinked'], False)
            self.assertIs(d['NSPrivacyCollectedDataTypeTracking'], False)
            self.assertEqual(d['NSPrivacyCollectedDataTypePurposes'], ['NSPrivacyCollectedDataTypePurposeAppFunctionality'])
        # the target copies it: a file reference, a build file, and the build file in the Resources phase
        ref = re.search(r'(\w{24}) /\* PrivacyInfo\.xcprivacy \*/ = \{isa = PBXFileReference;', self.pbx).group(1)
        bf = re.search(r'(\w{24}) /\* PrivacyInfo\.xcprivacy in Resources \*/ = \{isa = PBXBuildFile; fileRef = ' + ref, self.pbx).group(1)
        res = re.search(r'/\* Resources \*/ = \{\s*isa = PBXResourcesBuildPhase;.*?files = \((.*?)\);', self.pbx, re.S).group(1)
        self.assertIn(bf, res)

    def test_signs_as_quincysoft(self):
        # Mike's team for every app (Sep 28): with it set, Xcode's automatic signing registers com.philly3d.app, which is
        # what App Store Connect's New App list needs before it offers the bundle id
        self.assertEqual(self.pbx.count('DEVELOPMENT_TEAM = 72U2ZL3GVM;'), 2)            # Debug and Release
        self.assertIn('DevelopmentTeam = 72U2ZL3GVM;', self.pbx)                          # the target attribute Xcode reads
        self.assertEqual(self.pbx.count('CODE_SIGN_STYLE = Automatic;'), 2)
        self.assertNotRegex(self.pbx, r'DEVELOPMENT_TEAM = (?!72U2ZL3GVM;)')

    def test_launch_screen_and_assets(self):
        sb = (IOS / 'App' / 'Base.lproj' / 'LaunchScreen.storyboard').read_text()
        self.assertNotIn('systemBackgroundColor', sb)                  # white in light mode: a flash before the dark city
        cat = IOS / 'App' / 'Assets.xcassets' / 'Splash.imageset'
        named = {i['filename'] for i in json.loads((cat / 'Contents.json').read_text())['images']}
        self.assertEqual(named, {p.name for p in cat.glob('*.png')})    # every image referenced, none stray

    def test_the_launch_screen_is_the_pages_ink(self):
        # Round 277 (the phone plan's item 15, verdict E6): the launch screen was the brand plate's warm #171512 and the
        # page under it the cool #161a1e, a step in colour as the web view took over. The launch screen is one image view,
        # the Splash image filling the screen (scaleAspectFill, opaque), so the colour a person sees is the IMAGE's plate:
        # the storyboard's own background shows only if the image did not load. Both are the page's ink, and so is
        # everything else that draws before the page does.
        ink = re.search(r'--ink:\s*#([0-9a-f]{6});', (MODEL / 'style.css').read_text()).group(1)
        rgb = tuple(int(ink[k:k + 2], 16) for k in (0, 2, 4))
        self.assertEqual(ink, '161a1e')
        sb = (IOS / 'App' / 'Base.lproj' / 'LaunchScreen.storyboard').read_text()
        self.assertIn('contentMode="scaleAspectFill"', sb)
        self.assertIn('image="Splash"', sb)
        m = re.search(r'<color key="backgroundColor" red="([\d.]+)" green="([\d.]+)" blue="([\d.]+)" alpha="1" colorSpace="custom" customColorSpace="sRGB"/>', sb)
        self.assertEqual(tuple(round(float(v) * 255) for v in m.groups()), rgb)
        self.assertEqual(json.loads((APP / 'capacitor.config.json').read_text())['backgroundColor'], '#' + ink)
        for tag in ('name="theme-color" content="#%s"' % ink,):
            self.assertIn(tag, (MODEL / 'template.html').read_text())
        cat = IOS / 'App' / 'Assets.xcassets' / 'Splash.imageset'
        shots = sorted(cat.glob('*.png'))
        self.assertEqual(len(shots), 6)
        for p in shots:
            self.assertEqual(png_first_pixel(p), rgb, p.name)
        # the sources they are drawn from, the script that draws them and the command that spreads them, and Android's copies
        for p in (APP / 'assets' / 'splash.png', APP / 'assets' / 'splash-dark.png'):
            self.assertEqual(png_first_pixel(p), rgb, p.name)
        make = (APP / 'scripts' / 'make-assets.py').read_text()
        self.assertIn('SPLASH_INK = (0x%s, 0x%s, 0x%s)' % (ink[0:2], ink[2:4], ink[4:6]), make)
        self.assertEqual(make.count("plate(2732, 0.18, SPLASH_INK + (255,), OUT / 'splash"), 2)
        self.assertIn('INK = (0x17, 0x15, 0x12)', make)                 # the icons keep the brand plate
        self.assertEqual(png_first_pixel(APP / 'assets' / 'icon-only.png'), (0x17, 0x15, 0x12))
        cmd = "npx @capacitor/assets generate --iconBackgroundColor '#171512' --splashBackgroundColor '#%s'" % ink
        self.assertIn(cmd, make)
        self.assertIn(cmd, (APP / 'README.md').read_text())
        droid = sorted((APP / 'android' / 'app' / 'src' / 'main' / 'res').glob('drawable*/splash.png'))
        self.assertEqual(len(droid), 26)
        for p in droid:
            self.assertEqual(png_first_pixel(p), rgb, str(p.relative_to(APP)))

    def test_one_location_prompt(self):
        pkg = json.loads((APP / 'package.json').read_text())
        self.assertIn('@capacitor/geolocation', pkg['dependencies'])
        self.assertIn('bump', pkg['scripts'])
        self.assertIn('CapacitorGeolocation', (IOS / 'CapApp-SPM' / 'Package.swift').read_text())
        self.assertIn("include ':capacitor-geolocation'", (APP / 'android' / 'capacitor.settings.gradle').read_text())
        src = (MODEL / 'app.js').read_text()
        self.assertIn("const appGeo = () => { const C = IN_APP && window.Capacitor; return (C && C.Plugins && C.Plugins.Geolocation) || null; };", src)
        loc = src[src.index('  function locateMe() {'):src.index("  if (btnLocate) btnLocate.addEventListener('click', locateMe);")]
        self.assertLess(loc.index('const G = appGeo();'), loc.index('navigator.geolocation.getCurrentPosition'))   # the plugin first


if __name__ == '__main__':
    unittest.main()
