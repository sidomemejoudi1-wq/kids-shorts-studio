// Inside the fire station: a cosy, toy-like room at sunrise, with beds, a
// fire pole, bunting, and the big alarm bell.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import { std, mesh, glow, canvasTexture, makeRng } from './kit';
import { INT } from './layout';

export interface BedSlot { pillow: THREE.Vector3; z: number; mattressTop: number }

export class Interior {
  group = new THREE.Group();
  lights = new THREE.Group();
  alarmLight: THREE.PointLight;
  private bell = new THREE.Group();
  private beacon = new THREE.Group();
  private beaconMat: THREE.MeshStandardMaterial;
  private dust: THREE.Sprite[] = [];
  beds: BedSlot[] = [];
  bellPos: THREE.Vector3;

  constructor() {
    const rng = makeRng(99);
    this.group.position.copy(INT);
    const W = 24, D = 18, H = 20;

    // floor: warm planks, and a round rug under the beds
    const planks = canvasTexture(512, 512, (g) => {
      g.fillStyle = '#efc993';
      g.fillRect(0, 0, 512, 512);
      for (let y = 0; y < 512; y += 64) {
        g.fillStyle = y % 128 === 0 ? '#e9bf86' : '#f3d29f';
        g.fillRect(0, y, 512, 60);
        g.fillStyle = '#d9a86c';
        g.fillRect(0, y + 60, 512, 4);
        const off = (y / 64) % 2 === 0 ? 120 : 330;
        g.fillRect(off, y, 4, 60);
      }
    });
    planks.wrapS = planks.wrapT = THREE.RepeatWrapping;
    planks.repeat.set(3, 3);
    const floor = mesh(new THREE.PlaneGeometry(W * 2, D * 2), std('#ffffff', { map: planks, roughness: 0.7 }), 0, 0, 0);
    floor.rotation.x = -Math.PI / 2;
    floor.castShadow = false;
    this.group.add(floor);
    const rug = mesh(new THREE.CircleGeometry(9.5, 48), std('#7fd0aa', { roughness: 1 }), 14, 0.03, 0);
    rug.rotation.x = -Math.PI / 2;
    rug.castShadow = false;
    this.group.add(rug);
    const rugRing = mesh(new THREE.RingGeometry(8.2, 8.9, 48), std('#fff3c9', { roughness: 1 }), 14, 0.04, 0);
    rugRing.rotation.x = -Math.PI / 2;
    rugRing.castShadow = false;
    this.group.add(rugRing);

    // walls: red wainscot, white rail, cream above. Walls never cast shadows,
    // so the morning sun reaches into the room.
    const lower = std('#e2554a', { roughness: 0.8 });
    const upper = std('#fff0d6', { roughness: 0.9 });
    const trim = std('#ffffff', { roughness: 0.6 });
    const wall = (w: number, x: number, z: number, ry: number) => {
      const a = mesh(new THREE.PlaneGeometry(w, 6.5), lower, x, 3.25, z);
      const b = mesh(new THREE.PlaneGeometry(w, H - 6.5), upper, x, 6.5 + (H - 6.5) / 2, z);
      const r = mesh(new THREE.BoxGeometry(w, 0.5, 0.3), trim, x, 6.5, z);
      for (const m of [a, b, r]) { m.rotation.y = ry; m.castShadow = false; this.group.add(m); }
    };
    wall(W * 2, 0, -D, 0);
    wall(W * 2, 0, D, Math.PI);
    wall(D * 2, -W, 0, Math.PI / 2);
    wall(D * 2, W, 0, -Math.PI / 2);
    const ceiling = mesh(new THREE.PlaneGeometry(W * 2, D * 2), std('#fff6e6', { roughness: 1 }), 0, H, 0);
    ceiling.rotation.x = Math.PI / 2;
    ceiling.castShadow = false;
    this.group.add(ceiling);

    // two big arched windows full of sunrise, with soft beams of light
    const sunrise = canvasTexture(256, 512, (g) => {
      const grd = g.createLinearGradient(0, 0, 0, 512);
      grd.addColorStop(0, '#9ec9ff');
      grd.addColorStop(0.45, '#ffd7b0');
      grd.addColorStop(0.8, '#ffb070');
      grd.addColorStop(1, '#ff9a5c');
      g.fillStyle = grd;
      g.fillRect(0, 0, 256, 512);
      g.fillStyle = 'rgba(255,250,225,0.95)';
      g.beginPath();
      g.arc(150, 360, 60, 0, Math.PI * 2);
      g.fill();
      g.fillStyle = 'rgba(120,150,200,0.55)';         // little toy skyline
      for (let i = 0; i < 9; i++) g.fillRect(i * 30, 390 - ((i * 53) % 90), 24, 140);
    });
    const winShape = new THREE.Shape();
    winShape.moveTo(-3.4, 0); winShape.lineTo(3.4, 0); winShape.lineTo(3.4, 6.5);
    winShape.absarc(0, 6.5, 3.4, 0, Math.PI, false); winShape.lineTo(-3.4, 0);
    const winGeo = new THREE.ShapeGeometry(winShape, 24);
    winGeo.computeBoundingBox();
    const bb = winGeo.boundingBox!;
    const uv = winGeo.attributes.uv as THREE.BufferAttribute;
    const pos = winGeo.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < uv.count; i++) {
      uv.setXY(i, (pos.getX(i) - bb.min.x) / (bb.max.x - bb.min.x), (pos.getY(i) - bb.min.y) / (bb.max.y - bb.min.y));
    }
    const winMat = new THREE.MeshStandardMaterial({ color: '#000000', emissive: '#ffffff', emissiveMap: sunrise, emissiveIntensity: 1.6 });
    const beamTex = canvasTexture(64, 256, (g) => {
      const grd = g.createLinearGradient(0, 0, 0, 256);
      grd.addColorStop(0, 'rgba(255,230,170,0.9)');
      grd.addColorStop(1, 'rgba(255,200,140,0)');
      g.fillStyle = grd;
      g.fillRect(0, 0, 64, 256);
    });
    for (const wx of [-1.5, 10.5]) {
      const w = mesh(winGeo, winMat, wx, 7, -D + 0.05, false);
      this.group.add(w);
      const frame = std('#ffffff', { roughness: 0.5 });
      this.group.add(mesh(new THREE.BoxGeometry(0.35, 10, 0.3), frame, wx, 11.2, -D + 0.2, false));
      this.group.add(mesh(new THREE.BoxGeometry(6.8, 0.35, 0.3), frame, wx, 10.5, -D + 0.2, false));
      this.group.add(mesh(new THREE.BoxGeometry(7.6, 0.6, 1.0), frame, wx, 6.8, -D + 0.4, false));
      for (let k = 0; k < 2; k++) {
        const beam = new THREE.Mesh(
          new THREE.PlaneGeometry(5.5 - k * 1.5, 34),
          new THREE.MeshBasicMaterial({ map: beamTex, transparent: true, opacity: 0.16 - k * 0.04, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, fog: false })
        );
        beam.position.set(wx + 3.5 + k * 1.2, 7.4, -D + 13);
        beam.rotation.set(-1.0, 0.1 + k * 0.25, 0.15);
        this.group.add(beam);
      }
    }
    // dust motes floating in the light
    const moteTex = canvasTexture(32, 32, (g) => {
      const grd = g.createRadialGradient(16, 16, 0, 16, 16, 16);
      grd.addColorStop(0, 'rgba(255,245,210,1)');
      grd.addColorStop(1, 'rgba(255,245,210,0)');
      g.fillStyle = grd;
      g.fillRect(0, 0, 32, 32);
    });
    for (let i = 0; i < 40; i++) {
      const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: moteTex, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, opacity: 0.7 }));
      s.position.set(-4 + rng() * 22, 2 + rng() * 12, -14 + rng() * 22);
      s.scale.setScalar(0.12 + rng() * 0.18);
      s.userData.ph = rng() * 10;
      this.dust.push(s);
      this.group.add(s);
    }

    // bunting across the ceiling
    const flagCols = ['#ff5a5a', '#ffb13b', '#ffe14d', '#5fd17a', '#4fb6ff', '#a77bff'];
    const flagGeo = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(-0.7, 0, 0), new THREE.Vector3(0.7, 0, 0), new THREE.Vector3(0, -1.3, 0)]);
    flagGeo.computeVertexNormals();
    for (const [z0, z1, x0, x1] of [[-14, 12, -20, 20], [-8, 14, 20, -18]]) {
      for (let i = 0; i <= 22; i++) {
        const u = i / 22;
        const f = new THREE.Mesh(flagGeo, std(flagCols[i % flagCols.length], { side: THREE.DoubleSide, roughness: 0.8 }));
        f.position.set(x0 + (x1 - x0) * u, 18.2 - Math.sin(u * Math.PI) * 2.2, z0 + (z1 - z0) * u);
        f.rotation.y = Math.atan2(x1 - x0, z1 - z0) + Math.PI / 2;
        this.group.add(f);
      }
    }

    // fire pole through a hole in the ceiling, with a soft landing mat
    const brass = std('#ffcd5a', { metalness: 0.85, roughness: 0.22, emissive: '#7a4a00', emissiveIntensity: 0.15 });
    this.group.add(mesh(new THREE.CylinderGeometry(0.38, 0.38, H, 20), brass, 4, H / 2, -9));
    const hole = mesh(new THREE.TorusGeometry(1.6, 0.35, 10, 32), std('#d84a3f'), 4, H - 0.1, -9, false);
    hole.rotation.x = Math.PI / 2;
    this.group.add(hole);
    this.group.add(mesh(new THREE.CylinderGeometry(2.6, 2.8, 0.6, 32), std('#ff6b5b', { roughness: 0.9 }), 4, 0.3, -9));

    // spare helmets and coats on pegs along the left wall
    const coat = std('#ff7d1f', { roughness: 0.7 });
    const helmet = std('#ffd21a', { roughness: 0.3 });
    for (let i = 0; i < 4; i++) {
      const z = -10 + i * 4.2;
      this.group.add(mesh(new THREE.CylinderGeometry(0.15, 0.15, 0.8, 8).rotateZ(Math.PI / 2), trim, -W + 0.4, 9, z, false));
      const c = mesh(new RoundedBoxGeometry(0.8, 3.4, 2.4, 3, 0.4), coat, -W + 0.6, 7.3, z);
      this.group.add(c);
      this.group.add(mesh(new THREE.SphereGeometry(0.9, 20, 12, 0, Math.PI * 2, 0, Math.PI / 2), helmet, -W + 1.0, 9.3, z));
    }

    // a friendly wall clock
    const clock = new THREE.Group();
    clock.position.set(4.5, 15.6, -D + 0.2);
    clock.add(mesh(new THREE.CylinderGeometry(1.7, 1.7, 0.3, 32).rotateX(Math.PI / 2), std('#e2554a'), 0, 0, 0, false));
    clock.add(mesh(new THREE.CylinderGeometry(1.45, 1.45, 0.35, 32).rotateX(Math.PI / 2), std('#fffaf0'), 0, 0, 0.02, false));
    clock.add(mesh(new THREE.BoxGeometry(0.14, 1.0, 0.1), std('#333'), 0, 0.45, 0.25, false));
    const hand2 = mesh(new THREE.BoxGeometry(0.12, 0.8, 0.1), std('#333'), 0.32, -0.1, 0.25, false);
    hand2.rotation.z = 1.9;
    clock.add(hand2);
    this.group.add(clock);

    // the alarm bell and a rotating beacon, high on the back wall
    this.bellPos = new THREE.Vector3(-13, 13.2, -D + 0.9);
    this.bell.position.copy(this.bellPos);
    this.group.add(this.bell);
    const bellRed = std('#e3242b', { roughness: 0.22, metalness: 0.35 });
    const chromeM = std('#e6e9ef', { roughness: 0.25, metalness: 0.85 });
    this.group.add(mesh(new THREE.CylinderGeometry(1.0, 1.0, 0.3, 24).rotateX(Math.PI / 2), chromeM, this.bellPos.x, this.bellPos.y, -D + 0.2, false));
    const dome = mesh(new THREE.SphereGeometry(2.1, 36, 20, 0, Math.PI * 2, 0, Math.PI / 2), bellRed, 0, 0, 0);
    dome.rotation.x = Math.PI / 2;
    this.bell.add(dome);
    this.bell.add(mesh(new THREE.TorusGeometry(2.1, 0.16, 10, 36), chromeM, 0, 0, 0.02, false));
    this.bell.add(mesh(new THREE.SphereGeometry(0.42, 16, 12), chromeM, 0, 0, 1.35, false));
    this.bell.add(mesh(new THREE.SphereGeometry(0.3, 12, 10), chromeM, 1.6, -1.5, 0.5, false));   // striker

    this.beacon.position.set(-8.6, 14.6, -D + 0.9);
    this.group.add(this.beacon);
    this.beaconMat = glow('#ff2a2a', 1.0, { transparent: true, opacity: 0.9 });
    this.beacon.add(mesh(new THREE.CylinderGeometry(0.9, 1.0, 0.5, 20), chromeM, 0, -0.9, 0, false));
    this.beacon.add(mesh(new THREE.SphereGeometry(0.95, 20, 14, 0, Math.PI * 2, 0, Math.PI / 2), this.beaconMat, 0, -0.65, 0, false));
    this.alarmLight = new THREE.PointLight('#ff3030', 0, 70, 1.4);
    this.alarmLight.position.set(-4, 10, -D + 9);
    this.lights.add(this.alarmLight);

    // garage door on the inside of the front wall
    const door = std('#ffc24d', { roughness: 0.55 });
    this.group.add(mesh(new RoundedBoxGeometry(11, 11, 0.6, 3, 0.3), door, -9, 5.6, D - 0.35, false));
    for (let r = 0; r < 5; r++) this.group.add(mesh(new THREE.BoxGeometry(10.6, 0.22, 0.2), std('#e0a23a'), -9, 1.6 + r * 2.1, D - 0.75, false));

    // three little beds with tall bright headboards
    const headCols = ['#4fb6ff', '#ffb13b', '#ff6b8b'];
    const blanketCols = ['#9fd8ff', '#ffe08a', '#ffb3c8'];
    for (let i = 0; i < 3; i++) {
      const z = -8 + i * 8;
      const bx = 17.6;
      this.group.add(mesh(new RoundedBoxGeometry(6.4, 1.1, 4.4, 3, 0.35), std('#f2f2f7', { roughness: 0.6 }), bx, 0.95, z));
      this.group.add(mesh(new RoundedBoxGeometry(6.0, 0.6, 4.0, 3, 0.25), std('#ffffff', { roughness: 0.9 }), bx, 1.75, z));
      this.group.add(mesh(new RoundedBoxGeometry(0.6, 4.2, 4.6, 3, 0.28), std(headCols[i], { roughness: 0.45 }), bx + 3.3, 2.4, z));
      this.group.add(mesh(new RoundedBoxGeometry(1.5, 0.7, 2.8, 3, 0.32), std('#ffffff', { roughness: 0.9 }), bx + 2.15, 2.35, z));
      this.group.add(mesh(new RoundedBoxGeometry(3.7, 1.25, 4.3, 3, 0.45), std(blanketCols[i], { roughness: 0.9 }), bx - 0.55, 2.45, z));
      this.beds.push({ pillow: new THREE.Vector3(bx + 2.15, 2.7, z).add(INT), z: z + INT.z, mattressTop: 2.05 });
    }

    // warm ceiling lamps
    for (const [x, z] of [[-8, -4], [12, 4]]) {
      this.group.add(mesh(new THREE.CylinderGeometry(1.4, 1.6, 0.4, 24), glow('#fff1cf', 1.2), x, H - 0.3, z, false));
      const pl = new THREE.PointLight('#ffd9a8', 70, 70, 1.6);
      pl.position.set(x, H - 3, z);
      this.lights.add(pl);
    }
    this.lights.position.copy(INT);
  }

  update(time: number, alarm: number) {
    // bell judders and the beacon spins while the alarm is on
    const j = alarm > 0 ? 1 : 0;
    this.bell.rotation.z = Math.sin(time * 70) * 0.06 * j;
    this.bell.position.x = this.bellPos.x + Math.sin(time * 90) * 0.08 * j;
    this.beacon.rotation.y = time * 9 * j;
    const flash = alarm > 0 ? 0.5 + 0.5 * Math.sin(time * 18) : 0;
    this.beaconMat.emissiveIntensity = 0.6 + 4 * flash * alarm;
    this.alarmLight.intensity = 70 * flash * alarm;
    for (const s of this.dust) {
      const ph = s.userData.ph as number;
      s.position.y += Math.sin(time * 0.6 + ph) * 0.002;
      s.position.x += Math.cos(time * 0.4 + ph) * 0.002;
    }
  }
}
