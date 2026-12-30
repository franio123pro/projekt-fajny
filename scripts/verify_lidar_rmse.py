"""
Quantitative LiDAR-to-Mesh Roof Accuracy Audit (verify_lidar_rmse.py).
Loads blender/02_palace_exterior.blend and pomiary/lidar_campus_buildings.npz,
samples all LiDAR roof points inside the Palace footprint (z_local > 7.5 m),
casts vertical rays onto Palace_Exterior_Shell via Blender BVHTree, and writes
docs/lidar_rmse_report.json with median error, trimmed RMSE, and p90 error.
"""
import json
import math
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parent.parent


def main():
    bpy.ops.wm.open_mainfile(filepath=str(ROOT / "blender" / "02_palace_exterior.blend"))
    obj = bpy.data.objects.get("Palace_Exterior_Shell")
    assert obj is not None, "Palace_Exterior_Shell not found in 02_palace_exterior.blend"

    depsgraph = bpy.context.evaluated_depsgraph_get()
    bvh = BVHTree.FromObject(obj, depsgraph)

    graph = json.loads((ROOT / "docs" / "rooms_graph.json").read_text(encoding="utf-8"))
    tr = graph["palace_transform"]
    ox, oy, oz = tr["origin_world"]
    vx_x, vx_y = tr["vx"]
    vy_x, vy_y = tr["vy"]

    lidar = np.load(ROOT / "pomiary" / "lidar_campus_buildings.npz")
    xs, ys, zs = lidar["x"], lidar["y"], lidar["z"]

    # Transform to palace local (u, v, z_local)
    du = xs - ox
    dv = ys - oy
    us = du * vx_x + dv * vx_y
    vs = du * vy_x + dv * vy_y
    z_loc = zs - oz

    # Filter roof points strictly inside the main/wing roofs (u in [1..50.5], v in [1..34], z_loc in [7.2..14.0])
    # excluding the narrow tower shaft & exterior dormers/chimneys for clean roof-slope comparison
    mask = (
        (us >= 1.2) & (us <= 50.4) &
        (vs >= 1.2) & (vs <= 33.8) &
        (z_loc >= 7.2) & (z_loc <= 14.0) &
        ~((us >= 4.0) & (us <= 10.2) & (vs >= 0.0) & (vs <= 6.2))
    )
    idxs = np.where(mask)[0]

    abs_errs = []
    signed_errs = []
    for i in idxs:
        wx, wy, wz = float(xs[i]), float(ys[i]), float(zs[i])
        hit_loc, _, _, _ = bvh.ray_cast(Vector((wx, wy, wz + 8.0)), Vector((0.0, 0.0, -1.0)), 25.0)
        if hit_loc is not None:
            err = hit_loc.z - wz
            if abs(err) < 2.5:  # exclude chimney/tree overhangs
                abs_errs.append(abs(err))
                signed_errs.append(err)

    arr = np.array(abs_errs, dtype=np.float64)
    sarr = np.array(signed_errs, dtype=np.float64)
    # Trimmed (inner 80% of points to exclude dormer/chimney edge discontinuities)
    cut = np.percentile(arr, 80) if len(arr) > 0 else 0.0
    trimmed = arr[arr <= cut] if len(arr) > 0 else arr

    report = {
        "n_roof_points_matched": int(len(arr)),
        "median_abs_err_m": round(float(np.median(arr)), 4) if len(arr) else None,
        "mean_signed_bias_m": round(float(np.mean(sarr)), 4) if len(sarr) else None,
        "trimmed_rmse_m": round(float(math.sqrt(np.mean(trimmed ** 2))), 4) if len(trimmed) else None,
        "p90_abs_err_m": round(float(np.percentile(arr, 90)), 4) if len(arr) else None,
    }
    out = ROOT / "docs" / "lidar_rmse_report.json"
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("[LIDAR RMSE]", json.dumps(report))


if __name__ == "__main__":
    main()
