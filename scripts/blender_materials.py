"""
Wspólna fabryka materiałów PBR dla Blender 5.3 (w 100% kompatybilna z Cycles oraz glTF 2.0 / Three.js).
v3 Photorealistic PBR:
- Bezszwowe (toroidalne, zero odbić lustrzanych!) tekstury 1024x1024 BaseColor + Normal + Roughness:
  tynk wapienny elewacji i lukarn, jasny piaskowiec śląski (detale i cokół boniowany),
  kamień polny/łamany wieży, cegła neogotycka, łupek dachowy, stolarka dębowa,
  kostka granitowa dziedzińca, rzeźbiony kartusz herbowy, tarcza zegara wieżowego, cynk rynien.
- Czysty graf Principled BSDF (wyłącznie Image Texture -> Base Color / Roughness / Normal Map)
  bez niekompatybilnych z GLB proceduralnych obejść Cycles.
"""
from pathlib import Path
import bpy

ROOT = Path(__file__).resolve().parent.parent
TEX_DIR = ROOT / "data" / "processed" / "textures"


def _load_image(path: Path, colorspace: str = "sRGB"):
    if not path.exists():
        return None
    img = bpy.data.images.load(str(path), check_existing=True)
    try:
        img.colorspace_settings.name = colorspace
    except Exception:
        pass
    return img


def get_pbr_material(
    name: str,
    base_color=(0.55, 0.55, 0.55, 1.0),
    roughness: float = 0.72,
    metallic: float = 0.0,
    color_tex: str | None = None,
    normal_tex: str | None = None,
    roughness_tex: str | None = None,
    normal_strength: float = 1.0,
    emission: tuple | None = None,
    emission_strength: float = 0.0,
    alpha: float = 1.0,
    uv_scale: tuple[float, float] = (1.0, 1.0),
):
    if name in bpy.data.materials:
        return bpy.data.materials[name]

    mat = bpy.data.materials.new(name=name)
    if not mat.use_nodes:
        mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    if bsdf is None:
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")

    bsdf.inputs["Base Color"].default_value = base_color
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic

    if alpha < 0.999:
        bsdf.inputs["Alpha"].default_value = alpha
        if hasattr(mat, "blend_method"):
            mat.blend_method = "BLEND"

    if emission is not None and emission_strength > 0:
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = emission
            bsdf.inputs["Emission Strength"].default_value = emission_strength

    mapping_out = None
    if (color_tex or normal_tex or roughness_tex) and uv_scale != (1.0, 1.0):
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (uv_scale[0], uv_scale[1], 1.0)
        nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
        mapping_out = mp.outputs["Vector"]

    if color_tex:
        img = _load_image(TEX_DIR / color_tex, "sRGB")
        if img:
            t = nt.nodes.new("ShaderNodeTexImage")
            t.image = img
            if mapping_out:
                nt.links.new(mapping_out, t.inputs["Vector"])
            nt.links.new(t.outputs["Color"], bsdf.inputs["Base Color"])

    if roughness_tex:
        img_r = _load_image(TEX_DIR / roughness_tex, "Non-Color")
        if img_r:
            tr = nt.nodes.new("ShaderNodeTexImage")
            tr.image = img_r
            if mapping_out:
                nt.links.new(mapping_out, tr.inputs["Vector"])
            nt.links.new(tr.outputs["Color"], bsdf.inputs["Roughness"])

    if normal_tex:
        img_n = _load_image(TEX_DIR / normal_tex, "Non-Color")
        if img_n:
            tn = nt.nodes.new("ShaderNodeTexImage")
            tn.image = img_n
            if mapping_out:
                nt.links.new(mapping_out, tn.inputs["Vector"])
            nm = nt.nodes.new("ShaderNodeNormalMap")
            nm.inputs["Strength"].default_value = normal_strength
            nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
            nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])

    return mat


def create_material_palette() -> dict:
    """Photorealistic glTF-compatible PBR palette calibrated to Krzyżowice palace references."""
    return {
        # --- Exterior architecture (1024x1024 seamless Color + Normal + Roughness) ---
        "plaster_cream": get_pbr_material(
            "Mat_Plaster_Cream", (0.76, 0.74, 0.69, 1.0), roughness=0.85,
            color_tex="plaster_cream_color.jpg",
            normal_tex="plaster_cream_normal.png",
            roughness_tex="plaster_cream_roughness.png",
            normal_strength=0.45,
        ),
        "plaster_ochre_dormer": get_pbr_material(
            "Mat_Plaster_Ochre_Dormer", (0.68, 0.59, 0.42, 1.0), roughness=0.85,
            color_tex="plaster_ochre_dormer_color.jpg",
            normal_tex="plaster_cream_normal.png",
            roughness_tex="plaster_cream_roughness.png",
            normal_strength=0.45,
        ),
        "plaster_villa": get_pbr_material(
            "Mat_Plaster_Villa", (0.62, 0.54, 0.38, 1.0), roughness=0.84,
            normal_tex="plaster_cream_normal.png",
            roughness_tex="plaster_cream_roughness.png",
            normal_strength=0.40,
        ),
        "plaster_white": get_pbr_material(
            "Mat_Plaster_White", (0.74, 0.72, 0.68, 1.0), roughness=0.85,
            normal_tex="plaster_cream_normal.png",
            roughness_tex="plaster_cream_roughness.png",
            normal_strength=0.28,
        ),
        "plaster_terracotta": get_pbr_material(
            "Mat_Plaster_Terracotta", (0.40, 0.14, 0.10, 1.0), roughness=0.82,
            normal_tex="plaster_cream_normal.png", normal_strength=0.35,
        ),
        "plaster_lime": get_pbr_material(
            "Mat_Plaster_Lime", (0.42, 0.52, 0.22, 1.0), roughness=0.82,
            normal_tex="plaster_cream_normal.png", normal_strength=0.30,
        ),
        "plaster_gym": get_pbr_material(
            "Mat_Plaster_Gym", (0.60, 0.50, 0.30, 1.0), roughness=0.84,
            normal_tex="plaster_cream_normal.png", normal_strength=0.35,
        ),
        "plaster_logistics": get_pbr_material(
            "Mat_Plaster_Logistics", (0.11, 0.29, 0.16, 1.0), roughness=0.82,
        ),
        "spichlerz_plaster": get_pbr_material(
            "Mat_Spichlerz_Plaster", (0.50, 0.45, 0.35, 1.0), roughness=0.90,
            color_tex="spichlerz_plaster_real.jpg",
            normal_tex="spichlerz_plaster_normal.png",
            normal_strength=0.65,
        ),
        "sandstone": get_pbr_material(
            "Mat_Sandstone", (0.58, 0.54, 0.47, 1.0), roughness=0.82,
            color_tex="sandstone_color.jpg",
            normal_tex="sandstone_normal.png",
            roughness_tex="sandstone_roughness.png",
            normal_strength=0.75,
        ),
        "sandstone_plinth": get_pbr_material(
            "Mat_Sandstone_Plinth", (0.52, 0.48, 0.41, 1.0), roughness=0.85,
            color_tex="sandstone_plinth_color.jpg",
            normal_tex="sandstone_plinth_normal.png",
            roughness_tex="sandstone_plinth_roughness.png",
            normal_strength=0.85,
        ),
        "tower_stone": get_pbr_material(
            "Mat_Tower_Stone", (0.52, 0.49, 0.43, 1.0), roughness=0.88,
            color_tex="tower_stone_color.jpg",
            normal_tex="tower_stone_normal.png",
            roughness_tex="tower_stone_roughness.png",
            normal_strength=1.0,
        ),
        "brick_gothic": get_pbr_material(
            "Mat_Brick_Gothic", (0.38, 0.17, 0.11, 1.0), roughness=0.86,
            color_tex="brick_gothic_color.jpg",
            normal_tex="brick_gothic_normal.png",
            roughness_tex="brick_gothic_roughness.png",
            normal_strength=0.95,
        ),
        "brick_vault": get_pbr_material(
            "Mat_Brick_Vault", (0.42, 0.18, 0.11, 1.0), roughness=0.86,
            color_tex="brick_vault_real.jpg",
            normal_tex="brick_vault_normal.png",
            normal_strength=0.95,
        ),
        "roof_slate": get_pbr_material(
            "Mat_Roof_Slate", (0.12, 0.14, 0.17, 1.0), roughness=0.58,
            color_tex="roof_slate_color.jpg",
            normal_tex="roof_slate_normal.png",
            roughness_tex="roof_slate_roughness.png",
            normal_strength=1.0,
        ),
        "roof_terracotta": get_pbr_material(
            "Mat_Roof_Terracotta", (0.38, 0.16, 0.10, 1.0), roughness=0.78,
            normal_tex="roof_slate_normal.png", normal_strength=0.75,
        ),
        "zinc_gutter": get_pbr_material(
            "Mat_Zinc_Gutter", (0.20, 0.22, 0.24, 1.0), roughness=0.42, metallic=0.78,
        ),
        "copper_aged": get_pbr_material(
            "Mat_Copper_Aged", (0.18, 0.25, 0.22, 1.0), roughness=0.44, metallic=0.70,
        ),
        "window_frame_wood": get_pbr_material(
            "Mat_Window_Frame_Wood", (0.20, 0.12, 0.07, 1.0), roughness=0.42,
            color_tex="wood_window_color.jpg",
            normal_tex="wood_window_normal.png",
            roughness_tex="wood_window_roughness.png",
            normal_strength=0.30,
        ),
        "window_frame_white": get_pbr_material(
            "Mat_Window_Frame_White", (0.72, 0.70, 0.66, 1.0), roughness=0.42,
        ),
        "glass_window": get_pbr_material(
            "Mat_Glass_Window", (0.05, 0.08, 0.12, 1.0), roughness=0.05, metallic=0.35, alpha=0.68,
        ),
        "stained_glass": get_pbr_material(
            "Mat_Stained_Glass", (0.22, 0.32, 0.42, 1.0), roughness=0.14, metallic=0.15, alpha=0.78,
            emission=(0.24, 0.30, 0.34, 1.0), emission_strength=0.35,
        ),
        "wrought_iron": get_pbr_material(
            "Mat_Wrought_Iron", (0.07, 0.08, 0.09, 1.0), roughness=0.40, metallic=0.86,
        ),
        "brass": get_pbr_material(
            "Mat_Brass", (0.68, 0.52, 0.18, 1.0), roughness=0.28, metallic=0.92,
        ),
        "coat_of_arms": get_pbr_material(
            "Mat_Coat_Of_Arms", (0.58, 0.54, 0.47, 1.0), roughness=0.78,
            color_tex="coat_of_arms_sculpted.jpg",
            normal_tex="coat_of_arms_normal.png",
            roughness_tex="coat_of_arms_roughness.png",
            normal_strength=1.0,
        ),
        "tower_clock": get_pbr_material(
            "Mat_Tower_Clock", (0.85, 0.83, 0.78, 1.0), roughness=0.36,
            color_tex="tower_clock_color.jpg",
            normal_tex="tower_clock_normal.png",
            roughness_tex="tower_clock_roughness.png",
            normal_strength=0.70,
        ),

        # --- Real Interior Signature Photo Surfaces ---
        "door_baroque_oak": get_pbr_material(
            "Mat_Door_Baroque_Oak", (0.24, 0.15, 0.09, 1.0), roughness=0.42,
            color_tex="door_baroque_oak_real.jpg",
            normal_tex="door_baroque_oak_normal.png",
            roughness_tex="door_baroque_oak_roughness.png",
            normal_strength=0.45,
        ),
        "door_baroque_leaf": get_pbr_material(
            "Mat_Door_Baroque_Leaf", (0.24, 0.15, 0.09, 1.0), roughness=0.42,
            color_tex="door_baroque_leaf.jpg",
            normal_tex="door_baroque_oak_normal.png",
            roughness_tex="door_baroque_oak_roughness.png",
            normal_strength=0.45,
        ),
        "stucco_rococo_ceiling": get_pbr_material(
            "Mat_Stucco_Rococo_Ceiling", (0.62, 0.60, 0.56, 1.0), roughness=0.78,
            color_tex="stucco_rococo_ceiling_real.jpg",
            normal_tex="stucco_rococo_ceiling_normal.png",
            normal_strength=0.95,
        ),
        "staircase_dome_turquoise": get_pbr_material(
            "Mat_Staircase_Dome_Turquoise", (0.28, 0.46, 0.44, 1.0), roughness=0.44,
            color_tex="staircase_dome_turquoise.jpg",
            normal_tex="staircase_dome_normal.png",
            normal_strength=0.85,
        ),
        "staircase_marble_wall": get_pbr_material(
            "Mat_Staircase_Marble_Wall", (0.50, 0.48, 0.46, 1.0), roughness=0.42,
            color_tex="staircase_marble_wall.jpg",
            normal_tex="staircase_marble_wall_normal.png",
            normal_strength=0.45,
        ),
        "fireplace_historyczna": get_pbr_material(
            "Mat_Fireplace_Historyczna", (0.52, 0.42, 0.24, 1.0), roughness=0.32,
            color_tex="fireplace_historyczna_real.jpg",
        ),
        "fireplace_ballroom": get_pbr_material(
            "Mat_Fireplace_Ballroom", (0.50, 0.46, 0.42, 1.0), roughness=0.58,
            color_tex="fireplace_ballroom_real.jpg",
        ),
        "portraits_gallery": get_pbr_material(
            "Mat_Portraits_Gallery", (0.56, 0.52, 0.46, 1.0), roughness=0.45,
            color_tex="portraits_gallery_real.jpg",
            normal_tex="portraits_gallery_normal.png",
            normal_strength=0.45,
        ),
        "park_map_board": get_pbr_material(
            "Mat_Park_Map_Board", (0.62, 0.60, 0.55, 1.0), roughness=0.52,
            color_tex="park_map_board_real.jpg",
        ),
        "logistics_charts": get_pbr_material(
            "Mat_Logistics_Charts", (0.62, 0.60, 0.58, 1.0), roughness=0.55,
            color_tex="logistics_charts_real.jpg",
        ),
        "marble_checker": get_pbr_material(
            "Mat_Marble_Checker", (0.55, 0.55, 0.55, 1.0), roughness=0.26,
            color_tex="marble_checker_color.jpg",
            normal_tex="marble_checker_normal.png",
            normal_strength=0.40,
        ),
        "marble_white": get_pbr_material(
            "Mat_Marble_White", (0.64, 0.63, 0.60, 1.0), roughness=0.28,
        ),
        "marble_grey": get_pbr_material(
            "Mat_Marble_Grey", (0.36, 0.37, 0.39, 1.0), roughness=0.32,
        ),
        "parquet_oak": get_pbr_material(
            "Mat_Parquet_Oak", (0.46, 0.33, 0.19, 1.0), roughness=0.38,
            color_tex="parquet_oak_color.jpg",
            normal_tex="parquet_oak_normal.png",
            roughness_tex="parquet_oak_roughness.png",
            normal_strength=0.32,
        ),
        "gym_parquet": get_pbr_material(
            "Mat_Gym_Parquet", (0.52, 0.36, 0.20, 1.0), roughness=0.36,
            color_tex="parquet_oak_color.jpg",
            normal_tex="parquet_oak_normal.png",
            roughness_tex="parquet_oak_roughness.png",
            normal_strength=0.25,
        ),
        "oak_dark": get_pbr_material(
            "Mat_Oak_Dark", (0.18, 0.11, 0.07, 1.0), roughness=0.40,
            color_tex="oak_paneling_color.jpg",
            normal_tex="oak_paneling_normal.png",
            roughness_tex="oak_paneling_roughness.png",
            normal_strength=0.30,
        ),
        "oak_honey": get_pbr_material(
            "Mat_Oak_Honey", (0.44, 0.30, 0.16, 1.0), roughness=0.40,
            color_tex="oak_honey_color.jpg",
            normal_tex="oak_honey_normal.png",
            roughness_tex="oak_honey_roughness.png",
            normal_strength=0.30,
        ),
        "wood_ceiling_coffer": get_pbr_material(
            "Mat_Wood_Ceiling_Coffer", (0.16, 0.10, 0.06, 1.0), roughness=0.40,
            color_tex="wood_ceiling_coffer_color.jpg",
            normal_tex="wood_ceiling_coffer_normal.png",
            roughness_tex="wood_ceiling_coffer_roughness.png",
            normal_strength=0.28,
        ),
        "wood_desk": get_pbr_material(
            "Mat_Wood_Desk", (0.60, 0.48, 0.32, 1.0), roughness=0.42,
            color_tex="wood_desk_color.jpg",
            normal_tex="wood_desk_normal.png",
            roughness_tex="wood_desk_roughness.png",
            normal_strength=0.22,
        ),
        "delft_panel_wall": get_pbr_material(
            "Mat_Delft_Panel_Wall", (0.68, 0.67, 0.65, 1.0), roughness=0.34,
            color_tex="delft_panel_wall.jpg",
            normal_tex="delft_panel_normal.png",
            normal_strength=0.55,
        ),
        "delft_full_wall": get_pbr_material(
            "Mat_Delft_Full_Wall", (0.68, 0.67, 0.65, 1.0), roughness=0.28,
            color_tex="delft_full_wall.jpg",
            normal_tex="delft_full_normal.png",
            normal_strength=0.55,
        ),
        "stolowka_tiles": get_pbr_material(
            "Mat_Stolowka_Tiles", (0.54, 0.50, 0.44, 1.0), roughness=0.36,
            color_tex="stolowka_tiles_color.jpg",
        ),
        "tile_modern": get_pbr_material(
            "Mat_Tile_Modern", (0.54, 0.53, 0.50, 1.0), roughness=0.40,
        ),
        "tile_stove_green": get_pbr_material(
            "Mat_Tile_Stove_Green", (0.14, 0.30, 0.22, 1.0), roughness=0.22,
        ),
        "stone_tile": get_pbr_material(
            "Mat_Stone_Tile", (0.50, 0.48, 0.44, 1.0), roughness=0.76,
            color_tex="sandstone_color.jpg",
            normal_tex="sandstone_normal.png",
            roughness_tex="sandstone_roughness.png",
            normal_strength=0.55,
        ),
        "cobble_granite": get_pbr_material(
            "Mat_Cobble_Granite", (0.36, 0.35, 0.33, 1.0), roughness=0.72,
            color_tex="cobble_granite_color.jpg",
            normal_tex="cobble_granite_normal.png",
            roughness_tex="cobble_granite_roughness.png",
            normal_strength=1.0,
        ),
        "chalkboard_green": get_pbr_material(
            "Mat_Chalkboard_Green", (0.07, 0.18, 0.11, 1.0), roughness=0.80,
            color_tex="chalkboard_green_color.jpg",
            normal_tex="chalkboard_green_normal.png",
            roughness_tex="chalkboard_green_roughness.png",
            normal_strength=0.20,
        ),
        "screen_black": get_pbr_material(
            "Mat_Screen_Black", (0.05, 0.07, 0.10, 1.0), roughness=0.18, metallic=0.2,
            emission=(0.10, 0.18, 0.28, 1.0), emission_strength=0.35,
        ),
        "whiteboard": get_pbr_material(
            "Mat_Whiteboard", (0.68, 0.69, 0.70, 1.0), roughness=0.26,
        ),
        "lamp_warm": get_pbr_material(
            "Mat_Lamp_Warm", (0.95, 0.84, 0.64, 1.0), roughness=0.25,
            emission=(1.0, 0.86, 0.62, 1.0), emission_strength=1.6,
        ),
        "curtain_fabric": get_pbr_material(
            "Mat_Curtain_Fabric", (0.36, 0.09, 0.10, 1.0), roughness=0.88,
            color_tex="curtain_fabric_color.jpg",
            normal_tex="fabric_weave_normal.png",
            roughness_tex="fabric_weave_roughness.png",
            normal_strength=0.35,
        ),
        "chair_red": get_pbr_material(
            "Mat_Chair_Red", (0.44, 0.10, 0.10, 1.0), roughness=0.86,
            color_tex="chair_red_color.jpg",
            normal_tex="fabric_weave_normal.png",
            roughness_tex="fabric_weave_roughness.png",
            normal_strength=0.32,
        ),
        "chair_green": get_pbr_material(
            "Mat_Chair_Green", (0.16, 0.34, 0.16, 1.0), roughness=0.86,
            color_tex="chair_green_color.jpg",
            normal_tex="fabric_weave_normal.png",
            roughness_tex="fabric_weave_roughness.png",
            normal_strength=0.32,
        ),
        "chair_orange": get_pbr_material(
            "Mat_Chair_Orange", (0.54, 0.30, 0.10, 1.0), roughness=0.86,
            color_tex="chair_orange_color.jpg",
            normal_tex="fabric_weave_normal.png",
            roughness_tex="fabric_weave_roughness.png",
            normal_strength=0.32,
        ),
        "chair_blue": get_pbr_material(
            "Mat_Chair_Blue", (0.12, 0.22, 0.40, 1.0), roughness=0.86,
            color_tex="chair_blue_color.jpg",
            normal_tex="fabric_weave_normal.png",
            roughness_tex="fabric_weave_roughness.png",
            normal_strength=0.32,
        ),
        "mat_gym_green": get_pbr_material("Mat_Gym_WallMat", (0.08, 0.26, 0.14, 1.0), roughness=0.68),
        "steel_lab": get_pbr_material("Mat_Steel_Lab", (0.58, 0.60, 0.62, 1.0), roughness=0.30, metallic=0.80),
        "portrait_frame": get_pbr_material(
            "Mat_Portrait_Art", (0.46, 0.40, 0.34, 1.0), roughness=0.42,
            color_tex="portrait_royal_oil.jpg",
            normal_tex="portrait_royal_oil_normal.png",
            normal_strength=0.25,
        ),
        "book_red": get_pbr_material("Mat_Book_Red", (0.42, 0.10, 0.09, 1.0), roughness=0.78),
        "book_blue": get_pbr_material("Mat_Book_Blue", (0.10, 0.18, 0.38, 1.0), roughness=0.78),
        "book_green": get_pbr_material("Mat_Book_Green", (0.11, 0.30, 0.16, 1.0), roughness=0.78),
        "stable_blue": get_pbr_material("Mat_Stable_Blue", (0.09, 0.17, 0.36, 1.0), roughness=0.64),
        "pitch_red": get_pbr_material("Mat_Pitch_Red", (0.44, 0.16, 0.11, 1.0), roughness=0.84),
        "sand_arena": get_pbr_material("Mat_Sand_Arena", (0.56, 0.52, 0.44, 1.0), roughness=0.94),
        "hedge_boxwood": get_pbr_material("Mat_Hedge_Boxwood", (0.11, 0.24, 0.08, 1.0), roughness=0.88),
        "bark_dark": get_pbr_material("Mat_Bark_Dark", (0.18, 0.13, 0.09, 1.0), roughness=0.92),
        "foliage_park": get_pbr_material("Mat_Foliage_Park", (0.12, 0.27, 0.09, 1.0), roughness=0.88),
        "foliage_conifer": get_pbr_material("Mat_Foliage_Conifer", (0.07, 0.18, 0.09, 1.0), roughness=0.88),
        "asphalt": get_pbr_material("Mat_Asphalt", (0.16, 0.17, 0.19, 1.0), roughness=0.88),
        "water_pond": get_pbr_material("Mat_Water_Pond", (0.07, 0.16, 0.13, 1.0), roughness=0.08, metallic=0.18),
    }
