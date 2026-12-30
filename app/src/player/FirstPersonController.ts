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
  private readonly _rayDir = new THREE.Vector3();
  private readonly _forward = new THREE.Vector3();
  private readonly _right = new THREE.Vector3();
  private readonly _move = new THREE.Vector3();
  private readonly _move3 = new THREE.Vector3();
  private readonly _lookDir = new THREE.Vector3();
  private readonly _euler = new THREE.Euler(0, 0, 0, "YXZ");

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

  private canMoveHorizontal(from: THREE.Vector3, dx: number, dz: number): boolean {
    const dist = Math.hypot(dx, dz);
    if (dist < 1e-5) return true;
    // 1. Check dynamic closed-door collider at candidate target position
    if (this.doorBlockedFn) {
      this._testPos.set(from.x + dx, from.y, from.z + dz);
      if (this.doorBlockedFn(this._testPos, this.playerRadius)) {
        return false;
      }
    }
    if (!this.colliderMesh) return true;
    const dirX = dx / dist;
    const dirZ = dz / dist;
    this._rayDir.set(dirX, 0, dirZ);
    // Perpendicular shoulder offsets prevent diagonal corner clipping through jambs & thin walls
    const perpX = -dirZ;
    const perpZ = dirX;
    const latOff = this.playerRadius * 0.78;
    for (const hOff of [0.48, 1.32]) {
      for (const side of [0, -latOff, latOff]) {
        this._rayOrigin.set(from.x + perpX * side, from.y + hOff, from.z + perpZ * side);
        this.raycaster.set(this._rayOrigin, this._rayDir);
        this.raycaster.near = 0.01;
        this.raycaster.far = dist + this.playerRadius;
        (this.raycaster as THREE.Raycaster & { firstHitOnly?: boolean }).firstHitOnly = true;
        const hits = this.raycaster.intersectObject(this.colliderMesh, false);
        if (hits.length > 0) {
          return false;
        }
      }
    }
    return true;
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

    // Sliding wall collision (test X and Z independently for smooth wall sliding!)
    let movedX = 0;
    let movedZ = 0;
    if (Math.abs(stepX) > 1e-6 && this.canMoveHorizontal(this.feetPos, stepX, 0)) {
      this.feetPos.x += stepX;
      movedX = stepX;
    }
    if (Math.abs(stepZ) > 1e-6 && this.canMoveHorizontal(this.feetPos, 0, stepZ)) {
      this.feetPos.z += stepZ;
      movedZ = stepZ;
    }
    this.horizontalSpeed = Math.hypot(movedX, movedZ) / Math.max(1e-4, clampedDt);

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
