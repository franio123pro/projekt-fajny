import * as THREE from "three";
import { Sky } from "three/examples/jsm/objects/Sky.js";
import { PalaceTransform, TimePreset, blenderToThree } from "../types";

interface VirtualLight {
  pos: THREE.Vector3;
  color: number;
  baseIntensity: number;
  distance: number;
  decay: number;
  isLantern: boolean;
}

const POINT_LIGHT_POOL_SIZE = 4;

export class LightingSystem {
  private scene: THREE.Scene;
  private renderer: THREE.WebGLRenderer;
  private sky: Sky;
  private sunLight: THREE.DirectionalLight;
  private hemiLight: THREE.HemisphereLight;
  private ambientLight: THREE.AmbientLight;
  private virtualLights: VirtualLight[] = [];
  private lightPool: THREE.PointLight[] = [];
  private pmrem: THREE.PMREMGenerator;
  private envRT: THREE.WebGLRenderTarget | null = null;
  public flashlight: THREE.SpotLight;
  public flashlightOn = false;
  public currentPreset: TimePreset = "noon";

  // Current intensity scaling from time preset
  private interiorScale = 0.72;
  private lanternIntensity = 0.0;

  // Target lighting values smoothly blended between outdoor daylight and sheltered historic interiors
  private outdoorHemi = 0.32;
  private outdoorEnv = 0.62;
  private outdoorExposure = 0.86;
  private indoorFactor = 0.0;

  // Light pool update throttling
  private lastPoolCamPos = new THREE.Vector3(Infinity, Infinity, Infinity);
  private poolAccum = 0;

  constructor(scene: THREE.Scene, renderer: THREE.WebGLRenderer, camera: THREE.PerspectiveCamera, palaceTr: PalaceTransform) {
    this.scene = scene;
    this.renderer = renderer;
    this.pmrem = new THREE.PMREMGenerator(renderer);
    this.pmrem.compileEquirectangularShader();

    // Physical Atmospheric Sky Dome (rendered last so Early-Z skips occluded pixels!)
    this.sky = new Sky();
    this.sky.scale.setScalar(2500);
    this.sky.renderOrder = 10;
    scene.add(this.sky);

    // Directional Sun casting crisp architectural relief shadows (baked once per preset change -> 4K has zero per-frame cost!)
    const shadowRes = Math.min(4096, renderer.capabilities.maxTextureSize || 2048);
    this.sunLight = new THREE.DirectionalLight(0xfff3e0, 2.45);
    this.sunLight.castShadow = true;
    this.sunLight.shadow.mapSize.set(shadowRes, shadowRes);
    this.sunLight.shadow.camera.near = 5;
    this.sunLight.shadow.camera.far = 360;
    const d = 115;
    this.sunLight.shadow.camera.left = -d;
    this.sunLight.shadow.camera.right = d;
    this.sunLight.shadow.camera.top = d;
    this.sunLight.shadow.camera.bottom = -d;
    this.sunLight.shadow.bias = -0.00025;
    this.sunLight.shadow.normalBias = 0.016;
    this.sunLight.shadow.radius = 2.0;
    scene.add(this.sunLight);
    scene.add(this.sunLight.target);

    this.hemiLight = new THREE.HemisphereLight(0x9ec4ef, 0x4c4236, 0.32);
    scene.add(this.hemiLight);

    this.ambientLight = new THREE.AmbientLight(0xfff2dc, 0.03);
    scene.add(this.ambientLight);

    // Player Flashlight attached to camera
    this.flashlight = new THREE.SpotLight(0xfff1d4, 0.0, 28, Math.PI * 0.22, 0.48, 1.6);
    this.flashlight.position.set(0, 0, 0);
    this.flashlight.target.position.set(0, 0, -1);
    camera.add(this.flashlight);
    camera.add(this.flashlight.target);

    // Fixed small pool of real Three.js PointLights (keeps shader NUM_POINT_LIGHTS=4 permanently!)
    for (let i = 0; i < POINT_LIGHT_POOL_SIZE; i++) {
      const pl = new THREE.PointLight(0xffd6a0, 0, 16, 1.8);
      pl.position.set(0, -100, 0);
      this.scene.add(pl);
      this.lightPool.push(pl);
    }

    this.setupInteriorLights(palaceTr);
    this.setPreset("noon");
  }

  private setupInteriorLights(tr: PalaceTransform) {
    const [ox, oy, oz] = tr.origin_world;
    const [vxX, vxY] = tr.vx;
    const [vyX, vyY] = tr.vy;
    const palPt = (u: number, v: number, z: number) =>
      blenderToThree(ox + u * vxX + v * vyX, oy + u * vxY + v * vyY, oz + z);

    // Warm, physically calibrated chandelier lights matching V4 corrected rooms (no washout!)
    const palaceSpots: Array<[number, number, number, number, number]> = [
      [24.8, 8.5, 2.75, 8.5, 13],   // Sień Główna (HALL-0)
      [20.5, 13.4, 7.20, 11.0, 15], // Grand Staircase Turquoise Dome
      [21.2, 12.6, 2.85, 7.0, 12],  // Grand Staircase Lower Steps
      [30.5, 8.6, 2.75, 9.0, 12],   // Pokój Holenderski (Kafle z Delft)
      [37.6, 8.1, 2.75, 8.0, 13],   // Salon Narożny (SAL-E0)
      [19.9, 3.1, 2.75, 8.5, 12],   // Gabinet Dyrektora z Wykuszem
      [14.1, 3.5, 2.75, 7.0, 11],   // Gabinet Zachodni (sufit belkowy)
      [24.9, 2.3, 2.75, 7.5, 11],   // Sień Ogrodowa Delft
      [29.3, 3.3, 2.75, 7.5, 12],   // Sala 5
      [48.2, 2.9, 2.75, 8.5, 13],   // Biblioteka Szkolna
      [46.5, 10.5, 2.75, 11.5, 16], // Wielka Sala Kominkowa z Filarem (KOMINK!)
      [43.8, 24.9, 2.75, 7.5, 13],  // Klatka Schodowa Wsch.
      [45.5, 31.0, 2.75, 7.5, 13],  // Sklepione pokoje NE (14 / SKLEP-E)
      [7.2, 10.8, 2.75, 7.5, 14],   // Skrzydło Zach. Parter (Sala 7)
      [3.0, 15.0, 2.75, 7.5, 14],   // Skrzydło Zach. Parter (SKLEP-W)
      [7.3, 31.3, 2.75, 7.5, 13],   // Skrzydło Zach. Parter (Sala 8)
      [19.9, 3.0, 6.20, 12.5, 16],  // Sala Historyczna (I Piętro — 15 portretów & kominek!)
      [16.5, 8.8, 6.20, 10.5, 18],  // Wielki Hall Piętra (HALL-1)
      [28.5, 8.7, 6.20, 9.0, 15],   // Sala 18
      [36.7, 8.3, 6.20, 8.5, 13],   // Salon Sztukateryjny (Sala 24)
      [46.7, 9.8, 6.20, 8.5, 14],   // Pracownia INF (I Piętro)
      [47.9, 30.8, 6.10, 9.5, 14],  // Pokój Nauczycielski (Piece kaflowe!)
      [3.5, 20.0, 6.10, 8.5, 16],   // Skrzydło Zachodnie I Piętro
      [5.28, 19.9, 9.10, 8.5, 14],  // Poddasze Zachodnie — Sala PODD-14
      [6.90, 25.9, 9.10, 7.5, 12],  // Poddasze Zachodnie — Korytarz PODD-15
      [5.28, 31.4, 9.10, 8.5, 14],  // Poddasze Zachodnie — Sala PODD-18 (owalne okna!)
    ];
    for (const [u, v, z, intensity, dist] of palaceSpots) {
      this.virtualLights.push({
        pos: palPt(u, v, z),
        color: 0xffd6a0,
        baseIntensity: intensity,
        distance: dist,
        decay: 1.85,
        isLantern: false,
      });
    }

    // Campus interior lights (warm, natural contrast, zero white washout!)
    const campusSpots: Array<[number, number, number, number, number]> = [
      [55.6, 56.9, 5.2, 9.5, 26],  // Sala Gimnastyczna SG
      [91.0, -6.5, 4.1, 9.0, 28],  // Stajnia KZ
      [-23.6, 47.9, 3.0, 7.5, 16], // Willa Parter
      [-23.6, 47.9, 6.6, 7.5, 16], // Willa I Piętro
      [-29.7, 84.0, 3.1, 9.0, 20], // Internat Stołówka
    ];
    for (const [x, y, z, intensity, dist] of campusSpots) {
      this.virtualLights.push({
        pos: blenderToThree(x, y, z),
        color: 0xffdfb4,
        baseIntensity: intensity,
        distance: dist,
        decay: 1.75,
        isLantern: false,
      });
    }

    // Outdoor heritage courtyard lanterns (active at golden hour / night)
    for (const [u, v] of [[13, 16], [38, 16], [13, 32], [38, 32]]) {
      this.virtualLights.push({
        pos: palPt(u, v, 3.8),
        color: 0xffb45c,
        baseIntensity: 1.0,
        distance: 22,
        decay: 1.7,
        isLantern: true,
      });
    }
  }

  private buildClampedEnvMap(
    topHex: number,
    midHex: number,
    botHex: number,
    sunDir: THREE.Vector3,
    sunHex: number,
    sunStrength: number
  ) {
    // Rich procedural sky + horizon glow + subtle cloud veil + directional sun highlight + warm ground bounce.
    // Clamped radiance prevents HDR blowout on pale stucco while giving glass windows & metals authentic sky reflections!
    if (this.envRT) this.envRT.dispose();
    const envScene = new THREE.Scene();
    const sphereGeo = new THREE.SphereGeometry(20, 48, 32);
    const pos = sphereGeo.attributes.position;
    const colors = new Float32Array(pos.count * 3);
    const cTop = new THREE.Color(topHex);
    const cMid = new THREE.Color(midHex);
    const cBot = new THREE.Color(botHex);
    const cSun = new THREE.Color(sunHex);
    const cCloud = new THREE.Color(0xffffff);
    const dir = new THREE.Vector3();
    const tmp = new THREE.Color();

    for (let i = 0; i < pos.count; i++) {
      dir.set(pos.getX(i), pos.getY(i), pos.getZ(i)).normalize();
      const y = dir.y;
      if (y >= 0) {
        tmp.copy(cMid).lerp(cTop, Math.pow(y, 0.58));
        // Subtle procedural cumulus cloud veil in upper sky so glass reflections look alive
        const cloudNoise =
          0.5 +
          0.28 * Math.sin(dir.x * 5.2 + dir.z * 3.1) * Math.cos(dir.z * 4.7 - dir.y * 2.4) +
          0.22 * Math.sin(dir.x * 11.3 - dir.z * 8.9);
        const cloudMask = Math.max(0, (cloudNoise - 0.56) * 2.2) * Math.sin(Math.min(1, y * 2.2) * Math.PI * 0.5);
        tmp.lerp(cCloud, Math.min(0.28, cloudMask * 0.28));
      } else {
        tmp.copy(cMid).lerp(cBot, Math.pow(-y, 0.45));
      }

      // Soft directional sun highlight lobe + tight solar glint for glass/copper/slate specular response
      const sunDot = Math.max(0, dir.dot(sunDir));
      const sunHalo = Math.pow(sunDot, 10) * 0.35 * sunStrength;
      const sunDisc = Math.pow(sunDot, 96) * 1.15 * sunStrength;
      tmp.r = Math.min(1.6, tmp.r + cSun.r * (sunHalo + sunDisc));
      tmp.g = Math.min(1.6, tmp.g + cSun.g * (sunHalo + sunDisc));
      tmp.b = Math.min(1.6, tmp.b + cSun.b * (sunHalo + sunDisc));

      colors[i * 3] = tmp.r;
      colors[i * 3 + 1] = tmp.g;
      colors[i * 3 + 2] = tmp.b;
    }
    sphereGeo.setAttribute("color", new THREE.BufferAttribute(colors, 3));
    const mat = new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.BackSide });
    envScene.add(new THREE.Mesh(sphereGeo, mat));
    this.envRT = this.pmrem.fromScene(envScene, 0.025);
    this.scene.environment = this.envRT.texture;
    sphereGeo.dispose();
    mat.dispose();
  }

  public setPreset(preset: TimePreset) {
    this.currentPreset = preset;
    const uniforms = this.sky.material.uniforms;
    let elevation = 36;
    let azimuth = 142;
    let envTop = 0x3b6db3;
    let envMid = 0xa8c6e4;
    let envBot = 0x453d33;
    let envSunHex = 0xfff0d4;
    let envSunStrength = 1.0;

    if (preset === "morning") {
      elevation = 16;
      azimuth = 104;
      uniforms["turbidity"].value = 4.8;
      uniforms["rayleigh"].value = 2.4;
      uniforms["mieCoefficient"].value = 0.006;
      uniforms["mieDirectionalG"].value = 0.82;
      this.sunLight.color.setHex(0xffd6a6);
      this.sunLight.intensity = 2.25;
      this.hemiLight.color.setHex(0x98bce8);
      this.hemiLight.groundColor.setHex(0x463d32);
      this.outdoorHemi = 0.28;
      this.outdoorEnv = 0.52;
      this.outdoorExposure = 0.88;
      this.ambientLight.intensity = 0.03;
      this.scene.fog = new THREE.FogExp2(0xc4d3e3, 0.0011);
      this.interiorScale = 0.75;
      this.lanternIntensity = 0.0;
      envTop = 0x436a9e;
      envMid = 0xb4c2d4;
      envBot = 0x3d352c;
      envSunHex = 0xffcf94;
      envSunStrength = 0.95;
    } else if (preset === "noon") {
      // 36° elevation gives crisp architectural relief shadows on quoins, window reveals, gables & tower!
      elevation = 36;
      azimuth = 142;
      uniforms["turbidity"].value = 3.2;
      uniforms["rayleigh"].value = 1.8;
      uniforms["mieCoefficient"].value = 0.004;
      uniforms["mieDirectionalG"].value = 0.78;
      this.sunLight.color.setHex(0xfff3e0);
      this.sunLight.intensity = 2.45;
      this.hemiLight.color.setHex(0x9ec4ef);
      this.hemiLight.groundColor.setHex(0x4c4236);
      this.outdoorHemi = 0.32;
      this.outdoorEnv = 0.62;
      this.outdoorExposure = 0.86;
      this.ambientLight.intensity = 0.03;
      this.scene.fog = new THREE.FogExp2(0xc8dcf0, 0.00085);
      this.interiorScale = 0.72;
      this.lanternIntensity = 0.0;
      envTop = 0x3b6db3;
      envMid = 0xa8c6e4;
      envBot = 0x453d33;
      envSunHex = 0xfff2da;
      envSunStrength = 1.05;
    } else if (preset === "golden") {
      elevation = 8.5;
      azimuth = 248;
      uniforms["turbidity"].value = 9.0;
      uniforms["rayleigh"].value = 3.4;
      uniforms["mieCoefficient"].value = 0.011;
      uniforms["mieDirectionalG"].value = 0.88;
      this.sunLight.color.setHex(0xff944a);
      this.sunLight.intensity = 2.55;
      this.hemiLight.color.setHex(0xe8a46c);
      this.hemiLight.groundColor.setHex(0x32261e);
      this.outdoorHemi = 0.24;
      this.outdoorEnv = 0.48;
      this.outdoorExposure = 0.90;
      this.ambientLight.intensity = 0.025;
      this.scene.fog = new THREE.FogExp2(0xc99268, 0.0016);
      this.interiorScale = 0.95;
      this.lanternIntensity = 14.0;
      envTop = 0x4f486e;
      envMid = 0xc98254;
      envBot = 0x2b2019;
      envSunHex = 0xff9244;
      envSunStrength = 1.15;
    } else {
      elevation = -4;
      azimuth = 270;
      uniforms["turbidity"].value = 2.0;
      uniforms["rayleigh"].value = 0.4;
      uniforms["mieCoefficient"].value = 0.002;
      uniforms["mieDirectionalG"].value = 0.7;
      this.sunLight.color.setHex(0x5472ad);
      this.sunLight.intensity = 0.35;
      this.hemiLight.color.setHex(0x1b2b4a);
      this.hemiLight.groundColor.setHex(0x0f1218);
      this.outdoorHemi = 0.20;
      this.outdoorEnv = 0.22;
      this.outdoorExposure = 0.92;
      this.ambientLight.intensity = 0.03;
      this.scene.fog = new THREE.FogExp2(0x0e1420, 0.0022);
      this.interiorScale = 1.25;
      this.lanternIntensity = 24.0;
      envTop = 0x101d38;
      envMid = 0x1c2c46;
      envBot = 0x0c0f15;
      envSunHex = 0x6b89c4;
      envSunStrength = 0.25;
    }

    const phi = THREE.MathUtils.degToRad(90 - elevation);
    const theta = THREE.MathUtils.degToRad(azimuth);
    const sunDir = new THREE.Vector3().setFromSphericalCoords(1, phi, theta);
    uniforms["sunPosition"].value.copy(sunDir);
    this.sunLight.position.copy(sunDir).multiplyScalar(140);
    this.sunLight.target.position.set(0, 4, 0);

    this.buildClampedEnvMap(envTop, envMid, envBot, sunDir, envSunHex, envSunStrength);

    // Re-bake static sun shadow map once when sun angle changes
    this.renderer.shadowMap.needsUpdate = true;

    // Force immediate refresh of pooled point light intensities
    this.lastPoolCamPos.set(Infinity, Infinity, Infinity);
    this.applyCurrentBlend();
  }

  /** Assigns the 4 nearest active virtual lights to the fixed WebGL PointLight pool. */
  public forceUpdatePool(camPos: THREE.Vector3) {
    this.lastPoolCamPos.copy(camPos);
    this.poolAccum = 0;

    // Select top POINT_LIGHT_POOL_SIZE closest active lights without sorting the whole array
    const bestIdx: number[] = [];
    const bestDistSq: number[] = [];

    for (let i = 0; i < this.virtualLights.length; i++) {
      const vl = this.virtualLights[i];
      const intensity = vl.isLantern ? this.lanternIntensity : vl.baseIntensity * this.interiorScale;
      if (intensity <= 0.01) continue;

      const dx = vl.pos.x - camPos.x;
      const dy = (vl.pos.y - camPos.y) * 2.2; // Bias strongly toward same floor!
      const dz = vl.pos.z - camPos.z;
      const dSq = dx * dx + dy * dy + dz * dz;
      const maxRange = vl.distance + 18;
      if (dSq > maxRange * maxRange) continue;

      let insertAt = bestIdx.length;
      for (let k = 0; k < bestIdx.length; k++) {
        if (dSq < bestDistSq[k]) {
          insertAt = k;
          break;
        }
      }
      if (insertAt < POINT_LIGHT_POOL_SIZE) {
        bestIdx.splice(insertAt, 0, i);
        bestDistSq.splice(insertAt, 0, dSq);
        if (bestIdx.length > POINT_LIGHT_POOL_SIZE) {
          bestIdx.pop();
          bestDistSq.pop();
        }
      }
    }

    for (let slot = 0; slot < POINT_LIGHT_POOL_SIZE; slot++) {
      const pl = this.lightPool[slot];
      if (slot < bestIdx.length) {
        const vl = this.virtualLights[bestIdx[slot]];
        pl.position.copy(vl.pos);
        pl.color.setHex(vl.color);
        pl.distance = vl.distance;
        pl.decay = vl.decay;
        pl.intensity = vl.isLantern ? this.lanternIntensity : vl.baseIntensity * this.interiorScale;
      } else {
        pl.intensity = 0;
      }
    }
  }

  /** Smoothly damp skylight IBL & boost interior chandelier readability when stepping indoors! */
  public updateEnvironment(isIndoors: boolean, dt: number, camPos?: THREE.Vector3) {
    const target = isIndoors ? 1.0 : 0.0;
    if (Math.abs(target - this.indoorFactor) > 1e-4) {
      this.indoorFactor += (target - this.indoorFactor) * Math.min(1.0, dt * 4.5);
      if (Math.abs(target - this.indoorFactor) <= 1e-4) this.indoorFactor = target;
      this.applyCurrentBlend();
    }

    if (camPos) {
      this.poolAccum += dt;
      if (this.poolAccum >= 0.15 && camPos.distanceToSquared(this.lastPoolCamPos) > 0.25) {
        this.forceUpdatePool(camPos);
      } else if (this.lastPoolCamPos.x === Infinity) {
        this.forceUpdatePool(camPos);
      }
    }
  }

  private applyCurrentBlend() {
    const f = this.indoorFactor;
    this.scene.environmentIntensity = THREE.MathUtils.lerp(this.outdoorEnv, 0.12, f);
    this.hemiLight.intensity = THREE.MathUtils.lerp(this.outdoorHemi, 0.14, f);
    this.renderer.toneMappingExposure = THREE.MathUtils.lerp(this.outdoorExposure, 0.88, f);
  }

  public toggleFlashlight(): boolean {
    this.flashlightOn = !this.flashlightOn;
    this.flashlight.intensity = this.flashlightOn ? 22.0 : 0.0;
    return this.flashlightOn;
  }
}
