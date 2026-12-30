/**
 * Automated Headless Chromium Walkability & WebGL Smoke Test (CDP over Node 24 built-in WebSocket).
 * Boots a local static server for app/dist, launches headless Chrome/Edge with WebGL,
 * verifies zero console/page errors, checks progressive interior loading, 3D confidence overlay,
 * Guided Tours, and walks through all 6 active palace entrances + all 5 staircases + tower!
 */
import http from "node:http";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { spawn } from "node:child_process";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, "..");
const DIST_DIR = path.join(ROOT, "app", "dist");

const MIME = {
  ".html": "text/html; charset=utf-8",
  ".js": "application/javascript; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".glb": "model/gltf-binary",
  ".wasm": "application/wasm",
  ".webp": "image/webp",
  ".jpg": "image/jpeg",
  ".png": "image/png",
};

function startStaticServer() {
  return new Promise((resolve) => {
    const server = http.createServer((req, res) => {
      const urlPath = (req.url || "/").split("?")[0];
      const rel = urlPath === "/" ? "index.html" : urlPath.replace(/^\/+/, "");
      const fp = path.join(DIST_DIR, rel);
      if (!fp.startsWith(DIST_DIR) || !fs.existsSync(fp) || fs.statSync(fp).isDirectory()) {
        res.writeHead(404);
        res.end("Not found");
        return;
      }
      const ext = path.extname(fp).toLowerCase();
      res.writeHead(200, { "Content-Type": MIME[ext] || "application/octet-stream" });
      fs.createReadStream(fp).pipe(res);
    });
    server.listen(0, "127.0.0.1", () => {
      const addr = server.address();
      resolve({ server, port: addr.port });
    });
  });
}

function findBrowser() {
  const candidates = [
    "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
    "C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe",
    "C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe",
  ];
  for (const c of candidates) {
    if (fs.existsSync(c)) return c;
  }
  throw new Error("No Chrome/Edge binary found for headless walkability test.");
}

async function waitForCdpEndpoint(port, timeoutMs = 15000) {
  const t0 = Date.now();
  while (Date.now() - t0 < timeoutMs) {
    try {
      const res = await fetch(`http://127.0.0.1:${port}/json/list`);
      const targets = await res.json();
      const page = targets.find((t) => t.type === "page" && t.webSocketDebuggerUrl);
      if (page) return page.webSocketDebuggerUrl;
    } catch {
      // retry
    }
    await new Promise((r) => setTimeout(r, 200));
  }
  throw new Error("Timed out waiting for Chrome DevTools Protocol.");
}

class CdpClient {
  constructor(ws) {
    this.ws = ws;
    this.nextId = 1;
    this.pending = new Map();
    this.errors = [];
    ws.addEventListener("message", (ev) => {
      const msg = JSON.parse(ev.data.toString());
      if (msg.id && this.pending.has(msg.id)) {
        const { resolve, reject } = this.pending.get(msg.id);
        this.pending.delete(msg.id);
        if (msg.error) reject(new Error(msg.error.message));
        else resolve(msg.result);
      } else if (msg.method === "Runtime.exceptionThrown") {
        const desc = msg.params?.exceptionDetails?.exception?.description || msg.params?.exceptionDetails?.text || "Runtime exception";
        this.errors.push(desc);
      } else if (msg.method === "Log.entryAdded" && msg.params?.entry?.level === "error") {
        this.errors.push(msg.params.entry.text);
      }
    });
  }
  send(method, params = {}) {
    const id = this.nextId++;
    return new Promise((resolve, reject) => {
      this.pending.set(id, { resolve, reject });
      this.ws.send(JSON.stringify({ id, method, params }));
    });
  }
  async evalAsync(expression) {
    const res = await this.send("Runtime.evaluate", {
      expression,
      awaitPromise: true,
      returnByValue: true,
    });
    if (res.exceptionDetails) {
      throw new Error(res.exceptionDetails.exception?.description || res.exceptionDetails.text);
    }
    return res.result?.value;
  }
}

async function main() {
  if (!fs.existsSync(path.join(DIST_DIR, "index.html"))) {
    throw new Error("app/dist/index.html missing — run `npm run build` in app/ first.");
  }
  const { server, port } = await startStaticServer();
  const browserPath = findBrowser();
  const debugPort = 9300 + Math.floor(Math.random() * 400);
  const userDataDir = path.join(os.tmpdir(), "krzyzowice_chrome_qa_" + debugPort);

  const chrome = spawn(
    browserPath,
    [
      "--headless=new",
      "--disable-gpu-sandbox",
      "--no-sandbox",
      "--enable-webgl",
      "--ignore-gpu-blocklist",
      "--use-gl=angle",
      "--use-angle=swiftshader",
      "--enable-unsafe-swiftshader",
      `--remote-debugging-port=${debugPort}`,
      `--user-data-dir=${userDataDir}`,
      "--window-size=1280,720",
      "about:blank",
    ],
    { stdio: "ignore" }
  );

  try {
    const wsUrl = await waitForCdpEndpoint(debugPort);
    const ws = new WebSocket(wsUrl);
    await new Promise((resolve, reject) => {
      ws.addEventListener("open", resolve, { once: true });
      ws.addEventListener("error", reject, { once: true });
    });
    const cdp = new CdpClient(ws);
    await cdp.send("Page.enable");
    await cdp.send("Runtime.enable");
    await cdp.send("Log.enable");

    await cdp.send("Page.navigate", { url: `http://127.0.0.1:${port}/` });

    // Wait for app bootstrap + progressive interiors load
    const stats = await cdp.evalAsync(`(async () => {
      const t0 = Date.now();
      while (!window.__krzyzowiceApp) {
        if (Date.now() - t0 > 30000) throw new Error("Timed out waiting for __krzyzowiceApp");
        await new Promise(r => setTimeout(r, 150));
      }
      await window.__krzyzowiceApp.waitInteriors();
      return window.__krzyzowiceApp.getStats();
    })()`);

    console.log("[BROWSER QA] App loaded:", JSON.stringify(stats));
    if (!stats.ready || !stats.interiorsReady) {
      throw new Error("App failed to finish progressive interior loading.");
    }
    if (stats.rooms < 90 || stats.doors < 75) {
      throw new Error(`Unexpected rooms/doors count: ${JSON.stringify(stats)}`);
    }

    // Verify 3D Confidence Overlay toggle & Guided Tour trigger
    const uiCheck = await cdp.evalAsync(`(() => {
      const app = window.__krzyzowiceApp;
      const on = app.toggleConfidenceOverlay(true);
      const off = app.toggleConfidenceOverlay(false);
      app.startTour("tour1");
      app.stopTour();
      app.openAllDoors();
      return { on, off };
    })()`);
    if (uiCheck.on !== true || uiCheck.off !== false) {
      throw new Error("Confidence overlay toggle failed.");
    }

    // Walkability checks across palace entrances + staircases using real Capsule-vs-BVH physics!
    const walkResults = await cdp.evalAsync(`(() => {
      const app = window.__krzyzowiceApp;
      const tr = app.graph.palace_transform;
      const pt = (u, v, z) => [
        tr.origin_world[0] + u * tr.vx[0] + v * tr.vy[0],
        tr.origin_world[1] + u * tr.vx[1] + v * tr.vy[1],
        tr.origin_world[2] + z,
      ];

      const tests = [
        // All 6 active palace exterior entrances (E1, E2, E3, E6, E7, E8)
        { name: "E1 Garden Entrance", a: pt(24.80, -0.6, 0.1), b: pt(24.80, 2.6, 0.35), minZ: 0.2 },
        { name: "E2 Main Courtyard Portal", a: pt(24.66, 14.3, 0.1), b: pt(24.66, 10.2, 0.35), minZ: 0.2 },
        { name: "E3 Staircase Turret Door", a: pt(16.8, 13.34, 0.1), b: pt(19.5, 13.34, 0.35), minZ: 0.2 },
        { name: "E6 West Wing Corridor Door", a: pt(11.4, 14.48, 0.1), b: pt(8.6, 14.48, 0.35), minZ: 0.2 },
        { name: "E7 East Wing Courtyard Door", a: pt(39.6, 25.87, 0.1), b: pt(42.3, 25.87, 0.35), minZ: 0.2 },
        { name: "E8 West Wing Staircase Bay", a: pt(12.8, 25.75, 0.1), b: pt(10.0, 25.75, 0.35), minZ: 0.2 },
        // All 5 palace staircases + Tower interior staircase
        { name: "KL-S0 Metal Stairs (F0->F1)", a: pt(34.15, 4.75, 0.35), b: pt(34.15, 2.35, 3.69), minZ: 2.8 },
        { name: "SCHODY-W Flight (F0->mid)", a: pt(5.72, 25.4, 0.35), b: pt(5.72, 27.6, 2.02), minZ: 1.4 },
        { name: "SCHODY-E Flight (F0->mid)", a: pt(43.2, 22.9, 0.35), b: pt(45.7, 22.9, 2.02), minZ: 1.4 },
        { name: "SCHODY-G Lower Flight (F0->mid)", a: pt(21.45, 11.95, 0.35), b: pt(21.45, 13.10, 1.05), minZ: 0.7 },
        { name: "Attic Stairs (mid->PODD-20)", a: pt(1.9, 24.1, 5.30), b: pt(4.7, 24.1, 6.89), minZ: 6.4 },
        { name: "Tower Interior Stairs (Flight 1)", a: pt(6.75, 1.90, 0.35), b: pt(8.45, 1.90, 1.30), minZ: 0.9 },
      ];

      return tests.map((t) => {
        const res = app.walkSegmentBlender(t.a, t.b, 140);
        const zLocal = res.finalBlender[2] - tr.origin_world[2];
        const ok = res.reached && zLocal >= t.minZ;
        return { name: t.name, ok, dist2d: +res.dist2d.toFixed(2), zLocal: +zLocal.toFixed(2) };
      });
    })()`);

    for (const r of walkResults) {
      console.log(`  [${r.ok ? "PASS" : "FAIL"}] ${r.name}: dist2d=${r.dist2d}m, z_local=${r.zLocal}m`);
    }

    const failed = walkResults.filter((r) => !r.ok);
    if (failed.length > 0) {
      throw new Error(`Walkability test failed for: ${failed.map((f) => f.name).join(", ")}`);
    }
    if (cdp.errors.length > 0) {
      throw new Error(`Browser console/runtime errors detected:\n${cdp.errors.join("\n")}`);
    }

    ws.close();
    console.log("[BROWSER QA] ALL CHECKS PASSED (0 console errors, all entrances & stairs walkable)!");
  } finally {
    chrome.kill();
    server.close();
    try {
      fs.rmSync(userDataDir, { recursive: true, force: true });
    } catch {
      // ignore cleanup race on Windows
    }
  }
}

main().catch((err) => {
  console.error("[BROWSER QA FAILED]", err);
  process.exit(1);
});
