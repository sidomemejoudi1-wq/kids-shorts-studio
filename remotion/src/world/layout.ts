// Where everything sits, and where the camera goes in each shot.
import * as THREE from 'three';
import { easeInOut, easeOut, lerp } from './kit';

export const FPS = 30;
export const SHOT_FRAMES = 60;           // a new shot every 2 seconds
export const SHOTS = 10;
export const TOTAL_FRAMES = SHOT_FRAMES * SHOTS;

// city grid: blocks centred on multiples of BLOCK, roads between them
export const BLOCK = 46, ROAD = 15, GRID = 9;
export const CITY_SPAN = GRID * BLOCK;
export const HALF = CITY_SPAN / 2;
export const ROAD_LINES: number[] = [];
for (let i = -GRID / 2; i <= GRID / 2; i++) ROAD_LINES.push(i * BLOCK);

export const STATION = new THREE.Vector3(46, 0, 44);
export const STATION_BLOCK = { x: 46, z: 46 };
export const PARK_BLOCK = { x: 46, z: 92 };
export const FIRE_BLOCK = { x: 138, z: 46 };
export const FIRE_POS = new THREE.Vector3(138, 0, 47);     // the toy shop that catches fire
export const FIRE_SIZE = { w: 18, h: 12, d: 16 };
export const RESCUE_ROAD_Z = 69;                            // the avenue the truck drives
export const TRUCK_LANE_Z = RESCUE_ROAD_Z + 3.4;
export const TRUCK_PARK_X = 130;                            // where it stops at the fire
export const KITTEN_SPOT = new THREE.Vector3(134.2, 13.2, 58.6); // ladder tip, by the roof edge
export const HOSE_TEAM = [new THREE.Vector3(145.4, 0, 79.6), new THREE.Vector3(146.9, 0, 77.2)];

// the inside of the fire station is built well away from the city
export const INT = new THREE.Vector3(2000, 0, 0);

const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

export interface CamKey { pos: THREE.Vector3; look: THREE.Vector3; fov: number; roll?: number }

// truck x position along the avenue in the tracking and aerial shots
export const trackX = (t: number) => lerp(-40, 22, t);
export const aerialTruckX = (t: number) => lerp(62, 122, easeOut(Math.min(1, t * 1.05)));

// exterior shots, by shot index; t runs 0..1 across the shot
export const EXTERIOR_CAMS: Record<number, { cam: (t: number) => CamKey; los: [number, number] }> = {
  // 1: cinematic aerial over the city at sunrise, swooping toward the station
  1: {
    cam: (t) => {
      const e = easeOut(t);
      const pos = v(lerp(270, 120, e) + Math.sin(e * Math.PI) * 55, lerp(240, 80, e), lerp(330, 182, e));
      const look = v(lerp(0, 46, e), lerp(40, 10, e), lerp(0, 46, e));
      return { pos, look, fov: 44 };
    },
    los: [0.7, 1],
  },
  // 4: low hero angle on the road as the truck bursts out of the garage
  4: {
    cam: (t) => ({ pos: v(59.5 - t * 1.2, 2.6 + t * 0.4, 75.5 - t * 1.5), look: v(52.4, 4.4 + t * 0.6, 55), fov: 50 }),
    los: [0, 1],
  },
  // 5: fast tracking shot alongside the truck, the riders in frame
  5: {
    cam: (t) => {
      const x = trackX(t);
      return { pos: v(x - 3.6 + t * 2.2, 3.9, RESCUE_ROAD_Z - 10.6), look: v(x - 2.4, 3.1, TRUCK_LANE_Z - 3.3), fov: 50, roll: -0.04 };
    },
    los: [0, 1],
  },
  // 6: aerial chase, the truck racing toward the smoke over the toy shop
  6: {
    cam: (t) => {
      const e = easeInOut(t);
      const tx = aerialTruckX(t);
      const pos = v(lerp(22, 84, e), lerp(100, 70, e), lerp(132, 118, e));
      const look = new THREE.Vector3(tx, 3, TRUCK_LANE_Z).lerp(v(FIRE_POS.x, 12, FIRE_POS.z), 0.35 + 0.35 * e);
      return { pos, look, fov: 46 };
    },
    los: [0, 1],
  },
  // 7: dynamic action, low behind the hose team as they hit the roof
  7: {
    cam: (t) => {
      const e = easeInOut(t);
      return { pos: v(lerp(147.4, 146.6, e), lerp(4.6, 5.1, e), lerp(87.6, 86.2, e)), look: v(lerp(140.6, 139.4, e), lerp(9.8, 10.8, e), 52), fov: 56, roll: lerp(0.06, -0.03, e) };
    },
    los: [0, 1],
  },
  // 8: emotional close-up, the rescued kitten held up high
  8: {
    cam: (t) => {
      const e = easeInOut(t);
      return { pos: v(lerp(136.6, 135.9, e), lerp(13.2, 13.7, e), lerp(65.0, 63.4, e)), look: v(134.2, 13.95, 58.6), fov: 34 };
    },
    los: [0, 1],
  },
  // 9: sweeping pullback over the city at sunset
  9: {
    cam: (t) => {
      const e = easeInOut(t);
      const pos = v(lerp(151, 330, e), lerp(7.5, 215, e) + Math.sin(e * Math.PI) * 25, lerp(86, 335, e));
      const look = v(lerp(140, 10, e * e), lerp(1.2, 30, e), lerp(70, 0, e * e));
      return { pos, look, fov: lerp(48, 44, e) };
    },
    los: [0, 0.3],
  },
};
