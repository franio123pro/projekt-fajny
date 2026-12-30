import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { blenderToThree } from "../types";

export interface TreeInstanceData {
  x: number;
  y: number;
  z: number;
  h: number;
  r: number;
  t: number; // 0 = oak/linden, 1 = deep hornbeam/chestnut, 2 = conifer spruce/pine
  rot: number;
}

/**
 * Generates a crisp procedural RGBA alpha-cutout foliage leaf-cluster texture
 * on an offscreen HTMLCanvasElement (zero external network assets).
 */
function createFoliageCardTexture(conifer: boolean): THREE.CanvasTexture {
  const size = 512;
  const canvas = document.createElement("canvas");
  canvas.width = size;
  canvas.height = size;
  const ctx = canvas.getContext("2d")!;
  ctx.clearRect(0, 0, size, size);

  // Deterministic PRNG so foliage looks consistent across runs
  let seed = conifer ? 918273 : 48271;
  const rand = () => {
    seed = (seed * 16807) % 2147483647;
    return (seed - 1) / 2147483646;
  };

  // Subtle dark woody twigs radiating from center
  ctx.strokeStyle = "#3a2d1f";
  ctx.lineWidth = 4;
  for (let b = 0; b < 7; b++) {
    const a = (b / 7) * Math.PI * 2 + rand() * 0.4;
    ctx.beginPath();
    ctx.moveTo(size * 0.5, size * 0.52);
    ctx.lineTo(size * 0.5 + Math.cos(a) * size * 0.32, size * 0.5 + Math.sin(a) * size * 0.32);
    ctx.stroke();
  }

  if (conifer) {
    // Layered spruce/pine needle sprays
    const palette = ["#1f3b24", "#284b2c", "#325c35", "#3d6b3c", "#182e1c"];
    for (let i = 0; i < 360; i++) {
      const ang = rand() * Math.PI * 2;
      const rad = Math.sqrt(rand()) * (size * 0.42);
      const cx = size * 0.5 + Math.cos(ang) * rad;
      const cy = size * 0.5 + Math.sin(ang) * rad;
      const len = 18 + rand() * 24;
      const dir = ang + (rand() - 0.5) * 0.9;
      ctx.strokeStyle = palette[Math.floor(rand() * palette.length)];
      ctx.lineWidth = 3.2 + rand() * 2.5;
      ctx.beginPath();
      ctx.moveTo(cx, cy);
      ctx.lineTo(cx + Math.cos(dir) * len, cy + Math.sin(dir) * len);
      ctx.stroke();
    }
  } else {
    // Dense sunlit/shaded deciduous leaf cluster (oak/linden/hornbeam)
    const palette = ["#2d4e26", "#39612d", "#457434", "#54873c", "#639644", "#233d1d"];
    for (let i = 0; i < 260; i++) {
      const ang = rand() * Math.PI * 2;
      const rad = Math.sqrt(rand()) * (size * 0.40);
      const cx = size * 0.5 + Math.cos(ang) * rad;
      const cy = size * 0.5 + Math.sin(ang) * rad;
      const rx = 14 + rand() * 14;
      const ry = 8 + rand() * 7;
      ctx.save();
      ctx.translate(cx, cy);
      ctx.rotate(rand() * Math.PI * 2);
      ctx.fillStyle = palette[Math.floor(rand() * palette.length)];
      ctx.beginPath();
      ctx.ellipse(0, 0, rx, ry, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
    }
  }

  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.generateMipmaps = true;
  tex.minFilter = THREE.LinearMipmapLinearFilter;
  tex.magFilter = THREE.LinearFilter;
  tex.needsUpdate = true;
  return tex;
}

/**
 * Builds a multi-card volumetric foliage archetype geometry (unit crown radius=1, y in [0.35..1.0]).
 */
function createDeciduousCanopyGeo(): THREE.BufferGeometry {
  const parts: THREE.BufferGeometry[] = [];
  // 14 intersecting angled foliage cards forming a lush volumetric crown from every viewing angle
  const cards: Array<[number, number, number, number, number, number, number]> = [
    // [x, y, z, scale, rotX, rotY, rotZ]
    [0.0, 0.72, 0.0, 1.35, 0.0, 0.0, 0.0],
    [0.0, 0.72, 0.0, 1.35, 0.0, Math.PI / 3, 0.0],
    [0.0, 0.72, 0.0, 1.35, 0.0, (2 * Math.PI) / 3, 0.0],
    [0.0, 0.80, 0.0, 1.25, Math.PI * 0.42, 0.3, 0.1],
    [0.42, 0.65, 0.25, 0.95, 0.25, 0.5, 0.1],
    [-0.42, 0.66, 0.22, 0.95, -0.22, 1.2, -0.1],
    [0.20, 0.62, -0.44, 0.92, 0.18, 2.1, 0.15],
    [-0.32, 0.60, -0.35, 0.92, -0.28, 2.7, -0.12],
    [0.05, 0.88, 0.08, 0.90, 0.45, 0.9, 0.2],
    [-0.12, 0.85, -0.10, 0.88, -0.40, 1.8, -0.15],
    [0.45, 0.52, -0.12, 0.80, 0.15, 0.2, 0.0],
    [-0.45, 0.52, 0.05, 0.80, -0.15, 1.5, 0.0],
  ];
  for (const [cx, cy, cz, sc, rx, ry, rz] of cards) {
    const plane = new THREE.PlaneGeometry(sc, sc);
    plane.rotateX(rx);
    plane.rotateY(ry);
    plane.rotateZ(rz);
    plane.translate(cx, cy, cz);
    parts.push(plane);
  }
  const merged = mergeGeometries(parts, false);
  parts.forEach((p) => p.dispose());
  return merged!;
}

function createConiferCanopyGeo(): THREE.BufferGeometry {
  const parts: THREE.BufferGeometry[] = [];
  // 5-tier spruce/pine crossing foliage cards tapering to crown tip
  const tiers = [
    { y: 0.34, s: 1.45 },
    { y: 0.50, s: 1.22 },
    { y: 0.65, s: 0.98 },
    { y: 0.79, s: 0.72 },
    { y: 0.91, s: 0.46 },
  ];
  for (const tier of tiers) {
    for (let k = 0; k < 3; k++) {
      const plane = new THREE.PlaneGeometry(tier.s, tier.s * 0.85);
      plane.rotateY((k * Math.PI) / 3 + tier.y * 2.0);
      plane.rotateX(0.18);
      plane.translate(0, tier.y, 0);
      parts.push(plane);
    }
  }
  const merged = mergeGeometries(parts, false);
  parts.forEach((p) => p.dispose());
  return merged!;
}

export async function loadInstancedParkTrees(
  scene: THREE.Scene,
  maxAnisotropy: number
): Promise<THREE.InstancedMesh[]> {
  const res = await fetch("./models/park_tree_instances.json");
  if (!res.ok) return [];
  const instances: TreeInstanceData[] = await res.json();
  if (instances.length === 0) return [];

  const decidTex = createFoliageCardTexture(false);
  const conifTex = createFoliageCardTexture(true);
  decidTex.anisotropy = maxAnisotropy;
  conifTex.anisotropy = maxAnisotropy;

  const trunkGeo = new THREE.CylinderGeometry(0.16, 0.30, 0.48, 7, 1, false);
  trunkGeo.translate(0, 0.22, 0);
  const trunkMat = new THREE.MeshStandardMaterial({
    color: 0x4b3a2c,
    roughness: 0.94,
    metalness: 0.0,
  });

  const decidGeo = createDeciduousCanopyGeo();
  const conifGeo = createConiferCanopyGeo();

  const decidMatWarm = new THREE.MeshStandardMaterial({
    map: decidTex,
    alphaTest: 0.45,
    side: THREE.DoubleSide,
    roughness: 0.85,
    metalness: 0.0,
    color: 0xd9e8c8,
  });
  const decidMatDeep = new THREE.MeshStandardMaterial({
    map: decidTex,
    alphaTest: 0.45,
    side: THREE.DoubleSide,
    roughness: 0.88,
    metalness: 0.0,
    color: 0xaec79f,
  });
  const conifMat = new THREE.MeshStandardMaterial({
    map: conifTex,
    alphaTest: 0.45,
    side: THREE.DoubleSide,
    roughness: 0.88,
    metalness: 0.0,
    color: 0xb6cfb0,
  });

  const groupWarm = instances.filter((i) => i.t === 0);
  const groupDeep = instances.filter((i) => i.t === 1);
  const groupConif = instances.filter((i) => i.t === 2);

  const trunkMesh = new THREE.InstancedMesh(trunkGeo, trunkMat, instances.length);
  const warmMesh = new THREE.InstancedMesh(decidGeo, decidMatWarm, Math.max(1, groupWarm.length));
  const deepMesh = new THREE.InstancedMesh(decidGeo, decidMatDeep, Math.max(1, groupDeep.length));
  const conifMesh = new THREE.InstancedMesh(conifGeo, conifMat, Math.max(1, groupConif.length));

  const dummy = new THREE.Object3D();
  const color = new THREE.Color();

  // Populate trunks
  instances.forEach((inst, idx) => {
    const pos = blenderToThree(inst.x, inst.y, inst.z - 0.15);
    dummy.position.copy(pos);
    dummy.rotation.set(0, inst.rot, 0);
    const trScale = Math.min(1.5, Math.max(0.55, inst.r * 0.28));
    dummy.scale.set(trScale, inst.h, trScale);
    dummy.updateMatrix();
    trunkMesh.setMatrixAt(idx, dummy.matrix);
  });
  trunkMesh.instanceMatrix.needsUpdate = true;

  const populateCanopy = (mesh: THREE.InstancedMesh, list: TreeInstanceData[]) => {
    list.forEach((inst, idx) => {
      const pos = blenderToThree(inst.x, inst.y, inst.z);
      dummy.position.copy(pos);
      dummy.rotation.set(0, inst.rot, 0);
      dummy.scale.set(inst.r * 1.18, inst.h, inst.r * 1.18);
      dummy.updateMatrix();
      mesh.setMatrixAt(idx, dummy.matrix);
      // Subtle per-tree hue/lightness variation for natural park richness
      const shade = 0.88 + ((idx * 37) % 24) * 0.01;
      color.setRGB(shade, shade * 1.02, shade * 0.96);
      mesh.setColorAt(idx, color);
    });
    mesh.instanceMatrix.needsUpdate = true;
    if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
  };

  populateCanopy(warmMesh, groupWarm);
  populateCanopy(deepMesh, groupDeep);
  populateCanopy(conifMesh, groupConif);

  const created = [trunkMesh, warmMesh, deepMesh, conifMesh];
  for (const m of created) {
    m.castShadow = true;
    m.receiveShadow = true;
    m.frustumCulled = false;
    m.matrixAutoUpdate = false;
    scene.add(m);
  }
  return created;
}
