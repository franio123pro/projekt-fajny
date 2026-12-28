"""
Faza 2B: Skrypt Blender 5.3 (bpy) budujący 1:1 bazę geodezyjną blender/00_geodetic_base.blend
Uruchamianie:
  "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts/05_blender_import_base.py
"""
import json
import math
from pathlib import Path
import numpy as np
import bpy
import bmesh

ROOT = Path(__file__).resolve().parent.parent
PROC_DIR = ROOT / "data" / "processed"
OUT_BLEND = ROOT / "blender" / "00_geodetic_base.blend"


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0


def get_or_create_collection(name: str):
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col


def make_material(name: str, color=(0.7, 0.7, 0.7, 1.0), roughness=0.75, image_path: Path | None = None):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = roughness
    if image_path and image_path.exists():
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(str(image_path), check_existing=True)
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    else:
        bsdf.inputs["Base Color"].default_value = color
    return mat


def import_terrain(col):
    obj_path = PROC_DIR / "terrain_nmt.obj"
    orto_path = PROC_DIR / "ortofoto_2025_520m.jpg"
    bpy.ops.wm.obj_import(filepath=str(obj_path), forward_axis="Y", up_axis="Z")
    # Note: our OBJ is already written in Blender coords (X=East, Y=North, Z=Up), so re-check axis or build directly!
    # Wait: wm.obj_import with forward_axis='Y', up_axis='Z' preserves (X, Y, Z) verbatim!
    imported = [o for o in bpy.context.selected_objects]
    mat = make_material("Mat_Terrain_Orto2025", roughness=0.92, image_path=orto_path)
    for o in imported:
        o.name = "Terrain_NMT_520m"
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)
        o.data.materials.clear()
        o.data.materials.append(mat)
    print(f"  [BLENDER] Imported Terrain_NMT_520m ({len(imported)} obj)")


def build_extruded_massings(col):
    b_path = PROC_DIR / "campus_buildings_measured.json"
    buildings = json.loads(b_path.read_text(encoding="utf-8"))

    mat_palace = make_material("Mat_Ref_Palace", (0.85, 0.42, 0.28, 1.0), 0.7)
    mat_campus = make_material("Mat_Ref_Campus", (0.82, 0.72, 0.45, 1.0), 0.75)
    mat_neigh = make_material("Mat_Ref_Neighborhood", (0.55, 0.58, 0.62, 1.0), 0.85)

    for b in buildings:
        ring = b["footprint"]
        if len(ring) < 3:
            continue
        if ring[0] == ring[-1]:
            ring = ring[:-1]
        if len(ring) < 3:
            continue
        z0 = b["z_ground"] - 0.5  # sink 0.5m into terrain to avoid floating
        h = b["h_eave_m"] + 0.5

        bm = bmesh.new()
        verts_bot = [bm.verts.new((x, y, z0)) for x, y in ring]
        try:
            f_bot = bm.faces.new(verts_bot)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            res = bmesh.ops.extrude_face_region(bm, geom=[f_bot])
            top_verts = [g for g in res["geom"] if isinstance(g, bmesh.types.BMVert)]
            bmesh.ops.translate(bm, verts=top_verts, vec=(0, 0, h))
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        except Exception:
            bm.free()
            continue

        mesh = bpy.data.meshes.new(f"Ref_{b['uid']}")
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(f"Ref_{b['uid']}", mesh)
        col.objects.link(obj)
        mat = mat_palace if b["is_palace"] else (mat_campus if b["in_campus"] else mat_neigh)
        obj.data.materials.append(mat)
    print(f"  [BLENDER] Created {len(buildings)} LiDAR-calibrated reference massings")


def import_lidar_pointcloud(col):
    npz_path = PROC_DIR / "lidar_campus_buildings.npz"
    if not npz_path.exists():
        return
    arr = np.load(npz_path)
    xs, ys, zs = arr["x"], arr["y"], arr["z"]
    mesh = bpy.data.meshes.new("LiDAR_Class6_Buildings_Cloud")
    verts = list(zip(xs.tolist(), ys.tolist(), zs.tolist()))
    mesh.from_pydata(verts, [], [])
    mesh.update()
    obj = bpy.data.objects.new("LiDAR_Class6_Buildings_Cloud", mesh)
    col.objects.link(obj)
    print(f"  [BLENDER] Imported {len(verts):,} LiDAR Class 6 reference vertices")


def import_trees_markers(col):
    t_path = PROC_DIR / "park_trees_lidar.json"
    if not t_path.exists():
        return
    trees = json.loads(t_path.read_text(encoding="utf-8"))
    mat_tree = make_material("Mat_Ref_Tree", (0.18, 0.42, 0.16, 1.0), 0.9)
    bm = bmesh.new()
    for t in trees:
        x, y, zg, h, r = t["x"], t["y"], t["z_ground"], t["height_m"], t["crown_r_m"]
        # Simple low-poly reference cone/icosphere marker for base verification
        res = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r)
        bmesh.ops.translate(bm, verts=res["verts"], vec=(x, y, zg + h * 0.68))
    mesh = bpy.data.meshes.new("LiDAR_Park_Trees_Ref")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("LiDAR_Park_Trees_Ref", mesh)
    obj.data.materials.append(mat_tree)
    col.objects.link(obj)
    print(f"  [BLENDER] Created {len(trees)} LiDAR tree crown reference markers")


def main():
    clear_scene()
    col_ter = get_or_create_collection("01_Terrain_NMT")
    col_bldg = get_or_create_collection("02_LiDAR_Massings")
    col_pts = get_or_create_collection("03_LiDAR_PointCloud")
    col_trees = get_or_create_collection("04_LiDAR_Trees")

    import_terrain(col_ter)
    build_extruded_massings(col_bldg)
    import_lidar_pointcloud(col_pts)
    import_trees_markers(col_trees)

    OUT_BLEND.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))
    print(f"[DONE] Saved {OUT_BLEND}")


if __name__ == "__main__":
    main()
