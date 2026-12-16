// The shot plan: ten 2-second shots, each setting the world, the actors and
// the camera for a global frame.
import * as THREE from 'three';
import { Stage, Director } from './stage';
import { City, Preset } from './city';
import { Interior } from './interior';
import { FireTruck } from './truck';
import { Toddler, Kitten, LOOKS, defaultPose, Pose } from './characters';
import { CartoonFire, WaterStream, Rainbow, Sparkles, SleepyZs } from './effects';
import { clamp01, lerp, easeInOut, easeOut, easeIn, easeOutBack, span, shake, std, mesh } from './kit';
import {
  FPS, SHOT_FRAMES, INT, STATION, FIRE_POS, FIRE_SIZE, TRUCK_LANE_Z, TRUCK_PARK_X,
  KITTEN_SPOT, HOSE_TEAM, EXTERIOR_CAMS, trackX, aerialTruckX, CamKey,
} from './layout';

const v3 = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const HEAD_Z = -Math.PI / 2;            // truck heading +z
const P = (o: Partial<Pose>): Pose => ({ ...defaultPose(), ...o });

// lying on the back, head toward +x, face up
const LYING = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(v3(0, 0, 1), v3(1, 0, 0), v3(0, 1, 0)));

export function makeTinyHeroes(stage: Stage): Director {
  const { scene, camera } = stage;
  const city = new City(scene);
  const interior = new Interior();
  scene.add(interior.group, interior.lights);

  // warm morning light pouring in through the back windows
  const intSun = new THREE.DirectionalLight('#ffcf9a', 1.7);
  intSun.position.copy(INT).add(v3(-6, 42, -48));
  intSun.target.position.copy(INT).add(v3(8, 0, 4));
  intSun.castShadow = true;
  intSun.shadow.mapSize.set(2048, 2048);
  Object.assign(intSun.shadow.camera, { left: -34, right: 34, top: 34, bottom: -34, near: 10, far: 140 });
  intSun.shadow.bias = -0.0006;
  intSun.shadow.normalBias = 0.03;
  const intHemi = new THREE.HemisphereLight('#fff1dc', '#c98f5a', 0.75);
  const intLights = new THREE.Group();
  intLights.add(intSun, intSun.target, intHemi);
  scene.add(intLights);

  const truck = new FireTruck();
  scene.add(truck.root);
  const crew = LOOKS.map((l) => new Toddler(l));
  const kitten = new Kitten(0.85);
  scene.add(kitten.root);

  const fire = new CartoonFire(FIRE_SIZE.w - 4, FIRE_SIZE.d - 5, 7);
  fire.group.position.copy(FIRE_POS).add(v3(0, FIRE_SIZE.h + 0.3, 0));
  scene.add(fire.group);
  fire.light.position.y += 0;
  const water = new WaterStream(11);
  scene.add(water.group);
  const rainbow = new Rainbow(15);
  scene.add(rainbow.group);
  const sparkles = new Sparkles(30, 4.2, 5);
  scene.add(sparkles.group);
  const zs = [new SleepyZs(), new SleepyZs(), new SleepyZs()];
  zs.forEach((z) => scene.add(z.group));

  // a brass nozzle and a hose for the hose team
  const nozzle = new THREE.Group();
  nozzle.add(mesh(new THREE.CylinderGeometry(0.16, 0.28, 1.5, 14).rotateX(Math.PI / 2), std('#ffcd5a', { metalness: 0.8, roughness: 0.25 })));
  scene.add(nozzle);
  let hose: THREE.Mesh | null = null;

  const _a = new THREE.Vector3(), _b = new THREE.Vector3(), _s = new THREE.Vector3(), _tip = new THREE.Vector3();

  // point the truck's ladder so its tip lands on a world target
  const aimLadder = (target: THREE.Vector3) => {
    truck.root.updateMatrixWorld(true);
    const local = truck.root.worldToLocal(target.clone());
    const base = truck.turntable.position.clone().add(truck.ladderPivot.position);
    const d = local.sub(base);
    const yaw = Math.atan2(-d.z, d.x);
    let pitch = Math.atan2(d.y, Math.hypot(d.x, d.z));
    let best = 0;
    for (let it = 0; it < 3; it++) {
      let bestD = Infinity;
      for (let e = 0; e <= 1.0001; e += 0.01) {
        truck.setLadder(yaw, pitch, e);
        truck.root.updateMatrixWorld(true);
        const dist = truck.ladderTip(_tip).distanceTo(target);
        if (dist < bestD) { bestD = dist; best = e; }
      }
      truck.setLadder(yaw, pitch, best);
      truck.root.updateMatrixWorld(true);
      truck.ladderTip(_tip);
      pitch += (target.y - _tip.y) / 18;
    }
    return { yaw, pitch, extend: best };
  };
  truck.root.position.set(TRUCK_PARK_X, 0, TRUCK_LANE_Z);
  truck.root.rotation.set(0, 0, 0);
  const LADDER_TIP_AT = KITTEN_SPOT.clone().add(v3(0.2, -1.25, 0.6));
  const ladderAim = aimLadder(LADDER_TIP_AT);

  const placeCam = (k: CamKey, shakeAmt: number, time: number) => {
    camera.position.copy(k.pos);
    if (shakeAmt > 0) camera.position.add(shake(time, shakeAmt, _s));
    camera.fov = k.fov;
    camera.up.set(0, 1, 0);
    camera.lookAt(k.look);
    if (k.roll) camera.rotateZ(k.roll);
  };

  const rider = (k: Toddler, slot: THREE.Vector3, outward: number, time: number, ph: number, brows: Pose['brows'] = 'determined') => {
    truck.root.add(k.root);
    k.root.position.copy(slot);
    k.root.rotation.set(0, outward, 0);
    const bob = Math.abs(Math.sin(time * 9 + ph)) * 0.08;
    k.setPose(P({
      brows, mouth: ph > 1 ? 'grin' : 'cheer', armR: [2.4, 0.15], armL: [0.2, 1.3 + Math.sin(time * 7 + ph) * 0.15],
      hop: bob, headTilt: Math.sin(time * 5 + ph) * 0.06, headYaw: outward > 0 ? -0.35 : 0.35,
    }));
  };

  let preset: Preset | null = null;
  const usePreset = (p: Preset) => { if (p !== preset) { city.setPreset(p); preset = p; } };

  // a toddler at ground level, facing a point
  const standAt = (k: Toddler, pos: THREE.Vector3, face: THREE.Vector3) => {
    scene.add(k.root);
    k.root.position.copy(pos);
    k.root.quaternion.identity();
    k.root.rotation.set(0, Math.atan2(face.x - pos.x, face.z - pos.z), 0);
  };

  return {
    apply(frame: number) {
      const shot = Math.min(9, Math.floor(frame / SHOT_FRAMES));
      const f = frame - shot * SHOT_FRAMES;
      const t = f / (SHOT_FRAMES - 1);
      const time = frame / FPS;
      const inside = shot === 0 || shot === 2 || shot === 3;

      // ------------------------------------------------ defaults
      city.group.visible = !inside;
      city.sky.visible = !inside;
      interior.group.visible = interior.lights.visible = inside;
      intLights.visible = inside;
      crew.forEach((k) => { k.root.visible = true; k.root.quaternion.identity(); k.root.scale.setScalar(0.66); });
      kitten.root.visible = false;
      fire.group.visible = false;
      water.group.visible = false;
      rainbow.set(0);
      sparkles.update(time, 0);
      zs.forEach((z) => (z.group.visible = false));
      nozzle.visible = false;
      if (hose) hose.visible = false;
      truck.setLights(time, false);
      truck.setLadder(0, 0, 0);
      stage.renderer.toneMappingExposure = 1.0;
      stage.bloom.strength = 0.55;
      interior.update(time, 0);
      truck.root.rotation.set(0, 0, 0);
      truck.root.visible = true;

      // ------------------------------------------------ inside the station
      if (inside) {
        truck.root.position.copy(INT).add(v3(-9, 0, 1.5));
        truck.root.rotation.y = HEAD_Z;
        truck.roll(0);
        crew[3].root.visible = false;
        const alarm = shot === 0 ? 0 : 1;
        interior.update(time, alarm);
        // three toddlers asleep in their beds
        crew.slice(0, 3).forEach((k, i) => {
          const bed = interior.beds[i];
          scene.add(k.root);
          k.root.quaternion.copy(LYING);
          k.root.position.set(bed.pillow.x - 2.3, 2.95, bed.z);
          const breathe = Math.sin(time * 2.4 + i * 1.7);
          k.setPose(P({ eyeOpen: 0, mouth: 'sleep', helmet: 0, headTilt: 0.18 * (i - 1), squash: 1 + breathe * 0.02 }));
          const z = zs[i];
          z.group.visible = shot === 0;
          z.group.position.set(bed.pillow.x - 0.4, 3.9, bed.z - 0.6);
          z.update(time + i * 0.7);
        });
        // a sleepy kitten curled at the foot of a bed

        if (shot === 0) {
          // sunrise inside: warm, slow push along the row of beds
          const e = easeInOut(t);
          placeCam({ pos: INT.clone().add(v3(lerp(13.2, 13.9, e), lerp(6.6, 5.9, e), lerp(17, 14.2, e))), look: INT.clone().add(v3(17.4, 2.6, lerp(-5, -4, e))), fov: 56 }, 0, time);
        } else if (shot === 2) {
          // the alarm bell, rattling and flashing
          const e = easeOut(t);
          stage.bloom.strength = 0.8;
          placeCam({ pos: INT.clone().add(v3(lerp(-7.6, -9.4, e), lerp(11.2, 12.2, e), lerp(-4.2, -7.8, e))), look: INT.clone().add(v3(-11.2, 13.6, -17.4)), fov: 50, roll: 0.08 * Math.sin(time * 3) }, 0.1 + 0.08 * (1 - t), time);
        } else {
          // the wake-up: eyes pop, determination, helmet drops on
          const k = crew[1];
          const bed = interior.beds[1];
          k.root.quaternion.identity();
          k.root.rotation.set(0, -Math.PI / 2, 0);
          const hop = f >= 8 && f < 18 ? Math.sin(span(f, 8, 18) * Math.PI) * 0.35 : 0;
          k.root.position.set(bed.pillow.x - 1.5, 2.4 + hop, bed.z);
          const helmet = f < 26 ? 0 : easeOutBack(span(f, 26, 34));
          const squash = f >= 33 && f < 41 ? 1 - Math.sin(span(f, 33, 41) * Math.PI) * 0.14 : 1;
          let pose: Pose;
          if (f < 8) pose = P({ eyeOpen: 0.05, mouth: 'sleep', helmet: 0, headTilt: 0.22, headPitch: 0.1 });
          else if (f < 20) pose = P({ eyeOpen: 1.38, brows: 'surprised', mouth: 'o', helmet: 0, armL: [0.3, 0.9], armR: [0.3, 0.9], look: [-0.3, 0.2] });
          else if (f < 40) pose = P({ eyeOpen: 1.05, brows: 'determined', mouth: 'smile', helmet, squash, headPitch: -0.05 });
          else pose = P({ eyeOpen: 1.05, brows: 'determined', mouth: 'cheer', helmet: 1, armR: [0.4, 2.7 + Math.sin(f * 0.7) * 0.15], headTilt: -0.08 });
          k.setPose(pose);
          // the neighbours wake up too
          crew.forEach((c, i) => {
            if (i === 1 || i > 2) return;
            if (f >= 12) c.setPose(P({ eyeOpen: 1.2, brows: 'surprised', mouth: 'o', helmet: 0 }));
          });
          const head = v3(bed.pillow.x - 1.5, 4.55 + hop * 0.6, bed.z);
          const push = easeInOut(t);
          placeCam({ pos: head.clone().add(v3(lerp(-7.6, -6.2, push), lerp(0.2, 0.05, push), lerp(1.6, 1.0, push))), look: head.clone().add(v3(0, lerp(-0.05, 0.25, span(f, 24, 40)), 0)), fov: 38 }, f >= 8 && f < 14 ? 0.06 : 0.012, time);
        }
        return;
      }

      // ------------------------------------------------ outside
      city.setDoors(shot >= 4 ? 1 : 0);
      if (shot === 1) usePreset('sunrise');
      else if (shot === 9) usePreset('sunset');
      else usePreset('day');
      const camKey = EXTERIOR_CAMS[shot].cam(t);

      if (shot === 1) {
        // the city waking up; the truck still asleep inside
        truck.root.visible = false;
        crew.forEach((k) => (k.root.visible = false));
        city.focusShadow(v3(40, 0, 40), 260);
        placeCam(camKey, 0, time);
        city.update(time, shot, camera, t);
        return;
      }

      fire.group.visible = shot >= 6 && shot <= 8;
      truck.setLights(time, shot >= 4 && shot <= 6);

      if (shot === 4 || shot === 5 || shot === 6) {
        let dist = 0;
        if (shot === 4) {
          const m = easeIn(span(t, 0.0, 1));
          const z = lerp(STATION.z + 2.5, STATION.z + 21, m);
          truck.root.position.set(STATION.x + 6.4, 0, z);
          truck.root.position.y = z > STATION.z + 13 ? 0.3 - span(z, STATION.z + 13, STATION.z + 17) * 0.3 : 0.3;
          truck.root.rotation.y = HEAD_Z + 0.32 * easeIn(span(t, 0.55, 1));
          truck.root.rotation.z = -0.03 * Math.sin(span(t, 0.2, 0.7) * Math.PI);
          dist = z;
          stage.bloom.strength = 0.35;
          city.setDoors(lerp(0.75, 1, easeOut(span(t, 0, 0.15))));
          city.focusShadow(v3(54, 0, 62), 34);
        } else if (shot === 5) {
          const x = trackX(t);
          truck.root.position.set(x, 0, TRUCK_LANE_Z);
          dist = x;
          city.focusShadow(v3(x, 0, TRUCK_LANE_Z), 34);
        } else {
          const x = aerialTruckX(t);
          truck.root.position.set(x, 0, TRUCK_LANE_Z);
          dist = x;
          city.focusShadow(v3(96, 0, 66), 90);
        }
        truck.roll(dist);
        rider(crew[0], truck.slots.leftRear, Math.PI, time, 0.3);
        rider(crew[1], truck.slots.leftFront, Math.PI, time, 1.7);
        rider(crew[2], truck.slots.rightRear, 0, time, 2.6);
        rider(crew[3], truck.slots.rightFront, 0, time, 4.1);
        fire.update(time, 1, 1);
        if (shot === 6) stage.bloom.strength = 0.38;
        placeCam(camKey, shot === 4 ? 0.1 * (0.4 + easeIn(t)) : shot === 5 ? 0.07 : 0.15, time);
        city.update(time, shot, camera, t);
        return;
      }

      // at the fire: truck parked, ladder up toward the roof edge
      truck.root.position.set(TRUCK_PARK_X, 0, TRUCK_LANE_Z);
      truck.roll(0);

      if (shot === 7) {
        const up = easeInOut(span(t, 0, 1));
        truck.setLadder(ladderAim.yaw * up, ladderAim.pitch * up, ladderAim.extend * up * 0.9);
        truck.setLights(time, true);
        // the hose team
        const roof = v3(lerp(141, 137.5, easeInOut(t)), FIRE_SIZE.h + 0.8, FIRE_POS.z + 2);
        standAt(crew[0], HOSE_TEAM[0], roof);
        standAt(crew[1], HOSE_TEAM[1], roof);
        const recoil = Math.sin(time * 26) * 0.03;
        crew[0].setPose(P({ brows: 'determined', mouth: f > 30 ? 'grin' : 'cheer', armL: [1.45, -0.2], armR: [1.45, -0.2], squash: 1 - recoil * 0.5, headPitch: -0.25 }));
        crew[1].setPose(P({ brows: 'determined', mouth: 'grin', armL: [1.05, -0.25], armR: [1.05, -0.25], hop: Math.abs(Math.sin(time * 8)) * 0.05, headPitch: -0.2 }));
        crew[2].root.visible = false;
        crew[3].root.visible = false;
        // nozzle held out in front of the first toddler, aimed at the roof
        crew[0].root.updateMatrixWorld(true);
        const tip = crew[0].root.localToWorld(_a.set(0, 1.85, 1.75));
        nozzle.visible = true;
        nozzle.position.copy(crew[0].root.localToWorld(_b.set(0, 1.62, 1.05)));
        nozzle.lookAt(tip);
        if (!hose) {
          const start = nozzle.position.clone();
          const curve = new THREE.CatmullRomCurve3([
            start, crew[1].root.position.clone().add(v3(0, 1.3, 0.4)),
            v3(HOSE_TEAM[1].x + 1.5, 0.35, HOSE_TEAM[1].z + 2), v3(140, 0.35, 78), v3(TRUCK_PARK_X + 2, 1.6, TRUCK_LANE_Z + 2.6),
          ]);
          hose = mesh(new THREE.TubeGeometry(curve, 60, 0.18, 8), std('#f4f1ea', { roughness: 0.7 }), 0, 0, 0);
          scene.add(hose);
        }
        hose.visible = true;
        water.group.visible = true;
        const on = easeOut(span(f, 2, 14));
        water.update(time, tip, roof, 5.5, on, 1);
        const level = lerp(1, 0.3, easeInOut(span(t, 0.15, 1)));
        fire.update(time, level, lerp(1, 0.75, t));
        city.focusShadow(v3(140, 0, 66), 42);
        stage.bloom.strength = 0.4;
        placeCam(camKey, 0.045, time);
        city.update(time, shot, camera, t);
        return;
      }

      // shots 8 and 9: the rescue, then the celebration
      truck.setLadder(ladderAim.yaw, ladderAim.pitch, ladderAim.extend);
      crew[0].root.visible = crew[1].root.visible = crew[3].root.visible = shot === 9;

      if (shot === 8) {
        // the kitten, safe in a toddler's arms at the top of the ladder
        const k = crew[2];
        const camPos = camKey.pos;
        standAt(k, KITTEN_SPOT.clone().add(v3(0, -1.15, 0)), camPos);
        const happy = span(f, 10, 22);
        const hop = f >= 34 && f < 46 ? Math.sin(span(f, 34, 46) * Math.PI) * 0.22 : 0;
        k.root.position.y += hop;
        k.setPose(P({
          brows: happy > 0.5 ? 'happy' : 'worried', mouth: f < 12 ? 'o' : f < 34 ? 'grin' : 'cheer',
          armL: [1.25, -0.28], armR: [1.25, -0.28], eyeOpen: f < 34 ? 1 : 0.15 + Math.abs(Math.sin(span(f, 34, 59) * 3)) * 0,
          headTilt: 0.18 * Math.sin(time * 3), headPitch: 0.06, look: [0.1, 0.25],
        }));
        if (f >= 34) k.setPose(P({ brows: 'happy', mouth: 'cheer', eyeOpen: 1.1, armL: [1.25, -0.28], armR: [1.25, -0.28], headTilt: 0.15, hop: 0 }));
        k.root.updateMatrixWorld(true);
        kitten.root.visible = true;
        kitten.root.position.copy(k.root.localToWorld(_a.set(0, 1.0, 0.95)));
        kitten.root.rotation.set(0, k.root.rotation.y, 0);
        kitten.animate(time, 1);
        sparkles.group.position.copy(k.root.localToWorld(_b.set(0, 2.0, 0.6)));
        sparkles.update(time, easeOut(span(f, 14, 30)));
        rainbow.group.position.set(126, 6, 34);
        rainbow.group.rotation.set(0, 0.25, 0);
        rainbow.set(easeInOut(span(f, 8, 40)));
        fire.update(time, lerp(0.22, 0, easeOut(span(f, 0, 16))), lerp(0.55, 0.1, t));
        city.focusShadow(v3(134, 8, 60), 24);
        placeCam(camKey, 0, time);
        city.update(time, shot, camera, t);
        return;
      }

      // 9: sunset, waving goodbye as the camera sweeps up over the city
      const camPos0 = EXTERIOR_CAMS[9].cam(0).pos;
      const look0 = EXTERIOR_CAMS[9].cam(0).look;
      const d = look0.clone().sub(camPos0).setY(0).normalize();
      const perp = v3(-d.z, 0, d.x);
      const C = camPos0.clone().addScaledVector(d, 13.5).setY(0.3);
      [-2.7, -0.9, 0.9, 2.7].forEach((o, i) => {
        const k = crew[i];
        standAt(k, C.clone().addScaledVector(perp, o).addScaledVector(d, Math.abs(o) * 0.25), camPos0);
        const wave = Math.sin(time * 9 + i);
        if (i === 2) k.setPose(P({ brows: 'happy', mouth: 'grin', armL: [1.25, -0.28], armR: [1.25, -0.28], hop: Math.abs(Math.sin(time * 5)) * 0.1 }));
        else k.setPose(P({ brows: 'happy', mouth: i % 2 ? 'cheer' : 'grin', armR: [0.3, 2.5 + wave * 0.35], armL: i === 0 ? [0.3, 2.5 - wave * 0.35] : [0, 0.1], hop: Math.abs(Math.sin(time * 6 + i)) * 0.12, headTilt: wave * 0.08 }));
      });
      crew[2].root.updateMatrixWorld(true);
      kitten.root.visible = true;
      kitten.root.position.copy(crew[2].root.localToWorld(_a.set(0, 1.0, 0.95)));
      kitten.root.rotation.set(0, crew[2].root.rotation.y, 0);
      kitten.animate(time, 1);
      truck.setLadder(0, 0, 0);
      const e = easeInOut(t);
      city.focusShadow(v3(lerp(142, 20, e), 0, lerp(72, 20, e)), lerp(36, 260, e));
      placeCam(camKey, 0, time);
      city.update(time, shot, camera, t);
    },
  };
}
