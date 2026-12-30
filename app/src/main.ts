import "./style.css";
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { DRACOLoader } from "three/examples/jsm/loaders/DRACOLoader.js";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { MeshBVH, acceleratedRaycast } from "three-mesh-bvh";

import { DoorMeta, RoomNode, RoomsGraph, TimePreset, blenderToThree, threeToBlender } from "./types";
import { LightingSystem } from "./world/LightingSystem";
import { InteractiveDoors } from "./world/InteractiveDoors";
import { FirstPersonController } from "./player/FirstPersonController";
import { HudManager } from "./ui/HudManager";
import { AmbientAudio } from "./audio/AmbientAudio";
import { loadInstancedParkTrees } from "./world/InstancedParkTrees";
import { ConfidenceOverlay } from "./world/ConfidenceOverlay";

// Accelerate Three.js raycasting with three-mesh-bvh!
THREE.Mesh.prototype.raycast = acceleratedRaycast;

const loadingBar = document.getElementById("loading-bar")!;
const loadingStatus = document.getElementById("loading-status")!;
const loadingOverlay = document.getElementById("loading-overlay")!;

function setProgress(pct: number, msg: string) {
  loadingBar.style.width = `${Math.min(100, pct)}%`;
  loadingStatus.textContent = msg;
}

interface TourStop {
  roomId: string;
  label: string;
  dwellSec: number;
}

const GUIDED_TOURS: Record<string, { title: string; stops: TourStop[] }> = {
  tour1: {
    title: "Trasa TikTok 1 (Parter Pałacu)",
    stops: [
      { roomId: "ext_courtyard", label: "Dziedziniec Pałacowy", dwellSec: 3.5 },
      { roomId: "palac_g_sien", label: "Sień Główna (HALL-0)", dwellSec: 3.5 },
      { roomId: "palac_g_delft", label: "Pokój Holenderski — Błękitna Laguna", dwellSec: 4.0 },
      { roomId: "palac_g_sala_kominkowa", label: "Wielka Sala Kominkowa (KOMINK)", dwellSec: 4.0 },
      { roomId: "palac_g_klatka_glowna", label: "Reprezentacyjna Klatka Schodowa", dwellSec: 3.5 },
    ],
  },
  tour2: {
    title: "Trasa TikTok 2 (I Piętro, Poddasze, Wieża i Willa)",
    stops: [
      { roomId: "palac_f1_historyczna", label: "Sala Historyczna (15 portretów)", dwellSec: 4.0 },
      { roomId: "palac_f1_nauczycielski", label: "Pokój Nauczycielski (piece kaflowe)", dwellSec: 3.5 },
      { roomId: "palac_f2_podd18", label: "Poddasze Zachodnie (Sala komputerowa)", dwellSec: 3.5 },
      { roomId: "palac_tower_top", label: "Taras Widokowy Wieży (+27,7 m)", dwellSec: 4.0 },
      { roomId: "willa_w11", label: "Willa Pałacowa (NID 1:1)", dwellSec: 3.5 },
    ],
  },
};

async function bootstrap() {
  setProgress(8, "Wczytywanie grafu pomieszczeń 1:1...");
  const [graphRes, palDoorsRes, campDoorsRes] = await Promise.all([
    fetch("./data/rooms_graph.json"),
    fetch("./models/palace_doors.json"),
    fetch("./models/campus_doors.json"),
  ]);
  const graph: RoomsGraph = await graphRes.json();
  const palaceDoors: DoorMeta[] = await palDoorsRes.json();
  const campusDoors: DoorMeta[] = await campDoorsRes.json();

  // Initialize High-Craft Three.js Renderer
  const rootEl = document.getElementById("canvas-root")!;
  const maxPixelRatio = Math.min(window.devicePixelRatio || 1, 2.0);
  let currentPixelRatio = maxPixelRatio;
  const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: "high-performance" });
  renderer.setSize(window.innerWidth, window.innerHeight);
  renderer.setPixelRatio(currentPixelRatio);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.autoUpdate = false;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 0.86;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  rootEl.appendChild(renderer.domElement);

  const maxAnisotropy = Math.min(renderer.capabilities.getMaxAnisotropy(), 16);

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(68, window.innerWidth / window.innerHeight, 0.12, 1200);
  scene.add(camera);

  const lighting = new LightingSystem(scene, renderer, camera, graph.palace_transform);
  const doors = new InteractiveDoors(scene, maxAnisotropy);
  doors.loadDoors([...palaceDoors, ...campusDoors]);
  const confidenceOverlay = new ConfidenceOverlay(scene, graph);

  const audio = new AmbientAudio();
  const controller = new FirstPersonController(camera, renderer.domElement);
  controller.setDoorCollisionCheck((feetPos, radius) => doors.isBlockedByClosedDoor(feetPos, radius));

  // Draco + WebP GLB Loader + Texture Loader for Cycles AO Lightmaps
  const loader = new GLTFLoader();
  const dracoLoader = new DRACOLoader();
  dracoLoader.setDecoderPath("./draco/");
  loader.setDRACOLoader(dracoLoader);
  const texLoader = new THREE.TextureLoader();

  interface ModSpec {
    key: string;
    file: string;
    label: string;
    collide: boolean;
    visible?: boolean;
    castShadow: boolean;
    receiveShadow: boolean;
    aoLightmap?: string;
  }

  // Phase 1 (Immediate Courtyard & Campus Playability)
  const phase1Modules: ModSpec[] = [
    { key: "terrain", file: "./models/terrain_surroundings.glb", label: "Teren NMT LiDAR + Ortofotomapa 2025", collide: true, visible: true, castShadow: false, receiveShadow: true },
    { key: "palace_collider", file: "./models/palace_collider.glb", label: "Kolizje Pałacu + Wieży 1:1", collide: true, visible: false, castShadow: false, receiveShadow: false },
    { key: "campus_collider", file: "./models/campus_collider.glb", label: "Kolizje Kampusu + Willi 1:1", collide: true, visible: false, castShadow: false, receiveShadow: false },
    { key: "exterior", file: "./models/palace_exterior.glb", label: "Bryła Pałacu i Wieży (29,62 m)", collide: false, visible: true, castShadow: true, receiveShadow: true },
    { key: "campus", file: "./models/campus_buildings.glb", label: "Willa, SG, Stajnia, Internat, Pawilon", collide: false, visible: true, castShadow: true, receiveShadow: true },
  ];

  // Phase 2 (Chunked Per-Floor Interiors + Cycles-baked UV1 AO Lightmaps, streamed smoothly in parallel)
  const phase2Modules: ModSpec[] = [
    { key: "interiors_f0", file: "./models/palace_interiors_f0.glb", label: "Wnętrza Parteru + Lightmap AO", collide: false, visible: true, castShadow: false, receiveShadow: true, aoLightmap: "./models/lightmap_f0.webp" },
    { key: "interiors_f1", file: "./models/palace_interiors_f1.glb", label: "Wnętrza I Piętra + Lightmap AO", collide: false, visible: true, castShadow: false, receiveShadow: true, aoLightmap: "./models/lightmap_f1.webp" },
    { key: "interiors_f2", file: "./models/palace_interiors_f2.glb", label: "Wnętrza Poddasza (II p.) + Lightmap AO", collide: false, visible: true, castShadow: false, receiveShadow: true, aoLightmap: "./models/lightmap_f2.webp" },
  ];

  const moduleMeshes: Record<string, THREE.Mesh[]> = {};
  const colliderGeos: THREE.BufferGeometry[] = [];
  let loadedCount = 0;

  const applyAnisotropy = (mat: THREE.Material) => {
    const std = mat as THREE.MeshStandardMaterial;
    for (const tex of [std.map, std.normalMap, std.roughnessMap, std.metalnessMap, std.aoMap, std.emissiveMap]) {
      if (tex) {
        tex.anisotropy = maxAnisotropy;
        tex.needsUpdate = true;
      }
    }
  };

  const attachLoadedModule = (mod: ModSpec, gltfScene: THREE.Group, aoTex: THREE.Texture | null) => {
    gltfScene.updateMatrixWorld(true);
    const meshes: THREE.Mesh[] = [];
    const processedMats = new Set<THREE.Material>();

    gltfScene.traverse((obj) => {
      obj.matrixAutoUpdate = false;
      if ((obj as THREE.Mesh).isMesh) {
        const mesh = obj as THREE.Mesh;
        const mats = Array.isArray(mesh.material) ? mesh.material : [mesh.material];
        let isGlassMesh = false;

        // Ensure uv1 exists for Cycles aoMap if baked lightmap is provided
        if (aoTex && !mesh.geometry.getAttribute("uv1") && mesh.geometry.getAttribute("uv")) {
          mesh.geometry.setAttribute("uv1", mesh.geometry.getAttribute("uv"));
        }

        for (const m of mats) {
          if (!m) continue;
          const std = m as THREE.MeshStandardMaterial;
          const nameLower = (m.name || "").toLowerCase();
          const isGlass = nameLower.includes("glass") || m.transparent === true;
          if (isGlass) isGlassMesh = true;

          if (!processedMats.has(m)) {
            processedMats.add(m);
            applyAnisotropy(m);

            if (std.isMeshStandardMaterial) {
              if (aoTex && !isGlass) {
                std.aoMap = aoTex;
                std.aoMapIntensity = 0.85;
                std.needsUpdate = true;
              }
              if (isGlass) {
                std.envMapIntensity = 2.4;
                std.roughness = Math.min(std.roughness, 0.08);
                std.depthWrite = false;
              } else if (
                nameLower.includes("copper") ||
                nameLower.includes("iron") ||
                nameLower.includes("brass") ||
                nameLower.includes("zinc") ||
                std.metalness >= 0.5
              ) {
                std.envMapIntensity = 1.35;
              } else {
                std.envMapIntensity = 1.0;
              }
              if (!isGlass && mod.castShadow) {
                std.shadowSide = THREE.FrontSide;
              }
            }
          }
        }

        mesh.castShadow = mod.castShadow && !isGlassMesh;
        mesh.receiveShadow = mod.receiveShadow;
        meshes.push(mesh);

        if (mod.collide && !isGlassMesh) {
          const cloned = mesh.geometry.clone();
          cloned.applyMatrix4(mesh.matrixWorld);
          const posOnly = new THREE.BufferGeometry();
          posOnly.setAttribute("position", cloned.getAttribute("position"));
          if (cloned.index) posOnly.setIndex(cloned.index);
          const nonIndexed = posOnly.index ? posOnly.toNonIndexed() : posOnly;
          colliderGeos.push(nonIndexed);
          cloned.dispose();
        }
      }
    });

    moduleMeshes[mod.key] = meshes;
    if (mod.visible !== false) {
      scene.add(gltfScene);
    }
  };

  setProgress(15, "Wczytywanie bryły kampusu, kolizji 1:1 i instancjonowanego parku...");
  const [phase1Results, treeMeshes] = await Promise.all([
    Promise.all(
      phase1Modules.map(async (mod) => {
        const gltf = await loader.loadAsync(mod.file);
        loadedCount++;
        setProgress(15 + (loadedCount / phase1Modules.length) * 60, `Wczytano: ${mod.label}`);
        return { mod, gltf };
      })
    ),
    loadInstancedParkTrees(scene, maxAnisotropy),
  ]);

  for (const { mod, gltf } of phase1Results) {
    attachLoadedModule(mod, gltf.scene, null);
  }
  moduleMeshes["trees"] = treeMeshes as unknown as THREE.Mesh[];

  // Build BVH collision index immediately from Phase 1 colliders (terrain + palace_collider + campus_collider)
  setProgress(82, "Budowanie przestrzennego indeksu kolizji 1:1 (Capsule BVH)...");
  await new Promise((r) => setTimeout(r, 20));
  if (colliderGeos.length > 0) {
    const merged = mergeGeometries(colliderGeos, false);
    if (merged) {
      const bvh = new MeshBVH(merged, { maxLeafTris: 12 });
      const colliderMesh = new THREE.Mesh(merged, new THREE.MeshBasicMaterial({ visible: false, side: THREE.DoubleSide }));
      controller.setCollider(colliderMesh, bvh);
    }
    colliderGeos.forEach((g) => g.dispose());
  }

  // Stream Phase 2 per-floor interiors + Cycles AO lightmaps asynchronously!
  let interiorsReady = false;
  const phase2Promise = Promise.all(
    phase2Modules.map(async (mod) => {
      const [gltf, aoTex] = await Promise.all([
        loader.loadAsync(mod.file),
        mod.aoLightmap
          ? texLoader.loadAsync(mod.aoLightmap).then((t) => {
              t.flipY = false;
              t.colorSpace = THREE.NoColorSpace;
              t.anisotropy = maxAnisotropy;
              return t;
            })
          : Promise.resolve(null),
      ]);
      attachLoadedModule(mod, gltf.scene, aoTex);
    })
  ).then(() => {
    interiorsReady = true;
    dracoLoader.dispose();
    renderer.shadowMap.needsUpdate = true;
  });

  // Front-to-back render ordering for Early-Z hardware depth rejection
  let lastOrderIndoors: boolean | null = null;
  const applyRenderOrder = (indoors: boolean) => {
    if (lastOrderIndoors === indoors) return;
    lastOrderIndoors = indoors;
    const order: Record<string, number> = indoors
      ? { interiors_f0: 1, interiors_f1: 1, interiors_f2: 1, exterior: 2, terrain: 3, campus: 4, trees: 5 }
      : { exterior: 1, campus: 2, trees: 3, terrain: 4, interiors_f0: 5, interiors_f1: 5, interiors_f2: 5 };
    for (const [key, ro] of Object.entries(order)) {
      const list = moduleMeshes[key];
      if (!list) continue;
      for (let i = 0; i < list.length; i++) list[i].renderOrder = ro;
    }
  };
  applyRenderOrder(false);
  renderer.shadowMap.needsUpdate = true;

  // Bind HUD mode button references
  const btnWalk = document.getElementById("btn-walk")!;
  const btnFly = document.getElementById("btn-fly")!;
  const btnFlash = document.getElementById("btn-flashlight")!;
  const btnAudio = document.getElementById("btn-audio")!;
  const btnConf = document.getElementById("btn-confidence")!;
  const btnTour1 = document.getElementById("btn-tour-1")!;
  const btnTour2 = document.getElementById("btn-tour-2")!;
  const tourBanner = document.getElementById("tour-banner")!;
  const tourLabel = document.getElementById("tour-label")!;
  const btnStopTour = document.getElementById("btn-stop-tour")!;

  const updateModeButtons = () => {
    btnWalk.classList.toggle("active", !controller.flyMode);
    btnFly.classList.toggle("active", controller.flyMode);
  };

  // Guided Tour state
  let activeTourKey: string | null = null;
  let tourIdx = 0;
  let tourTimer = 0;

  const stopTour = () => {
    activeTourKey = null;
    tourBanner.classList.add("hidden");
    btnTour1.classList.remove("active");
    btnTour2.classList.remove("active");
  };

  const tr = graph.palace_transform;
  const palPt = (u: number, v: number, z: number) =>
    blenderToThree(
      tr.origin_world[0] + u * tr.vx[0] + v * tr.vy[0],
      tr.origin_world[1] + u * tr.vx[1] + v * tr.vy[1],
      tr.origin_world[2] + z
    );

  const teleportToRoom = (room: RoomNode) => {
    let spawn = blenderToThree(...room.world_spawn);
    const [bx, by, bz] = room.world_spawn;
    let look: THREE.Vector3;
    if (room.id === "ext_courtyard") {
      spawn = palPt(29.0, 35.5, 0.05);
      look = palPt(19.5, 8.0, 10.2);
    } else if (room.id === "ext_main_gate") {
      look = blenderToThree(2, 8, 7.0);
    } else if (room.id === "palac_g_sien") {
      look = palPt(21.2, 12.2, 2.2);
    } else if (room.id === "palac_g_klatka_glowna") {
      look = palPt(20.5, 12.5, 7.2);
    } else if (room.id === "palac_g_delft") {
      look = palPt(32.2, 6.8, 1.8);
    } else if (room.id === "palac_g_sala_kominkowa") {
      look = palPt(42.5, 11.2, 1.8);
    } else if (room.id === "palac_g_gabinet_wykusz") {
      look = palPt(21.5, 5.2, 1.9);
    } else if (room.id === "palac_f1_historyczna") {
      look = palPt(24.5, 5.0, 5.2);
    } else if (room.id === "palac_f1_nauczycielski") {
      look = palPt(42.5, 29.0, 5.0);
    } else if (room.id === "sg_main") {
      look = blenderToThree(bx + 3.0, by - 12.0, bz + 2.8);
    } else if (room.id === "kz_stajnia") {
      spawn = blenderToThree(bx - 16.0, by + 3.8, bz + 0.78);
      look = blenderToThree(bx + 15.0, by - 3.5, bz + 2.5);
    } else if (room.id === "palac_tower_top") {
      look = blenderToThree(12.0, 22.0, 12.0);
    } else {
      look = spawn.clone().add(new THREE.Vector3(0, 1.65, -4.0));
    }
    controller.setFlyMode(false);
    updateModeButtons();
    controller.teleport(spawn, look);
    lighting.forceUpdatePool(controller.getPositionRef());
  };

  const startTour = (key: string) => {
    const t = GUIDED_TOURS[key];
    if (!t) return;
    activeTourKey = key;
    tourIdx = 0;
    tourTimer = 0;
    btnTour1.classList.toggle("active", key === "tour1");
    btnTour2.classList.toggle("active", key === "tour2");
    tourBanner.classList.remove("hidden");
    const first = graph.rooms.find((r) => r.id === t.stops[0].roomId);
    if (first) teleportToRoom(first);
    tourLabel.textContent = `🎬 ${t.title} — [1/${t.stops.length}] ${t.stops[0].label}`;
  };

  const hud = new HudManager(graph, (room) => {
    stopTour();
    teleportToRoom(room);
  });

  // Initial spawn: Palace Courtyard
  const courtyardRoom = graph.rooms.find((r) => r.id === "ext_courtyard") || graph.rooms[0];
  teleportToRoom(courtyardRoom);

  btnWalk.addEventListener("click", () => { stopTour(); controller.setFlyMode(false); updateModeButtons(); });
  btnFly.addEventListener("click", () => { stopTour(); controller.setFlyMode(true); updateModeButtons(); });
  btnFlash.addEventListener("click", () => {
    const on = lighting.toggleFlashlight();
    btnFlash.classList.toggle("active", on);
  });
  btnAudio.addEventListener("click", () => {
    const on = audio.toggle();
    btnAudio.textContent = on ? "🔊 U" : "🔇 U";
    btnAudio.classList.toggle("active", on);
  });
  btnConf.addEventListener("click", () => {
    const on = confidenceOverlay.toggle();
    btnConf.classList.toggle("active", on);
  });
  btnTour1.addEventListener("click", () => (activeTourKey === "tour1" ? stopTour() : startTour("tour1")));
  btnTour2.addEventListener("click", () => (activeTourKey === "tour2" ? stopTour() : startTour("tour2")));
  btnStopTour.addEventListener("click", () => stopTour());

  document.querySelectorAll(".time-btn[data-preset]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const p = btn.getAttribute("data-preset") as TimePreset;
      lighting.setPreset(p);
      document.querySelectorAll(".time-btn[data-preset]").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
    });
  });

  renderer.domElement.addEventListener("click", () => {
    if (!hud.isMapOpen) {
      stopTour();
      controller.requestLock();
    }
  });

  window.addEventListener("keydown", (e) => {
    if (document.activeElement?.tagName === "INPUT") return;
    if (e.code === "KeyM" || e.code === "Tab") {
      e.preventDefault();
      hud.toggleMap();
    } else if (e.code === "Escape") {
      if (activeTourKey) stopTour();
      if (hud.isMapOpen) hud.setMapOpen(false);
    } else if (e.code === "KeyV") {
      stopTour();
      controller.setFlyMode(!controller.flyMode);
      updateModeButtons();
    } else if (e.code === "KeyF") {
      const on = lighting.toggleFlashlight();
      btnFlash.classList.toggle("active", on);
    } else if (e.code === "KeyU") {
      const on = audio.toggle();
      btnAudio.textContent = on ? "🔊 U" : "🔇 U";
      btnAudio.classList.toggle("active", on);
    } else if (e.code === "KeyO") {
      const on = confidenceOverlay.toggle();
      btnConf.classList.toggle("active", on);
    } else if (e.code === "KeyI") {
      hud.toggleInspector();
    } else if (e.code === "KeyE") {
      const toggled = doors.toggleNearest(controller.getPosition());
      if (toggled) audio.playDoorSound();
    } else if (e.code === "Digit1") {
      lighting.setPreset("morning");
    } else if (e.code === "Digit2") {
      lighting.setPreset("noon");
    } else if (e.code === "Digit3") {
      lighting.setPreset("golden");
    } else if (e.code === "Digit4") {
      lighting.setPreset("night");
    }
  });

  window.addEventListener("resize", () => {
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(window.innerWidth, window.innerHeight);
  });

  // Expose verification & automated walkability API on window
  (window as unknown as Record<string, unknown>).__krzyzowiceApp = {
    graph,
    waitInteriors: () => phase2Promise,
    setTimePreset: (p: TimePreset) => lighting.setPreset(p),
    toggleConfidenceOverlay: (v?: boolean) => {
      const next = v !== undefined ? v : !confidenceOverlay.visible;
      confidenceOverlay.setVisible(next);
      btnConf.classList.toggle("active", next);
      return next;
    },
    startTour: (key: string) => startTour(key),
    stopTour: () => stopTour(),
    teleportRoomId: (id: string) => {
      const r = graph.rooms.find((rm) => rm.id === id);
      if (r) teleportToRoom(r);
      return Boolean(r);
    },
    setCameraBlender: (posB: [number, number, number], lookB: [number, number, number]) => {
      controller.setCameraExact(blenderToThree(...posB), blenderToThree(...lookB));
      lighting.forceUpdatePool(controller.getPositionRef());
    },
    openAllDoors: () => doors.openAll(),
    walkSegmentBlender: (startB: [number, number, number], endB: [number, number, number], maxSteps = 120) => {
      controller.setFlyMode(false);
      const s3 = blenderToThree(...startB);
      const e3 = blenderToThree(...endB);
      controller.teleport(s3, new THREE.Vector3(e3.x, e3.y + 1.65, e3.z));
      for (let i = 0; i < maxSteps; i++) {
        const cur = controller.getFeetPosition();
        const dx = e3.x - cur.x;
        const dz = e3.z - cur.z;
        const rem = Math.hypot(dx, dz);
        if (rem < 0.28) break;
        const step = Math.min(0.14, rem);
        controller.stepHorizontal((dx / rem) * step, (dz / rem) * step);
        controller.update(0.03);
      }
      const fin = threeToBlender(controller.getFeetPosition());
      const dist2d = Math.hypot(fin[0] - endB[0], fin[1] - endB[1]);
      return { finalBlender: fin, dist2d, reached: dist2d < 0.75 };
    },
    toggleMap: (open?: boolean) => hud.setMapOpen(open ?? !hud.isMapOpen),
    getStats: () => ({
      rooms: graph.rooms.length,
      doors: palaceDoors.length + campusDoors.length,
      triangles: renderer.info.render.triangles,
      drawCalls: renderer.info.render.calls,
      fps: Math.round(smoothFps),
      pixelRatio: currentPixelRatio,
      interiorsReady,
      ready: true,
    }),
  };

  setProgress(100, "Gotowe! Wnętrza pięter doczytują się w tle...");
  setTimeout(() => {
    loadingOverlay.style.opacity = "0";
    setTimeout(() => loadingOverlay.classList.add("hidden"), 420);
  }, 180);

  // Main Animation Loop
  let lastT = performance.now();
  let smoothFps = 60;
  let hudAccum = 0;
  let perfAccum = 0;
  let lastRoom: RoomNode | null = courtyardRoom;

  function animate(now: number) {
    requestAnimationFrame(animate);
    const rawDt = (now - lastT) / 1000;
    lastT = now;
    if (rawDt > 0 && rawDt < 0.5) {
      smoothFps = smoothFps * 0.92 + (1 / rawDt) * 0.08;
    }
    const dt = Math.min(0.05, Math.max(0, rawDt));

    // Advance Guided Tour if active
    if (activeTourKey) {
      const tour = GUIDED_TOURS[activeTourKey];
      if (tour) {
        tourTimer += dt;
        const curStop = tour.stops[tourIdx];
        if (tourTimer >= curStop.dwellSec) {
          tourTimer = 0;
          tourIdx = (tourIdx + 1) % tour.stops.length;
          const nextStop = tour.stops[tourIdx];
          const nextRoom = graph.rooms.find((r) => r.id === nextStop.roomId);
          if (nextRoom) teleportToRoom(nextRoom);
          tourLabel.textContent = `🎬 ${tour.title} — [${tourIdx + 1}/${tour.stops.length}] ${nextStop.label}`;
        }
      }
    }

    controller.update(dt);
    doors.update(dt);

    const pos = controller.getPositionRef();
    const nearDoor = doors.getNearestDoor(pos);
    hud.setDoorPrompt(nearDoor ? nearDoor.meta.label : null);

    hudAccum += dt;
    if (hudAccum >= 0.12) {
      hudAccum = 0;
      lastRoom = hud.updateTelemetryAndRoom(pos, controller.getYaw(), smoothFps);
    }

    // Gentle adaptive resolution scaling
    perfAccum += dt;
    if (perfAccum >= 1.2) {
      perfAccum = 0;
      if (smoothFps < 26 && currentPixelRatio > 0.75) {
        currentPixelRatio = Math.max(0.75, +(currentPixelRatio - 0.15).toFixed(2));
        renderer.setPixelRatio(currentPixelRatio);
      } else if (smoothFps > 52 && currentPixelRatio < maxPixelRatio) {
        currentPixelRatio = Math.min(maxPixelRatio, +(currentPixelRatio + 0.1).toFixed(2));
        renderer.setPixelRatio(currentPixelRatio);
      }
    }

    const indoors = lastRoom ? lastRoom.building !== "exterior" && lastRoom.id !== "palac_tower_top" : false;
    applyRenderOrder(indoors);
    lighting.updateEnvironment(indoors, dt, pos);
    audio.updateFootsteps(dt, controller.getHorizontalSpeed(), indoors);

    renderer.render(scene, camera);
  }
  requestAnimationFrame(animate);
}

bootstrap().catch((err) => {
  console.error("Bootstrap error:", err);
  loadingStatus.textContent = `Błąd ładowania sceny 3D: ${err?.message || err}`;
});
