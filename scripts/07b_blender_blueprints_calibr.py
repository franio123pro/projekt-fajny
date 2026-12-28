"""
Faza 3C: Buduje skalibrowaną scenę rzutów 1:200 w Blenderze 5.3 (blender/01_blueprints_calibr.blend)
na podstawie 00_geodetic_base.blend oraz docs/rooms_graph.json (nakładka page_20 i page_25 + białe boxy sal).
"""
import json
import math
from pathlib import Path
import bpy
import bmesh

ROOT = Path(__file__).resolve().parent.parent
TEX_DIR = ROOT / "data" / "processed" / "textures"
GRAPH_PATH = ROOT / "docs" / "rooms_graph.json"
BASE_BLEND = ROOT / "blender" / "00_geodetic_base.blend"
OUT_BLEND = ROOT / "blender" / "01_blueprints_calibr.blend"


def make_image_plane(name, img_path: Path, u0, v0, u1, v1, z_rel, tr, col):
    ox, oy, oz = tr["origin_world"]
    vx_x, vx_y = tr["vx"]
    vy_x, vy_y = tr["vy"]

    def pt(u, v):
        return (ox + u * vx_x + v * vy_x, oy + u * vx_y + v * vy_y, oz + z_rel)

    bm = bmesh.new()
    v00 = bm.verts.new(pt(u0, v0))
    v10 = bm.verts.new(pt(u1, v0))
    v11 = bm.verts.new(pt(u1, v1))
    v01 = bm.verts.new(pt(u0, v1))
    f = bm.faces.new((v00, v10, v11, v01))
    uv_layer = bm.loops.layers.uv.new("UVMap")
    # Note: page_20 & page_25 have South UP, North DOWN, East LEFT, West RIGHT (180 deg rotated relative to +u=East, +v=North)
    uvs = [(1.0, 1.0), (0.0, 1.0), (0.0, 0.0), (1.0, 0.0)]
    for loop, uv in zip(f.loops, uvs):
        loop[uv_layer].uv = uv

    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)

    mat = bpy.data.materials.new(name=f"Mat_{name}")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(img_path), check_existing=True)
    mat.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.9
    obj.data.materials.append(mat)
    return obj


def main():
    bpy.ops.wm.open_mainfile(filepath=str(BASE_BLEND))
    graph = json.loads(GRAPH_PATH.read_text(encoding="utf-8"))
    tr = graph["palace_transform"]

    col_bp = bpy.data.collections.new("05_Blueprints_1to200")
    bpy.context.scene.collection.children.link(col_bp)
    col_wb = bpy.data.collections.new("06_Whitebox_Rooms")
    bpy.context.scene.collection.children.link(col_wb)

    bp0 = TEX_DIR / "blueprint_palace_ground.jpg"
    bp1 = TEX_DIR / "blueprint_palace_first.jpg"
    if bp0.exists():
        make_image_plane("Blueprint_Ground_1to200", bp0, -1.0, -3.5, 53.0, 36.0, 0.36, tr, col_bp)
    if bp1.exists():
        make_image_plane("Blueprint_First_1to200", bp1, -1.0, -3.5, 53.0, 36.0, 4.16, tr, col_bp)

    # Create translucent whitebox volumes for all Palace rooms to verify alignment visually
    ox, oy, oz = tr["origin_world"]
    vx_x, vx_y = tr["vx"]
    vy_x, vy_y = tr["vy"]

    mat_g = bpy.data.materials.new("Mat_WB_Ground")
    mat_g.use_nodes = True
    mat_g.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.2, 0.65, 0.9, 1.0)
    mat_f1 = bpy.data.materials.new("Mat_WB_First")
    mat_f1.use_nodes = True
    mat_f1.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.95, 0.55, 0.2, 1.0)

    for r in graph["rooms"]:
        if r["building"] != "palac" or "local_uv_box" not in r or r["floor"] > 1:
            continue
        u0, v0, u1, v1 = r["local_uv_box"]
        zf = 0.38 if r["floor"] == 0 else 4.18
        h = r["size_m"][2] - 0.15

        def pt(u, v, z):
            return (ox + u * vx_x + v * vy_x, oy + u * vx_y + v * vy_y, oz + z)

        bm = bmesh.new()
        bverts = [bm.verts.new(pt(u0, v0, zf)), bm.verts.new(pt(u1, v0, zf)),
                  bm.verts.new(pt(u1, v1, zf)), bm.verts.new(pt(u0, v1, zf))]
        f = bm.faces.new(bverts)
        res = bmesh.ops.extrude_face_region(bm, geom=[f])
        tverts = [g for g in res["geom"] if isinstance(g, bmesh.types.BMVert)]
        bmesh.ops.translate(bm, verts=tverts, vec=(0, 0, h))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        mesh = bpy.data.meshes.new(f"WB_{r['id']}")
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(f"WB_{r['id']}", mesh)
        obj.data.materials.append(mat_g if r["floor"] == 0 else mat_f1)
        col_wb.objects.link(obj)

    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))
    print(f"[DONE] Saved calibrated blueprint scene -> {OUT_BLEND}")


if __name__ == "__main__":
    main()
