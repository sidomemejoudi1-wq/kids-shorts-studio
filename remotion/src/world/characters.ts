// Toy-figure toddler firefighters and a kitten, built from primitives.
import * as THREE from 'three';
import { std, mesh } from './kit';

export type Brows = 'neutral' | 'determined' | 'surprised' | 'happy' | 'worried';
export type Mouth = 'smile' | 'grin' | 'o' | 'sleep' | 'cheer';

export interface Pose {
  eyeOpen: number;              // 0 closed (sleep arcs) .. 1 open, >1 pops wide
  brows: Brows;
  mouth: Mouth;
  armL: [number, number];       // [forward raise (x), side raise (z)]
  armR: [number, number];
  helmet: number;               // 0 off (hidden) .. 1 on; values between fall from above
  hop: number;                  // body lift
  squash: number;               // 1 = normal
  headTilt: number;             // roll
  headYaw: number;
  headPitch: number;
  look: [number, number];       // pupil glint offset, -1..1
}

export const defaultPose = (): Pose => ({
  eyeOpen: 1, brows: 'neutral', mouth: 'smile', armL: [0, 0], armR: [0, 0],
  helmet: 1, hop: 0, squash: 1, headTilt: 0, headYaw: 0, headPitch: 0, look: [0, 0],
});

export interface ToddlerLook { skin: string; hair: string; curly?: boolean }

export const LOOKS: ToddlerLook[] = [
  { skin: '#ffd8b8', hair: '#6b3f22' },
  { skin: '#c98a5c', hair: '#1c1412', curly: true },
  { skin: '#f6cba4', hair: '#f0bf45' },
  { skin: '#8d5a3b', hair: '#120c0a', curly: true },
];

const COAT = '#ff7d1f';
const HELMET = '#ffd21a';

export class Toddler {
  root = new THREE.Group();
  private hips = new THREE.Group();
  private head = new THREE.Group();
  private helmet = new THREE.Group();
  private eyes: { open: THREE.Group; closed: THREE.Mesh; glints: THREE.Object3D[] }[] = [];
  private brows: THREE.Mesh[] = [];
  private mouths: Record<Mouth, THREE.Object3D>;
  private armPivots: THREE.Group[] = [];
  hands: THREE.Mesh[] = [];

  constructor(look: ToddlerLook, scale = 0.66) {
    const skin = std(look.skin, { roughness: 0.55 });
    const coat = std(COAT, { roughness: 0.65 });
    const reflect = new THREE.MeshStandardMaterial({ color: '#eef4ff', emissive: '#dfe9ff', emissiveIntensity: 0.12, roughness: 0.45 });
    const dark = std('#2a2a33', { roughness: 0.5 });
    const glove = std('#ffcf2e', { roughness: 0.6 });

    this.root.add(this.hips);
    this.root.scale.setScalar(scale);

    // legs and boots
    for (const s of [-1, 1]) {
      this.hips.add(mesh(new THREE.CapsuleGeometry(0.27, 0.3, 6, 12), coat, s * 0.38, 0.62, 0));
      const boot = mesh(new THREE.SphereGeometry(1, 20, 14), dark, s * 0.38, 0.2, 0.1);
      boot.scale.set(0.33, 0.23, 0.47);
      this.hips.add(boot);
    }

    // chubby coat body with reflective bands
    const body = mesh(new THREE.SphereGeometry(1, 36, 24), coat, 0, 1.4, 0);
    body.scale.set(0.95, 1.05, 0.84);
    this.hips.add(body);
    const ring = (y: number, rx: number, rz: number, mat: THREE.Material, th = 0.075) => {
      const g = new THREE.TorusGeometry(1, th, 8, 48);
      g.rotateX(Math.PI / 2);
      const m = mesh(g, mat, 0, y, 0, false);
      m.scale.set(rx, 1, rz);
      this.hips.add(m);
    };
    ring(1.08, 0.905, 0.80, reflect);
    ring(1.66, 0.915, 0.81, reflect);
    ring(2.33, 0.5, 0.45, std('#d8322b'), 0.12);     // collar

    // arms on shoulder pivots so they can wave and reach
    for (const s of [-1, 1]) {
      const pivot = new THREE.Group();
      pivot.position.set(s * 0.8, 2.05, 0);
      pivot.add(mesh(new THREE.CapsuleGeometry(0.23, 0.5, 6, 12), coat, 0, -0.45, 0));
      const hand = mesh(new THREE.SphereGeometry(0.26, 16, 12), glove, 0, -0.95, 0);
      pivot.add(hand);
      this.hands.push(hand);
      this.hips.add(pivot);
      this.armPivots.push(pivot);
    }

    // head
    this.head.position.set(0, 3.25, 0);
    this.hips.add(this.head);
    const skull = mesh(new THREE.SphereGeometry(1, 48, 32), skin);
    skull.scale.set(1.04, 0.98, 1);
    this.head.add(skull);
    for (const s of [-1, 1]) this.head.add(mesh(new THREE.SphereGeometry(0.2, 16, 12), skin, s * 1.02, -0.05, 0));

    // hair cap, fringe and a top curl (seen when the helmet is off)
    const hairMat = std(look.hair, { roughness: 0.75 });
    const cap = mesh(new THREE.SphereGeometry(1.045, 40, 20, 0, Math.PI * 2, 0, 1.12), hairMat);
    cap.rotation.x = -0.18;
    this.head.add(cap);
    const tufts = look.curly ? 9 : 6;
    for (let i = 0; i < tufts; i++) {
      const a = -0.75 + (1.5 * i) / (tufts - 1);
      const r = look.curly ? 0.2 : 0.17;
      const t = mesh(new THREE.SphereGeometry(r, 12, 10), hairMat, Math.sin(a) * 0.86, 0.6 - Math.abs(a) * 0.12, Math.cos(a) * 0.62);
      this.head.add(t);
    }
    const curl = mesh(new THREE.TorusGeometry(0.16, 0.06, 8, 16, Math.PI * 1.6), hairMat, 0.1, 1.08, 0.1);
    curl.rotation.set(0.2, 0.4, 0.5);
    this.head.add(curl);

    // big glossy eyes with glints; closed eyes are soft arcs
    const eyeMat = new THREE.MeshStandardMaterial({ color: '#2a1915', roughness: 0.12, metalness: 0.1 });
    const glintMat = new THREE.MeshBasicMaterial({ color: '#e4e4e4' });
    const lidMat = new THREE.MeshBasicMaterial({ color: '#3a221c' });
    for (const s of [-1, 1]) {
      const open = new THREE.Group();
      open.position.set(s * 0.37, 0.03, 0.83);
      const eye = mesh(new THREE.SphereGeometry(0.28, 24, 18), eyeMat, 0, 0, 0, false);
      eye.scale.set(0.82, 1.12, 0.52);
      open.add(eye);
      const g1 = mesh(new THREE.SphereGeometry(0.08, 10, 8), glintMat, 0.07, 0.12, 0.13, false);
      const g2 = mesh(new THREE.SphereGeometry(0.04, 8, 6), glintMat, -0.07, -0.1, 0.13, false);
      open.add(g1, g2);
      this.head.add(open);
      const arcG = new THREE.TorusGeometry(0.17, 0.035, 6, 18, Math.PI);
      const closed = mesh(arcG, lidMat, s * 0.37, 0.0, 0.92, false);
      closed.rotation.z = Math.PI;       // a U: content, sleepy
      this.head.add(closed);
      this.eyes.push({ open, closed, glints: [g1, g2] });
    }

    const browMat = std(look.hair === '#f0bf45' ? '#a87a2a' : '#3b2418');
    for (const s of [-1, 1]) {
      const b = mesh(new THREE.CapsuleGeometry(0.05, 0.22, 4, 8), browMat, s * 0.37, 0.42, 0.88, false);
      b.rotation.z = Math.PI / 2;
      this.head.add(b);
      this.brows.push(b);
    }

    // cheeks and nose
    const blush = new THREE.MeshStandardMaterial({ color: '#ff8c8c', transparent: true, opacity: 0.55, roughness: 0.8 });
    for (const s of [-1, 1]) {
      const c = mesh(new THREE.SphereGeometry(0.19, 16, 10), blush, s * 0.62, -0.25, 0.74, false);
      c.scale.set(1, 0.62, 0.25);
      c.rotation.y = s * 0.68;
      this.head.add(c);
    }
    this.head.add(mesh(new THREE.SphereGeometry(0.075, 12, 10), std(look.skin, { roughness: 0.45 }), 0, -0.1, 1.0, false));

    // mouths, one shown at a time
    const mouthGroup = new THREE.Group();
    mouthGroup.position.set(0, -0.38, 0.925);
    mouthGroup.rotation.x = 0.39;
    this.head.add(mouthGroup);
    const lip = new THREE.MeshBasicMaterial({ color: '#7a2630' });
    const inner = new THREE.MeshBasicMaterial({ color: '#6e1a26', side: THREE.DoubleSide });
    const tongue = new THREE.MeshBasicMaterial({ color: '#ff7f8f' });

    const smile = mesh(new THREE.TorusGeometry(0.16, 0.035, 6, 20, Math.PI), lip, 0, 0.06, 0, false);
    smile.rotation.z = Math.PI;

    const grin = new THREE.Group();
    grin.add(mesh(new THREE.CircleGeometry(0.24, 28, Math.PI, Math.PI), inner, 0, 0.05, 0, false));
    const tg = mesh(new THREE.CircleGeometry(0.12, 20, Math.PI, Math.PI), tongue, 0, -0.06, 0.005, false);
    grin.add(tg);
    const teeth = mesh(new THREE.PlaneGeometry(0.3, 0.05), new THREE.MeshBasicMaterial({ color: '#e6e6e6' }), 0, 0.025, 0.006, false);
    grin.add(teeth);

    const cheer = new THREE.Group();
    const c1 = mesh(new THREE.CircleGeometry(0.2, 28), inner, 0, 0, 0, false);
    c1.scale.set(1.1, 1.0, 1);
    cheer.add(c1);
    cheer.add(mesh(new THREE.CircleGeometry(0.11, 20, Math.PI, Math.PI), tongue, 0, -0.07, 0.005, false));

    const o = mesh(new THREE.CircleGeometry(0.1, 20), inner, 0, 0, 0, false);
    o.scale.set(0.85, 1.15, 1);

    const sleep = mesh(new THREE.CircleGeometry(0.06, 16), inner, 0.02, 0.02, 0, false);

    for (const m of [smile, grin, cheer, o, sleep]) mouthGroup.add(m);
    this.mouths = { smile, grin, cheer, o, sleep };

    // firefighter helmet: dome, comb, long-tailed brim, shield
    this.helmet.position.set(0, 0.62, 0);
    this.head.add(this.helmet);
    const helmetMat = std(HELMET, { roughness: 0.3, metalness: 0.05 });
    this.helmet.add(mesh(new THREE.SphereGeometry(1.1, 40, 20, 0, Math.PI * 2, 0, Math.PI / 2), helmetMat));
    const comb = mesh(new THREE.TorusGeometry(1.1, 0.07, 8, 40, Math.PI), helmetMat);
    comb.rotation.y = Math.PI / 2;
    this.helmet.add(comb);
    const brim = mesh(new THREE.CylinderGeometry(1.4, 1.46, 0.1, 48), std('#f2be12', { roughness: 0.35 }), 0, 0.03, -0.18);
    brim.scale.set(1, 1, 1.22);
    this.helmet.add(brim);
    const shield = new THREE.Group();
    shield.position.set(0, 0.55, 0.98);
    shield.rotation.x = -0.52;
    shield.scale.setScalar(0.62);
    const hexR = mesh(new THREE.CylinderGeometry(0.42, 0.42, 0.08, 6), std('#d8262f', { roughness: 0.35 }), 0, 0, 0, false);
    hexR.rotation.x = Math.PI / 2;
    const hexG = mesh(new THREE.CylinderGeometry(0.25, 0.25, 0.1, 6),
      new THREE.MeshStandardMaterial({ color: '#ffd86b', emissive: '#ffb627', emissiveIntensity: 0.6, metalness: 0.6, roughness: 0.3 }), 0, 0, 0.02, false);
    hexG.rotation.x = Math.PI / 2;
    shield.add(hexR, hexG);
    this.helmet.add(shield);

    this.setPose(defaultPose());
  }

  setPose(p: Pose) {
    // eyes: >1 pops them wider for a beat
    const open = Math.max(0, p.eyeOpen);
    for (const e of this.eyes) {
      const shown = open > 0.14;
      e.open.visible = shown;
      e.closed.visible = !shown;
      const sy = Math.max(0.08, Math.min(1.35, open));
      e.open.scale.set(open > 1 ? 1 + (open - 1) * 0.6 : 1, sy, 1);
      for (const g of e.glints) g.visible = open > 0.4;
      e.glints[0].position.set(0.07 + p.look[0] * 0.05, 0.12 + p.look[1] * 0.04, 0.13);
    }

    // brows: [height, inner-end angle]
    const b: Record<Brows, [number, number]> = {
      neutral: [0.42, 0], determined: [0.38, 0.38], surprised: [0.55, -0.12],
      happy: [0.47, -0.22], worried: [0.46, -0.36],
    };
    const [by, ang] = b[p.brows];
    this.brows.forEach((m, i) => {
      const s = i === 0 ? -1 : 1;
      m.position.y = by;
      m.rotation.z = Math.PI / 2 + s * ang;
    });

    for (const k of Object.keys(this.mouths) as Mouth[]) this.mouths[k].visible = k === p.mouth;

    // arms: x raises forward, z raises out to the side
    const arms = [p.armL, p.armR];
    this.armPivots.forEach((pv, i) => {
      const s = i === 0 ? -1 : 1;
      pv.rotation.set(-arms[i][0], 0, s * (0.22 + arms[i][1]));
    });

    // helmet falls in from above as it goes from 0 to 1
    this.helmet.visible = p.helmet > 0.001;
    this.helmet.position.y = 0.62 + (1 - Math.min(1, p.helmet)) * 4.5;

    this.hips.position.y = p.hop;
    this.hips.scale.set(1 + (1 - p.squash) * 0.5, p.squash, 1 + (1 - p.squash) * 0.5);
    this.head.rotation.set(p.headPitch, p.headYaw, p.headTilt);
  }

  headWorld(out: THREE.Vector3) {
    return this.head.getWorldPosition(out);
  }
}

export class Kitten {
  root = new THREE.Group();
  private tail: THREE.Group;
  private head: THREE.Group;

  constructor(scale = 1) {
    const fur = std('#ffa24a', { roughness: 0.85 });
    const white = std('#fff6ea', { roughness: 0.85 });
    const pink = std('#ff9db0', { roughness: 0.6 });
    const stripe = std('#e9781f', { roughness: 0.85 });

    const body = mesh(new THREE.SphereGeometry(0.5, 24, 18), fur, 0, 0.45, 0);
    body.scale.set(0.85, 0.78, 1.2);
    this.root.add(body);
    for (const z of [-0.15, 0.1]) {
      const st = mesh(new THREE.TorusGeometry(0.4, 0.05, 6, 20, Math.PI), stripe, 0, 0.5, z, false);
      st.rotation.y = Math.PI / 2;
      this.root.add(st);
    }
    for (const [x, z] of [[-0.22, 0.32], [0.22, 0.32], [-0.22, -0.3], [0.22, -0.3]]) {
      this.root.add(mesh(new THREE.SphereGeometry(0.13, 12, 10), white, x, 0.12, z));
    }

    this.head = new THREE.Group();
    this.head.position.set(0, 0.9, 0.42);
    this.root.add(this.head);
    this.head.add(mesh(new THREE.SphereGeometry(0.42, 28, 20), fur));
    for (const s of [-1, 1]) {
      const ear = mesh(new THREE.ConeGeometry(0.15, 0.32, 4), fur, s * 0.24, 0.36, -0.02);
      ear.rotation.z = -s * 0.3;
      this.head.add(ear);
      const inner = mesh(new THREE.ConeGeometry(0.08, 0.2, 4), pink, s * 0.235, 0.35, 0.04, false);
      inner.rotation.z = -s * 0.3;
      this.head.add(inner);
      const eye = mesh(new THREE.SphereGeometry(0.105, 16, 12),
        new THREE.MeshStandardMaterial({ color: '#1d2a18', roughness: 0.1 }), s * 0.16, 0.06, 0.34, false);
      eye.scale.set(0.9, 1.15, 0.6);
      this.head.add(eye);
      this.head.add(mesh(new THREE.SphereGeometry(0.035, 8, 6), new THREE.MeshBasicMaterial({ color: '#fff' }), s * 0.16 + 0.03, 0.11, 0.4, false));
    }
    const muzzle = mesh(new THREE.SphereGeometry(0.15, 16, 12), white, 0, -0.1, 0.33, false);
    muzzle.scale.set(1.35, 0.8, 0.8);
    this.head.add(muzzle);
    this.head.add(mesh(new THREE.SphereGeometry(0.045, 10, 8), pink, 0, -0.03, 0.43, false));

    this.tail = new THREE.Group();
    this.tail.position.set(0, 0.55, -0.55);
    this.root.add(this.tail);
    const curve = new THREE.CatmullRomCurve3([
      new THREE.Vector3(0, 0, 0), new THREE.Vector3(0, 0.25, -0.25),
      new THREE.Vector3(0.05, 0.6, -0.3), new THREE.Vector3(0.18, 0.8, -0.15),
    ]);
    this.tail.add(mesh(new THREE.TubeGeometry(curve, 20, 0.07, 8), fur));

    this.root.scale.setScalar(scale);
  }

  animate(time: number, happy: number) {
    this.tail.rotation.z = Math.sin(time * (3 + happy * 4)) * (0.25 + happy * 0.3);
    this.head.rotation.z = Math.sin(time * 2.2) * 0.12;
    this.head.rotation.x = -0.1 * happy;
  }
}
