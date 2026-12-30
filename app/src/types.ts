import * as THREE from "three";

export interface PalaceTransform {
  origin_world: [number, number, number];
  theta_deg: number;
  theta_rad: number;
  vx: [number, number];
  vy: [number, number];
  span_u_m: number;
  span_v_m: number;
  eave_h_m: number;
  ridge_h_m: number;
  tower_world: [number, number];
  tower_uv: [number, number];
  tower_height_m: number;
}

export interface RoomNode {
  id: string;
  code: string;
  display_code?: string;
  name: string;
  building: string;
  bldg_uid?: string;
  floor: number;
  polygon_uv?: [number, number][];
  area_m2?: number;
  spawn_uv?: [number, number];
  local_uv_box?: [number, number, number, number];
  size_m: [number, number, number];
  world_spawn: [number, number, number];
  ceiling_type: string;
  floor_material: string;
  wall_style: string;
  furniture_preset: string;
  subjects: string[];
  connected_to: string[];
  confidence?: string;
  source?: string;
  verification: string;
}

export interface RoomsGraph {
  project: string;
  palace_transform: PalaceTransform;
  stats: Record<string, number>;
  rooms: RoomNode[];
}

export interface DoorMeta {
  id: string;
  label: string;
  hinge_world: [number, number, number];
  yaw_rad: number;
  width_m: number;
  height_m: number;
  double: boolean;
  swing?: number;
}

export type TimePreset = "morning" | "noon" | "golden" | "night";

/** Convert Blender Z-Up (X=East, Y=North, Z=Up) -> Three.js glTF Y-Up (X=East, Y=Up, Z=-North). */
export function blenderToThree(x: number, y: number, z: number): THREE.Vector3 {
  return new THREE.Vector3(x, z, -y);
}

/** Convert Three.js Y-Up -> Blender Z-Up (East, North, Up). */
export function threeToBlender(v: THREE.Vector3): [number, number, number] {
  return [v.x, -v.z, v.y];
}
