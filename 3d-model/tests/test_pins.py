"""Floating pin rendering and selection share one annotation policy."""
import json
from pathlib import Path
import shutil
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Pins(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not shutil.which('node'):
            raise unittest.SkipTest('Node.js unavailable')
        cls.source = (ROOT / 'app.js').read_text()
        helpers = cls.source[cls.source.index('  const PIN_ANCHOR_GLSL'):cls.source.index('  function pinMesh(')]
        script = r'''
const THREE=require(THREE_PATH),clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
let gateShows=true,gateAsked=null,gateFn=null;const pinGateShows=(x,y,z)=>{gateAsked=[x,y,z];return gateFn?gateFn(x,y,z):gateShows;};   // Round 169: the gate's own answer at the tap (test_pin_gate.py); gateFn: Round 277's slop asks it pin by pin
HELPERS
const result={};
const wall=new THREE.Mesh(new THREE.BoxGeometry(8,8,8),new THREE.MeshBasicMaterial());
const badge=pinSceneDepth(new THREE.InstancedMesh(new THREE.PlaneGeometry(4,5),new THREE.MeshBasicMaterial(),2));
badge.geometry.deleteAttribute('aPinVis');   // the legacy checks below model a pin without aPinVis, which keeps the ray test
const line=pinSceneDepth(new THREE.Line(new THREE.BufferGeometry(),new THREE.LineBasicMaterial()));
const ball=pinSceneDepth(new THREE.Mesh(new THREE.SphereGeometry(),new THREE.MeshBasicMaterial()));
result.render=[badge,line,ball].map(m=>({depthTest:m.material.depthTest,depthWrite:m.material.depthWrite,transparent:m.material.transparent,order:m.renderOrder,alphaTest:m.material.alphaTest}));
// Round 126: a flat pin carries its anchor's depth in the vertex shader, chained after any shader hook the material already had (Indego's atlas remap)
const chained=new THREE.MeshBasicMaterial();let prevRan=false;chained.onBeforeCompile=(sh)=>{prevRan=true;sh.vertexShader=sh.vertexShader.replace('#include <uv_vertex>','vUv = uv;');};
pinSceneDepth(new THREE.InstancedMesh(new THREE.PlaneGeometry(),chained,1));
const sh={vertexShader:'#include <uv_vertex>\n#include <project_vertex>\n#include <logdepthbuf_vertex>\n',fragmentShader:''};chained.onBeforeCompile(sh,null);
const sh2={vertexShader:'#include <logdepthbuf_vertex>\n',fragmentShader:''};badge.material.onBeforeCompile(sh2,null);
result.anchor={prevRan,keepsPrev:sh.vertexShader.includes('vUv = uv;'),anchorLog:sh.vertexShader.includes('vFragDepth = 1.0 + pinA.w'),anchorPlain:sh.vertexShader.includes('gl_Position.z = pinA.z / pinA.w * gl_Position.w'),instanced:sh.vertexShader.includes('instanceMatrix * vec4(0.0, 0.0, 0.0, 1.0)'),badgeToo:sh2.vertexShader.includes('pinA'),keyDiffers:chained.customProgramCacheKey()!==badge.material.customProgramCacheKey(),lineHook:(()=>{const s3={vertexShader:'#include <logdepthbuf_vertex>\n',fragmentShader:''};line.material.onBeforeCompile(s3,null);return s3.vertexShader;})()};
result.wall={depthTest:wall.material.depthTest,depthWrite:wall.material.depthWrite,transparent:wall.material.transparent};
const point=new THREE.Vector3(0,0,-10);
const hit=(object,id=0,distance=10)=>({object,instanceId:id,distance,point,uv:new THREE.Vector2(.5,.5)});
const solid=hit(wall),icon=hit(badge,0,20);
result.hiddenPin=pickSceneHit([solid,icon],()=>true)===null;
result.visiblePin=pickSceneHit([solid,icon],()=>false)===icon;
result.hiddenSolid=pickSceneHit([solid],()=>true)===null;
result.visibleSolid=pickSceneHit([solid],()=>false)===solid;
let alpha=0,lastPixel;
const image={width:256,height:320,getContext:()=>({getImageData:(x,y)=>{lastPixel=[x,y];return {data:[255,255,255,alpha]};}})};
badge.material.map=new THREE.CanvasTexture(image);
result.clearCorner=pickSceneHit([icon,solid],()=>false)===solid;
result.clearCornerBehindWall=pickSceneHit([icon,solid],()=>true)===null;
alpha=255;result.opaqueFace=pickSceneHit([icon,solid],()=>false)===icon;
const uv=new THREE.Vector2(.25,.75);pinHitOpaque({...icon,uv});
result.pixel=lastPixel;result.originalUV=uv.toArray();
image.width=4096;image.height=2048;
badge.geometry.setAttribute('aTile',new THREE.InstancedBufferAttribute(new Float32Array([2/32,1-4/16,7/32,1-10/16]),2));
pinHitOpaque({...icon,instanceId:1});result.indegoPixel=lastPixel;
const other=pinSceneDepth(new THREE.InstancedMesh(new THREE.PlaneGeometry(),new THREE.MeshBasicMaterial(),2));
other.geometry.deleteAttribute('aPinVis');
const later=hit(other,0,100);
result.batchOrder=pickPinHit([icon,later],()=>false)===later;
const last=hit(other,1,200);result.instanceOrder=pickPinHit([last,later],()=>false)===last;
const hiddenLater={...later,point:new THREE.Vector3(1,0,-100)};
result.hiddenDoesNotSteal=pickSceneHit([icon,hiddenLater],x=>x===1)===icon;
icon.point=new THREE.Vector3(1,0,-20);
result.blockedPinFallsBack=pickSceneHit([icon,solid],x=>x===1)===solid;
// review, Sep 22: a pin that carries aPinVis is picked by its tip's visibility, exactly what the render used, so a
// drawn pin overlapping a nearer wall still takes the tap, and a hidden one never does
const tipPin=pinSceneDepth(new THREE.InstancedMesh(new THREE.PlaneGeometry(4,5),new THREE.MeshBasicMaterial(),2));
tipPin.material.map=badge.material.map;
const tipHit=hit(tipPin,0,20);
result.tipVisibleOverWall=pickSceneHit([tipHit,solid],()=>true)===tipHit;
// Round 169 (review): a pin the gate hides (its image newer than the CPU's state) never takes the tap, asked at the instance's tip
tipPin.setMatrixAt(0,new THREE.Matrix4().makeTranslation(3,4,-20));gateShows=false;
result.tipGateHiddenFallsBack=pickSceneHit([tipHit,solid],()=>false)===solid;result.gateAskedAt=gateAsked;gateShows=true;
tipPin.geometry.attributes.aPinVis.setX(0,0);
result.tipHiddenFallsBack=pickSceneHit([tipHit,solid],()=>false)===solid;
// Round 277 (finger slop): a tap the ray finds nothing under takes the nearest shown pin whose badge, as it stands on the
// screen, lies within PIN_SLOP CSS px of it. A phone's screen (956 by 440), two pins of the page's own quad at 135 m at a
// phone's scale (2: about 32 by 40 px), the second with its badge 20 px to the right of the first's
const W=956,H=440,cam=new THREE.PerspectiveCamera(50,W/H,1,5000);cam.lookAt(0,0,-1);cam.updateMatrixWorld();cam.updateProjectionMatrix();
const slopPin=pinSceneDepth(new THREE.InstancedMesh(new THREE.PlaneGeometry(4.6,5.75).translate(0,2.95,0),new THREE.MeshBasicMaterial(),4));
const place=(i,x,y,z,k)=>slopPin.setMatrixAt(i,new THREE.Matrix4().compose(new THREE.Vector3(x,y,z),cam.quaternion,new THREE.Vector3(k,k,k)));
const pxPerM=(H/2)/Math.tan(25*Math.PI/180)/135;
place(0,0,0,-135,2);place(1,(9.2*pxPerM+20)/pxPerM,0,-135,2);slopPin.count=1;
const r0=pinSlopRect(slopPin,0,cam,W,H),midY=(r0[1]+r0[3])/2,free=()=>false;
const slop=(x,y)=>{const h=pinSlopHit([wall,line,ball,badge,slopPin],x,y,cam,W,H);return h?h.instanceId:-1;};
result.slop={px:PIN_SLOP,rect:r0.map(v=>+v.toFixed(2)),size:[+(r0[2]-r0[0]).toFixed(2),+(r0[3]-r0[1]).toFixed(2)],
  at8:slop(r0[2]+8,midY),at14:slop(r0[2]+14,midY),at24:slop(r0[2]+24,midY),      // 8 and 14 px off the badge's edge take it; 24 falls through
  left14:slop(r0[0]-14,midY),above14:slop((r0[0]+r0[2])/2,r0[1]-14),below14:slop((r0[0]+r0[2])/2,r0[3]+14),
  corner10:slop(r0[2]+10,r0[1]-10),corner9:slop(r0[2]+9.8,r0[1]-9.8),              // from a corner the distance is the straight line: 14.1 misses, 13.9 takes
  inside:slop((r0[0]+r0[2])/2,midY)};                                              // (a tap inside the quad the ray missed: a clear corner of the badge's picture)
// the tip is the instance's own origin, well under the badge: a tap 14 px under the TIP is 14 px under the quad's foot too (the foot is 0.5 px over the tip)
const tipY=H/2;result.slop.tipToFoot=+(tipY-r0[3]).toFixed(2);result.slop.underTip13=slop(W/2,tipY+13);result.slop.underTip15=slop(W/2,tipY+15);
// the answer has the shape of the ray's hit, and feeds the one dispatch where the scene pick found nothing
const hs=pickSceneHit([],free)||pinSlopHit([slopPin],r0[2]+8,midY,cam,W,H);
result.slop.shape=!!hs&&hs.object===slopPin&&hs.instanceId===0;
result.slop.fallsThrough=(pickSceneHit([],free)||pinSlopHit([slopPin],r0[2]+24,midY,cam,W,H))===null;
// only a pin a direct hit could have had: the gate's images clear at its tip, its fade at half or more, its mesh drawn
gateShows=false;result.slop.gateHidden=slop(r0[2]+8,midY);result.slop.gateAskedAtTip=gateAsked;gateShows=true;
slopPin.geometry.attributes.aPinVis.setX(0,0.49);result.slop.faded=slop(r0[2]+8,midY);slopPin.geometry.attributes.aPinVis.setX(0,0.5);result.slop.halfFaded=slop(r0[2]+8,midY);slopPin.geometry.attributes.aPinVis.setX(0,1);
slopPin.visible=false;result.slop.notDrawn=slop(r0[2]+8,midY);slopPin.visible=true;
// the round's review: and every pin a direct hit has. A pin carrying aPinVis is drawn whole over a nearer wall (Round 127), so a
// tap on its badge takes it whatever the tap's ray says of the way to it (pickPinHit, Round 136), and the slop is no stricter:
// it takes no ray test, and one handed to it is never asked. Fade by fade and gate by gate, with the ray refusing every
// point, a tap on the badge and a tap 8 px off it answer alike
let rayAsked=0;const wallBefore=()=>{rayAsked++;return true;};
const handed=pinSlopHit([slopPin],r0[2]+8,midY,cam,W,H,wallBefore);
result.slop.rayNeverAsked=[!!handed&&handed.instanceId===0,rayAsked,pinSlopHit.length];
const onBadge=()=>{const h=pickSceneHit([hit(slopPin,0,135)],wallBefore);return h?h.instanceId:-1;};
result.slop.parity=[[1,true],[0.5,true],[0.49,true],[1,false],[0,true],[0,false]].map(([vis,gate])=>{slopPin.geometry.attributes.aPinVis.setX(0,vis);gateShows=gate;return [onBadge(),slop(r0[2]+8,midY)];});
slopPin.geometry.attributes.aPinVis.setX(0,1);gateShows=true;result.slop.directRayAsked=rayAsked;
// two badges within reach of one tap: the nearer by its centre, and where the gate hides that one, the other
slopPin.count=2;const r1=pinSlopRect(slopPin,1,cam,W,H);
result.slop.gap=+(r1[0]-r0[2]).toFixed(2);
result.slop.nearFirst=slop(r0[2]+8,midY);result.slop.nearSecond=slop(r0[2]+12,midY);
gateFn=(x)=>x>1;result.slop.nextWhenGateHidesNearest=slop(r0[2]+8,midY);gateFn=null;
// behind the eye, and past the count, never
place(2,0,0,135,2);slopPin.count=3;result.slop.behind=pinSlopRect(slopPin,2,cam,W,H);slopPin.count=1;
result.slop.pastCount=slop(r1[0]+4,midY);
// the Indego badge's own quad (4.4 square, 2.6 up): the rectangle follows each mesh's geometry
const sq=pinSceneDepth(new THREE.InstancedMesh(new THREE.PlaneGeometry(4.4,4.4).translate(0,2.6,0),new THREE.MeshBasicMaterial(),1));
sq.setMatrixAt(0,new THREE.Matrix4().compose(new THREE.Vector3(0,0,-135),cam.quaternion,new THREE.Vector3(2,2,2)));
const rs=pinSlopRect(sq,0,cam,W,H);result.slop.square=[+(rs[2]-rs[0]).toFixed(2),+(rs[3]-rs[1]).toFixed(2),+(tipY-rs[3]).toFixed(2)];
result.slop.noBox=wall.geometry.boundingBox===null&&slopPin.geometry.boundingBox===null;   // the ray's own tests are untouched: no boundingBox was set
console.log(JSON.stringify(result));
'''.replace('THREE_PATH', json.dumps(str(ROOT / 'three.min.js'))).replace('HELPERS', helpers)
        run = subprocess.run(['node', '-e', script], capture_output=True, text=True, timeout=20)
        if run.returncode:
            raise AssertionError(run.stderr)
        cls.result = json.loads(run.stdout)

    def test_badges_and_pin_connectors_respect_scene_depth(self):
        badge, line, ball = self.result['render']
        for material in (badge, line, ball):
            self.assertTrue(material['depthTest'])
            self.assertTrue(material['transparent'])
            self.assertGreater(material['order'], 60)
        # Round 126: a flat pin writes its anchor's depth so the pins sort among themselves, its
        # clear pixels kept out by alphaTest; the search tether stays a plain line that writes none
        for material in (badge, ball):
            self.assertTrue(material['depthWrite'])
            self.assertEqual(0.5, material['alphaTest'])
        self.assertFalse(line['depthWrite'])
        self.assertEqual(self.result['wall'], {'depthTest': True, 'depthWrite': True, 'transparent': False})

    def test_flat_pins_carry_their_anchor_depth(self):
        a = self.result['anchor']
        for key in ('prevRan', 'keepsPrev', 'anchorLog', 'anchorPlain', 'instanced', 'badgeToo', 'keyDiffers'):
            self.assertTrue(a[key], key)
        self.assertNotIn('pinA', a['lineHook'])   # the tether's default hook (three's no-op) leaves its shader alone

    def test_buildings_block_pins_and_hidden_pins_do_not_take_clicks(self):
        for key in ('hiddenPin', 'visiblePin', 'hiddenSolid', 'visibleSolid', 'hiddenDoesNotSteal', 'blockedPinFallsBack', 'tipVisibleOverWall', 'tipHiddenFallsBack', 'tipGateHiddenFallsBack'):
            self.assertTrue(self.result[key], key)
        self.assertEqual(self.result['gateAskedAt'], [3, 4, -20])   # the gate is asked at the instance's own tip

    def test_transparent_texture_corners_do_not_steal_clicks(self):
        for key in ('clearCorner', 'clearCornerBehindWall', 'opaqueFace'):
            self.assertTrue(self.result[key], key)
        self.assertEqual(self.result['pixel'], [64, 80])
        self.assertEqual(self.result['originalUV'], [.25, .75])

    def test_indego_picking_uses_its_own_instance_atlas_tile(self):
        self.assertEqual(self.result['indegoPixel'], [960, 1216])

    def test_overlapping_pins_select_the_last_drawn_icon(self):
        self.assertTrue(self.result['batchOrder'] and self.result['instanceOrder'])

    def test_every_pin_family_uses_the_shared_policy(self):
        for anchor in ('pinSceneDepth(m);', 'pinSceneDepth(mesh);', 'pinSceneDepth(septaBadge);',
                       'pinSceneDepth(indegoBadge);', 'pinSceneDepth(pin);', 'pinSceneDepth(shipAnchor);',
                       'pinSceneDepth(amtrakPin);'):
            self.assertIn(anchor, self.source)
        self.assertEqual(self.source.count('pinSceneDepth(line);'), 2)  # scores + concerts
        self.assertEqual(self.source.count('pinSceneDepth(ball);'), 3)  # scores + concerts + Round 246's placardMarks
        self.assertIn('pinSceneDepth(ring);', self.source)
        self.assertIn('pinSceneDepth(ripple);', self.source)
        # Round 277: the same policy first, then the finger slop where it found nothing (touch only). The slop is handed no
        # ray test (the round's review): shown is the pin's fade and the gate, as a direct hit on a badge reads it
        self.assertIn('const h = pickSceneHit(hits, pickOccluded) || (isTouch && PIN_SLOP ? pinSlopHit(targets, cx, cy, camera, window.innerWidth, window.innerHeight) : null);', self.source)

    def test_finger_slop_takes_the_nearest_shown_pin_within_14_px(self):
        # Round 277 (the phone plan's item 15, verdict E5): a pin is 26 to 42 CSS px tall on a phone, and a tap that missed
        # it by a hair fell through to the building behind it. Taps at 8, 14 and 24 px from a badge: the last falls through
        s = self.result['slop']
        self.assertEqual(s['px'], 14)
        self.assertAlmostEqual(s['size'][0], 32.15, delta=0.1)       # the page's quad at a phone's scale, as the page draws it
        self.assertAlmostEqual(s['size'][1], 40.19, delta=0.1)
        self.assertEqual([s['at8'], s['at14'], s['at24']], [0, 0, -1])
        self.assertEqual([s['left14'], s['above14'], s['below14']], [0, 0, 0])
        self.assertEqual([s['corner10'], s['corner9']], [-1, 0])     # measured from the badge's rectangle, as a straight line
        self.assertEqual(s['inside'], 0)
        self.assertAlmostEqual(s['tipToFoot'], 0.52, delta=0.05)     # the badge stands over its tip: the slop is the badge's, not the tip's
        self.assertEqual([s['underTip13'], s['underTip15']], [0, -1])
        self.assertTrue(s['shape'])                                  # { object, instanceId }, what the dispatch reads
        self.assertTrue(s['fallsThrough'])                           # 24 px: null, so the forest and the building are asked
        # never a pin a direct hit could not have had
        self.assertEqual(s['gateHidden'], -1)
        self.assertEqual(s['gateAskedAtTip'], [0, 0, -135])          # the gate is asked at the instance's own tip
        self.assertEqual([s['faded'], s['halfFaded']], [-1, 0])      # aPinVis under a half: not shown
        self.assertEqual(s['notDrawn'], -1)
        # the nearest by the badge's centre; the next where the gate hides the nearest
        self.assertAlmostEqual(s['gap'], 20, delta=0.01)
        self.assertEqual([s['nearFirst'], s['nearSecond']], [0, 1])
        self.assertEqual(s['nextWhenGateHidesNearest'], 1)
        self.assertIsNone(s['behind'])
        self.assertEqual(s['pastCount'], -1)
        self.assertAlmostEqual(s['square'][0], s['square'][1], delta=0.01)   # the Indego badge is square, its foot 0.4 units over its tip
        self.assertAlmostEqual(s['square'][2], 0.4 * 2 * s['size'][0] / 9.2, delta=0.05)
        self.assertTrue(s['noBox'])

    def test_finger_slop_is_no_stricter_than_a_tap_on_the_badge(self):
        # The round's review. A pin carrying aPinVis is drawn whole over any nearer building (Round 127), and a tap on its
        # badge asks its fade and the gate and no ray (Round 136: the ray refused the part of a drawn pin over a nearer
        # facade and the tap fell through to the building's property card). The first cut of the slop put the tap's ray
        # to the tip as well, so a pin standing drawn at a facade's edge took a direct tap and no slop, and the near
        # miss opened the house behind it still. The slop now asks exactly what the direct hit asks
        s = self.result['slop']
        self.assertEqual(s['rayNeverAsked'], [True, 0, 6])           # taken with a wall on the way to its tip; a ray test handed over is never called; six arguments, no seventh
        # [fade, gate]: shown, shown at a half, faded, gate-hidden, hidden, both; a tap on the badge and a tap 8 px off it
        self.assertEqual(s['parity'], [[0, 0], [0, 0], [-1, -1], [-1, -1], [-1, -1], [-1, -1]])
        self.assertEqual(s['directRayAsked'], 0)                     # and the direct hit asked the ray of this pin no more than the slop did
        src = self.source
        body = src[src.index('  function pinSlopHit('):src.index('  function pinMesh(')]
        self.assertNotIn('occluded', body)
        self.assertIn('if (pinGateShows(t[0], t[1], t[2])) return c;', body)
        # the direct hit's own line, which the slop mirrors: the ray only for a pin without aPinVis
        self.assertIn("{ const v = hit.object.geometry.attributes.aPinVis; if (v) { if (v.getX(hit.instanceId) < 0.5 || !pinGateShows(...pinTipOf(hit.object, hit.instanceId))) continue; } else if (occluded(hit.point.x, hit.point.y, hit.point.z)) continue; }", src)
        self.assertIn('if (v.getX(i) < 0.5) continue;', body)
        # the ?dev probe is the tap's own answer now, not a version of it without the building test
        self.assertIn('const h = pinSlopHit(PIN_MESHES, cx, cy, camera, W, H); out.h = h &&', src)
        self.assertEqual(src.count('pinSlopHit('), 3)                # its definition, the tap and the probe

    def test_the_tap_scan_reads_what_the_page_still_has(self):
        # The proof of the test above on a built page, kept in the capture skill so it can be run again (render.mjs --eval):
        # every shown marker pin tapped on its badge and 8 CSS px off it at 54 eyes; refused and other must read 0
        scan = ROOT.parent / '.claude' / 'skills' / 'philly3d-capture' / 'scripts' / 'pin_taps.js'
        if not scan.exists():
            self.skipTest('no capture skill in this checkout')
        run = subprocess.run(['node', '--check', str(scan)], capture_output=True, text=True, timeout=20)
        self.assertEqual(run.returncode, 0, run.stderr)
        s = scan.read_text()
        self.assertIn('d.PERF.pinSlop(x, y).h', s)                   # the slop's own answer at the tap
        self.assertIn('o.userData.markerPin', s)                     # the marker pins' mesh, by the key pinMesh gives it
        self.assertIn("pointerType: 'touch'", s)                     # real pointer events on the canvas, as a finger makes them
        self.assertIn('d.pinAsync(false)', s)                        # every answer to the eye the tap is made from
        # what it reads of the page is still there
        self.assertIn('  PERF.pinSlop = (cx, cy) => {', self.source)
        self.assertIn("nType[0] + nType[1], 'markerPin');", self.source)
        self.assertIn('pinAsync: (on) => { if (on === false) {', self.source)

    def test_finger_slop_runs_before_the_building_and_has_its_hatch(self):
        src = self.source
        tap = src[src.index("  canvas.addEventListener('pointerup', (e) => {"):]
        tap = tap[:tap.index('  // Road-network spatial hash')]
        i_slop = tap.index('pinSlopHit(targets, cx, cy, camera')
        i_reach = tap.index('let bestV = null, bestS = null, bestD =')
        i_tree = tap.index('if (treeInv) {')
        i_bldg = tap.index('if (!vpLockReq && bldgPick(cx, cy)) return;')
        self.assertLess(i_slop, i_reach)                             # before the forgiving reach,
        self.assertLess(i_reach, i_tree)                             # the forest
        self.assertLess(i_tree, i_bldg)                              # and the building
        self.assertEqual(tap.count('pinSlopHit('), 1)
        # the flag is read once, where the pins' other flag is, and ?pinslop=0 takes the reach to nothing
        line = "  const PIN_SLOP = typeof location !== 'undefined' && /[?&]pinslop=0\\b/.test(location.search) ? 0 : 14;"
        self.assertEqual(src.count(line), 1)
        self.assertEqual(src.count('[?&]pinslop='), 1)               # no second read anywhere
        out = {}
        for q in ('?dev=1&pinslop=0', '?pinslop=0&dev=1', '?dev=1', '?pinslop=1', '?pinslop=00', '?xpinslop=0'):
            run = subprocess.run(['node', '-e', 'const location={search:%s};\n%s\nconsole.log(PIN_SLOP)' % (json.dumps(q), line)], capture_output=True, text=True, timeout=20)
            self.assertEqual(run.returncode, 0, run.stderr)
            out[q] = int(run.stdout)
        self.assertEqual(out, {'?dev=1&pinslop=0': 0, '?pinslop=0&dev=1': 0, '?dev=1': 14, '?pinslop=1': 14, '?pinslop=00': 14, '?xpinslop=0': 14})


if __name__ == '__main__':
    unittest.main()
