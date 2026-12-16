// The toy city: sky, sun, lights, roads, colourful buildings with glowing
// signs, the fire station, a park, the toy shop that catches fire, traffic
// and birds. Lighting comes in three presets: sunrise, day and sunset.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import { makeRng, std, mesh, glow, canvasTexture, clamp01 } from './kit';
import { sunTextures } from './effects';
import {
  BLOCK, ROAD, GRID, CITY_SPAN, HALF, ROAD_LINES, STATION, STATION_BLOCK, PARK_BLOCK,
  FIRE_BLOCK, FIRE_POS, FIRE_SIZE, RESCUE_ROAD_Z, EXTERIOR_CAMS,
} from './layout';

export type Preset = 'sunrise' | 'day' | 'sunset';

interface PresetDef {
  horizon: string; low: string; high: string; zenith: string;
  sun: [number, number, number]; sunVisible: boolean; sunColor: string; sunI: number;
  hemiSky: string; hemiGround: string; hemiI: number;
  fillColor: string; fillI: number;
  windows: number; neon: number; fogNear: number; fogFar: number; exposure: number;
}

const PRESETS: Record<Preset, PresetDef> = {
  sunrise: {
    horizon: '#ffd09a', low: '#ff9c70', high: '#d785a8', zenith: '#3f72c8',
    sun: [-300, 58, -560], sunVisible: true, sunColor: '#ffd6a8', sunI: 2.7,
    hemiSky: '#c4dcff', hemiGround: '#6b5540', hemiI: 1.3, fillColor: '#a9cbff', fillI: 0.85,
    windows: 0.85, neon: 2.4, fogNear: 260, fogFar: 1050, exposure: 1.0,
  },
  day: {
    horizon: '#d9eeff', low: '#b4dcff', high: '#86bdf3', zenith: '#3d84dd',
    sun: [-220, 330, -260], sunVisible: false, sunColor: '#fff3df', sunI: 3.1,
    hemiSky: '#dcefff', hemiGround: '#7a6a50', hemiI: 1.55, fillColor: '#bcd8ff', fillI: 0.7,
    windows: 0.3, neon: 1.6, fogNear: 300, fogFar: 1150, exposure: 1.0,
  },
  sunset: {
    horizon: '#ffc08a', low: '#ff9466', high: '#e07aa6', zenith: '#5b6fd2',
    sun: [-560, 64, -380], sunVisible: true, sunColor: '#ffbd85', sunI: 2.6,
    hemiSky: '#ffd6c4', hemiGround: '#6b5048', hemiI: 1.35, fillColor: '#b6b8ff', fillI: 0.8,
    windows: 1.25, neon: 3.0, fogNear: 280, fogFar: 1100, exposure: 1.02,
  },
};

const v3 = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

// camera samples across all exterior shots, for keeping buildings out of the way
const pathSamples: { p: THREE.Vector3; q: THREE.Vector3; los: boolean }[] = [];
for (const k of Object.keys(EXTERIOR_CAMS)) {
  const { cam, los } = EXTERIOR_CAMS[+k];
  for (let i = 0; i <= 40; i++) {
    const t = i / 40;
    const c = cam(t);
    pathSamples.push({ p: c.pos, q: c.look, los: t >= los[0] && t <= los[1] });
  }
}

// true when a building of radius r and height h would hold the camera inside
// it, or stand between the camera and what it looks at
function blocksShot(x: number, z: number, r: number, h: number) {
  for (const { p, q, los } of pathSamples) {
    if (Math.hypot(x - p.x, z - p.z) < r + 10 && h > p.y - 10) return true;
    if (!los) continue;
    const sx = q.x - p.x, sz = q.z - p.z;
    const len2 = sx * sx + sz * sz;
    if (len2 < 1e-6) continue;
    const s = ((x - p.x) * sx + (z - p.z) * sz) / len2;
    if (s < 0.02 || s > 0.97) continue;
    const d = Math.hypot(x - (p.x + sx * s), z - (p.z + sz * s));
    const lineY = p.y + (q.y - p.y) * s;
    if (d < r + 4 && h > lineY - 4) return true;
  }
  return false;
}

interface Car { g: THREE.Group; horizontal: boolean; line: number; dir: number; offset: number; speed: number }
interface Bird { g: THREE.Group; wings: { pivot: THREE.Group; s: number }[] }

export class City {
  group = new THREE.Group();
  sky: THREE.Mesh;
  private skyMat: THREE.ShaderMaterial;
  private sunCore: THREE.Sprite;
  private sunHalo: THREE.Sprite;
  sunLight: THREE.DirectionalLight;
  private hemi: THREE.HemisphereLight;
  private fill: THREE.DirectionalLight;
  private windowMats: THREE.MeshStandardMaterial[] = [];
  private neonMats: THREE.MeshStandardMaterial[] = [];
  private doors: THREE.Mesh[] = [];
  private bellPivot = new THREE.Group();
  private cars: Car[] = [];
  private flock: { b: Bird; ox: number; oy: number; oz: number; ph: number }[] = [];
  private circlers: { b: Bird; radius: number; y: number; ph: number; speed: number; flap: number }[] = [];
  private spout: THREE.Mesh;
  shopWindowMat: THREE.MeshStandardMaterial;
  fireGlowMat: THREE.MeshStandardMaterial;
  shopSoot: THREE.Mesh;

  constructor(private scene: THREE.Scene) {
    const rng = makeRng(2024);
    scene.add(this.group);

    // ---------------------------------------------------------- sky
    this.skyMat = new THREE.ShaderMaterial({
      side: THREE.BackSide, depthWrite: false, depthTest: false, fog: false,
      uniforms: {
        horizon: { value: new THREE.Color() }, low: { value: new THREE.Color() },
        high: { value: new THREE.Color() }, zenith: { value: new THREE.Color() },
      },
      vertexShader: `
        varying vec3 vWorld;
        void main() {
          vec4 wp = modelMatrix * vec4(position, 1.0);
          vWorld = wp.xyz;
          gl_Position = projectionMatrix * viewMatrix * wp;
        }`,
      fragmentShader: `
        uniform vec3 horizon, low, high, zenith;
        varying vec3 vWorld;
        void main() {
          float h = normalize(vWorld - cameraPosition).y;
          vec3 c = mix(horizon, low, smoothstep(-0.02, 0.12, h));
          c = mix(c, high, smoothstep(0.10, 0.35, h));
          c = mix(c, zenith, smoothstep(0.30, 0.78, h));
          gl_FragColor = vec4(c, 1.0);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }`,
    });
    this.sky = new THREE.Mesh(new THREE.SphereGeometry(1000, 40, 24), this.skyMat);
    this.sky.renderOrder = -1;
    this.sky.frustumCulled = false;
    scene.add(this.sky);
    scene.fog = new THREE.Fog('#ffd09a', 260, 1050);

    const st = sunTextures();
    this.sunCore = new THREE.Sprite(new THREE.SpriteMaterial({ map: st.core, fog: false, depthWrite: false, transparent: true }));
    this.sunCore.scale.set(130, 130, 1);
    this.sunHalo = new THREE.Sprite(new THREE.SpriteMaterial({ map: st.halo, fog: false, depthWrite: false, transparent: true, blending: THREE.AdditiveBlending }));
    this.sunHalo.scale.set(620, 620, 1);
    this.group.add(this.sunCore, this.sunHalo);

    // ---------------------------------------------------------- lights
    this.sunLight = new THREE.DirectionalLight('#ffd6a8', 2.7);
    this.sunLight.castShadow = true;
    this.sunLight.shadow.mapSize.set(2048, 2048);
    this.sunLight.shadow.bias = -0.0008;
    this.sunLight.shadow.normalBias = 0.04;
    this.group.add(this.sunLight, this.sunLight.target);
    this.hemi = new THREE.HemisphereLight('#c4dcff', '#6b5540', 1.3);
    this.group.add(this.hemi);
    this.fill = new THREE.DirectionalLight('#a9cbff', 0.85);
    this.fill.position.set(140, 70, 200);
    this.group.add(this.fill);

    // ---------------------------------------------------------- ground and roads
    const ground = mesh(new THREE.CircleGeometry(1500, 64), std('#6a9a5b', { roughness: 1 }), 0, -0.1, 0, false);
    ground.rotation.x = -Math.PI / 2;
    ground.receiveShadow = true;
    this.group.add(ground);
    const roadMat = std('#4c4c58', { roughness: 0.95 });
    const stripeMat = std('#f3e7c6', { roughness: 0.8 });
    const kerbMat = std('#d8d2c4', { roughness: 0.9 });
    for (const r of ROAD_LINES) {
      const ns = mesh(new THREE.PlaneGeometry(ROAD, CITY_SPAN + ROAD), roadMat, r, 0.02, 0, false);
      ns.rotation.x = -Math.PI / 2;
      ns.receiveShadow = true;
      const ew = mesh(new THREE.PlaneGeometry(CITY_SPAN + ROAD, ROAD), roadMat, 0, 0.03, r, false);
      ew.rotation.x = -Math.PI / 2;
      ew.receiveShadow = true;
      this.group.add(ns, ew);
    }
    {
      const perRoad = Math.ceil(CITY_SPAN / 9);
      const count = perRoad * ROAD_LINES.length;
      const dashNS = new THREE.InstancedMesh(new THREE.PlaneGeometry(0.5, 4), stripeMat, count);
      const dashEW = new THREE.InstancedMesh(new THREE.PlaneGeometry(4, 0.5), stripeMat, count);
      const m = new THREE.Matrix4();
      const flat = new THREE.Matrix4().makeRotationX(-Math.PI / 2);
      let i = 0;
      for (const r of ROAD_LINES) {
        for (let k = -HALF; k < HALF; k += 9) {
          m.makeTranslation(r, 0.05, k).multiply(flat);
          dashNS.setMatrixAt(i, m);
          m.makeTranslation(k, 0.06, r).multiply(flat);
          dashEW.setMatrixAt(i, m);
          i++;
        }
      }
      dashNS.count = dashEW.count = i;
      dashNS.receiveShadow = dashEW.receiveShadow = true;
      this.group.add(dashNS, dashEW);
    }
    // pale pavements on every block, so the roads read as streets
    const paveMats = ['#dccbb0', '#e3d5b8', '#d9cdb9'].map((c) => std(c, { roughness: 0.9 }));
    for (let gx = -GRID / 2; gx < GRID / 2; gx++) {
      for (let gz = -GRID / 2; gz < GRID / 2; gz++) {
        const cx = gx * BLOCK + BLOCK / 2, cz = gz * BLOCK + BLOCK / 2;
        const p = mesh(new THREE.BoxGeometry(BLOCK - ROAD, 0.3, BLOCK - ROAD), paveMats[(gx + gz + 20) % 3], cx, 0.15, cz, false);
        p.receiveShadow = true;
        this.group.add(p);
        const k = mesh(new THREE.BoxGeometry(BLOCK - ROAD + 0.6, 0.32, BLOCK - ROAD + 0.6), kerbMat, cx, 0.1, cz, false);
        this.group.add(k);
      }
    }

    // ---------------------------------------------------------- buildings
    const winTex = (cols: number, rows: number, warm: string) => {
      const t = canvasTexture(128, 256, (g) => {
        g.fillStyle = '#000';
        g.fillRect(0, 0, 128, 256);
        const cw = 108 / cols, ch = 236 / rows;
        for (let y = 0; y < rows; y++) for (let x = 0; x < cols; x++) {
          if (rng() < 0.38) continue;
          g.fillStyle = rng() < 0.72 ? warm : '#a8dcff';
          g.globalAlpha = 0.5 + rng() * 0.5;
          g.fillRect(10 + x * cw + cw * 0.2, 10 + y * ch + ch * 0.22, cw * 0.6, ch * 0.52);
        }
      });
      t.wrapS = t.wrapT = THREE.RepeatWrapping;
      return t;
    };
    const winBase = [winTex(4, 9, '#ffd98a'), winTex(3, 8, '#ffe6a8')];
    const palette = ['#ec7563', '#f2a24e', '#f6cf63', '#8fd0a2', '#6db6da', '#9d82c8', '#f3958e', '#80c6b8', '#ebc27c', '#f0a3c4'];
    const neon = ['#ff4fa3', '#3de0ff', '#ffe14d', '#7dff8a', '#ff8a3d', '#b07dff'];
    const towerGeo = new RoundedBoxGeometry(1, 1, 1, 3, 0.12);
    const roofGeo = new THREE.ConeGeometry(0.72, 0.9, 4);
    const signGeo = new RoundedBoxGeometry(1, 1, 1, 2, 0.15);
    const roofMat = std('#c95e4f', { roughness: 0.85 });
    const neonByCol = new Map<string, THREE.MeshStandardMaterial>();
    const neonMat = (c: string) => {
      if (!neonByCol.has(c)) {
        const m = glow(c, 2.4);
        neonByCol.set(c, m);
        this.neonMats.push(m);
      }
      return neonByCol.get(c)!;
    };

    const addBuilding = (x: number, z: number, w: number, d: number, h: number, color: string, tall: boolean) => {
      const roofExtra = tall ? 3 : Math.min(w, d) * 0.5;
      if (blocksShot(x, z, 0.5 * Math.hypot(w, d), h + roofExtra)) return;
      const tex = winBase[tall ? 0 : 1].clone();
      tex.repeat.set(Math.max(1, Math.round(w / 12)), Math.max(1, h / 28));
      tex.offset.set(rng(), rng());
      tex.needsUpdate = true;
      const mat = new THREE.MeshStandardMaterial({ color, roughness: 0.7, metalness: 0.02, emissive: '#ffffff', emissiveIntensity: 0.85, emissiveMap: tex });
      this.windowMats.push(mat);
      const m = mesh(towerGeo, mat, x, h / 2, z);
      m.scale.set(w, h, d);
      this.group.add(m);
      if (!tall && rng() < 0.6) {
        const r = mesh(roofGeo, roofMat, x, h + Math.min(w, d) * 0.22, z);
        r.scale.set(w * 1.15, Math.min(w, d) * 0.5, d * 1.15);
        r.rotation.y = Math.PI / 4;
        r.receiveShadow = false;
        this.group.add(r);
      }
      if (tall && rng() < 0.4) {
        const col = neon[Math.floor(rng() * neon.length)];
        const sign = mesh(signGeo, neonMat(col), 0, 0, 0, false);
        const face = Math.floor(rng() * 4);
        const along = face % 2 === 0;
        sign.scale.set(along ? w * 0.72 : 0.5, 2.6, along ? 0.5 : d * 0.72);
        const off = [[0, d / 2 - 0.4], [w / 2 - 0.4, 0], [0, -d / 2 + 0.4], [-w / 2 + 0.4, 0]][face];
        sign.position.set(x + off[0], h + 1.6, z + off[1]);
        this.group.add(sign);
      }
      // glowing vertical blade signs on the street faces of some towers
      if (tall && rng() < 0.35) {
        const col = neon[Math.floor(rng() * neon.length)];
        const blade = mesh(signGeo, neonMat(col), x + w / 2 + 0.3, Math.min(h * 0.55, 22), z + (rng() - 0.5) * d * 0.5, false);
        blade.scale.set(0.6, Math.min(h * 0.35, 12), 2.2);
        this.group.add(blade);
      }
    };

    for (let gx = -GRID / 2; gx < GRID / 2; gx++) {
      for (let gz = -GRID / 2; gz < GRID / 2; gz++) {
        const cx = gx * BLOCK + BLOCK / 2, cz = gz * BLOCK + BLOCK / 2;
        const same = (b: { x: number; z: number }) => Math.abs(cx - b.x) < 1 && Math.abs(cz - b.z) < 1;
        if (same(STATION_BLOCK) || same(PARK_BLOCK) || same(FIRE_BLOCK)) continue;
        const dist = Math.hypot(cx, cz) / HALF;
        const coreBias = Math.max(0, 1 - dist * 1.1);
        const perBlock = 2 + Math.floor(rng() * 3);
        for (let b = 0; b < perBlock; b++) {
          const w = 7 + rng() * 11, d = 7 + rng() * 11;
          const tall = rng() < 0.25 + coreBias * 0.6;
          const h = tall ? 26 + rng() * (50 + coreBias * 80) : 9 + rng() * 14;
          const ox = (rng() - 0.5) * (BLOCK - ROAD - w);
          const oz = (rng() - 0.5) * (BLOCK - ROAD - d);
          addBuilding(cx + ox, cz + oz, w, d, h, palette[Math.floor(rng() * palette.length)], tall);
        }
      }
    }
    // a few small shops along the fire block's back, so it is not bare
    addBuilding(FIRE_BLOCK.x - 12, FIRE_BLOCK.z - 12, 9, 8, 11, '#8fd0a2', false);
    addBuilding(FIRE_BLOCK.x + 12, FIRE_BLOCK.z - 13, 8, 8, 30, '#6db6da', true);

    // ---------------------------------------------------------- park
    const lawn = mesh(new THREE.CircleGeometry(12.5, 40), std('#7cc46a', { roughness: 1 }), PARK_BLOCK.x, 0.32, PARK_BLOCK.z, false);
    lawn.rotation.x = -Math.PI / 2;
    lawn.receiveShadow = true;
    this.group.add(lawn);
    const trunkMat = std('#8a5a3c', { roughness: 0.9 });
    const leafMats = ['#5cbf5a', '#79d36a', '#4fae63'].map((c) => std(c, { roughness: 0.85, flatShading: true }));
    for (let k = 0; k < 9; k++) {
      const a = (k / 9) * Math.PI * 2 + 0.3;
      if (Math.cos(a) > 0.2) continue;
      const x = PARK_BLOCK.x + Math.cos(a) * 12.5, z = PARK_BLOCK.z + Math.sin(a) * 12.5, s = 0.9 + rng() * 0.35;
      this.group.add(mesh(new THREE.CylinderGeometry(0.45 * s, 0.6 * s, 3 * s, 8), trunkMat, x, 1.5 * s, z));
      const crown = mesh(new THREE.IcosahedronGeometry(3 * s, 0), leafMats[Math.floor(rng() * 3)], x, 5.2 * s, z);
      crown.rotation.set(rng() * 3, rng() * 3, 0);
      this.group.add(crown);
    }
    this.group.add(mesh(new THREE.CylinderGeometry(4.2, 4.6, 1.2, 28), std('#efe4cf', { roughness: 0.7 }), PARK_BLOCK.x, 0.8, PARK_BLOCK.z));
    this.group.add(mesh(new THREE.CylinderGeometry(3.7, 3.7, 0.2, 28), glow('#59c3f2', 0.55, { roughness: 0.6 }), PARK_BLOCK.x, 1.35, PARK_BLOCK.z, false));
    this.spout = mesh(new THREE.CylinderGeometry(0.25, 0.6, 3.2, 12), glow('#bfe9ff', 1.0, { transparent: true, opacity: 0.85 }), PARK_BLOCK.x, 2.8, PARK_BLOCK.z, false);
    this.group.add(this.spout);

    // ---------------------------------------------------------- fire station
    const station = new THREE.Group();
    station.position.copy(STATION);
    station.position.y = 0.3;
    this.group.add(station);
    const redMat = std('#dc3a3a', { roughness: 0.55 });
    const trimMat = std('#fdf3e3', { roughness: 0.7 });
    station.add(mesh(new RoundedBoxGeometry(26, 15, 18, 4, 0.9), redMat, 0, 7.5, 0));
    station.add(mesh(new RoundedBoxGeometry(26.5, 1.9, 18.5, 3, 0.5), trimMat, 0, 12.6, 0));
    const openingMat = new THREE.MeshStandardMaterial({ color: '#2a1d1f', emissive: '#ff8a3a', emissiveIntensity: 0.25, roughness: 1 });
    const doorMat = std('#ffc24d', { roughness: 0.5, emissive: '#ff9f1a', emissiveIntensity: 0.3 });
    const ribMat = std('#e0a23a', { roughness: 0.6 });
    for (const dx of [-6.4, 6.4]) {
      station.add(mesh(new THREE.PlaneGeometry(9.2, 9.4), openingMat, dx, 4.9, 9.02, false));
      const doorGeo = new RoundedBoxGeometry(9.4, 9.4, 0.8, 3, 0.3);
      doorGeo.translate(0, -4.7, 0);
      const door = mesh(doorGeo, doorMat, dx, 9.6, 9.3);
      for (let r = 0; r < 4; r++) door.add(mesh(new THREE.BoxGeometry(9.0, 0.22, 0.2), ribMat, 0, -1.6 - r * 2.1, 0.45, false));
      station.add(door);
      this.doors.push(door);
      // a white arch over each door
      const arch = mesh(new THREE.TorusGeometry(4.9, 0.45, 8, 24, Math.PI), trimMat, dx, 9.6, 9.15, false);
      arch.scale.y = 0.35;
      station.add(arch);
    }
    station.add(mesh(new RoundedBoxGeometry(7.5, 20, 7.5, 4, 0.6), redMat, -9, 10, -5));
    for (const [px, pz] of [[-3, -3], [3, -3], [-3, 3], [3, 3]]) station.add(mesh(new THREE.CylinderGeometry(0.42, 0.42, 5.6, 10), trimMat, -9 + px, 22.8, -5 + pz));
    const belfry = mesh(new THREE.ConeGeometry(6.4, 5.4, 4), std('#8c2f2f', { roughness: 0.8 }), -9, 28.3, -5);
    belfry.rotation.y = Math.PI / 4;
    station.add(belfry);
    this.bellPivot.position.set(-9, 25.0, -5);
    station.add(this.bellPivot);
    this.bellPivot.add(mesh(new THREE.CylinderGeometry(0.9, 2.1, 2.8, 22, 1, true), std('#ffcf52', { metalness: 0.7, roughness: 0.3, emissive: '#ffae2b', emissiveIntensity: 0.9, side: THREE.DoubleSide }), 0, -1.6, 0, false));
    const signTex = canvasTexture(1024, 256, (g) => {
      g.fillStyle = '#fff4d8';
      g.fillRect(0, 0, 1024, 256);
      g.strokeStyle = '#d23a32';
      g.lineWidth = 18;
      g.strokeRect(14, 14, 996, 228);
      g.fillStyle = '#c8282a';
      g.font = 'bold 132px "DejaVu Sans", Arial, sans-serif';
      g.textAlign = 'center';
      g.textBaseline = 'middle';
      g.fillText('FIRE STATION', 512, 134);
    });
    station.add(mesh(new THREE.BoxGeometry(18, 4.5, 0.5), new THREE.MeshStandardMaterial({ map: signTex, emissive: '#ffffff', emissiveMap: signTex, emissiveIntensity: 0.75, roughness: 0.5 }), 3.2, 17.6, 8.4, false));
    for (const sx of [-5, 11]) station.add(mesh(new THREE.BoxGeometry(0.5, 2.4, 0.5), trimMat, sx + 0.2, 15.6, 8.2, false));
    station.add(mesh(new THREE.CircleGeometry(1.5, 28), glow('#ffd27a', 1.4), -9, 17.6, -1.2, false));
    // driveway from the doors to the road
    const drive = mesh(new THREE.PlaneGeometry(22, 12), std('#c9c1b4', { roughness: 0.95 }), STATION.x, 0.33, STATION.z + 14.5, false);
    drive.rotation.x = -Math.PI / 2;
    drive.receiveShadow = true;
    this.group.add(drive);

    // ---------------------------------------------------------- the toy shop (it catches fire)
    const shop = new THREE.Group();
    shop.position.copy(FIRE_POS);
    shop.position.y = 0.3;
    this.group.add(shop);
    const { w, h, d } = FIRE_SIZE;
    const shopTex = canvasTexture(256, 256, (g) => {
      g.fillStyle = '#000';
      g.fillRect(0, 0, 256, 256);
      g.fillStyle = '#fff0b8';
      for (const x of [30, 106, 182]) g.fillRect(x, 40, 44, 54);
    });
    this.shopWindowMat = new THREE.MeshStandardMaterial({ color: '#ff9ec4', roughness: 0.6, emissive: '#ffffff', emissiveMap: shopTex, emissiveIntensity: 0.6 });
    shop.add(mesh(new RoundedBoxGeometry(w, h, d, 4, 0.8), this.shopWindowMat, 0, h / 2, 0));
    // a scalloped striped awning and a big glowing sign
    const awnCols = ['#ffffff', '#4fb6ff'];
    for (let i = 0; i < 9; i++) {
      const a = mesh(new THREE.BoxGeometry(w / 9, 0.3, 3.2), std(awnCols[i % 2], { roughness: 0.7 }), -w / 2 + w / 18 + (i * w) / 9, 4.6, d / 2 + 1.4);
      a.rotation.x = 0.35;
      shop.add(a);
      shop.add(mesh(new THREE.SphereGeometry(w / 18, 12, 8, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2), std(awnCols[i % 2]), -w / 2 + w / 18 + (i * w) / 9, 4.05, d / 2 + 2.95, false));
    }
    const toyTex = canvasTexture(1024, 256, (g) => {
      g.fillStyle = '#ffe14d';
      g.fillRect(0, 0, 1024, 256);
      g.font = 'bold 150px "DejaVu Sans", Arial, sans-serif';
      g.textAlign = 'center';
      g.textBaseline = 'middle';
      const word = 'TOY SHOP';
      const cols = ['#ff4d6d', '#ff8a3d', '#3db7ff', '#5fd17a', '#ff4d6d', '#b07dff', '#3db7ff', '#ff8a3d'];
      let x = 140;
      for (let i = 0; i < word.length; i++) {
        g.fillStyle = cols[i];
        g.fillText(word[i], x, 134);
        x += word[i] === ' ' ? 60 : 108;
      }
    });
    shop.add(mesh(new RoundedBoxGeometry(14, 3.4, 0.6, 3, 0.25), new THREE.MeshStandardMaterial({ map: toyTex, emissive: '#ffffff', emissiveMap: toyTex, emissiveIntensity: 0.7, roughness: 0.5 }), 0, 8.2, d / 2 + 0.4, false));
    // display window with toy blocks and a ball
    shop.add(mesh(new THREE.PlaneGeometry(12, 3.2), glow('#fff3c4', 0.9), 0, 2.2, d / 2 + 0.05, false));
    const blockCols = ['#ff4d6d', '#3db7ff', '#5fd17a', '#ffe14d'];
    blockCols.forEach((c, i) => shop.add(mesh(new RoundedBoxGeometry(1.1, 1.1, 1.1, 2, 0.15), std(c), -4.5 + i * 1.4, 1.2, d / 2 + 0.7)));
    shop.add(mesh(new THREE.SphereGeometry(0.9, 20, 14), std('#ff8a3d'), 3.5, 1.5, d / 2 + 0.9));
    // roof parapet, and a warm glow on it from the fire
    this.fireGlowMat = glow('#ff7a2a', 0.0);
    this.shopSoot = mesh(new RoundedBoxGeometry(w - 1, 0.4, d - 1, 2, 0.15), this.fireGlowMat, 0, h + 0.05, 0, false);
    shop.add(this.shopSoot);
    shop.add(mesh(new THREE.BoxGeometry(w + 0.4, 1.0, 0.6), std('#ffffff'), 0, h + 0.3, d / 2 - 0.2, false));

    // ---------------------------------------------------------- traffic
    const carCols = ['#ffd166', '#6ec6ff', '#ff8fa3', '#9ae6b4', '#f6f6f6', '#c39bff'];
    const carGeo = new RoundedBoxGeometry(5.2, 2.2, 2.6, 3, 0.35);
    const cabinGeo = new RoundedBoxGeometry(2.8, 1.4, 2.3, 3, 0.3);
    const cabinMat = std('#cfeaff', { roughness: 0.5, metalness: 0.1 });
    const wheelGeo = new THREE.CylinderGeometry(0.6, 0.6, 2.7, 12).rotateX(Math.PI / 2);
    const wheelMat = std('#2a2a30', { roughness: 0.9 });
    const addCar = (horizontal: boolean, line: number, dir: number, offset: number, speed: number) => {
      const g = new THREE.Group();
      const shell = mesh(carGeo, std(carCols[Math.floor(rng() * carCols.length)], { roughness: 0.35, metalness: 0.1 }), 0, 1.6, 0);
      g.add(shell);
      g.add(mesh(cabinGeo, cabinMat, -0.3, 3.0, 0, false));
      for (const wx of [-1.6, 1.6]) g.add(mesh(wheelGeo, wheelMat, wx, 0.6, 0, false));
      this.cars.push({ g, horizontal, line, dir, offset, speed });
      this.group.add(g);
    };
    for (const [horizontal, line] of [[true, 23], [false, 23], [false, 69], [true, 115], [false, -23]] as [boolean, number][]) {
      for (let i = 0; i < 7; i++) addCar(horizontal, line, i % 2 === 0 ? 1 : -1, (i / 7) * CITY_SPAN + rng() * 12, 15 + rng() * 9);
    }
    for (let i = 0; i < 44; i++) {
      const horizontal = rng() < 0.5;
      let line = ROAD_LINES[Math.floor(rng() * ROAD_LINES.length)];
      if (horizontal && line === RESCUE_ROAD_Z) line = 115;
      addCar(horizontal, line, rng() < 0.5 ? 1 : -1, rng() * CITY_SPAN, 15 + rng() * 12);
    }

    // ---------------------------------------------------------- birds
    const birdMat = std('#36364a', { roughness: 0.9, side: THREE.DoubleSide });
    const makeBird = (scale: number): Bird => {
      const g = new THREE.Group();
      const body = mesh(new THREE.SphereGeometry(0.55, 10, 8), birdMat, 0, 0, 0, false);
      body.scale.set(1, 0.7, 2.1);
      g.add(body);
      const wings: Bird['wings'] = [];
      for (const s of [-1, 1]) {
        const pivot = new THREE.Group();
        pivot.add(mesh(new THREE.BoxGeometry(3.0, 0.14, 1.1), birdMat, s * 1.5, 0, 0, false));
        g.add(pivot);
        wings.push({ pivot, s });
      }
      g.scale.setScalar(scale);
      this.group.add(g);
      return { g, wings };
    };
    const offsets = [[0, 0], [-1, -1], [1, -1], [-2, -2], [2, -2], [-3, -3], [3, -3]];
    for (const [ox, oz] of offsets) this.flock.push({ b: makeBird(0.75), ox: ox * 4, oz: oz * 3.5, oy: Math.abs(ox) * 0.5, ph: rng() * 6 });
    for (let i = 0; i < 14; i++) {
      this.circlers.push({ b: makeBird(1.3), radius: 100 + rng() * 140, y: 95 + rng() * 70, ph: rng() * Math.PI * 2, speed: 0.22 + rng() * 0.22, flap: 6 + rng() * 4 });
    }
  }

  setPreset(name: Preset) {
    const p = PRESETS[name];
    const u = this.skyMat.uniforms;
    u.horizon.value.set(p.horizon);
    u.low.value.set(p.low);
    u.high.value.set(p.high);
    u.zenith.value.set(p.zenith);
    const fog = this.scene.fog as THREE.Fog;
    fog.color.set(p.horizon);
    fog.near = p.fogNear;
    fog.far = p.fogFar;
    this.sunCore.visible = this.sunHalo.visible = p.sunVisible;
    this.sunCore.position.set(...p.sun);
    this.sunHalo.position.set(...p.sun);
    this.sunLight.color.set(p.sunColor);
    this.sunLight.intensity = p.sunI;
    this.hemi.color.set(p.hemiSky);
    this.hemi.groundColor.set(p.hemiGround);
    this.hemi.intensity = p.hemiI;
    this.fill.color.set(p.fillColor);
    this.fill.intensity = p.fillI;
    for (const m of this.windowMats) m.emissiveIntensity = p.windows;
    for (const m of this.neonMats) m.emissiveIntensity = p.neon;
    this.sunDir.set(...p.sun).normalize();
  }
  private sunDir = new THREE.Vector3(-0.47, 0.09, -0.88);

  // aim the sun's shadow at what the camera sees: tight for close-ups
  focusShadow(center: THREE.Vector3, size: number) {
    const sc = this.sunLight.shadow.camera;
    this.sunLight.position.copy(center).addScaledVector(this.sunDir.clone().setY(Math.max(0.35, this.sunDir.y)).normalize(), 400);
    this.sunLight.target.position.copy(center);
    sc.left = sc.bottom = -size;
    sc.right = sc.top = size;
    sc.near = 50;
    sc.far = 900;
    sc.updateProjectionMatrix();
  }

  setDoors(open: number) {
    for (const d of this.doors) d.scale.y = Math.max(0.04, 1 - open);
  }

  update(time: number, shot: number, cam: THREE.Camera, flockT: number) {
    this.sky.position.copy(cam.position);
    // the station bell swings while the alarm sounds
    this.bellPivot.rotation.z = shot >= 2 && shot <= 4 ? Math.sin(time * 14) * 0.45 : Math.sin(time * 1.3) * 0.04;
    this.spout.scale.y = 1 + Math.sin(time * 6) * 0.08;

    for (const c of this.cars) {
      const s = ((c.offset + c.speed * time * c.dir) % CITY_SPAN + CITY_SPAN) % CITY_SPAN - HALF;
      const side = c.dir * 3.4;
      if (c.horizontal) c.g.position.set(s, 0, c.line + side);
      else c.g.position.set(c.line - side, 0, s);
      c.g.rotation.y = c.horizontal ? (c.dir > 0 ? 0 : Math.PI) : (c.dir > 0 ? -Math.PI / 2 : Math.PI / 2);
      // keep the rescue route clear while the truck is out
      const nearRoute = !c.horizontal && Math.abs(s - RESCUE_ROAD_Z) < 16 && c.line > 0 && c.line < 170;
      const nearStation = Math.hypot(c.g.position.x - STATION.x, c.g.position.z - STATION.z) < 30;
      c.g.visible = !(shot >= 4 && (nearRoute || nearStation));
    }

    for (const c of this.circlers) {
      const a = c.ph + time * c.speed;
      c.b.g.position.set(Math.cos(a) * c.radius, c.y + Math.sin(time * 0.7 + c.ph) * 4, Math.sin(a) * c.radius);
      c.b.g.rotation.y = -a;
      this.flap(c.b, time, c.flap, c.ph);
    }

    // the V formation crosses the frame in the opening aerial
    const showFlock = shot === 1;
    if (showFlock) {
      const fwd = new THREE.Vector3();
      cam.getWorldDirection(fwd);
      const right = new THREE.Vector3().crossVectors(fwd, v3(0, 1, 0)).normalize();
      const up = new THREE.Vector3().crossVectors(right, fwd).normalize();
      const lateral = -40 + 85 * clamp01((flockT - 0.05) / 0.8);
      const centre = cam.position.clone().addScaledVector(fwd, 95).addScaledVector(right, lateral).addScaledVector(up, 14);
      const heading = Math.atan2(right.x, right.z);
      for (const f of this.flock) {
        f.b.g.position.copy(centre).addScaledVector(right, f.oz).addScaledVector(fwd, f.ox).addScaledVector(up, f.oy + Math.sin(time * 2 + f.ph));
        f.b.g.rotation.set(0, heading, 0);
        this.flap(f.b, time, 9, f.ph);
      }
    }
    for (const f of this.flock) f.b.g.visible = showFlock;
  }

  private flap(b: Bird, time: number, rate: number, ph: number) {
    const a = 0.32 + Math.sin(time * rate + ph) * 0.58;
    for (const { pivot, s } of b.wings) pivot.rotation.z = s * a;
  }
}
