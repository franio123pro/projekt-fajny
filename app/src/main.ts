import "./style.css";
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { MeshBVH, acceleratedRaycast } from "three-mesh-bvh";

import { DoorMeta, RoomNode, RoomsGraph, TimePreset, blenderToThree } from "./types";
import { LightingSystem } from "./world/LightingSystem";
import { InteractiveDoors } from "./world/InteractiveDoors";
import { FirstPersonController } from "./player/FirstPersonController";
import { HudManager } from "./ui/HudManager";
import { AmbientAudio } from "./audio/AmbientAudio";

// Accelerate Three.js raycasting with three-mesh-bvh!
THREE.Mesh.prototype.raycast = acceleratedRaycast;

const loadingBar = document.getElementById("loading-bar")!;
const loadingStatus = document.getElementById("loading-status")!;
const loadingOverlay = document.getElementById("loading-overlay")!;

function setProgress(pct: number, msg: string) {
  loadingBar.style.width = `${Math.min(100, pct)}%`;
  loadingStatus.textContent = msg;
}

async function bootstrap() {
  setProgress(8, "Wczytywanie grafu pomieszczeń (61 stref 1:200, 26 sal)...");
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
  const maxPixelRatio = Math.min(window.devicePixelRatio || 1, 1.25);
  let currentPixelRatio = maxPixelRatio;
  const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: "high-performance" });
  renderer.setSize(window.innerWidth, window.innerHeight);
  renderer.setPixelRatio(currentPixelRatio);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.autoUpdate = false;
  renderer.shadowMap.type = THREE.PCFShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 0.68;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  rootEl.appendChild(renderer.domElement);

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(68, window.innerWidth / window.innerHeight, 0.12, 1200);
  scene.add(camera);

  const lighting = new LightingSystem(scene, renderer, camera, graph.palace_transform);
  const doors = new InteractiveDoors(scene);
  doors.loadDoors([...palaceDoors, ...campusDoors]);

  const audio = new AmbientAudio();
  const controller = new FirstPersonController(camera, renderer.domElement);

  // Load Modular Blender 5.3 GLB Scenes
  const loader = new GLTFLoader();
  const modules: Array<{
    key: string;
    file: string;
    label: string;
    collide: boolean;
    castShadow: boolean;
    receiveShadow: boolean;
    frontSideOnly?: boolean;
  }> = [
    { key: "terrain", file: "./models/terrain_surroundings.glb", label: "Teren NMT LiDAR + Ortofotomapa 2025 + Otoczenie 2026", collide: true, castShadow: false, receiveShadow: true },
    { key: "exterior", file: "./models/palace_exterior.glb", label: "Bryła 1:1 Pałacu i Wieży Neogotyckiej (29,86 m)", collide: true, castShadow: true, receiveShadow: true },
    { key: "interiors", file: "./models/palace_interiors.glb", label: "Wnętrza Pałacu (Kafle z Delft, Schody, Sala Historyczna, Sale)", collide: true, castShadow: false, receiveShadow: false },
    { key: "campus", file: "./models/campus_buildings.glb", label: "Willa, Sala Gimnastyczna SG, Stajnia KZ, Internat i Oficyny", collide: true, castShadow: true, receiveShadow: true },
    { key: "trees", file: "./models/park_trees.glb", label: "514 rzeczywistych drzew zabytkowego parku z LiDARu", collide: false, castShadow: true, receiveShadow: true, frontSideOnly: true },
  ];

  const moduleMeshes: Record<string, THREE.Mesh[]> = {};
  const colliderGeos: THREE.BufferGeometry[] = [];
  let loadedCount = 0;

  for (const mod of modules) {
    setProgress(15 + (loadedCount / modules.length) * 70, `Wczytywanie: ${mod.label}...`);
    const gltf = await loader.loadAsync(mod.file);
    gltf.scene.updateMatrixWorld(true);
    const meshes: THREE.Mesh[] = [];
    gltf.scene.traverse((obj) => {
      obj.matrixAutoUpdate = false;
      if ((obj as THREE.Mesh).isMesh) {
        const mesh = obj as THREE.Mesh;
        const mat = mesh.material as THREE.MeshStandardMaterial;
        const isGlass = mat?.name?.includes("Glass") || mat?.transparent === true;
        mesh.castShadow = mod.castShadow && !isGlass;
        mesh.receiveShadow = mod.receiveShadow;
        if (mod.frontSideOnly && mat && !isGlass) {
          mat.side = THREE.FrontSide;
        }
        meshes.push(mesh);

        if (mod.collide && !isGlass) {
          const cloned = mesh.geometry.clone();
          cloned.applyMatrix4(mesh.matrixWorld);
          // Strip non-position attributes before merging into pure collision BVH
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
    scene.add(gltf.scene);
    loadedCount++;
  }

  // Front-to-back render ordering for Early-Z hardware depth rejection
  let lastOrderIndoors: boolean | null = null;
  const applyRenderOrder = (indoors: boolean) => {
    if (lastOrderIndoors === indoors) return;
    lastOrderIndoors = indoors;
    const order: Record<string, number> = indoors
      ? { interiors: 1, exterior: 2, terrain: 3, campus: 4, trees: 5 }
      : { exterior: 1, campus: 2, trees: 3, terrain: 4, interiors: 5 };
    for (const [key, ro] of Object.entries(order)) {
      const list = moduleMeshes[key];
      if (!list) continue;
      for (let i = 0; i < list.length; i++) list[i].renderOrder = ro;
    }
  };
  applyRenderOrder(false);

  // Bake static sun shadow map once after all world geometry is loaded
  renderer.shadowMap.needsUpdate = true;

  setProgress(90, "Budowanie przestrzennego indeksu kolizji 1:1 (BVH)...");
  await new Promise((r) => setTimeout(r, 30));
  if (colliderGeos.length > 0) {
    const merged = mergeGeometries(colliderGeos, false);
    if (merged) {
      const bvh = new MeshBVH(merged, { maxLeafTris: 12 });
      const colliderMesh = new THREE.Mesh(merged, new THREE.MeshBasicMaterial({ visible: false }));
      controller.setCollider(colliderMesh, bvh);
    }
    colliderGeos.forEach((g) => g.dispose());
  }

  // Bind HUD mode button references BEFORE teleportToRoom uses updateModeButtons
  const btnWalk = document.getElementById("btn-walk")!;
  const btnFly = document.getElementById("btn-fly")!;
  const btnFlash = document.getElementById("btn-flashlight")!;
  const btnAudio = document.getElementById("btn-audio")!;

  const updateModeButtons = () => {
    btnWalk.classList.toggle("active", !controller.flyMode);
    btnFly.classList.toggle("active", controller.flyMode);
  };

  // Teleport helper facing each room's iconic architectural focal point on guaranteed clear floor!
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
      // Grand establishing view framing the entire Horseshoe Palace + Domed Staircase Turret + Two-Tone 29.86m Tower!
      spawn = palPt(29.0, 35.5, 0.05);
      look = palPt(19.5, 8.0, 10.2);
    } else if (room.id === "ext_main_gate") {
      look = blenderToThree(2, 8, 7.0);
    } else if (room.id === "palac_g_sien") {
      // Sień Główna (HALL-0): clear marble checker floor looking West-North toward dark oak wainscoting & Grand Staircase!
      spawn = palPt(26.8, 9.0, 0.38);
      look = palPt(21.2, 12.6, 2.5);
    } else if (room.id === "palac_g_klatka_glowna") {
      // Grand Marble Staircase mid-landing looking straight UP at the unobstructed TURQUOISE-AND-GOLD RIBBED HALF-DOME!
      spawn = palPt(20.6, 14.9, 2.30);
      look = palPt(20.6, 12.2, 7.6);
    } else if (room.id === "palac_g_delft") {
      // Pokój Holenderski (DELFT, u=28.2..33.6): clear parquet beside table looking at Delft fireplace, gilt mirror & stucco!
      spawn = palPt(29.0, 7.2, 0.38);
      look = palPt(33.2, 6.8, 2.0);
    } else if (room.id === "palac_g_sala_kominkowa") {
      // Wielka Sala Kominkowa (KOMINK, East Wing): looking past the central pillar straight at the REAL stone fireplace!
      spawn = palPt(48.0, 14.0, 0.38);
      look = palPt(41.2, 11.5, 2.0);
    } else if (room.id === "palac_g_gabinet_wykusz") {
      spawn = palPt(18.0, 2.0, 0.38);
      look = palPt(21.5, 5.6, 2.1);
    } else if (room.id === "palac_f1_historyczna") {
      // Sala Historyczna (u=14.4..26.8): frames REAL 15 Polish Kings Portrait Gallery + Marbled Fireplace + Rococo Stucco!
      spawn = palPt(21.2, 1.6, 4.18);
      look = palPt(25.2, 5.2, 5.9);
    } else if (room.id === "palac_f1_nauczycielski") {
      // Pokój Nauczycielski (PN): looking at the TWO green-glazed historic cylindrical tiled stoves!
      spawn = palPt(45.8, 33.2, 4.18);
      look = palPt(42.0, 28.4, 5.8);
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

  const hud = new HudManager(graph, teleportToRoom);

  // Initial spawn: Palace Courtyard facing the magnificent Horseshoe Facade & 29.86m Red-Brick Tower!
  const courtyardRoom = graph.rooms.find((r) => r.id === "ext_courtyard") || graph.rooms[0];
  teleportToRoom(courtyardRoom);

  btnWalk.addEventListener("click", () => { controller.setFlyMode(false); updateModeButtons(); });
  btnFly.addEventListener("click", () => { controller.setFlyMode(true); updateModeButtons(); });
  btnFlash.addEventListener("click", () => {
    const on = lighting.toggleFlashlight();
    btnFlash.classList.toggle("active", on);
  });
  btnAudio.addEventListener("click", () => {
    const on = audio.toggle();
    btnAudio.textContent = on ? "🔊 U" : "🔇 U";
    btnAudio.classList.toggle("active", on);
  });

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
      controller.requestLock();
    }
  });

  window.addEventListener("keydown", (e) => {
    if (document.activeElement?.tagName === "INPUT") return;
    if (e.code === "KeyM" || e.code === "Tab") {
      e.preventDefault();
      hud.toggleMap();
    } else if (e.code === "Escape" && hud.isMapOpen) {
      hud.setMapOpen(false);
    } else if (e.code === "KeyV") {
      controller.setFlyMode(!controller.flyMode);
      updateModeButtons();
    } else if (e.code === "KeyF") {
      const on = lighting.toggleFlashlight();
      btnFlash.classList.toggle("active", on);
    } else if (e.code === "KeyU") {
      const on = audio.toggle();
      btnAudio.textContent = on ? "🔊 U" : "🔇 U";
      btnAudio.classList.toggle("active", on);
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

  // Expose verification API on window for automated camera-matching & walkthrough checks (Phase 6!)
  (window as unknown as Record<string, unknown>).__krzyzowiceApp = {
    graph,
    setTimePreset: (p: TimePreset) => lighting.setPreset(p),
    teleportRoomId: (id: string) => {
      const r = graph.rooms.find((rm) => rm.id === id);
      if (r) teleportToRoom(r);
      return Boolean(r);
    },
    setCameraBlender: (posB: [number, number, number], lookB: [number, number, number]) => {
      controller.setCameraExact(blenderToThree(...posB), blenderToThree(...lookB));
      lighting.forceUpdatePool(controller.getPositionRef());
    },
    toggleMap: (open?: boolean) => hud.setMapOpen(open ?? !hud.isMapOpen),
    getStats: () => ({
      rooms: graph.rooms.length,
      doors: palaceDoors.length + campusDoors.length,
      triangles: renderer.info.render.triangles,
      drawCalls: renderer.info.render.calls,
      fps: Math.round(smoothFps),
      pixelRatio: currentPixelRatio,
      ready: true,
    }),
  };

  setProgress(100, "Gotowe! Miłego zwiedzania Zespołu Pałacowo-Parkowego w Krzyżowicach.");
  setTimeout(() => {
    loadingOverlay.style.opacity = "0";
    setTimeout(() => loadingOverlay.classList.add("hidden"), 450);
  }, 250);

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

    // Gentle adaptive resolution scaling to guarantee >= 20 FPS on high-DPI / integrated GPUs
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
