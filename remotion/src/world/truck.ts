// The fire truck. Its long axis is local +x, the cab at the front.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import { std, mesh, glow, canvasTexture } from './kit';

export class FireTruck {
  root = new THREE.Group();
  private wheels: THREE.Mesh[] = [];
  private lamps: THREE.Mesh[] = [];
  private beams: THREE.PointLight[] = [];
  turntable = new THREE.Group();
  ladderPivot = new THREE.Group();
  private fly = new THREE.Group();          // the telescoping upper section
  // where riders stand, in truck space: side boards, left (-z) and right (+z)
  slots = {
    leftRear: new THREE.Vector3(-3.9, 1.42, -3.3),
    leftFront: new THREE.Vector3(-0.8, 1.42, -3.3),
    rightRear: new THREE.Vector3(-3.9, 1.42, 3.3),
    rightFront: new THREE.Vector3(-0.8, 1.42, 3.3),
  };

  constructor() {
    const red = std('#e2262b', { roughness: 0.38, metalness: 0.12 });
    const chrome = std('#dfe3ea', { roughness: 0.25, metalness: 0.8 });
    const dark = std('#2a2a30', { roughness: 0.85 });

    const body = mesh(new RoundedBoxGeometry(12, 4.4, 5.2, 4, 0.55), red, 0, 3.0, 0);
    this.root.add(body);
    const cab = mesh(new RoundedBoxGeometry(4.3, 3.3, 5.0, 4, 0.55), red, 4.55, 5.45, 0);
    this.root.add(cab);
    const glass = new THREE.MeshStandardMaterial({ color: '#bfe6ff', roughness: 0.25, metalness: 0.3, emissive: '#7fc4ff', emissiveIntensity: 0.25 });
    this.root.add(mesh(new RoundedBoxGeometry(0.5, 2.0, 4.2, 3, 0.2), glass, 6.62, 5.55, 0, false));
    for (const s of [-1, 1]) this.root.add(mesh(new RoundedBoxGeometry(2.2, 1.6, 0.2, 2, 0.08), glass, 4.9, 5.8, s * 2.48, false));

    // cream stripe and the TINY HEROES decal on both flanks
    this.root.add(mesh(new THREE.BoxGeometry(12.1, 0.55, 5.32), std('#fff1c9', { emissive: '#ffe8a0', emissiveIntensity: 0.15 }), 0, 2.35, 0, false));
    const decal = canvasTexture(1024, 256, (g) => {
      g.clearRect(0, 0, 1024, 256);
      g.font = 'bold 150px "DejaVu Sans", Arial, sans-serif';
      g.textAlign = 'center';
      g.textBaseline = 'middle';
      g.lineWidth = 22;
      g.strokeStyle = '#8a1414';
      g.strokeText('TINY HEROES', 512, 136);
      g.fillStyle = '#ffd24a';
      g.fillText('TINY HEROES', 512, 136);
    });
    const decalMat = new THREE.MeshStandardMaterial({ map: decal, transparent: true, roughness: 0.4, emissive: '#ffcf4a', emissiveMap: decal, emissiveIntensity: 0.25 });
    for (const s of [-1, 1]) {
      const d = mesh(new THREE.PlaneGeometry(7.6, 1.9), decalMat, -1.6, 4.3, s * 2.62, false);
      if (s < 0) d.rotation.y = Math.PI;
      this.root.add(d);
    }

    // bumper, grille, lights
    this.root.add(mesh(new RoundedBoxGeometry(0.7, 0.8, 5.4, 2, 0.25), chrome, 6.6, 1.5, 0));
    this.root.add(mesh(new RoundedBoxGeometry(0.2, 1.4, 2.6, 2, 0.1), chrome, 6.05, 3.2, 0, false));
    for (const z of [-1.8, 1.8]) {
      this.root.add(mesh(new THREE.SphereGeometry(0.45, 14, 10), glow('#fff4cf', 3.2), 6.1, 3.55, z, false));
      this.root.add(mesh(new THREE.SphereGeometry(0.36, 12, 10), glow('#ff3020', 1.8), -6.0, 2.7, z, false));
    }

    // side running boards and grab rails, for the little riders
    for (const s of [-1, 1]) {
      this.root.add(mesh(new RoundedBoxGeometry(8.6, 0.3, 1.2, 2, 0.12), chrome, -2.1, 1.25, s * 3.05));
      const rail = mesh(new THREE.CylinderGeometry(0.11, 0.11, 8.2, 10), chrome, -2.2, 3.25, s * 2.74);
      rail.rotation.z = Math.PI / 2;
      this.root.add(rail);
    }

    // wheels with hubs
    const tyre = new THREE.CylinderGeometry(1.5, 1.5, 1.1, 24);
    const hubGeo = new THREE.CylinderGeometry(0.65, 0.65, 1.16, 8);
    for (const [x, z] of [[-3.7, 2.55], [-3.7, -2.55], [4.1, 2.55], [4.1, -2.55]]) {
      const w = mesh(tyre, dark, x, 1.5, z);
      w.rotation.x = Math.PI / 2;
      w.add(mesh(hubGeo, chrome, 0, 0, 0, false));
      this.root.add(w);
      this.wheels.push(w);
    }

    // light bar on the cab, red and blue, each with a real light
    for (const [z, c] of [[-1.05, '#ff2b2b'], [1.05, '#3d9bff']] as [number, string][]) {
      const lamp = mesh(new THREE.SphereGeometry(0.72, 16, 12), glow(c, 3), 4.6, 7.45, z, false);
      this.lamps.push(lamp);
      this.root.add(lamp);
      const pl = new THREE.PointLight(c, 0, 26, 1.8);
      pl.position.set(4.6, 8.2, z * 1.4);
      this.beams.push(pl);
      this.root.add(pl);
    }
    this.root.add(mesh(new RoundedBoxGeometry(1.2, 0.5, 3.6, 2, 0.2), chrome, 4.6, 7.05, 0, false));

    // hose reel on the rear deck
    const reel = mesh(new THREE.CylinderGeometry(0.9, 0.9, 1.6, 20), std('#ffcf2e', { roughness: 0.5 }), -5.0, 5.9, 1.5);
    reel.rotation.x = Math.PI / 2;
    this.root.add(reel);

    // turntable and a telescoping ladder that can swing and rise
    this.turntable.position.set(-4.6, 5.25, -0.4);
    this.root.add(this.turntable);
    this.turntable.add(mesh(new THREE.CylinderGeometry(1.2, 1.3, 0.5, 20), chrome, 0, 0.25, 0));
    this.ladderPivot.position.set(0, 0.8, 0);
    this.turntable.add(this.ladderPivot);
    const ladderMat = std('#f4f4f6', { roughness: 0.45, metalness: 0.35 });
    const buildSection = (len: number, w: number) => {
      const g = new THREE.Group();
      for (const z of [-w, w]) g.add(mesh(new THREE.BoxGeometry(len, 0.26, 0.26), ladderMat, len / 2, 0, z));
      for (let x = 0.6; x < len; x += 1.1) {
        const rung = mesh(new THREE.CylinderGeometry(0.08, 0.08, w * 2, 6), ladderMat, x, 0, 0, false);
        rung.rotation.x = Math.PI / 2;
        g.add(rung);
      }
      return g;
    };
    this.ladderPivot.add(buildSection(10, 0.72));
    this.fly.add(buildSection(9.5, 0.58));
    this.fly.position.set(0.4, 0.22, 0);
    this.ladderPivot.add(this.fly);
  }

  // yaw: swing of the turntable; pitch: rise; extend: 0 stowed .. 1 out
  setLadder(yaw: number, pitch: number, extend: number) {
    this.turntable.rotation.y = yaw;
    this.ladderPivot.rotation.z = pitch;
    this.fly.position.x = 0.4 + extend * 8.6;
  }

  ladderTip(out: THREE.Vector3) {
    return this.fly.localToWorld(out.set(9.3, 0.4, 0));
  }

  setLights(time: number, on: boolean) {
    const blink = Math.sin(time * 16) > 0;
    const a = on ? (blink ? 1 : 0.08) : 0.05;
    const b = on ? (blink ? 0.08 : 1) : 0.05;
    (this.lamps[0].material as THREE.MeshStandardMaterial).emissiveIntensity = 5 * a;
    (this.lamps[1].material as THREE.MeshStandardMaterial).emissiveIntensity = 5 * b;
    this.beams[0].intensity = 260 * a;
    this.beams[1].intensity = 260 * b;
  }

  roll(distance: number) {
    for (const w of this.wheels) w.rotation.y = -distance / 1.5;
  }
}
