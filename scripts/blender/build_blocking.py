#!/usr/bin/env python3
"""
Blender 45s Jointless Capsule Proxy Blocking Generator.

Reads `<project_dir>/beats.json`, builds a jointless capsule proxy scene
(NO rigging, NO skeletal animation — only character positions, environment
volumes, prop proxies, high-tension cinematic camera trajectories, handheld
micro-shake, and exact frame-locked timeline camera markers), saves `.blend`,
and renders a 1280x720 24fps 45.0s MP4 for HappyWan `video_references`.

Usage:
  /Applications/Blender.app/Contents/MacOS/Blender --background \
    --python scripts/blender/build_blocking.py -- \
    --project-dir projects/signal_zero
"""

from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
import sys
from pathlib import Path

import bpy
from mathutils import Vector


def parse_args() -> argparse.Namespace:
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    else:
        argv = []
    parser = argparse.ArgumentParser(description="Build & render 45s Blender Capsule Proxy Blocking.")
    parser.add_argument("--project-dir", required=True)
    parser.add_argument("--skip-render", action="store_true")
    return parser.parse_args(argv)


def clear_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_mat(name: str, rgba: tuple[float, float, float, float], emission: float = 0.0) -> bpy.types.Material:
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    mat.diffuse_color = rgba
    nodes = mat.node_tree.nodes
    bsdf = nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Roughness"].default_value = 0.55
        if emission > 0.0 and "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = rgba
            bsdf.inputs["Emission Strength"].default_value = emission
    return mat


def create_capsule_proxy(name: str, height: float, radius: float, mat: bpy.types.Material) -> bpy.types.Object:
    """Create a strictly jointless capsule proxy (cylinder + top/bottom spheres joined)."""
    cyl_h = max(0.2, height - 2.0 * radius)
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=radius, depth=cyl_h, location=(0, 0, radius + cyl_h / 2.0))
    body = bpy.context.active_object
    body.name = name

    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=radius, location=(0, 0, radius + cyl_h))
    head = bpy.context.active_object
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=radius, location=(0, 0, radius))
    base = bpy.context.active_object

    bpy.ops.object.select_all(action="DESELECT")
    body.select_set(True)
    head.select_set(True)
    base.select_set(True)
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.join()

    # Set origin to floor contact (0, 0, 0)
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
    body.data.materials.append(mat)
    return body


def build_environment() -> None:
    mat_floor = make_mat("Mat_Floor", (0.08, 0.09, 0.11, 1.0))
    mat_wall = make_mat("Mat_Wall", (0.05, 0.06, 0.08, 1.0))
    mat_console = make_mat("Mat_Console", (0.14, 0.16, 0.20, 1.0))
    mat_red = make_mat("Mat_RedGlow", (0.95, 0.12, 0.12, 1.0), emission=4.0)
    mat_cyan = make_mat("Mat_CyanGlow", (0.12, 0.85, 1.0, 1.0), emission=5.0)
    mat_earth = make_mat("Mat_Earth", (0.18, 0.48, 0.88, 1.0), emission=2.5)
    mat_visor = make_mat("Mat_Visor", (0.72, 0.56, 0.22, 1.0))

    # Ops Deck floor (BG_1 + BG_2)
    bpy.ops.mesh.primitive_plane_add(size=14.0, location=(0.0, 0.0, 0.0))
    floor = bpy.context.active_object
    floor.name = "BG_Floor"
    floor.data.materials.append(mat_floor)

    # Left & Right structural bulkheads
    for side, x in [("Left", -3.4), ("Right", 3.4)]:
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(x, 0.0, 1.7))
        wall = bpy.context.active_object
        wall.name = f"BG_Wall_{side}"
        wall.scale = (0.25, 10.0, 3.4)
        wall.data.materials.append(mat_wall)

    # Ceiling bulkhead
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 3.3))
    ceil = bpy.context.active_object
    ceil.name = "BG_Ceiling"
    ceil.scale = (7.0, 10.0, 0.2)
    ceil.data.materials.append(mat_wall)

    # Airlock Observation Window Frame (BG_2) at Y = +4.2
    for name, loc, scl in [
        ("BG2_Frame_Top", (0.0, 4.2, 2.95), (6.8, 0.35, 0.5)),
        ("BG2_Frame_Bot", (0.0, 4.2, 0.45), (6.8, 0.35, 0.9)),
    ]:
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
        obj = bpy.context.active_object
        obj.name = name
        obj.scale = scl
        obj.data.materials.append(mat_wall)

    # Giant Earth curve proxy outside Airlock Window
    bpy.ops.mesh.primitive_uv_sphere_add(segments=36, ring_count=20, radius=7.5, location=(0.0, 14.5, -5.2))
    earth = bpy.context.active_object
    earth.name = "BG2_Earth_Horizon"
    earth.data.materials.append(mat_earth)

    # OBJ_4: Red Warning Console at (0.0, 1.35, 0.5)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 1.35, 0.5))
    console = bpy.context.active_object
    console.name = "OBJ_4_RedConsole"
    console.scale = (1.6, 0.75, 1.0)
    console.data.materials.append(mat_console)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 1.32, 1.05))
    screen = bpy.context.active_object
    screen.name = "OBJ_4_ScreenGlow"
    screen.scale = (0.75, 0.08, 0.24)
    screen.data.materials.append(mat_red)

    # OBJ_1: Glowing Cyan Data Core on console
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.07, depth=0.28, location=(0.0, 1.1, 1.14))
    core = bpy.context.active_object
    core.name = "OBJ_1_DataCore"
    core.data.materials.append(mat_cyan)

    # OBJ_2: Cracked Visor Helmet on left rack
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.16, location=(-1.25, 1.55, 1.15))
    helmet = bpy.context.active_object
    helmet.name = "OBJ_2_CrackedVisor"
    helmet.data.materials.append(mat_visor)

    # OBJ_3: Override Keycard slot marker
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.25, 1.25, 1.02))
    key = bpy.context.active_object
    key.name = "OBJ_3_OverrideKeycard"
    key.scale = (0.08, 0.14, 0.02)
    key.data.materials.append(mat_red)


def setup_lights() -> None:
    # Cold cyan console bounce light
    bpy.ops.object.light_add(type="AREA", location=(0.0, 1.15, 1.35))
    cyan_l = bpy.context.active_object
    cyan_l.name = "Light_CyanConsole"
    cyan_l.data.color = (0.18, 0.78, 1.0)
    cyan_l.data.energy = 60.0

    # Crimson emergency key light
    bpy.ops.object.light_add(type="POINT", location=(-1.6, 0.4, 2.7))
    red_l = bpy.context.active_object
    red_l.name = "Light_CrimsonBeacon"
    red_l.data.color = (1.0, 0.12, 0.12)
    red_l.data.energy = 120.0

    # Cold blue Earth rim backlight
    bpy.ops.object.light_add(type="AREA", location=(0.0, 4.0, 1.9))
    earth_l = bpy.context.active_object
    earth_l.name = "Light_EarthRim"
    earth_l.rotation_euler = (math.radians(90), 0.0, 0.0)
    earth_l.data.color = (0.42, 0.68, 1.0)
    earth_l.data.energy = 180.0


def aim_camera_at(cam_obj: bpy.types.Object, loc: Vector, target: Vector) -> None:
    cam_obj.location = loc
    direction = target - loc
    if direction.length < 1e-4:
        direction = Vector((0.0, 1.0, 0.0))
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def add_beat_camera(scene: bpy.types.Scene, beat: dict) -> bpy.types.Object:
    cam_data = bpy.data.cameras.new(name=f"Cam_{beat['id']}")
    cam_data.lens = float(beat["lens_mm"])
    cam_data.sensor_width = 36.0
    cam_obj = bpy.data.objects.new(name=f"Cam_{beat['id']}", object_data=cam_data)
    scene.collection.objects.link(cam_obj)

    sf = int(beat["start_frame"])
    ef = max(sf + 1, int(beat["end_frame"]) - 1)
    c_start = Vector(beat["cam_start"])
    c_end = Vector(beat["cam_end"])
    l_start = Vector(beat["look_start"])
    l_end = Vector(beat["look_end"])

    note_lower = beat["camera_note"].lower()
    is_handheld = any(k in note_lower for k in ("handheld", "whip", "shake", "glitch", "crash"))
    is_dead_still = "dead-still" in note_lower

    # Sample keyframes across the beat so handheld micro-shake & easing feel cinematic
    steps = 8 if is_handheld else 3
    for i in range(steps + 1):
        t = i / steps
        frame = int(round(sf + (ef - sf) * t))

        # Ease curve: crash zoom / whip snaps fast, dead-still is pure linear
        if "crash" in note_lower or "whip" in note_lower:
            eased = 1.0 - pow(1.0 - t, 3)
        elif is_dead_still:
            eased = t
        else:
            eased = t * t * (3.0 - 2.0 * t)

        pos = c_start.lerp(c_end, eased)
        look = l_start.lerp(l_end, eased)

        if is_handheld and not is_dead_still:
            amp = 0.045 if ("shake" in note_lower or "whip" in note_lower) else 0.018
            pos = pos + Vector((
                math.sin(frame * 0.65) * amp,
                math.cos(frame * 0.42) * amp * 0.5,
                math.sin(frame * 0.91) * amp,
            ))

        aim_camera_at(cam_obj, pos, look)
        cam_obj.keyframe_insert(data_path="location", frame=frame)
        cam_obj.keyframe_insert(data_path="rotation_euler", frame=frame)

    # Bind camera to exact beat start_frame via timeline marker
    marker = scene.timeline_markers.new(name=beat["id"], frame=sf)
    marker.camera = cam_obj
    return cam_obj


def configure_render(scene: bpy.types.Scene, data: dict, frames_dir: Path) -> None:
    scene.render.resolution_x = int(data["resolution"][0])
    scene.render.resolution_y = int(data["resolution"][1])
    scene.render.resolution_percentage = 100
    scene.render.fps = int(data["fps"])
    scene.frame_start = 0
    scene.frame_end = int(data["total_frames"]) - 1

    # Use BLENDER_WORKBENCH for razor-fast, clean silhouette/camera proxy blocking
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "MATERIAL"
    scene.display.shading.show_shadows = True
    scene.display.shading.show_cavity = True

    if scene.world is None:
        scene.world = bpy.data.worlds.new("World")
    scene.world.color = (0.015, 0.018, 0.026)

    frames_dir.mkdir(parents=True, exist_ok=True)
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 88
    scene.render.filepath = str(frames_dir / "frame_")


def main() -> int:
    args = parse_args()
    project_dir = Path(args.project_dir).resolve()
    beats_path = project_dir / "beats.json"
    data = json.loads(beats_path.read_text(encoding="utf-8"))

    clear_scene()
    scene = bpy.context.scene

    build_environment()
    setup_lights()

    # Strictly jointless capsule proxies for Elena & Marcus
    mat_elena = make_mat("Mat_ElenaProxy", (0.72, 0.78, 0.86, 1.0))
    mat_marcus = make_mat("Mat_MarcusProxy", (0.28, 0.34, 0.44, 1.0))
    elena = create_capsule_proxy("CHAR_A_Elena_Capsule", height=1.70, radius=0.22, mat=mat_elena)
    marcus = create_capsule_proxy("CHAR_B_Marcus_Capsule", height=1.84, radius=0.24, mat=mat_marcus)

    first_cam = None
    for beat in data["beats"]:
        sf = int(beat["start_frame"])
        ef = max(sf, int(beat["end_frame"]) - 1)
        elena.location = Vector(beat["elena_pos"])
        marcus.location = Vector(beat["marcus_pos"])
        # Hold capsule position flat across each beat (Blender 4.x & 5.x safe, zero robotic sliding)
        for frame in (sf, ef):
            elena.keyframe_insert(data_path="location", frame=frame)
            marcus.keyframe_insert(data_path="location", frame=frame)

        cam = add_beat_camera(scene, beat)
        if first_cam is None:
            first_cam = cam

    scene.camera = first_cam

    out_dir = project_dir / "assets" / "blocking"
    frames_dir = out_dir / "_frames"
    out_dir.mkdir(parents=True, exist_ok=True)
    blend_path = out_dir / "signal_zero_blocking.blend"
    mp4_path = out_dir / "signal_zero_blocking_45s.mp4"

    configure_render(scene, data, frames_dir)
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    print(f"[blender] saved {blend_path}")

    if not args.skip_render:
        bpy.ops.render.render(animation=True)
        ffmpeg_bin = shutil.which("ffmpeg")
        if not ffmpeg_bin:
            print("ERROR: ffmpeg not found on PATH", file=sys.stderr)
            return 1
        cmd = [
            ffmpeg_bin,
            "-y",
            "-framerate",
            str(int(data["fps"])),
            "-start_number",
            "0",
            "-i",
            str(frames_dir / "frame_%04d.jpg"),
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-crf",
            "20",
            str(mp4_path),
        ]
        subprocess.run(cmd, check=True)
        shutil.rmtree(frames_dir, ignore_errors=True)
        print(f"[blender] encoded 45s MP4 -> {mp4_path}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
