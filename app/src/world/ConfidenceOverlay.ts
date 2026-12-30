import * as THREE from "three";
import { RoomsGraph, blenderToThree } from "../types";

const CONF_COLORS: Record<string, number> = {
  potwierdzone: 0x39d98a,
  prawdopodobne: 0xf5b841,
  nieustalone: 0x7aa2f7,
  sprzeczne: 0xff5964,
};

/**
 * 3D In-World Confidence Overlay (toggled with 'O' key or HUD button).
 * Renders translucent color-coded floor polygons & glowing perimeter borders inside every
 * Palace room so users can immediately see verified vs. probable vs. unverified spaces in 3D.
 */
export class ConfidenceOverlay {
  public readonly group = new THREE.Group();
  public visible = false;

  constructor(scene: THREE.Scene, graph: RoomsGraph) {
    this.group.name = "ConfidenceOverlay3D";
    this.group.visible = false;
    this.build(graph);
    scene.add(this.group);
  }

  private build(graph: RoomsGraph) {
    const tr = graph.palace_transform;
    const [ox, oy, oz] = tr.origin_world;
    const [vxX, vxY] = tr.vx;
    const [vyX, vyY] = tr.vy;

    const floorZ: Record<number, number> = { 0: 0.39, 1: 3.73, 2: 6.93 };

    const fillMats = new Map<number, THREE.MeshBasicMaterial>();
    const lineMats = new Map<number, THREE.LineBasicMaterial>();

    const getFillMat = (hex: number) => {
      let m = fillMats.get(hex);
      if (!m) {
        m = new THREE.MeshBasicMaterial({
          color: hex,
          transparent: true,
          opacity: 0.28,
          depthWrite: false,
          side: THREE.DoubleSide,
        });
        fillMats.set(hex, m);
      }
      return m;
    };

    const getLineMat = (hex: number) => {
      let m = lineMats.get(hex);
      if (!m) {
        m = new THREE.LineBasicMaterial({ color: hex, transparent: true, opacity: 0.92 });
        lineMats.set(hex, m);
      }
      return m;
    };

    for (const r of graph.rooms) {
      if (r.building !== "palac" || !r.polygon_uv || r.polygon_uv.length < 3) continue;
      const zLocal = floorZ[r.floor];
      if (zLocal === undefined) continue;
      const confKey = r.confidence || r.verification || "nieustalone";
      const hex = CONF_COLORS[confKey] ?? 0x7aa2f7;

      const pts3: THREE.Vector3[] = r.polygon_uv.map(([u, v]) =>
        blenderToThree(ox + u * vxX + v * vyX, oy + u * vxY + v * vyY, oz + zLocal)
      );

      // Triangulate 2D polygon in XZ plane using THREE.ShapeUtils
      const contour2 = pts3.map((p) => new THREE.Vector2(p.x, p.z));
      const tris = THREE.ShapeUtils.triangulateShape(contour2, []);
      if (tris.length > 0) {
        const positions: number[] = [];
        for (const [a, b, c] of tris) {
          positions.push(
            pts3[a].x, pts3[a].y, pts3[a].z,
            pts3[b].x, pts3[b].y, pts3[b].z,
            pts3[c].x, pts3[c].y, pts3[c].z
          );
        }
        const geo = new THREE.BufferGeometry();
        geo.setAttribute("position", new THREE.Float32BufferAttribute(positions, 3));
        const mesh = new THREE.Mesh(geo, getFillMat(hex));
        mesh.renderOrder = 20;
        this.group.add(mesh);
      }

      // Perimeter glowing border line slightly above fill
      const borderPts = [...pts3, pts3[0]].map((p) => new THREE.Vector3(p.x, p.y + 0.02, p.z));
      const lineGeo = new THREE.BufferGeometry().setFromPoints(borderPts);
      const line = new THREE.Line(lineGeo, getLineMat(hex));
      line.renderOrder = 21;
      this.group.add(line);
    }
  }

  public toggle(): boolean {
    this.visible = !this.visible;
    this.group.visible = this.visible;
    return this.visible;
  }

  public setVisible(v: boolean) {
    this.visible = v;
    this.group.visible = v;
  }
}
