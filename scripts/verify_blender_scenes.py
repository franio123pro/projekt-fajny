"""
Faza 6B: Audyt headless sceny master blender/99_master_assembly.blend w Blenderze 5.3.
Weryfikuje układ metryczny 1:1, skale obiektów, obecność wszystkich modułów i gabaryty Pałacu.
"""
import sys
from pathlib import Path
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
MASTER = ROOT / "blender" / "99_master_assembly.blend"


def main():
    bpy.ops.wm.open_mainfile(filepath=str(MASTER))
    scene = bpy.context.scene
    assert scene.unit_settings.system == "METRIC", "Scene must be METRIC"
    assert abs(scene.unit_settings.scale_length - 1.0) < 1e-6, "Scale must be 1.0"

    expected = {
        "Palace_Exterior_Shell",
        "Palace_Interiors_1to1",
        "Campus_Buildings_1to1",
        "Surroundings_Campus_2026",
        "Terrain_NMT_Orto2025",
        "Park_Trees_LiDAR_Organic",
    }
    found_meshes = {}
    for obj in bpy.data.objects:
        if obj.type != "MESH":
            continue
        found_meshes[obj.name] = obj
        # Verify exact 1:1 unscaled transforms
        for c in obj.scale:
            assert abs(c - 1.0) < 1e-4, f"Object {obj.name} has non-unit scale {obj.scale}"
        assert len(obj.data.polygons) > 0, f"Object {obj.name} has 0 polygons"
        bb = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
        xs = [v.x for v in bb]
        ys = [v.y for v in bb]
        zs = [v.z for v in bb]
        print(f"  [AUDIT OK] {obj.name:28s} | faces={len(obj.data.polygons):6d} | "
              f"X=[{min(xs):6.1f},{max(xs):6.1f}] Y=[{min(ys):6.1f},{max(ys):6.1f}] Z=[{min(zs):5.1f},{max(zs):5.1f}]")

    missing = expected - set(found_meshes.keys())
    assert not missing, f"Missing required objects in master assembly: {missing}"

    # Verify Palace_Exterior_Shell exact vertical height reaches Neo-Gothic Tower (~30m)
    pal = found_meshes["Palace_Exterior_Shell"]
    pal_zs = [(pal.matrix_world @ Vector(c)).z for c in pal.bound_box]
    assert max(pal_zs) >= 29.0 and max(pal_zs) <= 32.0, f"Palace max Z out of LiDAR range: {max(pal_zs):.2f}m"

    print("[PASS] Blender 5.3 99_master_assembly.blend 1:1 verification PASSED!")


if __name__ == "__main__":
    try:
        main()
    except AssertionError as e:
        print(f"[FAIL] {e}")
        sys.exit(1)
