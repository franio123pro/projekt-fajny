import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { DoorMeta, blenderToThree } from "../types";

interface LeafSlot {
  dir: 1 | -1;
  w: number;
  h: number;
  pivotOffsetX: number; // 0 for leaf A, meta.width_m for leaf B
  bodyIdx: number;
  stileAIdx: number;
  stileBIdx: number;
  handleIdx: number;
}

interface DoorInstance {
  meta: DoorMeta;
  hingePos: THREE.Vector3;
  yaw: number;
  leafA: LeafSlot;
  leafB?: LeafSlot;
  centerWorld: THREE.Vector3;
  isOpen: boolean;
  openProgress: number; // 0 = closed, 1 = open (95 deg)
}

const LEAF_THICKNESS = 0.055;
const MAX_ANGLE = THREE.MathUtils.degToRad(95);

// Reusable scratch objects (zero per-frame allocations)
const _mDoor = new THREE.Matrix4();
const _mPivot = new THREE.Matrix4();
const _mLeaf = new THREE.Matrix4();
const _mLocal = new THREE.Matrix4();
const _mFinal = new THREE.Matrix4();
const _pos = new THREE.Vector3();
const _quat = new THREE.Quaternion();
const _scale = new THREE.Vector3();
const _yAxis = new THREE.Vector3(0, 1, 0);

export class InteractiveDoors {
  public group = new THREE.Group();
  private doors: DoorInstance[] = [];
  private woodMat: THREE.MeshStandardMaterial;
  private panelMat: THREE.MeshStandardMaterial;
  private brassMat: THREE.MeshStandardMaterial;

  private bodyMesh: THREE.InstancedMesh | null = null;
  private stileMesh: THREE.InstancedMesh | null = null;
  private handleMesh: THREE.InstancedMesh | null = null;

  private maxAnisotropy: number;

  constructor(scene: THREE.Scene, maxAnisotropy = 8) {
    this.maxAnisotropy = maxAnisotropy;
    this.group.name = "Interactive_Doors";
    scene.add(this.group);

    const texLoader = new THREE.TextureLoader();
    const doorMap = texLoader.load("./data/door_baroque_leaf.jpg");
    doorMap.colorSpace = THREE.SRGBColorSpace;
    doorMap.anisotropy = this.maxAnisotropy;
    const doorNorm = texLoader.load("./data/door_baroque_oak_normal.png");
    doorNorm.anisotropy = this.maxAnisotropy;

    this.woodMat = new THREE.MeshStandardMaterial({
      color: 0xc8b29c,
      map: doorMap,
      normalMap: doorNorm,
      normalScale: new THREE.Vector2(0.85, 0.85),
      roughness: 0.46,
      metalness: 0.04,
    });
    this.panelMat = new THREE.MeshStandardMaterial({
      color: 0x3b2314,
      roughness: 0.48,
      metalness: 0.04,
    });
    this.brassMat = new THREE.MeshStandardMaterial({
      color: 0xc29838,
      roughness: 0.28,
      metalness: 0.9,
    });
  }

  public loadDoors(list: DoorMeta[]) {
    if (list.length === 0) return;

    // Count total leaves to allocate exact InstancedMesh capacities (3 draw calls for ALL doors!)
    let totalLeaves = 0;
    for (const meta of list) totalLeaves += meta.double ? 2 : 1;

    const unitBox = new THREE.BoxGeometry(1, 1, 1);
    this.bodyMesh = new THREE.InstancedMesh(unitBox, this.woodMat, totalLeaves);
    this.stileMesh = new THREE.InstancedMesh(unitBox, this.panelMat, totalLeaves * 2);
    this.handleMesh = new THREE.InstancedMesh(unitBox, this.brassMat, totalLeaves);

    for (const im of [this.bodyMesh, this.stileMesh, this.handleMesh]) {
      im.frustumCulled = false;
      im.castShadow = false;
      im.receiveShadow = true;
      im.matrixAutoUpdate = false;
      im.updateMatrix();
      this.group.add(im);
    }

    // Build a single texture atlas + 1 merged mesh for ALL door plaques (1 draw call instead of 49!)
    const cols = 4;
    const rows = Math.max(1, Math.ceil(list.length / cols));
    const slotW = 256;
    const slotH = 56;
    const atlasCanvas = document.createElement("canvas");
    atlasCanvas.width = cols * slotW;
    atlasCanvas.height = rows * slotH;
    const ctx = atlasCanvas.getContext("2d")!;
    ctx.fillStyle = "#1c1712";
    ctx.fillRect(0, 0, atlasCanvas.width, atlasCanvas.height);

    const plaqueGeos: THREE.BufferGeometry[] = [];
    let bodyCursor = 0;
    let stileCursor = 0;
    let handleCursor = 0;

    for (let i = 0; i < list.length; i++) {
      const meta = list[i];
      const hingePos = blenderToThree(...meta.hinge_world);
      const leafW = meta.double ? meta.width_m * 0.49 : meta.width_m * 0.98;
      const leafH = meta.height_m - 0.03;

      const leafA: LeafSlot = {
        dir: 1,
        w: leafW,
        h: leafH,
        pivotOffsetX: 0,
        bodyIdx: bodyCursor++,
        stileAIdx: stileCursor++,
        stileBIdx: stileCursor++,
        handleIdx: handleCursor++,
      };

      let leafB: LeafSlot | undefined;
      if (meta.double) {
        leafB = {
          dir: -1,
          w: leafW,
          h: leafH,
          pivotOffsetX: meta.width_m,
          bodyIdx: bodyCursor++,
          stileAIdx: stileCursor++,
          stileBIdx: stileCursor++,
          handleIdx: handleCursor++,
        };
      }

      // Draw this door's plaque into the shared atlas
      const col = i % cols;
      const row = Math.floor(i / cols);
      const ox = col * slotW;
      const oy = row * slotH;
      ctx.fillStyle = "#1c1712";
      ctx.fillRect(ox, oy, slotW, slotH);
      ctx.strokeStyle = "#d9a441";
      ctx.lineWidth = 4;
      ctx.strokeRect(ox + 3, oy + 3, slotW - 6, slotH - 6);
      ctx.fillStyle = "#f4e6c8";
      ctx.font = "bold 20px Segoe UI, sans-serif";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      const shortLabel = meta.label.length > 22 ? meta.label.slice(0, 21) + "…" : meta.label;
      ctx.fillText(shortLabel, ox + slotW / 2, oy + slotH / 2 + 1);

      // Remap BoxGeometry UVs to this atlas cell and bake world transform
      const plaqueW = Math.min(0.68, Math.max(0.32, meta.width_m * 0.92));
      const pGeo = new THREE.BoxGeometry(plaqueW, 0.15, 0.18);
      const uv = pGeo.attributes.uv;
      const u0 = col / cols;
      const u1 = (col + 1) / cols;
      // Canvas Y=0 is top, WebGL UV V=1 is top
      const v1 = 1 - row / rows;
      const v0 = 1 - (row + 1) / rows;
      for (let k = 0; k < uv.count; k++) {
        uv.setXY(
          k,
          u0 + uv.getX(k) * (u1 - u0),
          v0 + uv.getY(k) * (v1 - v0)
        );
      }

      _quat.setFromAxisAngle(_yAxis, meta.yaw_rad);
      _mDoor.compose(hingePos, _quat, _scale.set(1, 1, 1));
      _mLocal.makeTranslation(meta.width_m * 0.5, meta.height_m + 0.16, 0);
      _mFinal.multiplyMatrices(_mDoor, _mLocal);
      pGeo.applyMatrix4(_mFinal);
      plaqueGeos.push(pGeo);

      const centerLocal = new THREE.Vector3(meta.width_m * 0.5, leafH * 0.5, 0);
      const centerWorld = centerLocal.applyAxisAngle(_yAxis, meta.yaw_rad).add(hingePos);

      const startOpen = meta.id === "door_palace_main" || meta.id === "F0-002" || meta.id === "door_gym_main";
      const inst: DoorInstance = {
        meta,
        hingePos,
        yaw: meta.yaw_rad,
        leafA,
        leafB,
        centerWorld,
        isOpen: startOpen,
        openProgress: startOpen ? 1 : 0,
      };
      this.doors.push(inst);
      this.writeDoorMatrices(inst);
    }

    this.bodyMesh.instanceMatrix.needsUpdate = true;
    this.stileMesh.instanceMatrix.needsUpdate = true;
    this.handleMesh.instanceMatrix.needsUpdate = true;

    const mergedPlaques = mergeGeometries(plaqueGeos, false);
    plaqueGeos.forEach((g) => g.dispose());
    if (mergedPlaques) {
      const atlasTex = new THREE.CanvasTexture(atlasCanvas);
      atlasTex.colorSpace = THREE.SRGBColorSpace;
      atlasTex.generateMipmaps = true;
      atlasTex.anisotropy = this.maxAnisotropy;
      const plaqueMat = new THREE.MeshStandardMaterial({ map: atlasTex, roughness: 0.4 });
      const plaqueMesh = new THREE.Mesh(mergedPlaques, plaqueMat);
      plaqueMesh.castShadow = false;
      plaqueMesh.receiveShadow = false;
      plaqueMesh.matrixAutoUpdate = false;
      plaqueMesh.updateMatrix();
      this.group.add(plaqueMesh);
    }
  }

  private writeLeafMatrices(doorMatrix: THREE.Matrix4, leaf: LeafSlot, angle: number) {
    if (!this.bodyMesh || !this.stileMesh || !this.handleMesh) return;

    _quat.setFromAxisAngle(_yAxis, angle);
    _mPivot.compose(_pos.set(leaf.pivotOffsetX, 0, 0), _quat, _scale.set(1, 1, 1));
    _mLeaf.multiplyMatrices(doorMatrix, _mPivot);

    // Body
    _mLocal.compose(
      _pos.set(leaf.dir * leaf.w * 0.5, leaf.h * 0.5, 0),
      _quat.identity(),
      _scale.set(leaf.w, leaf.h, LEAF_THICKNESS)
    );
    _mFinal.multiplyMatrices(_mLeaf, _mLocal);
    this.bodyMesh.setMatrixAt(leaf.bodyIdx, _mFinal);

    // Side stiles
    const stileT = LEAF_THICKNESS + 0.012;
    _mLocal.compose(
      _pos.set(leaf.dir * 0.04, leaf.h * 0.5, 0),
      _quat.identity(),
      _scale.set(0.06, leaf.h, stileT)
    );
    _mFinal.multiplyMatrices(_mLeaf, _mLocal);
    this.stileMesh.setMatrixAt(leaf.stileAIdx, _mFinal);

    _mLocal.compose(
      _pos.set(leaf.dir * (leaf.w - 0.04), leaf.h * 0.5, 0),
      _quat.identity(),
      _scale.set(0.06, leaf.h, stileT)
    );
    _mFinal.multiplyMatrices(_mLeaf, _mLocal);
    this.stileMesh.setMatrixAt(leaf.stileBIdx, _mFinal);

    // Brass handle
    _mLocal.compose(
      _pos.set(leaf.dir * (leaf.w - 0.11), 1.05, 0),
      _quat.identity(),
      _scale.set(0.14, 0.03, 0.16)
    );
    _mFinal.multiplyMatrices(_mLeaf, _mLocal);
    this.handleMesh.setMatrixAt(leaf.handleIdx, _mFinal);
  }

  private writeDoorMatrices(d: DoorInstance) {
    _quat.setFromAxisAngle(_yAxis, d.yaw);
    _mDoor.compose(d.hingePos, _quat, _scale.set(1, 1, 1));

    const eased = 1 - Math.pow(1 - d.openProgress, 2.2);
    const swingDir = d.meta.swing === -1 ? 1 : -1;
    const angle = eased * MAX_ANGLE;
    this.writeLeafMatrices(_mDoor, d.leafA, d.leafB ? -angle : swingDir * angle);
    if (d.leafB) {
      this.writeLeafMatrices(_mDoor, d.leafB, angle);
    }
  }

  /** Dynamic solid collision test against closed doors (openProgress < 0.55). */
  public isBlockedByClosedDoor(feetPos: THREE.Vector3, radius: number): boolean {
    for (let i = 0; i < this.doors.length; i++) {
      const d = this.doors[i];
      if (d.openProgress >= 0.55) continue;
      // Vertical overlap check against player capsule [feetPos.y, feetPos.y + 1.75]
      if (feetPos.y + 1.75 < d.hingePos.y || feetPos.y > d.hingePos.y + d.meta.height_m) continue;
      // Quick horizontal distance reject
      const dx = feetPos.x - d.hingePos.x;
      const dz = feetPos.z - d.hingePos.z;
      const maxR = d.meta.width_m + radius + 0.2;
      if (dx * dx + dz * dz > maxR * maxR) continue;
      // Transform player position into door's local hinge frame (X along leaf width, Z perpendicular to leaf)
      const c = Math.cos(-d.yaw);
      const s = Math.sin(-d.yaw);
      const localX = dx * c - dz * s;
      const localZ = dx * s + dz * c;
      if (localX >= -radius * 0.6 && localX <= d.meta.width_m + radius * 0.6 && Math.abs(localZ) <= radius + LEAF_THICKNESS) {
        return true;
      }
    }
    return false;
  }

  public getNearestDoor(playerPos: THREE.Vector3, maxDist = 2.65): DoorInstance | null {
    let best: DoorInstance | null = null;
    let bestDSq = maxDist * maxDist;
    for (let i = 0; i < this.doors.length; i++) {
      const d = this.doors[i];
      if (Math.abs(d.centerWorld.y - playerPos.y) > 1.75) continue;
      const dSq = d.centerWorld.distanceToSquared(playerPos);
      if (dSq < bestDSq) {
        bestDSq = dSq;
        best = d;
      }
    }
    return best;
  }

  public toggleNearest(playerPos: THREE.Vector3): DoorMeta | null {
    const d = this.getNearestDoor(playerPos);
    if (!d) return null;
    d.isOpen = !d.isOpen;
    return d.meta;
  }

  public openAll() {
    for (let i = 0; i < this.doors.length; i++) {
      const d = this.doors[i];
      d.isOpen = true;
      d.openProgress = 1;
      this.writeDoorMatrices(d);
    }
    if (this.bodyMesh && this.stileMesh && this.handleMesh) {
      this.bodyMesh.instanceMatrix.needsUpdate = true;
      this.stileMesh.instanceMatrix.needsUpdate = true;
      this.handleMesh.instanceMatrix.needsUpdate = true;
    }
  }

  public update(dt: number) {
    const speed = 3.2;
    let anyMoved = false;
    for (let i = 0; i < this.doors.length; i++) {
      const d = this.doors[i];
      const target = d.isOpen ? 1 : 0;
      if (d.openProgress === target) continue;

      if (Math.abs(d.openProgress - target) > 0.001) {
        d.openProgress += (target - d.openProgress) * Math.min(1, dt * speed * 2.2);
      } else {
        d.openProgress = target;
      }
      this.writeDoorMatrices(d);
      anyMoved = true;
    }

    if (anyMoved && this.bodyMesh && this.stileMesh && this.handleMesh) {
      this.bodyMesh.instanceMatrix.needsUpdate = true;
      this.stileMesh.instanceMatrix.needsUpdate = true;
      this.handleMesh.instanceMatrix.needsUpdate = true;
    }
  }
}
