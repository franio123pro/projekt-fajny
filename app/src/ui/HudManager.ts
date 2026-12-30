import * as THREE from "three";
import { RoomNode, RoomsGraph, blenderToThree, threeToBlender } from "../types";

type MapLayer = "orto" | "bp0" | "bp1" | "bp2" | "bp_willa";

export class HudManager {
  private graph: RoomsGraph;
  private onTeleport: (room: RoomNode) => void;
  private modal: HTMLElement;
  private canvas: HTMLCanvasElement;
  private ctx: CanvasRenderingContext2D;
  private listEl: HTMLElement;
  private searchInput: HTMLInputElement;

  private activeLayer: MapLayer = "orto";
  private activeFilter = "all";
  private images: Partial<Record<MapLayer, HTMLImageElement>> = {};
  private pinHitboxes: Array<{ x: number; y: number; room: RoomNode }> = [];
  private roomPositions: THREE.Vector3[];
  private lastRoomId: string | null = null;
  private lastDoorLabel: string | null = null;
  private mapBgCache: HTMLCanvasElement;
  private mapBgLayer: MapLayer | null = null;
  private mapDirty = true;
  private lastMapBx = Infinity;
  private lastMapBy = Infinity;
  private lastMapYaw = Infinity;
  public isMapOpen = false;

  // DOM HUD elements
  private locCode = document.getElementById("loc-code")!;
  private locBadge = document.getElementById("loc-badge")!;
  private locName = document.getElementById("loc-name")!;
  private locMeta = document.getElementById("loc-meta")!;
  private locSubjects = document.getElementById("loc-subjects")!;
  private telemetryEl = document.getElementById("telemetry")!;
  private promptEl = document.getElementById("interact-prompt")!;
  private inspectorEl = document.getElementById("source-inspector");
  private inspectorBody = document.getElementById("inspector-body");
  private isInspectorOpen = false;

  constructor(graph: RoomsGraph, onTeleport: (room: RoomNode) => void) {
    this.graph = graph;
    this.onTeleport = onTeleport;
    this.modal = document.getElementById("map-modal")!;
    this.canvas = document.getElementById("minimap-canvas") as HTMLCanvasElement;
    this.ctx = this.canvas.getContext("2d")!;
    this.mapBgCache = document.createElement("canvas");
    this.mapBgCache.width = this.canvas.width;
    this.mapBgCache.height = this.canvas.height;
    this.roomPositions = graph.rooms.map((r) => blenderToThree(...r.world_spawn));
    this.listEl = document.getElementById("rooms-list")!;
    this.searchInput = document.getElementById("room-search") as HTMLInputElement;
    const titleEl = document.getElementById("map-title");
    if (titleEl) {
      titleEl.textContent = `Mapa Kampusu, Rzuty 1:200 i Spis Sal (${graph.rooms.length} stref)`;
    }

    this.preloadMapImages();
    this.bindUI();
    this.renderRoomsList();
  }

  private preloadMapImages() {
    const paths: Partial<Record<MapLayer, string>> = {
      orto: "./data/ortofoto_2025_campus_260m.jpg",
      bp0: "./data/blueprint_palace_ground.jpg",
      bp1: "./data/blueprint_palace_first.jpg",
    };
    (Object.keys(paths) as MapLayer[]).forEach((key) => {
      const src = paths[key];
      if (!src) return;
      const img = new Image();
      img.src = src;
      img.onload = () => {
        this.images[key] = img;
        if (key === this.activeLayer) {
          this.mapBgLayer = null;
          this.mapDirty = true;
        }
      };
    });
  }

  private bindUI() {
    document.getElementById("btn-map")?.addEventListener("click", () => this.toggleMap());
    document.getElementById("btn-close-map")?.addEventListener("click", () => this.setMapOpen(false));
    this.searchInput.addEventListener("input", () => this.renderRoomsList());

    document.querySelectorAll(".layer-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll(".layer-btn").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        this.activeLayer = (btn.getAttribute("data-layer") as MapLayer) || "orto";
        this.mapBgLayer = null;
        this.mapDirty = true;
      });
    });

    document.querySelectorAll("#building-filters .pill").forEach((pill) => {
      pill.addEventListener("click", () => {
        document.querySelectorAll("#building-filters .pill").forEach((p) => p.classList.remove("active"));
        pill.classList.add("active");
        this.activeFilter = pill.getAttribute("data-bldg") || "all";
        this.renderRoomsList();
      });
    });

    this.canvas.addEventListener("click", (e) => {
      const rect = this.canvas.getBoundingClientRect();
      const cx = ((e.clientX - rect.left) / rect.width) * this.canvas.width;
      const cy = ((e.clientY - rect.top) / rect.height) * this.canvas.height;
      let best: RoomNode | null = null;
      let bestD = 26;
      for (const pin of this.pinHitboxes) {
        const d = Math.hypot(pin.x - cx, pin.y - cy);
        if (d < bestD) {
          bestD = d;
          best = pin.room;
        }
      }
      if (best) {
        this.onTeleport(best);
        this.setMapOpen(false);
      }
    });
  }

  public toggleInspector() {
    this.isInspectorOpen = !this.isInspectorOpen;
    this.inspectorEl?.classList.toggle("hidden", !this.isInspectorOpen);
  }

  public toggleMap() {
    this.setMapOpen(!this.isMapOpen);
  }

  public setMapOpen(open: boolean) {
    this.isMapOpen = open;
    if (open) this.mapDirty = true;
    this.modal.classList.toggle("hidden", !open);
    if (open && document.pointerLockElement) {
      document.exitPointerLock?.();
    }
  }

  public setDoorPrompt(label: string | null) {
    if (label === this.lastDoorLabel) return;
    this.lastDoorLabel = label;
    if (!label) {
      this.promptEl.classList.add("hidden");
    } else {
      this.promptEl.textContent = `[E] Otwórz / Zamknij: ${label}`;
      this.promptEl.classList.remove("hidden");
    }
  }

  private renderRoomsList() {
    const q = this.searchInput.value.trim().toLowerCase();
    const filtered = this.graph.rooms.filter((r) => {
      if (this.activeFilter === "palac_0" && !(r.building === "palac" && r.floor === 0)) return false;
      if (this.activeFilter === "palac_1" && !(r.building === "palac" && r.floor === 1)) return false;
      if (this.activeFilter === "palac_2" && !(r.building === "palac" && r.floor >= 2)) return false;
      if (this.activeFilter === "willa" && r.building !== "willa") return false;
      if (this.activeFilter === "campus" && !["sala_gimnastyczna", "stajnia", "internat", "oficyna_gz", "oficyna_ckm"].includes(r.building)) return false;
      if (this.activeFilter === "exterior" && r.building !== "exterior") return false;
      if (q) {
        const hay = `${r.code} ${r.display_code || ""} ${r.name} ${r.building} ${r.confidence || ""} ${r.subjects.join(" ")}`.toLowerCase();
        return hay.includes(q);
      }
      return true;
    });

    this.listEl.innerHTML = "";
    const confIcon: Record<string, string> = {
      potwierdzone: "🟢",
      prawdopodobne: "🟡",
      nieustalone: "⚪",
      sprzeczne: "🔴",
    };
    for (const r of filtered) {
      const div = document.createElement("div");
      div.className = "room-item";
      const badge = confIcon[r.confidence || r.verification] || "⚪";
      const subText = r.subjects.length > 0 ? r.subjects.slice(0, 3).join(" • ") : this.formatBuildingFloor(r);
      div.innerHTML = `
        <div>
          <div class="room-item-title">${badge} ${r.name}</div>
          <div class="room-item-sub">${subText}</div>
        </div>
        <span class="room-item-tag">${r.display_code || r.code}</span>
      `;
      div.addEventListener("click", () => {
        this.onTeleport(r);
        this.setMapOpen(false);
      });
      this.listEl.appendChild(div);
    }
  }

  private formatBuildingFloor(r: RoomNode): string {
    const bNames: Record<string, string> = {
      palac: "Pałac (Główny Budynek)",
      willa: "Willa Pałacowa",
      sala_gimnastyczna: "Sala Gimnastyczna",
      stajnia: "Stajnia Szkolna (dz. 82/39)",
      internat: "Internat i Stołówka",
      oficyna_gz: "Oficyna — Weterynaria",
      oficyna_ckm: "Oficyna — CKM",
      exterior: "Teren Kampusu 2025/2026",
    };
    const fl =
      r.building === "exterior"
        ? "Zewnątrz"
        : r.floor === 0
          ? "Parter"
          : r.floor === 2
            ? "Poddasze (II p.)"
            : r.floor === 4
              ? "Wieża +27,7m"
              : `Piętro ${r.floor}`;
    return `${bNames[r.building] || r.building} • ${fl}`;
  }

  public updateTelemetryAndRoom(playerPosThree: THREE.Vector3, yawRad: number, fps: number): RoomNode | null {
    const [bx, by, bz] = threeToBlender(playerPosThree);
    this.telemetryEl.textContent = `E: ${bx.toFixed(1)}m • N: ${by.toFixed(1)}m • H: ${bz.toFixed(1)}m | ${Math.round(fps)} FPS`;

    // Find nearest room matching elevation band (using precomputed Three.js positions)
    let nearest: RoomNode | null = null;
    let bestScore = Infinity;
    for (let i = 0; i < this.graph.rooms.length; i++) {
      const p = this.roomPositions[i];
      const dh = Math.hypot(playerPosThree.x - p.x, playerPosThree.z - p.z);
      const dv = Math.abs((playerPosThree.y - 1.5) - p.y);
      const score = dh + dv * 3.5;
      if (score < bestScore) {
        bestScore = score;
        nearest = this.graph.rooms[i];
      }
    }

    if (nearest && nearest.id !== this.lastRoomId) {
      this.lastRoomId = nearest.id;
      this.locCode.textContent = nearest.display_code || nearest.code;
      this.locName.textContent = nearest.name;
      this.locMeta.textContent = this.formatBuildingFloor(nearest);
      const badgeMap: Record<string, string> = {
        potwierdzone: "🟢 Potwierdzone",
        prawdopodobne: "🟡 Prawdopodobne",
        nieustalone: "⚪ Nieustalone (przybliżenie)",
        sprzeczne: "🔴 Sprzeczne z planem V4",
      };
      const confKey = nearest.confidence || nearest.verification;
      this.locBadge.textContent = badgeMap[confKey] || confKey;
      const srcLine = nearest.source ? `Źródło: ${nearest.source}` : "";
      const subjLine = nearest.subjects.length > 0 ? `Zajęcia: ${nearest.subjects.slice(0, 4).join(", ")}` : "";
      this.locSubjects.textContent = [subjLine, srcLine].filter(Boolean).join(" • ");
      if (this.inspectorBody) {
        const areaStr = nearest.area_m2 ? `${nearest.area_m2.toFixed(1)} m²` : "—";
        this.inspectorBody.innerHTML = `
          <div><b>Kod / ID:</b> ${nearest.display_code || nearest.code} <span style="opacity:0.65;">(${nearest.code})</span></div>
          <div><b>Pewność:</b> ${badgeMap[confKey] || confKey}</div>
          <div><b>Powierzchnia / Sufit:</b> ${areaStr} • ${nearest.ceiling_type}</div>
          <div><b>Podstawa:</b> ${nearest.source || "brak"}</div>
          ${nearest.subjects.length > 0 ? `<div><b>Plan lekcji:</b> ${nearest.subjects.join(", ")}</div>` : ""}
        `;
      }
    }

    if (this.isMapOpen) {
      const moved = Math.abs(bx - this.lastMapBx) > 0.1 || Math.abs(by - this.lastMapBy) > 0.1 || Math.abs(yawRad - this.lastMapYaw) > 0.02;
      if (this.mapDirty || moved) {
        this.drawMinimap(bx, by, yawRad);
        this.lastMapBx = bx;
        this.lastMapBy = by;
        this.lastMapYaw = yawRad;
        this.mapDirty = false;
      }
    }
    return nearest;
  }

  private toMinimapCanvas(x: number, y: number, W: number, H: number): [number, number] {
    if (this.activeLayer === "orto") {
      // Orto 260m covers [-130, 130]m centered on (0,0)
      return [((x + 130) / 260) * W, ((130 - y) / 260) * H];
    }
    if (this.activeLayer === "bp_willa") {
      // Center on Willa Pałacowa rooms average centroid (approx 21.44 x 12.77 m)
      const wRooms = this.graph.rooms.filter((r) => r.building === "willa");
      const cx = wRooms.length > 0 ? wRooms.reduce((s, r) => s + r.world_spawn[0], 0) / wRooms.length : 12.0;
      const cy = wRooms.length > 0 ? wRooms.reduce((s, r) => s + r.world_spawn[1], 0) / wRooms.length : 45.0;
      const span = 28.0;
      return [((x - (cx - span * 0.5)) / span) * W, (((cy + span * 0.5) - y) / span) * H];
    }
    const tr = this.graph.palace_transform;
    const [ox, oy] = tr.origin_world;
    const [vxX, vxY] = tr.vx;
    const [vyX, vyY] = tr.vy;
    // Calibrated 1:1 against verified blueprint_ground_walls_overlay.png (page_23) & blueprint_first_walls_overlay.png (page_25)!
    const u = (x - ox) * vxX + (y - oy) * vxY;
    const v = (x - ox) * vyX + (y - oy) * vyY;
    if (this.activeLayer === "bp2") {
      // West-Wing Attic (u in [0, 11], v in [15.5, 35.5]) mapped cleanly onto 640x640 canvas
      const px = (0.15 + (u / 11.0) * 0.70) * W;
      const py = (0.08 + ((35.5 - v) / 20.0) * 0.84) * H;
      return [px, py];
    }
    const [fx0, fy0, fx1, fy1] =
      this.activeLayer === "bp0"
        ? [0.078, 0.112, 0.978, 0.955]
        : [0.032, 0.118, 0.985, 0.955];
    const px = (fx0 + ((51.55 - u) / 51.55) * (fx1 - fx0)) * W;
    const py = (fy0 + (v / 35.0) * (fy1 - fy0)) * H;
    return [px, py];
  }

  private rebuildMinimapBgCache() {
    const W = this.mapBgCache.width;
    const H = this.mapBgCache.height;
    const bctx = this.mapBgCache.getContext("2d")!;
    bctx.clearRect(0, 0, W, H);
    bctx.fillStyle = "#0e131b";
    bctx.fillRect(0, 0, W, H);

    const img = this.images[this.activeLayer];
    if (img) {
      bctx.drawImage(img, 0, 0, W, H);
    }

    const confFill: Record<string, string> = {
      potwierdzone: "#39d98a",
      prawdopodobne: "#f5b841",
      nieustalone: "#9aa6b8",
      sprzeczne: "#ff5964",
    };

    // For bp2 (Attic), draw clean vector room polygons directly from rooms_graph.json
    if (this.activeLayer === "bp2") {
      const tr = this.graph.palace_transform;
      const [ox, oy] = tr.origin_world;
      const [vxX, vxY] = tr.vx;
      const [vyX, vyY] = tr.vy;
      for (const r of this.graph.rooms) {
        if (r.building !== "palac" || r.floor !== 2 || !r.polygon_uv) continue;
        bctx.beginPath();
        r.polygon_uv.forEach(([pu, pv], idx) => {
          const wx = ox + pu * vxX + pv * vyX;
          const wy = oy + pu * vxY + pv * vyY;
          const [cx, cy] = this.toMinimapCanvas(wx, wy, W, H);
          if (idx === 0) bctx.moveTo(cx, cy);
          else bctx.lineTo(cx, cy);
        });
        bctx.closePath();
        bctx.fillStyle = "rgba(229, 168, 60, 0.22)";
        bctx.fill();
        bctx.strokeStyle = "#e5a83c";
        bctx.lineWidth = 2;
        bctx.stroke();
      }
    }

    // For bp_willa, draw clean NID s. 11-12 architectural vector diagram (21.44 x 12.77 m + rear apse)
    if (this.activeLayer === "bp_willa") {
      bctx.strokeStyle = "#e5a83c";
      bctx.fillStyle = "rgba(229, 168, 60, 0.16)";
      bctx.lineWidth = 2.5;
      bctx.fillRect(W * 0.14, H * 0.24, W * 0.72, H * 0.46);
      bctx.strokeRect(W * 0.14, H * 0.24, W * 0.72, H * 0.46);
      // Central corridor & rear semicircular staircase apse
      bctx.strokeStyle = "rgba(255,255,255,0.45)";
      bctx.lineWidth = 1.5;
      bctx.strokeRect(W * 0.44, H * 0.24, W * 0.12, H * 0.46);
      bctx.beginPath();
      bctx.arc(W * 0.50, H * 0.24, W * 0.08, Math.PI, 0);
      bctx.fill();
      bctx.stroke();
      bctx.font = "bold 13px Segoe UI, sans-serif";
      bctx.fillStyle = "#e5a83c";
      bctx.fillText("Willa Pałacowa (NID s. 11–12 • 21,44 × 12,77 m • Klatka w ryzalicie)", 22, 32);
    }

    this.pinHitboxes = [];
    for (const r of this.graph.rooms) {
      if (this.activeLayer === "bp0" && !(r.building === "palac" && r.floor === 0)) continue;
      if (this.activeLayer === "bp1" && !(r.building === "palac" && r.floor === 1)) continue;
      if (this.activeLayer === "bp2" && !(r.building === "palac" && r.floor === 2)) continue;
      if (this.activeLayer === "bp_willa" && r.building !== "willa") continue;
      const [px, py] = this.toMinimapCanvas(r.world_spawn[0], r.world_spawn[1], W, H);
      if (px < 0 || px > W || py < 0 || py > H) continue;
      this.pinHitboxes.push({ x: px, y: py, room: r });

      bctx.beginPath();
      bctx.arc(px, py, 7, 0, Math.PI * 2);
      bctx.fillStyle = confFill[r.confidence || r.verification] || "#e5a83c";
      bctx.fill();
      bctx.lineWidth = 2;
      bctx.strokeStyle = "#111";
      bctx.stroke();

      bctx.font = "bold 10px Segoe UI, sans-serif";
      bctx.fillStyle = "#fff";
      bctx.strokeStyle = "#000";
      bctx.lineWidth = 3;
      const lbl = r.display_code || r.code;
      bctx.strokeText(lbl, px + 9, py + 3);
      bctx.fillText(lbl, px + 9, py + 3);
    }
    this.mapBgLayer = this.activeLayer;
  }

  private drawMinimap(bx: number, by: number, yawRad: number) {
    const W = this.canvas.width;
    const H = this.canvas.height;
    const ctx = this.ctx;

    if (this.mapBgLayer !== this.activeLayer) {
      this.rebuildMinimapBgCache();
    }
    ctx.drawImage(this.mapBgCache, 0, 0);

    // Draw player live indicator
    const [px, py] = this.toMinimapCanvas(bx, by, W, H);
    ctx.save();
    ctx.translate(px, py);
    const heading = this.activeLayer === "orto" ? -yawRad : -yawRad + Math.PI;
    ctx.rotate(heading);
    ctx.beginPath();
    ctx.moveTo(0, -12);
    ctx.lineTo(8, 9);
    ctx.lineTo(0, 4);
    ctx.lineTo(-8, 9);
    ctx.closePath();
    ctx.fillStyle = "#ff4455";
    ctx.fill();
    ctx.lineWidth = 2;
    ctx.strokeStyle = "#fff";
    ctx.stroke();
    ctx.restore();
  }
}
