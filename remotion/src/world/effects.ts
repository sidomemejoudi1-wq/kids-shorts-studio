// Friendly cartoon effects: bright flames, puffy light smoke, a sparkling
// water stream with bubbles, a rainbow, twinkles and sleepy Zs.
import * as THREE from 'three';
import { makeRng, canvasTexture, radialTexture } from './kit';

const fract = (x: number) => x - Math.floor(x);

// ---------------------------------------------------------------- fire
export class CartoonFire {
  group = new THREE.Group();
  private tongues: { m: THREE.Group; base: number; ph: number }[] = [];
  private puffs: { m: THREE.Mesh; ph: number; dx: number; dz: number; mat: THREE.MeshStandardMaterial }[] = [];
  light: THREE.PointLight;

  constructor(width: number, depth: number, seed = 7) {
    const rng = makeRng(seed);
    const profile = [
      [0, 0], [0.55, 0.12], [0.86, 0.5], [0.82, 0.95], [0.58, 1.45], [0.3, 1.95], [0.1, 2.4], [0, 2.6],
    ].map(([x, y]) => new THREE.Vector2(x, y));
    const geo = new THREE.LatheGeometry(profile, 22);
    const layers: [string, number, number][] = [['#ff5a12', 1.25, 1], ['#ffa21f', 1.35, 0.66], ['#fff19a', 1.3, 0.36]];
    const mats = layers.map(([c, i]) => new THREE.MeshStandardMaterial({ color: '#000000', emissive: c, emissiveIntensity: i }));

    for (let i = 0; i < 11; i++) {
      const t = new THREE.Group();
      layers.forEach(([, , s], k) => {
        const m = new THREE.Mesh(geo, mats[k]);
        m.scale.setScalar(s);
        m.position.set(0, 0.02 * k, 0.12 * k);
        t.add(m);
      });
      const edge = Math.abs(rng() - 0.5) * 2;
      t.position.set((rng() - 0.5) * width, 0, (rng() - 0.5) * depth);
      this.tongues.push({ m: t, base: 1.3 + (1 - edge) * 1.6 + rng() * 0.5, ph: rng() * 10 });
      this.group.add(t);
    }

    this.light = new THREE.PointLight('#ff8a3a', 0, 70, 1.6);
    this.light.position.set(0, 4, 3);
    this.group.add(this.light);

    // light, puffy, cartoon smoke: never dark
    const puffGeo = new THREE.IcosahedronGeometry(1, 1);
    for (let i = 0; i < 16; i++) {
      const mat = new THREE.MeshStandardMaterial({ color: '#efe9e4', roughness: 1, transparent: true, opacity: 0.85, flatShading: true });
      const m = new THREE.Mesh(puffGeo, mat);
      this.puffs.push({ m, ph: i / 16 + rng() * 0.05, dx: (rng() - 0.5) * width * 0.6, dz: (rng() - 0.5) * depth * 0.6, mat });
      this.group.add(m);
    }
  }

  // level 0..1 shrinks the flames; smoke 0..1 thins the smoke
  update(time: number, level: number, smoke: number) {
    for (const { m, base, ph } of this.tongues) {
      const flick = 0.82 + 0.18 * Math.sin(time * 9 + ph) + 0.08 * Math.sin(time * 23 + ph * 2.3);
      const s = base * level;
      m.visible = s > 0.02;
      m.scale.set(s * (0.95 + 0.08 * Math.sin(time * 7 + ph)), s * flick, s);
      m.rotation.z = 0.13 * Math.sin(time * 5 + ph);
      m.rotation.x = 0.08 * Math.sin(time * 4.3 + ph * 1.7);
    }
    this.light.intensity = 320 * level * (0.85 + 0.15 * Math.sin(time * 17));
    for (const p of this.puffs) {
      const u = fract(p.ph + time * 0.3);
      p.m.visible = smoke > 0.01;
      p.m.position.set(p.dx + u * 9 + Math.sin(u * 6 + p.ph * 9) * 1.5, 3 + u * 30, p.dz - u * 4);
      p.m.scale.setScalar((1.4 + u * 4.2) * (0.6 + 0.4 * smoke));
      p.m.rotation.set(u * 2 + p.ph, u * 3, 0);
      p.mat.opacity = 0.6 * Math.pow(1 - u, 0.8) * smoke;
    }
  }
}

// ---------------------------------------------------------------- water
export class WaterStream {
  group = new THREE.Group();
  private drops: THREE.InstancedMesh;
  private splash: THREE.InstancedMesh;
  private steam: { m: THREE.Mesh; mat: THREE.MeshStandardMaterial; ph: number; dir: THREE.Vector3 }[] = [];
  private bubbles: { m: THREE.Mesh; ph: number; off: THREE.Vector3; r: number }[] = [];
  private N = 120;
  private jitter: THREE.Vector3[] = [];
  private splashDirs: THREE.Vector3[] = [];

  constructor(seed = 11) {
    const rng = makeRng(seed);
    const dropMat = new THREE.MeshStandardMaterial({ color: '#ffffff', emissive: '#a9dcff', emissiveIntensity: 0.55, roughness: 0.15, transparent: true, opacity: 0.92 });
    this.drops = new THREE.InstancedMesh(new THREE.SphereGeometry(0.24, 10, 8), dropMat, this.N);
    const pastel = ['#9fdcff', '#ffffff', '#b8f0ff', '#cfe9ff', '#ffd6f2', '#d6ffe4', '#fff3c2'];
    const col = new THREE.Color();
    for (let i = 0; i < this.N; i++) {
      this.drops.setColorAt(i, col.set(pastel[i % pastel.length]));
      this.jitter.push(new THREE.Vector3(rng() - 0.5, rng() - 0.5, rng() - 0.5));
    }
    this.drops.frustumCulled = false;
    this.group.add(this.drops);

    this.splash = new THREE.InstancedMesh(new THREE.SphereGeometry(0.18, 8, 6), dropMat, 50);
    for (let i = 0; i < 50; i++) {
      this.splash.setColorAt(i, col.set(pastel[(i * 3) % pastel.length]));
      this.splashDirs.push(new THREE.Vector3(rng() - 0.5, rng() * 0.9 + 0.3, rng() - 0.5).normalize().multiplyScalar(4 + rng() * 5));
    }
    this.splash.frustumCulled = false;
    this.group.add(this.splash);

    const puffGeo = new THREE.IcosahedronGeometry(1, 1);
    for (let i = 0; i < 12; i++) {
      const mat = new THREE.MeshStandardMaterial({ color: '#ffffff', emissive: '#ffffff', emissiveIntensity: 0.2, roughness: 1, transparent: true, opacity: 0.8, flatShading: true });
      const m = new THREE.Mesh(puffGeo, mat);
      this.steam.push({ m, mat, ph: i / 12, dir: new THREE.Vector3(rng() - 0.5, 0.6 + rng() * 0.6, rng() - 0.5).normalize() });
      this.group.add(m);
    }

    const bubbleMat = new THREE.MeshStandardMaterial({ color: '#e9f8ff', emissive: '#d9b8ff', emissiveIntensity: 0.25, roughness: 0.05, metalness: 0.3, transparent: true, opacity: 0.38 });
    for (let i = 0; i < 26; i++) {
      const r = 0.25 + rng() * 0.55;
      const m = new THREE.Mesh(new THREE.SphereGeometry(1, 16, 12), bubbleMat);
      this.bubbles.push({ m, ph: rng(), off: new THREE.Vector3(rng() - 0.5, rng() - 0.5, rng() - 0.5), r });
      this.group.add(m);
    }
  }

  private _m = new THREE.Matrix4();
  private _p = new THREE.Vector3();
  private _q = new THREE.Quaternion();
  private _s = new THREE.Vector3();

  private arc(a: THREE.Vector3, b: THREE.Vector3, h: number, s: number, out: THREE.Vector3) {
    return out.lerpVectors(a, b, s).setY(a.y + (b.y - a.y) * s + 4 * h * s * (1 - s));
  }

  // on: 0..1 how far the stream has reached; time drives everything else
  update(time: number, from: THREE.Vector3, to: THREE.Vector3, arcHeight: number, on: number, bubbles: number) {
    let n = 0;
    for (let i = 0; i < this.N; i++) {
      const s = fract(i / this.N + time * 1.7);
      if (s > on) continue;
      this.arc(from, to, arcHeight, s, this._p).addScaledVector(this.jitter[i], 0.35 + s * 1.1);
      const sc = 0.55 + s * 1.05;
      this._m.compose(this._p, this._q, this._s.set(sc, sc, sc));
      this.drops.setMatrixAt(n, this._m);
      this.drops.setColorAt(n, this.colorOf(i));
      n++;
    }
    this.drops.count = n;
    this.drops.instanceMatrix.needsUpdate = true;
    if (this.drops.instanceColor) this.drops.instanceColor.needsUpdate = true;

    // splash at the end of the stream, only once it lands
    const landed = on >= 0.999;
    let k = 0;
    if (landed) {
      for (let i = 0; i < 50; i++) {
        const u = fract(i / 50 + time * 2.2);
        this._p.copy(to).addScaledVector(this.splashDirs[i], u).setY(to.y + this.splashDirs[i].y * u - 9 * u * u);
        const sc = (1 - u) * 1.2;
        this._m.compose(this._p, this._q, this._s.set(sc, sc, sc));
        this.splash.setMatrixAt(k++, this._m);
      }
    }
    this.splash.count = k;
    this.splash.instanceMatrix.needsUpdate = true;

    for (const st of this.steam) {
      const u = fract(st.ph + time * 0.9);
      st.m.visible = landed;
      st.m.position.copy(to).addScaledVector(st.dir, 1 + u * 7);
      st.m.scale.setScalar(0.8 + u * 2.6);
      st.mat.opacity = 0.75 * (1 - u);
    }

    for (const b of this.bubbles) {
      const u = fract(b.ph + time * 0.35);
      const s = 0.15 + b.ph * 0.7;
      this.arc(from, to, arcHeight, s, this._p);
      b.m.visible = bubbles > 0.01;
      b.m.position.set(this._p.x + b.off.x * 6, this._p.y + b.off.y * 3 + u * 5 - 1, this._p.z + b.off.z * 6);
      b.m.scale.setScalar(b.r * bubbles * (0.7 + 0.3 * Math.sin(time * 3 + b.ph * 9)));
    }
  }

  private palette = ['#9fdcff', '#ffffff', '#b8f0ff', '#cfe9ff', '#ffd6f2', '#d6ffe4', '#fff3c2'].map((c) => new THREE.Color(c));
  private colorOf(i: number) { return this.palette[i % this.palette.length]; }
}

// ---------------------------------------------------------------- rainbow
export class Rainbow {
  group = new THREE.Group();
  private mats: THREE.MeshBasicMaterial[] = [];
  constructor(radius = 10) {
    const cols = ['#ff4d4d', '#ff9a3c', '#ffe14d', '#6bdc5a', '#4db8ff', '#6f6bff', '#c36bff'];
    cols.forEach((c, i) => {
      const mat = new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: 0.4, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, side: THREE.DoubleSide });
      this.mats.push(mat);
      this.group.add(new THREE.Mesh(new THREE.TorusGeometry(radius - i * 0.42, 0.22, 6, 90, Math.PI), mat));
    });
  }
  set(opacity: number) {
    this.group.visible = opacity > 0.01;
    for (const m of this.mats) m.opacity = 0.42 * opacity;
  }
}

// ---------------------------------------------------------------- twinkles
const starTex = () => canvasTexture(128, 128, (g) => {
  const grd = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  grd.addColorStop(0, 'rgba(255,255,255,1)');
  grd.addColorStop(0.18, 'rgba(255,246,200,0.9)');
  grd.addColorStop(1, 'rgba(255,220,120,0)');
  g.fillStyle = grd;
  g.beginPath();
  for (let i = 0; i < 8; i++) {
    const a = (i * Math.PI) / 4;
    const r = i % 2 === 0 ? 62 : 12;
    g.lineTo(64 + Math.cos(a) * r, 64 + Math.sin(a) * r);
  }
  g.closePath();
  g.fill();
});

export class Sparkles {
  group = new THREE.Group();
  private items: { s: THREE.Sprite; ph: number; off: THREE.Vector3 }[] = [];
  constructor(count = 26, spread = 5, seed = 3) {
    const rng = makeRng(seed);
    const tex = starTex();
    for (let i = 0; i < count; i++) {
      const mat = new THREE.SpriteMaterial({ map: tex, color: i % 3 === 0 ? '#ffd86b' : '#ffffff', transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false });
      const s = new THREE.Sprite(mat);
      this.items.push({ s, ph: rng() * 10, off: new THREE.Vector3((rng() - 0.5) * spread, (rng() - 0.3) * spread * 0.8, (rng() - 0.5) * spread * 0.6) });
      this.group.add(s);
    }
  }
  update(time: number, amount: number) {
    this.group.visible = amount > 0.01;
    for (const it of this.items) {
      const tw = Math.max(0, Math.sin(time * 6 + it.ph));
      it.s.position.copy(it.off).setY(it.off.y + Math.sin(time * 1.5 + it.ph) * 0.3);
      it.s.scale.setScalar((0.25 + tw * 0.55) * amount);
      (it.s.material as THREE.SpriteMaterial).opacity = tw * amount;
    }
  }
}

// ---------------------------------------------------------------- sleepy Zs
export class SleepyZs {
  group = new THREE.Group();
  private zs: THREE.Sprite[] = [];
  constructor() {
    const tex = canvasTexture(128, 128, (g) => {
      g.font = 'bold 104px "DejaVu Sans", sans-serif';
      g.textAlign = 'center';
      g.textBaseline = 'middle';
      g.lineWidth = 12;
      g.strokeStyle = '#4b6fd6';
      g.strokeText('Z', 64, 66);
      g.fillStyle = '#ffffff';
      g.fillText('Z', 64, 66);
    });
    for (let i = 0; i < 3; i++) {
      const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthWrite: false, fog: false }));
      this.zs.push(s);
      this.group.add(s);
    }
  }
  update(time: number) {
    this.zs.forEach((s, i) => {
      const u = fract(time * 0.45 + i / 3);
      s.position.set(Math.sin(u * 5 + i) * 0.5 + u * 1.2, u * 3.2, 0);
      s.scale.setScalar(0.5 + u * 0.9);
      (s.material as THREE.SpriteMaterial).opacity = Math.sin(u * Math.PI);
    });
  }
}

export const sunTextures = () => ({
  core: radialTexture([[0, 'rgba(255,252,236,1)'], [0.42, 'rgba(255,240,200,1)'], [0.55, 'rgba(255,214,150,0.55)'], [1, 'rgba(255,190,120,0)']]),
  halo: radialTexture([[0, 'rgba(255,214,150,0.55)'], [0.35, 'rgba(255,170,110,0.22)'], [1, 'rgba(255,140,100,0)']]),
});
