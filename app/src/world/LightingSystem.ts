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
  private outdoorHemi = 0.34;
  private outdoorEnv = 0.22;
  private outdoorExposure = 0.70;
  private indoorFactor = 0.0;

  // Light pool update throttling
  private lastPoolCamPos = new THREE.Vector3(Infinity, Infinity, Infinity);
  private poolAccum = 0;

  constructor(scene: THREE.Scene, renderer: THREE.WebGLRenderer, camera: THREE.PerspectiveCamera, palaceTr: PalaceTransform) {
    this.scene = scene;
    this.renderer = renderer;
    this.pmrem = new THREE.PMREMGenerator(renderer);

    // Physical Atmospheric Sky Dome (rendered last so Early-Z skips occluded pixels!)
    this.sky = new Sky();
    this.sky.scale.setScalar(2500);
    this.sky.renderOrder = 10;
    scene.add(this.sky);

    // Directional Sun casting crisp architectural relief shadows (baked on preset change!)
    this.sunLight = new THREE.DirectionalLight(0xfff1dc, 1.65);
    this.sunLight.castShadow = true;
    this.sunLight.shadow.mapSize.set(2048, 2048);
    this.sunLight.shadow.camera.near = 5;
    this.sunLight.shadow.camera.far = 360;
    const d = 115;
    this.sunLight.shadow.camera.left = -d;
    this.sunLight.shadow.camera.right = d;
    this.sunLight.shadow.camera.top = d;
    this.sunLight.shadow.camera.bottom = -d;
    this.sunLight.shadow.bias = -0.0005;
    this.sunLight.shadow.normalBias = 0.03;
    scene.add(this.sunLight);
    scene.add(this.sunLight.target);

    this.hemiLight = new THREE.HemisphereLight(0xaac8eb, 0x453d32, 0.34);
    scene.add(this.hemiLight);

    this.ambientLight = new THREE.AmbientLight(0xfff2dc, 0.08);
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

    // Warm, physically calibrated chandelier lights matching EVERY major room on page_23 & page_25 (no washout!)
    const palaceSpots: Array<[number, number, number, number, number]> = [
      [25.3, 9.1, 3.1, 8.5, 13],   // Sień Główna (HALL-0)
      [20.6, 13.4, 7.6, 11.0, 15], // Grand Staircase Turquoise Dome
      [21.6, 12.6, 3.2, 7.0, 12],  // Grand Staircase Lower Steps
      [30.9, 9.1, 3.1, 9.0, 12],   // Pokój Holenderski (Kafle z Delft)
      [37.0, 9.1, 3.1, 8.0, 13],   // Salon Narożny (SAL-E0)
      [19.8, 3.1, 3.1, 8.5, 12],   // Gabinet Dyrektora z Wykuszem
      [13.4, 3.1, 3.1, 7.0, 11],   // Gabinet Zachodni (sufit belkowy)
      [24.9, 3.1, 3.1, 7.5, 11],   // Sień Ogrodowa Delft
      [30.6, 3.1, 3.1, 7.5, 12],   // Sala 5
      [45.8, 3.3, 3.1, 8.5, 13],   // Biblioteka Szkolna
      [45.8, 11.5, 3.1, 11.5, 16], // Wielka Sala Kominkowa z Filarem (KOMINK!)
      [45.8, 25.0, 3.1, 7.5, 13],  // Klatka Schodowa Wsch.
      [45.8, 31.5, 3.1, 7.5, 13],  // Sklepione pokoje NE (14 / SKLEP-E)
      [5.2, 12.0, 3.1, 7.5, 14],   // Skrzydło Zach. Parter (Sala 7)
      [5.2, 22.0, 3.1, 7.5, 14],   // Skrzydło Zach. Parter (Sklepione)
      [5.2, 32.0, 3.1, 7.5, 13],   // Skrzydło Zach. Parter (Sala 8)
      [20.6, 3.2, 6.8, 12.5, 16],  // Sala Historyczna (I Piętro — 15 portretów & kominek!)
      [19.5, 9.1, 6.8, 10.5, 18],  // Wielki Hall Piętra (HALL-1)
      [36.8, 9.1, 6.8, 8.5, 13],   // Salon Sztukateryjny (Sala 24)
      [45.8, 10.0, 6.8, 8.5, 14],  // Pracownia INF (I Piętro)
      [45.8, 31.2, 6.8, 9.5, 14],  // Pokój Nauczycielski (Piece kaflowe!)
      [5.2, 20.0, 6.8, 8.5, 16],   // Skrzydło Zachodnie I Piętro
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

  private buildClampedEnvMap(topHex: number, midHex: number, botHex: number) {
    // Soft clamped hemisphere environment (radiance <= 0.55) prevents HDR Sky cubemap blowout indoors & on plaster!
    if (this.envRT) this.envRT.dispose();
    const envScene = new THREE.Scene();
    const sphereGeo = new THREE.SphereGeometry(20, 24, 16);
    const pos = sphereGeo.attributes.position;
    const colors = new Float32Array(pos.count * 3);
    const cTop = new THREE.Color(topHex);
    const cMid = new THREE.Color(midHex);
    const cBot = new THREE.Color(botHex);
    const tmp = new THREE.Color();

    for (let i = 0; i < pos.count; i++) {
      const y = pos.getY(i) / 20.0; // -1..+1
      if (y >= 0) {
        tmp.copy(cMid).lerp(cTop, Math.pow(y, 0.7));
      } else {
        tmp.copy(cMid).lerp(cBot, Math.pow(-y, 0.7));
      }
      colors[i * 3] = tmp.r;
      colors[i * 3 + 1] = tmp.g;
      colors[i * 3 + 2] = tmp.b;
    }
    sphereGeo.setAttribute("color", new THREE.BufferAttribute(colors, 3));
    const mat = new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.BackSide });
    envScene.add(new THREE.Mesh(sphereGeo, mat));
    this.envRT = this.pmrem.fromScene(envScene, 0.04);
    this.scene.environment = this.envRT.texture;
    sphereGeo.dispose();
    mat.dispose();
  }

  public setPreset(preset: TimePreset) {
    this.currentPreset = preset;
    const uniforms = this.sky.material.uniforms;
    let elevation = 36;
    let azimuth = 142;

    if (preset === "morning") {
      elevation = 16;
      azimuth = 104;
      uniforms["turbidity"].value = 4.8;
      uniforms["rayleigh"].value = 2.4;
      uniforms["mieCoefficient"].value = 0.006;
      uniforms["mieDirectionalG"].value = 0.82;
      this.sunLight.color.setHex(0xffd2a0);
      this.sunLight.intensity = 1.55;
      this.hemiLight.color.setHex(0x98bce8);
      this.hemiLight.groundColor.setHex(0x40382e);
      this.outdoorHemi = 0.30;
      this.outdoorEnv = 0.18;
      this.outdoorExposure = 0.70;
      this.ambientLight.intensity = 0.07;
      this.scene.fog = new THREE.FogExp2(0xc4d3e3, 0.0014);
      this.interiorScale = 0.75;
      this.lanternIntensity = 0.0;
      this.buildClampedEnvMap(0x4b6e99, 0x869eb8, 0x302b24);
    } else if (preset === "noon") {
      // 36° elevation gives crisp architectural relief shadows on quoins, window reveals, gables & tower!
      elevation = 36;
      azimuth = 142;
      uniforms["turbidity"].value = 3.2;
      uniforms["rayleigh"].value = 1.8;
      uniforms["mieCoefficient"].value = 0.004;
      uniforms["mieDirectionalG"].value = 0.78;
      this.sunLight.color.setHex(0xfff1dc);
      this.sunLight.intensity = 1.65;
      this.hemiLight.color.setHex(0xa2c4ea);
      this.hemiLight.groundColor.setHex(0x463e34);
      this.outdoorHemi = 0.34;
      this.outdoorEnv = 0.20;
      this.outdoorExposure = 0.68;
      this.ambientLight.intensity = 0.07;
      this.scene.fog = new THREE.FogExp2(0xc8dcf0, 0.0010);
      this.interiorScale = 0.72;
      this.lanternIntensity = 0.0;
      this.buildClampedEnvMap(0x4872a8, 0x8ba8c4, 0x342f28);
    } else if (preset === "golden") {
      elevation = 8.5;
      azimuth = 248;
      uniforms["turbidity"].value = 9.0;
      uniforms["rayleigh"].value = 3.4;
      uniforms["mieCoefficient"].value = 0.011;
      uniforms["mieDirectionalG"].value = 0.88;
      this.sunLight.color.setHex(0xff8e42);
      this.sunLight.intensity = 1.75;
      this.hemiLight.color.setHex(0xe8a46c);
      this.hemiLight.groundColor.setHex(0x2e231c);
      this.outdoorHemi = 0.26;
      this.outdoorEnv = 0.16;
      this.outdoorExposure = 0.74;
      this.ambientLight.intensity = 0.06;
      this.scene.fog = new THREE.FogExp2(0xc99268, 0.0019);
      this.interiorScale = 0.95;
      this.lanternIntensity = 14.0;
      this.buildClampedEnvMap(0x5a4c6e, 0xb8764a, 0x261d17);
    } else {
      elevation = -4;
      azimuth = 270;
      uniforms["turbidity"].value = 2.0;
      uniforms["rayleigh"].value = 0.4;
      uniforms["mieCoefficient"].value = 0.002;
      uniforms["mieDirectionalG"].value = 0.7;
      this.sunLight.color.setHex(0x5472ad);
      this.sunLight.intensity = 0.28;
      this.hemiLight.color.setHex(0x1b2b4a);
      this.hemiLight.groundColor.setHex(0x0f1218);
      this.outdoorHemi = 0.22;
      this.outdoorEnv = 0.10;
      this.outdoorExposure = 0.84;
      this.ambientLight.intensity = 0.05;
      this.scene.fog = new THREE.FogExp2(0x0e1420, 0.0024);
      this.interiorScale = 1.25;
      this.lanternIntensity = 24.0;
      this.buildClampedEnvMap(0x0e192e, 0x18253a, 0x0b0e14);
    }

    const phi = THREE.MathUtils.degToRad(90 - elevation);
    const theta = THREE.MathUtils.degToRad(azimuth);
    const sunDir = new THREE.Vector3().setFromSphericalCoords(1, phi, theta);
    uniforms["sunPosition"].value.copy(sunDir);
    this.sunLight.position.copy(sunDir).multiplyScalar(140);
    this.sunLight.target.position.set(0, 4, 0);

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
    this.scene.environmentIntensity = THREE.MathUtils.lerp(this.outdoorEnv, 0.05, f);
    this.hemiLight.intensity = THREE.MathUtils.lerp(this.outdoorHemi, 0.14, f);
    this.renderer.toneMappingExposure = THREE.MathUtils.lerp(this.outdoorExposure, 0.82, f);
  }

  public toggleFlashlight(): boolean {
    this.flashlightOn = !this.flashlightOn;
    this.flashlight.intensity = this.flashlightOn ? 22.0 : 0.0;
    return this.flashlightOn;
  }
}
