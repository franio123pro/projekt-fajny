import * as THREE from "three";
import { MeshBVH } from "three-mesh-bvh";

export class FirstPersonController {
  public camera: THREE.PerspectiveCamera;
  public domElement: HTMLElement;
  public flyMode = false;
  public isPointerLocked = false;

  // 1:1 Human physical proportions (USTALENIA.md / PLAN_BUDOWY_BLENDER.md)
  public readonly eyeHeightStand = 1.65;
  public readonly eyeHeightCrouch = 1.15;
  public readonly playerRadius = 0.22;
  public readonly maxStepHeight = 0.32;

  private feetPos = new THREE.Vector3(10, 0.35, -30);
  private velocityY = 0;
  private yaw = 0;
  private pitch = 0;
  private keys = new Set<string>();
  private grounded = false;
  private currentEyeHeight = 1.65;
  private horizontalSpeed = 0;

  private colliderMesh: THREE.Mesh | null = null;
  private bvh: MeshBVH | null = null;
  private doorBlockedFn: ((feetPos: THREE.Vector3, radius: number) => boolean) | null = null;
  private raycaster = new THREE.Raycaster();
  private readonly _testPos = new THREE.Vector3();

  // Reusable scratch objects (zero per-frame GC allocations)
  private readonly _down = new THREE.Vector3(0, -1, 0);
  private readonly _rayOrigin = new THREE.Vector3();
  private readonly _forward = new THREE.Vector3();
  private readonly _right = new THREE.Vector3();
  private readonly _move = new THREE.Vector3();
  private readonly _move3 = new THREE.Vector3();
  private readonly _lookDir = new THREE.Vector3();
  private readonly _euler = new THREE.Euler(0, 0, 0, "YXZ");
  private readonly _capBox = new THREE.Box3();
  private readonly _triClosest = new THREE.Vector3();
  private readonly _triNormal = new THREE.Vector3();
  private readonly _capSample = new THREE.Vector3();
  private readonly _pushVec = new THREE.Vector3();

  constructor(camera: THREE.PerspectiveCamera, domElement: HTMLElement) {
    this.camera = camera;
    this.domElement = domElement;
    this.camera.rotation.order = "YXZ";
    this.bindEvents();
  }

  public setCollider(mesh: THREE.Mesh, bvh: MeshBVH) {
    this.colliderMesh = mesh;
    this.bvh = bvh;
    (mesh.geometry as THREE.BufferGeometry & { boundsTree?: MeshBVH }).boundsTree = bvh;
  }

  public setDoorCollisionCheck(fn: (feetPos: THREE.Vector3, radius: number) => boolean) {
    this.doorBlockedFn = fn;
  }

  private bindEvents() {
    window.addEventListener("keydown", (e) => {
      if (document.activeElement?.tagName === "INPUT") return;
      this.keys.add(e.code);
    });
    window.addEventListener("keyup", (e) => {
      this.keys.delete(e.code);
    });
    window.addEventListener("blur", () => this.keys.clear());

    document.addEventListener("pointerlockchange", () => {
      this.isPointerLocked = document.pointerLockElement === this.domElement;
      const ch = document.getElementById("crosshair");
      if (ch) ch.classList.toggle("hidden", !this.isPointerLocked);
    });

    document.addEventListener("mousemove", (e) => {
      if (!this.isPointerLocked) return;
      const sens = 0.0021;
      this.yaw -= e.movementX * sens;
      this.pitch = THREE.MathUtils.clamp(this.pitch - e.movementY * sens, -Math.PI * 0.47, Math.PI * 0.47);
    });

    // Also allow drag-look when not pointer locked (super handy for inspecting or headless/browser preview!)
    let dragging = false;
    let lastX = 0;
    let lastY = 0;
    this.domElement.addEventListener("mousedown", (e) => {
      if (e.button === 0 && !this.isPointerLocked) {
        dragging = true;
        lastX = e.clientX;
        lastY = e.clientY;
      }
    });
    window.addEventListener("mouseup", () => { dragging = false; });
    window.addEventListener("mousemove", (e) => {
      if (!dragging || this.isPointerLocked) return;
      this.yaw -= (e.clientX - lastX) * 0.004;
      this.pitch = THREE.MathUtils.clamp(this.pitch - (e.clientY - lastY) * 0.004, -Math.PI * 0.47, Math.PI * 0.47);
      lastX = e.clientX;
      lastY = e.clientY;
    });
  }

  public requestLock() {
    if (!this.isPointerLocked) {
      this.domElement.requestPointerLock?.();
    }
  }

  public setFlyMode(enabled: boolean) {
    this.flyMode = enabled;
    this.velocityY = 0;
  }

  public teleport(feetPosition: THREE.Vector3, lookAtTarget?: THREE.Vector3) {
    this.feetPos.copy(feetPosition);
    this.velocityY = 0;
    this.grounded = false;
    // Snap cleanly onto floor right below spawn if in walk mode and collider exists
    if (!this.flyMode && this.colliderMesh) {
      const floorY = this.probeFloor(this.feetPos.x, this.feetPos.y + 1.2, this.feetPos.z, 3.0);
      if (floorY !== null) {
        this.feetPos.y = floorY;
        this.grounded = true;
      }
    }
    if (lookAtTarget) {
      const eye = new THREE.Vector3(this.feetPos.x, this.feetPos.y + this.eyeHeightStand, this.feetPos.z);
      const dir = lookAtTarget.clone().sub(eye).normalize();
      this.yaw = Math.atan2(-dir.x, -dir.z);
      this.pitch = Math.asin(THREE.MathUtils.clamp(dir.y, -0.98, 0.98));
    }
    this.applyCamera();
  }

  public setCameraExact(pos: THREE.Vector3, lookAt: THREE.Vector3) {
    this.flyMode = true;
    this.feetPos.set(pos.x, pos.y - this.eyeHeightStand, pos.z);
    const dir = lookAt.clone().sub(pos).normalize();
    this.yaw = Math.atan2(-dir.x, -dir.z);
    this.pitch = Math.asin(THREE.MathUtils.clamp(dir.y, -0.98, 0.98));
    this.applyCamera();
  }

  public getPosition(): THREE.Vector3 {
    return this.camera.position.clone();
  }

  public getPositionRef(): THREE.Vector3 {
    return this.camera.position;
  }

  public getFeetPosition(): THREE.Vector3 {
    return this.feetPos.clone();
  }

  public getYaw(): number {
    return this.yaw;
  }

  public getHorizontalSpeed(): number {
    return this.horizontalSpeed;
  }

  private probeFloor(x: number, fromY: number, z: number, maxDist: number): number | null {
    if (!this.colliderMesh) return null;
    this._rayOrigin.set(x, fromY, z);
    this.raycaster.set(this._rayOrigin, this._down);
    this.raycaster.near = 0.01;
    this.raycaster.far = maxDist;
    (this.raycaster as THREE.Raycaster & { firstHitOnly?: boolean }).firstHitOnly = true;
    const hits = this.raycaster.intersectObject(this.colliderMesh, false);
    if (hits.length > 0) {
      return hits[0].point.y;
    }
    return null;
  }

  /**
   * True Capsule-vs-BVH shapecast horizontal wall depenetration.
   * Starts the capsule bottom at `feetPos.y + maxStepHeight + radius` so stairs and low thresholds
   * are smoothly climbed by the vertical floor probe, while walls, door jambs, and columns slide cleanly!
   */
  private resolveCapsuleHorizontal(pos: THREE.Vector3): void {
    if (!this.bvh) return;
    const r = this.playerRadius;
    const yBot = pos.y + this.maxStepHeight + 0.16;
    const yTop = pos.y + this.currentEyeHeight - 0.08;
    const yMid = 0.5 * (yBot + yTop);

    for (let iter = 0; iter < 3; iter++) {
      this._capBox.min.set(pos.x - r - 0.02, yBot - r, pos.z - r - 0.02);
      this._capBox.max.set(pos.x + r + 0.02, yTop + r, pos.z + r + 0.02);

      let maxPen = 0;
      this._pushVec.set(0, 0, 0);

      this.bvh.shapecast({
        intersectsBounds: (box) => box.intersectsBox(this._capBox),
        intersectsTriangle: (tri) => {
          tri.getNormal(this._triNormal);
          // Ignore floors, ceilings & walkable ramps (handled by vertical floor probe)
          if (Math.abs(this._triNormal.y) > 0.62) return false;

          // Sample 3 vertical points along the capsule axis (knee, waist, head)
          for (const sy of [yBot, yMid, yTop]) {
            this._capSample.set(pos.x, sy, pos.z);
            tri.closestPointToPoint(this._capSample, this._triClosest);
            const dx = this._capSample.x - this._triClosest.x;
            const dz = this._capSample.z - this._triClosest.z;
            const dy = this._capSample.y - this._triClosest.y;
            const dSq = dx * dx + dy * dy + dz * dz;
            if (dSq < r * r && dSq > 1e-10) {
              const d = Math.sqrt(dSq);
              const pen = r - d;
              if (pen > maxPen) {
                maxPen = pen;
                const hLen = Math.hypot(dx, dz);
                if (hLen > 1e-5) {
                  this._pushVec.set((dx / hLen) * (pen + 0.002), 0, (dz / hLen) * (pen + 0.002));
                }
              }
            }
          }
          return false;
        },
      });

      if (maxPen > 1e-4) {
        pos.x += this._pushVec.x;
        pos.z += this._pushVec.z;
      } else {
        break;
      }
    }
  }

  /**
   * Programmatic single-step walk helper (shared by automated Playwright walkability QA & Guided Tours).
   */
  public stepHorizontal(stepX: number, stepZ: number): boolean {
    const startX = this.feetPos.x;
    const startZ = this.feetPos.z;
    const prevX = startX;
    const prevZ = startZ;

    // Check dynamic closed-door blocker before moving
    if (this.doorBlockedFn) {
      this._testPos.set(startX + stepX, this.feetPos.y, startZ + stepZ);
      if (this.doorBlockedFn(this._testPos, this.playerRadius)) {
        // Allow sliding along whichever axis is unblocked by the door
        const tryX = !this.doorBlockedFn(this._testPos.set(startX + stepX, this.feetPos.y, startZ), this.playerRadius);
        const tryZ = !this.doorBlockedFn(this._testPos.set(startX, this.feetPos.y, startZ + stepZ), this.playerRadius);
        if (tryX) this.feetPos.x += stepX;
        if (tryZ) this.feetPos.z += stepZ;
      } else {
        this.feetPos.x += stepX;
        this.feetPos.z += stepZ;
      }
    } else {
      this.feetPos.x += stepX;
      this.feetPos.z += stepZ;
    }

    // Resolve capsule-vs-BVH wall depenetration (smooth sliding along any wall angle!)
    this.resolveCapsuleHorizontal(this.feetPos);

    // Ensure depenetration never pushed us into a closed door
    if (this.doorBlockedFn && this.doorBlockedFn(this.feetPos, this.playerRadius)) {
      this.feetPos.x = prevX;
      this.feetPos.z = prevZ;
    }
    return Math.hypot(this.feetPos.x - prevX, this.feetPos.z - prevZ) > 1e-5;
  }

  public update(dt: number) {
    const clampedDt = Math.min(dt, 0.05);
    const sinY = Math.sin(this.yaw);
    const cosY = Math.cos(this.yaw);
    this._forward.set(-sinY, 0, -cosY);
    this._right.set(cosY, 0, -sinY);

    const move = this._move.set(0, 0, 0);
    if (this.keys.has("KeyW") || this.keys.has("ArrowUp")) move.add(this._forward);
    if (this.keys.has("KeyS") || this.keys.has("ArrowDown")) move.sub(this._forward);
    if (this.keys.has("KeyD") || this.keys.has("ArrowRight")) move.add(this._right);
    if (this.keys.has("KeyA") || this.keys.has("ArrowLeft")) move.sub(this._right);
    if (move.lengthSq() > 0) move.normalize();

    const sprint = this.keys.has("ShiftLeft") || this.keys.has("ShiftRight");
    const crouch = this.keys.has("ControlLeft") || this.keys.has("ControlRight") || this.keys.has("KeyC");

    if (this.flyMode) {
      const flySpeed = sprint ? 22.0 : 8.5;
      this._euler.set(this.pitch, this.yaw, 0, "YXZ");
      const lookDir = this._lookDir.set(0, 0, -1).applyEuler(this._euler);
      const move3 = this._move3.set(0, 0, 0);
      if (this.keys.has("KeyW") || this.keys.has("ArrowUp")) move3.add(lookDir);
      if (this.keys.has("KeyS") || this.keys.has("ArrowDown")) move3.sub(lookDir);
      if (this.keys.has("KeyD") || this.keys.has("ArrowRight")) move3.add(this._right);
      if (this.keys.has("KeyA") || this.keys.has("ArrowLeft")) move3.sub(this._right);
      if (this.keys.has("Space") || this.keys.has("KeyQ")) move3.y += 1;
      if (crouch) move3.y -= 1;
      if (move3.lengthSq() > 0) move3.normalize();
      this.feetPos.addScaledVector(move3, flySpeed * clampedDt);
      this.horizontalSpeed = 0;
      this.applyCamera();
      return;
    }

    // Walk / Sprint / Crouch physics
    const targetEye = crouch ? this.eyeHeightCrouch : this.eyeHeightStand;
    this.currentEyeHeight += (targetEye - this.currentEyeHeight) * Math.min(1, clampedDt * 12);

    const speed = crouch ? 1.1 : (sprint ? 5.2 : 2.1);
    const stepX = move.x * speed * clampedDt;
    const stepZ = move.z * speed * clampedDt;

    // Swept Capsule-vs-BVH smooth wall sliding (sub-stepped for fast sprinting!)
    const prevX = this.feetPos.x;
    const prevZ = this.feetPos.z;
    const totalDist = Math.hypot(stepX, stepZ);
    if (totalDist > 1e-6) {
      const subSteps = Math.max(1, Math.ceil(totalDist / (this.playerRadius * 0.45)));
      const sx = stepX / subSteps;
      const sz = stepZ / subSteps;
      for (let s = 0; s < subSteps; s++) {
        this.stepHorizontal(sx, sz);
      }
    }
    this.horizontalSpeed = Math.hypot(this.feetPos.x - prevX, this.feetPos.z - prevZ) / Math.max(1e-4, clampedDt);

    // Jump
    if (this.grounded && this.keys.has("Space")) {
      this.velocityY = 4.2;
      this.grounded = false;
    }

    // Gravity + Smooth Stair Step-Up via BVH Floor Probe
    const probeFromY = this.feetPos.y + this.maxStepHeight + 0.25;
    const floorY = this.probeFloor(this.feetPos.x, probeFromY, this.feetPos.z, 4.5);

    this.velocityY -= 13.5 * clampedDt;
    const nextY = this.feetPos.y + this.velocityY * clampedDt;

    if (floorY !== null && nextY <= floorY + 0.04 && floorY - this.feetPos.y <= this.maxStepHeight + 0.06) {
      // Smoothly climb stairs or stay locked to slopes
      this.feetPos.y = THREE.MathUtils.lerp(this.feetPos.y, floorY, Math.min(1, clampedDt * 24));
      if (Math.abs(this.feetPos.y - floorY) < 0.015) this.feetPos.y = floorY;
      this.velocityY = 0;
      this.grounded = true;
    } else {
      this.feetPos.y = nextY;
      this.grounded = false;
      // Safety net: never fall below terrain void
      if (this.feetPos.y < -6.0) {
        const rescueY = this.probeFloor(this.feetPos.x, 40.0, this.feetPos.z, 60.0);
        this.feetPos.y = rescueY !== null ? rescueY + 0.2 : 0.5;
        this.velocityY = 0;
      }
    }

    this.applyCamera();
  }

  private applyCamera() {
    this.camera.position.set(this.feetPos.x, this.feetPos.y + this.currentEyeHeight, this.feetPos.z);
    this.camera.rotation.y = this.yaw;
    this.camera.rotation.x = this.pitch;
  }
}
