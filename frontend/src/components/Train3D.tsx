import React, { useEffect, useRef, useState } from 'react';
import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import type { CoachInfo } from '../types';

export type TrainMetricMode = 'crowd' | 'class' | 'delay';
export type CameraPreset = 'hero' | 'side' | 'aerial' | 'front';

interface Props {
  coaches?: CoachInfo[];
  selectedCoach?: string | null;
  onSelectCoach?: (coachLabel: string) => void;
  metricMode?: TrainMetricMode;
  crowdIndex?: number | null;
  reducedMotion?: boolean;
  heightClass?: string;
  theme?: 'dark' | 'light';
  autoRotate360?: boolean;
  cameraPreset?: CameraPreset;
}

const DEFAULT_COACHES: CoachInfo[] = [
  { position: 1, coach_label: 'ENG', class_code: 'ENG', capacity: 0, is_verified: true },
  { position: 2, coach_label: 'SLR1', class_code: 'SLR', capacity: 0, is_verified: true },
  { position: 3, coach_label: 'GS1', class_code: 'GN', capacity: 90, is_verified: true },
  { position: 4, coach_label: 'GS2', class_code: 'GN', capacity: 90, is_verified: true },
  { position: 5, coach_label: 'S1', class_code: 'SL', capacity: 72, is_verified: true },
  { position: 6, coach_label: 'S2', class_code: 'SL', capacity: 72, is_verified: true },
  { position: 7, coach_label: 'S3', class_code: 'SL', capacity: 72, is_verified: true },
  { position: 8, coach_label: 'S4', class_code: 'SL', capacity: 72, is_verified: true },
  { position: 9, coach_label: 'B1', class_code: '3A', capacity: 64, is_verified: true },
  { position: 10, coach_label: 'B2', class_code: '3A', capacity: 64, is_verified: true },
  { position: 11, coach_label: 'B3', class_code: '3A', capacity: 64, is_verified: true },
  { position: 12, coach_label: 'A1', class_code: '2A', capacity: 46, is_verified: true },
  { position: 13, coach_label: 'GS3', class_code: 'GN', capacity: 90, is_verified: true },
  { position: 14, coach_label: 'SLR2', class_code: 'SLR', capacity: 0, is_verified: true },
];

function getCoachColorHex(
  coach: CoachInfo,
  metricMode: TrainMetricMode,
  crowdIndex: number | null | undefined,
  isSelected: boolean,
  theme: 'dark' | 'light'
): number {
  if (isSelected) return theme === 'dark' ? 0xffffff : 0x0f172a;
  if (coach.class_code === 'ENG') return 0x0284c7;
  if (coach.class_code === 'SLR') return 0x64748b;
  if (metricMode === 'crowd') {
    if (coach.class_code === 'GN') {
      const idx = crowdIndex ?? 75;
      return idx >= 75 ? 0xff3d79 : idx >= 50 ? 0xffb547 : 0x43e39a;
    }
    if (coach.class_code === 'SL') return 0xffb547;
    return 0x28d7ff;
  }
  if (metricMode === 'delay') return 0xffb547;
  if (coach.class_code === 'GN') return 0xff3d79;
  if (coach.class_code === 'SL') return 0xffb547;
  if (coach.class_code === '3A' || coach.class_code === 'CC') return 0x28d7ff;
  return 0x43e39a;
}

const PRESET_POSITIONS: Record<CameraPreset, [number, number, number]> = {
  hero: [16, 6.2, 18],
  side: [0, 3.2, 24],
  aerial: [10, 18, 12],
  front: [-22, 3.8, 5.5],
};

export const Train3D: React.FC<Props> = ({
  coaches = DEFAULT_COACHES,
  selectedCoach,
  onSelectCoach,
  metricMode = 'crowd',
  crowdIndex = 78,
  reducedMotion = false,
  heightClass = 'h-[420px] md:h-[500px]',
  theme = 'dark',
  autoRotate360 = true,
  cameraPreset = 'hero',
}) => {
  const mountRef = useRef<HTMLDivElement | null>(null);
  const [webglSupported, setWebglSupported] = useState(true);
  const displayCoaches = coaches.length > 0 ? coaches : DEFAULT_COACHES;

  useEffect(() => {
    const container = mountRef.current;
    if (!container) return;

    let renderer: THREE.WebGLRenderer | null = null;
    try {
      const testCanvas = document.createElement('canvas');
      const gl = testCanvas.getContext('webgl') || testCanvas.getContext('experimental-webgl');
      if (!gl) {
        setWebglSupported(false);
        return;
      }
      renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
    } catch {
      setWebglSupported(false);
      return;
    }

    const width = container.clientWidth || 900;
    const height = container.clientHeight || 460;
    renderer.setSize(width, height);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    container.innerHTML = '';
    container.appendChild(renderer.domElement);

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(40, width / height, 0.1, 300);
    const [cx, cy, cz] = PRESET_POSITIONS[cameraPreset] || PRESET_POSITIONS.hero;
    camera.position.set(cx, cy, cz);

    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.06;
    controls.minDistance = 8;
    controls.maxDistance = 45;
    controls.maxPolarAngle = Math.PI / 2 - 0.03;
    controls.autoRotate = autoRotate360 && !reducedMotion;
    controls.autoRotateSpeed = 1.4;
    controls.target.set(0, 0.9, 0);

    // Perspective digital railway grid
    const gridMain = theme === 'dark' ? 0x28d7ff : 0x0284c7;
    const gridSub = theme === 'dark' ? 0x162244 : 0xcbd5e1;
    const grid = new THREE.GridHelper(90, 64, gridMain, gridSub);
    grid.position.y = -0.02;
    (grid.material as THREE.Material).opacity = theme === 'dark' ? 0.42 : 0.65;
    (grid.material as THREE.Material).transparent = true;
    scene.add(grid);

    // Twin railway rails + sleepers
    const trackLen = 78;
    const railMat = new THREE.MeshBasicMaterial({ color: gridMain });
    const railGeo = new THREE.BoxGeometry(trackLen, 0.07, 0.09);
    const rail1 = new THREE.Mesh(railGeo, railMat);
    rail1.position.set(0, 0.03, -0.56);
    const rail2 = new THREE.Mesh(railGeo, railMat);
    rail2.position.set(0, 0.03, 0.56);
    scene.add(rail1, rail2);

    const sleeperGeo = new THREE.BoxGeometry(0.18, 0.05, 1.55);
    const sleeperMat = new THREE.MeshBasicMaterial({
      color: theme === 'dark' ? 0x334155 : 0x94a3b8,
    });
    for (let sx = -trackLen / 2; sx <= trackLen / 2; sx += 1.2) {
      const sleeper = new THREE.Mesh(sleeperGeo, sleeperMat);
      sleeper.position.set(sx, 0, 0);
      scene.add(sleeper);
    }

    // Train Group (all coaches + locomotive)
    const trainGroup = new THREE.Group();
    const clickableMeshes: THREE.Mesh[] = [];

    const coachLength = 2.45;
    const gap = 0.24;
    const totalSpan = displayCoaches.length * (coachLength + gap);
    const startX = -totalSpan / 2 + coachLength / 2;

    displayCoaches.forEach((coach, idx) => {
      const isEng = coach.class_code === 'ENG';
      const isSelected = selectedCoach === coach.coach_label;
      const colorHex = getCoachColorHex(coach, metricMode, crowdIndex, isSelected, theme);
      const x = startX + idx * (coachLength + gap);

      const coachGroup = new THREE.Group();
      coachGroup.position.set(x, 0, 0);

      // Main LHB/WAP-7 body
      const bodyW = isEng ? 2.65 : coachLength;
      const bodyH = isEng ? 1.48 : 1.36;
      const bodyD = 1.18;
      const bodyGeo = new THREE.BoxGeometry(bodyW, bodyH, bodyD);
      const bodyMat = new THREE.MeshBasicMaterial({
        color: colorHex,
        transparent: true,
        opacity: isSelected ? 0.36 : theme === 'dark' ? 0.16 : 0.24,
      });
      const bodyMesh = new THREE.Mesh(bodyGeo, bodyMat);
      bodyMesh.position.y = 0.9;
      bodyMesh.userData = { coachLabel: coach.coach_label };
      clickableMeshes.push(bodyMesh);
      coachGroup.add(bodyMesh);

      // Glowing wireframe edges
      const edgesWire = new THREE.LineSegments(
        new THREE.EdgesGeometry(bodyGeo),
        new THREE.LineBasicMaterial({ color: colorHex, transparent: true, opacity: 0.92 })
      );
      edgesWire.position.y = 0.9;
      coachGroup.add(edgesWire);

      // Curved/beveled roof shell
      const roofGeo = new THREE.CylinderGeometry(0.56, 0.59, bodyW, 8, 1, false, -Math.PI / 2, Math.PI);
      roofGeo.rotateZ(Math.PI / 2);
      roofGeo.scale(1, 0.28, 1);
      const roofWire = new THREE.LineSegments(
        new THREE.EdgesGeometry(roofGeo),
        new THREE.LineBasicMaterial({ color: colorHex, transparent: true, opacity: 0.65 })
      );
      roofWire.position.y = 0.9 + bodyH / 2;
      coachGroup.add(roofWire);

      // Inter-coach coupler
      if (idx < displayCoaches.length - 1) {
        const couplerGeo = new THREE.BoxGeometry(gap + 0.08, 0.16, 0.32);
        const coupler = new THREE.Mesh(
          couplerGeo,
          new THREE.MeshBasicMaterial({ color: 0x64748b })
        );
        coupler.position.set(bodyW / 2 + gap / 2, 0.52, 0);
        coachGroup.add(coupler);
      }

      if (isEng) {
        // Aerodynamic WAP-7 / Vande Bharat nose cone
        const noseGeo = new THREE.ConeGeometry(0.65, 1.05, 4);
        const noseWire = new THREE.LineSegments(
          new THREE.EdgesGeometry(noseGeo),
          new THREE.LineBasicMaterial({ color: 0x28d7ff })
        );
        noseWire.rotation.z = Math.PI / 2;
        noseWire.rotation.x = Math.PI / 4;
        noseWire.position.set(-bodyW / 2 - 0.5, 0.72, 0);
        coachGroup.add(noseWire);

        // Twin glowing headlights
        [-0.28, 0.28].forEach((hz) => {
          const lamp = new THREE.Mesh(
            new THREE.SphereGeometry(0.09, 8, 8),
            new THREE.MeshBasicMaterial({ color: 0xfef08a })
          );
          lamp.position.set(-bodyW / 2 - 0.55, 0.62, hz);
          coachGroup.add(lamp);
        });

        // Dual pantographs on locomotive roof
        [-0.5, 0.55].forEach((px) => {
          const pantoGeo = new THREE.OctahedronGeometry(0.26, 0);
          const pantoWire = new THREE.LineSegments(
            new THREE.EdgesGeometry(pantoGeo),
            new THREE.LineBasicMaterial({ color: 0xff3d79 })
          );
          pantoWire.scale.set(1.3, 0.75, 0.6);
          pantoWire.position.set(px, 1.88, 0);
          coachGroup.add(pantoWire);
        });
      } else {
        // Window strip & AC vents
        const winGeo = new THREE.BoxGeometry(bodyW - 0.25, 0.36, bodyD + 0.02);
        const winWire = new THREE.LineSegments(
          new THREE.EdgesGeometry(winGeo),
          new THREE.LineBasicMaterial({ color: gridMain, transparent: true, opacity: 0.55 })
        );
        winWire.position.y = 1.04;
        coachGroup.add(winWire);
      }

      // Bogies / Wheelsets (4 axles per coach)
      [-0.85, -0.55, 0.55, 0.85].forEach((wx) => {
        const wheelGeo = new THREE.CylinderGeometry(0.16, 0.16, 1.24, 10);
        const wheel = new THREE.Mesh(
          wheelGeo,
          new THREE.MeshBasicMaterial({ color: 0x64748b, wireframe: true })
        );
        wheel.rotation.x = Math.PI / 2;
        wheel.position.set(wx, 0.18, 0);
        coachGroup.add(wheel);
      });

      trainGroup.add(coachGroup);
    });

    scene.add(trainGroup);

    // Subtle background particles in dark mode
    if (theme === 'dark') {
      const pCount = 160;
      const pPos = new Float32Array(pCount * 3);
      for (let i = 0; i < pCount; i++) {
        pPos[i * 3] = (Math.random() - 0.5) * 65;
        pPos[i * 3 + 1] = Math.random() * 18 + 1;
        pPos[i * 3 + 2] = (Math.random() - 0.5) * 65;
      }
      const pGeo = new THREE.BufferGeometry();
      pGeo.setAttribute('position', new THREE.BufferAttribute(pPos, 3));
      const particles = new THREE.Points(
        pGeo,
        new THREE.PointsMaterial({ color: 0x28d7ff, size: 0.12, transparent: true, opacity: 0.5 })
      );
      scene.add(particles);
    }

    // Raycaster for coach click
    const raycaster = new THREE.Raycaster();
    const pointer = new THREE.Vector2();
    const handleClick = (event: MouseEvent) => {
      if (!onSelectCoach || !renderer) return;
      const rect = renderer.domElement.getBoundingClientRect();
      pointer.x = ((event.clientX - rect.left) / rect.width) * 2 - 1;
      pointer.y = -((event.clientY - rect.top) / rect.height) * 2 + 1;
      raycaster.setFromCamera(pointer, camera);
      const hits = raycaster.intersectObjects(clickableMeshes);
      if (hits.length > 0) {
        const label = hits[0].object.userData?.coachLabel;
        if (label) onSelectCoach(label);
      }
    };
    renderer.domElement.addEventListener('click', handleClick);

    let animId = 0;
    const animate = () => {
      controls.update();
      renderer?.render(scene, camera);
      animId = requestAnimationFrame(animate);
    };
    animate();

    const handleResize = () => {
      if (!container || !renderer) return;
      const w = container.clientWidth || 900;
      const h = container.clientHeight || 460;
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
      renderer.setSize(w, h);
    };
    window.addEventListener('resize', handleResize);

    return () => {
      cancelAnimationFrame(animId);
      window.removeEventListener('resize', handleResize);
      renderer?.domElement.removeEventListener('click', handleClick);
      controls.dispose();
      renderer?.dispose();
    };
  }, [displayCoaches, selectedCoach, metricMode, crowdIndex, reducedMotion, theme, autoRotate360, cameraPreset, onSelectCoach]);

  if (!webglSupported) {
    return (
      <div className={`${heightClass} glass-card rounded-2xl p-6 flex flex-col items-center justify-center cyber-grid-bg`}>
        <div className="text-xs font-mono text-[#28D7FF] uppercase mb-3">
          2D Schematic Fallback (WebGL Unavailable)
        </div>
        <div className="flex flex-wrap items-center justify-center gap-2">
          {displayCoaches.map((c) => {
            const active = selectedCoach === c.coach_label;
            return (
              <button
                key={c.coach_label}
                onClick={() => onSelectCoach?.(c.coach_label)}
                className={`px-3 py-2 rounded-lg border font-mono text-xs transition ${
                  active
                    ? 'border-white bg-[#28D7FF]/30 text-white'
                    : 'border-[#28D7FF]/40 bg-[#11152A] text-slate-200 hover:border-[#28D7FF]'
                }`}
              >
                {c.coach_label}
                <div className="text-[10px] text-slate-400">{c.class_code}</div>
              </button>
            );
          })}
        </div>
      </div>
    );
  }

  return (
    <div className="relative w-full">
      <div
        ref={mountRef}
        className={`w-full ${heightClass} rounded-2xl overflow-hidden cursor-grab active:cursor-grabbing`}
        aria-label="Interactive 360-degree 3D Indian Passenger Train Visualization"
      />
      <div className="absolute bottom-3 left-4 right-4 flex flex-wrap items-center justify-between gap-2 pointer-events-none">
        <span className="text-[11px] font-mono text-slate-300 bg-[#080A18]/85 px-3 py-1 rounded-md border border-slate-700">
          360° 3D Rake ({displayCoaches.length} Coaches) • Drag to Orbit • Scroll to Zoom • Click Coach
        </span>
        <div className="flex items-center gap-3 text-[11px] font-mono bg-[#080A18]/85 px-3 py-1 rounded-md border border-slate-700">
          <span className="flex items-center gap-1 text-[#FF3D79]">● High Crowd / GN</span>
          <span className="flex items-center gap-1 text-[#FFB547]">● Moderate / SL</span>
          <span className="flex items-center gap-1 text-[#28D7FF]">● AC / Reserved</span>
        </div>
      </div>
    </div>
  );
};
