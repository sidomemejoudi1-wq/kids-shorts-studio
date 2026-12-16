// Development composition: a lineup of the characters, for checking the look.
import React from 'react';
import * as THREE from 'three';
import { ThreeStage } from './ThreeStage';
import { Stage } from './world/stage';
import { Toddler, Kitten, LOOKS, defaultPose } from './world/characters';

function makeProbe(stage: Stage) {
  const { scene, camera } = stage;
  scene.background = new THREE.Color('#ffd7a8');
  scene.add(new THREE.HemisphereLight('#fff3e0', '#a07050', 1.4));
  const key = new THREE.DirectionalLight('#fff0dc', 2.4);
  key.position.set(4, 8, 10);
  key.castShadow = true;
  scene.add(key);
  const floor = new THREE.Mesh(new THREE.CircleGeometry(30, 48), new THREE.MeshStandardMaterial({ color: '#f2d3a6' }));
  floor.rotation.x = -Math.PI / 2;
  floor.receiveShadow = true;
  scene.add(floor);

  const kids = LOOKS.map((l) => new Toddler(l));
  kids.forEach((k, i) => {
    k.root.position.set((i - 1.5) * 2.4, 0, 0);
    scene.add(k.root);
  });
  const kitten = new Kitten(1.1);
  kitten.root.position.set(0.9, 0, 2.2);
  scene.add(kitten.root);

  return {
    apply(frame: number) {
      const t = frame / 30;
      const poses = [
        { ...defaultPose(), mouth: 'grin' as const, brows: 'happy' as const, armR: [0, 2.5] as [number, number] },
        { ...defaultPose(), mouth: 'o' as const, brows: 'surprised' as const, eyeOpen: 1.25 },
        { ...defaultPose(), mouth: 'smile' as const, brows: 'determined' as const, armL: [1.2, 0] as [number, number] },
        { ...defaultPose(), eyeOpen: 0, mouth: 'sleep' as const, helmet: 0, headTilt: 0.25 },
      ];
      kids.forEach((k, i) => k.setPose(poses[i]));
      kitten.animate(t, 1);
      const close = frame >= 15;
      camera.fov = close ? 30 : 40;
      if (close) {
        // face close-up of the first toddler
        camera.position.set(-3.6 + 0.6, 3.0, 4.2);
        camera.lookAt(-3.6, 2.35, 0);
      } else {
        camera.position.set(0, 3.2, 14);
        camera.lookAt(0, 1.7, 0);
      }
    },
  };
}

export const Probe: React.FC = () => <ThreeStage makeDirector={makeProbe} />;
