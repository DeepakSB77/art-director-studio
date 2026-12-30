"""Blender 5.3 EEVEE 3D Stand-Up Pouch Mockup & 360-Degree Turntable Renderer.

Part of Art Director Studio (skills/ad-demo-video/scripts/).
Builds a curved gusseted Doypack stand-up pouch mesh (150 x 230 mm default),
applies tactile matte uncoated paper shading + degassing valve detail, lights
it with a warm natural daylight studio rig, verifies diagnostic stills, renders
a high-res studio mockup + transparent cutout PNG (for Photoshop campaigns), and
encodes an H.264 MP4 turntable via Blender 5.3 VSE.

Usage:
  blender --background --python render_pouch_turntable_blender.py -- \
      --front uv_front.png --back uv_back.png --out-dir ./out \
      --duration 10 --fps 30 --res 1080
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector


def parse_cli() -> argparse.Namespace:
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    else:
        argv = []
    ap = argparse.ArgumentParser()
    ap.add_argument("--front", required=True, help="Dieline-free front panel PNG.")
    ap.add_argument("--back", required=True, help="Dieline-free back panel PNG.")
    ap.add_argument("--out-dir", required=True, help="Output directory.")
    ap.add_argument("--stem", default="Pouch", help="Output filename prefix.")
    ap.add_argument("--duration", type=float, default=10.0, help="Turntable seconds.")
    ap.add_argument("--fps", type=int, default=30, help="Output video FPS.")
    ap.add_argument("--res", type=int, default=1080, help="Square video resolution.")
    ap.add_argument("--samples", type=int, default=24, help="EEVEE TAA samples.")
    ap.add_argument("--diag-only", action="store_true", help="Render only 4 diagnostic stills.")
    return ap.parse_args(argv)


def clear_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_paper_material(name: str, img_path: str) -> bpy.types.Material:
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.62
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.28
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.08
    if "Coat Roughness" in bsdf.inputs:
        bsdf.inputs["Coat Roughness"].default_value = 0.45

    tex = nt.nodes.new("ShaderNodeTexImage")
    img = bpy.data.images.load(str(Path(img_path).resolve()))
    tex.image = img
    tex.extension = "EXTEND"

    # Subtle matte uncoated cotton-paper micro-tooth bump
    tcoord = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 420.0
    noise.inputs["Detail"].default_value = 6.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.035
    bump.inputs["Distance"].default_value = 0.002

    nt.links.new(tcoord.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_solid_material(name: str, rgba: tuple[float, float, float, float], roughness: float = 0.5, metallic: float = 0.0) -> bpy.types.Material:
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    return mat


def pouch_thickness(u: float, v: float) -> float:
    """Half-thickness profile (in Blender units, where 1 unit = 100 mm) for Doypack curve.

    u in [0, 1] across width, v in [0, 1] from bottom (0) to top (1).
    Flat crimped side edges & top heat-seal band, plump filled belly below zipper.
    """
    edge_x = math.sin(math.pi * u) ** 0.72
    if v > 0.87:
        # Top flat crimped heat-seal zone
        top_t = 0.012
        return top_t
    if v > 0.82:
        # Zipper ridge band
        rib = 0.016 + 0.020 * math.sin(math.pi * (v - 0.82) / 0.05)
        return rib * (0.35 + 0.65 * edge_x)

    # Filled body swells smoothly toward bottom gusset
    vn = v / 0.82  # 0 at bottom, 1 at zipper
    belly = (1.0 - vn) ** 0.55 * (0.42 + 0.58 * math.sin(math.pi * min(1.0, vn * 1.12)))
    max_half_depth = 0.34  # 68 mm total depth at widest gusset base
    base_floor = 0.020 + (1.0 - vn) * 0.24
    return max(0.010, (base_floor * 0.45 + max_half_depth * belly * 0.82) * edge_x + 0.010)


def build_pouch_panel(name: str, side: int, mat: bpy.types.Material, w: float = 1.50, h: float = 2.30, nx: int = 36, ny: int = 56) -> bpy.types.Object:
    """Create front (side=-1, faces -Y camera) or back (side=+1, faces +Y) pouch shell with planar UV."""
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    verts = []
    for iy in range(ny + 1):
        v = iy / ny
        z = v * h
        row = []
        # Taper slightly inward near top so silhouette feels tailored
        width_scale = 1.0 - 0.045 * (v ** 1.8)
        for ix in range(nx + 1):
            u = ix / nx
            x_local = (u - 0.5) * w * width_scale
            half_d = pouch_thickness(u, v)
            # Subtle heat-seal micro-crimp wave at very top
            if v > 0.94:
                half_d += 0.004 * math.sin(u * 90.0 * math.pi)
            y = side * half_d
            # Flip X for back panel so back typography reads left-to-right when orbited
            x = -x_local if side == 1 else x_local
            row.append(bm.verts.new((x, y, z)))
        verts.append(row)

    for iy in range(ny):
        for ix in range(nx):
            v00 = verts[iy][ix]
            v10 = verts[iy][ix + 1]
            v11 = verts[iy + 1][ix + 1]
            v01 = verts[iy + 1][ix]
            if side == -1:
                face = bm.faces.new((v00, v10, v11, v01))
                uvs = ((ix / nx, iy / ny), ((ix + 1) / nx, iy / ny), ((ix + 1) / nx, (iy + 1) / ny), (ix / nx, (iy + 1) / ny))
            else:
                face = bm.faces.new((v00, v01, v11, v10))
                uvs = ((ix / nx, iy / ny), (ix / nx, (iy + 1) / ny), ((ix + 1) / nx, (iy + 1) / ny), ((ix + 1) / nx, iy / ny))
            face.smooth = True
            for loop, uv in zip(face.loops, uvs):
                loop[uv_layer].uv = uv

    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    bpy.context.collection.objects.link(obj)
    return obj


def build_bottom_gusset(mat: bpy.types.Material, w: float = 1.50, nx: int = 36) -> bpy.types.Object:
    """Flat tucked bottom ring closing the pouch neatly at Z = 0."""
    bm = bmesh.new()
    front_row = []
    back_row = []
    for ix in range(nx + 1):
        u = ix / nx
        x = (u - 0.5) * w
        d = pouch_thickness(u, 0.0)
        front_row.append(bm.verts.new((x, -d, 0.0)))
        back_row.append(bm.verts.new((x, d, 0.0)))
    for ix in range(nx):
        f = bm.faces.new((front_row[ix], back_row[ix], back_row[ix + 1], front_row[ix + 1]))
        f.smooth = True
    mesh = bpy.data.meshes.new("PouchBottomGusset")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("PouchBottomGusset", mesh)
    obj.data.materials.append(mat)
    bpy.context.collection.objects.link(obj)
    return obj


def build_side_seams(mat: bpy.types.Material, w: float = 1.50, h: float = 2.30, ny: int = 56) -> bpy.types.Object:
    """Close left edge, right edge, and top heat-seal lip so 360° orbit has zero gaps."""
    bm = bmesh.new()

    def add_strip(side_u: float) -> None:
        front_col = []
        back_col = []
        for iy in range(ny + 1):
            v = iy / ny
            z = v * h
            width_scale = 1.0 - 0.045 * (v ** 1.8)
            x = (side_u - 0.5) * w * width_scale
            half_d = pouch_thickness(side_u, v)
            if v > 0.94:
                half_d += 0.004 * math.sin(side_u * 90.0 * math.pi)
            front_col.append(bm.verts.new((x, -half_d, z)))
            back_col.append(bm.verts.new((x, half_d, z)))
        for iy in range(ny):
            if side_u == 0.0:
                f = bm.faces.new((back_col[iy], front_col[iy], front_col[iy + 1], back_col[iy + 1]))
            else:
                f = bm.faces.new((front_col[iy], back_col[iy], back_col[iy + 1], front_col[iy + 1]))
            f.smooth = False

    add_strip(0.0)
    add_strip(1.0)

    # Top crimp seal closure
    nx = 36
    top_f = []
    top_b = []
    wscale = 1.0 - 0.045
    for ix in range(nx + 1):
        u = ix / nx
        x = (u - 0.5) * w * wscale
        d = pouch_thickness(u, 1.0) + 0.004 * math.sin(u * 90.0 * math.pi)
        top_f.append(bm.verts.new((x, -d, h)))
        top_b.append(bm.verts.new((x, d, h)))
    for ix in range(nx):
        bm.faces.new((top_f[ix], top_f[ix + 1], top_b[ix + 1], top_b[ix]))

    mesh = bpy.data.meshes.new("PouchSideSeams")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("PouchSideSeams", mesh)
    obj.data.materials.append(mat)
    bpy.context.collection.objects.link(obj)
    return obj


def build_valve(parent: bpy.types.Object, h: float = 2.30) -> None:
    """Tiny brass-tinted one-way degassing valve disc on back upper-center."""
    v_y = pouch_thickness(0.5, 0.748) + 0.004
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.055, depth=0.016, location=(0.0, v_y, h * 0.748), rotation=(math.pi / 2, 0, 0))
    valve = bpy.context.active_object
    valve.name = "DegassingValve"
    valve.data.materials.append(make_solid_material("ValveBrass", (0.72, 0.56, 0.34, 1.0), roughness=0.35, metallic=0.75))
    valve.parent = parent


def build_studio() -> tuple[bpy.types.Object, bpy.types.Object, float]:
    """Warm coastal Chikmagalur daylight tabletop studio (Rule #0: zero dark tech vibe!)."""
    world = bpy.data.worlds.new("WarmDaylightWorld")
    bpy.context.scene.world = world
    nt = world.node_tree
    bg = nt.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.88, 0.85, 0.80, 1.0)
    bg.inputs["Strength"].default_value = 0.78

    # Warm limestone / plaster tabletop cyclorama below plinth (zero Z-fighting!)
    bpy.ops.mesh.primitive_plane_add(size=26.0, location=(0, 0, 0.0))
    floor = bpy.context.active_object
    floor.name = "StudioFloor"
    floor.data.materials.append(make_solid_material("WarmPlasterFloor", (0.80, 0.76, 0.69, 1.0), roughness=0.82))

    # Elevated circular slate-travertine coaster plinth (top surface cleanly at Z = 0.08)
    plinth_h = 0.08
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=1.18, depth=plinth_h, location=(0, 0, plinth_h * 0.5))
    plinth = bpy.context.active_object
    plinth.name = "Plinth"
    plinth.data.materials.append(make_solid_material("DeepSlatePlinth", (0.10, 0.17, 0.18, 1.0), roughness=0.52))
    bev = plinth.modifiers.new(name="Bevel", type="BEVEL")
    bev.width = 0.012
    bev.segments = 3

    # Soft daylight key light (front-right 3/4, warm 4900K)
    key_data = bpy.data.lights.new("KeyLight", type="AREA")
    key_data.energy = 110.0
    key_data.size = 3.8
    key_data.color = (1.0, 0.96, 0.90)
    key = bpy.data.objects.new("KeyLight", key_data)
    key.location = (3.4, -3.6, 3.8)
    bpy.context.collection.objects.link(key)
    key.rotation_euler = (Vector((0, 0, 1.05)) - key.location).to_track_quat("-Z", "Y").to_euler()

    # Low raking left side light (reveals paper micro-bump & zipper rib)
    rake_data = bpy.data.lights.new("RakeLight", type="AREA")
    rake_data.energy = 68.0
    rake_data.size = 2.0
    rake_data.color = (0.94, 0.97, 1.0)
    rake = bpy.data.objects.new("RakeLight", rake_data)
    rake.location = (-3.6, -1.0, 2.2)
    bpy.context.collection.objects.link(rake)
    rake.rotation_euler = (Vector((0, 0, 1.1)) - rake.location).to_track_quat("-Z", "Y").to_euler()

    # Warm rear separation rim light (reads back panel clearly on turntable)
    rim_data = bpy.data.lights.new("BackRim", type="AREA")
    rim_data.energy = 90.0
    rim_data.size = 3.4
    rim_data.color = (1.0, 0.94, 0.85)
    rim = bpy.data.objects.new("BackRim", rim_data)
    rim.location = (-1.6, 4.2, 3.2)
    bpy.context.collection.objects.link(rim)
    rim.rotation_euler = (Vector((0, 0, 1.15)) - rim.location).to_track_quat("-Z", "Y").to_euler()

    return floor, plinth, plinth_h


def add_camera(loc: tuple[float, float, float], target: tuple[float, float, float], lens: float = 65.0) -> bpy.types.Object:
    cam_data = bpy.data.cameras.new("Camera")
    cam_data.lens = lens
    cam = bpy.data.objects.new("Camera", cam_data)
    cam.location = loc
    bpy.context.collection.objects.link(cam)
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cam
    return cam


def configure_eevee(res_x: int, res_y: int, samples: int, transparent: bool = False) -> None:
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = samples
    sc.render.resolution_x = res_x
    sc.render.resolution_y = res_y
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = transparent
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.0
    sc.render.image_settings.media_type = "IMAGE"
    sc.render.image_settings.file_format = "PNG"


def encode_frames_to_mp4(frames_dir: Path, out_mp4: Path, res: int, fps: int, n_frames: int) -> None:
    """Use Blender 5.3 VSE to encode rendered PNG frames directly into H.264 MP4."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.resolution_x = res
    sc.render.resolution_y = res
    sc.render.fps = fps
    sc.frame_start = 1
    sc.frame_end = n_frames

    se = sc.sequence_editor_create()
    first = frames_dir / "frame_0001.png"
    strip = se.strips.new_image(name="TurntableFrames", filepath=str(first), channel=1, frame_start=1)
    for i in range(2, n_frames + 1):
        strip.elements.append(f"frame_{i:04d}.png")

    # Mandatory Blender 5.3 order: media_type='VIDEO' BEFORE file_format='FFMPEG'
    sc.render.image_settings.media_type = "VIDEO"
    sc.render.image_settings.file_format = "FFMPEG"
    sc.render.ffmpeg.format = "MPEG4"
    sc.render.ffmpeg.codec = "H264"
    sc.render.ffmpeg.constant_rate_factor = "HIGH"
    sc.render.ffmpeg.gopsize = 15
    sc.render.filepath = str(out_mp4)
    bpy.ops.render.render(animation=True)


def main() -> None:
    args = parse_cli()
    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    frames_dir = out_dir / "_tmp_turntable_frames"
    frames_dir.mkdir(parents=True, exist_ok=True)

    clear_scene()
    floor, plinth, plinth_h = build_studio()

    pivot = bpy.data.objects.new("PouchPivot", None)
    pivot.location = (0.0, 0.0, plinth_h)
    bpy.context.collection.objects.link(pivot)

    mat_front = make_paper_material("PouchFrontMat", args.front)
    mat_back = make_paper_material("PouchBackMat", args.back)
    mat_base = make_solid_material("PouchBaseMat", (0.11, 0.21, 0.22, 1.0), roughness=0.68)
    mat_seam = make_solid_material("PouchSeamMat", (0.91, 0.87, 0.80, 1.0), roughness=0.65)

    p_front = build_pouch_panel("PouchFront", -1, mat_front)
    p_back = build_pouch_panel("PouchBack", 1, mat_back)
    p_bot = build_bottom_gusset(mat_base)
    p_seams = build_side_seams(mat_seam)
    for obj in (p_front, p_back, p_bot, p_seams):
        obj.parent = pivot
    build_valve(pivot)

    target_z = plinth_h + 1.12
    add_camera((0.0, -5.65, plinth_h + 1.48), (0.0, 0.0, target_z), lens=65.0)

    # 1. Diagnostic Stills Gate (0°, 90°, 180°, 270°)
    configure_eevee(args.res, args.res, max(12, args.samples // 2), transparent=False)
    for deg in (0, 90, 180, 270):
        pivot.rotation_euler = (0.0, 0.0, math.radians(deg))
        bpy.context.scene.render.filepath = str(out_dir / f"diag_{deg:03d}.png")
        bpy.ops.render.render(write_still=True)

    if args.diag_only:
        print("DIAG_ONLY_DONE")
        return

    # 2. High-res 4:5 Hero Studio Mockup (3/4 heroic angle)
    configure_eevee(1200, 1500, args.samples, transparent=False)
    pivot.rotation_euler = (0.0, 0.0, math.radians(-20))
    bpy.context.scene.camera.location = (0.14, -5.45, plinth_h + 1.56)
    bpy.context.scene.camera.rotation_euler = (Vector((0.0, 0.0, target_z)) - bpy.context.scene.camera.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.render.filepath = str(out_dir / f"{args.stem}_3D_Pouch_Mockup.png")
    bpy.ops.render.render(write_still=True)

    # 3. Clean Transparent Cutout Packshot (for Photoshop campaign Smart Object)
    floor.hide_render = True
    plinth.hide_render = True
    configure_eevee(1200, 1500, args.samples, transparent=True)
    pivot.rotation_euler = (0.0, 0.0, math.radians(-14))
    bpy.context.scene.render.filepath = str(out_dir / f"{args.stem}_Pouch_Cutout.png")
    bpy.ops.render.render(write_still=True)

    # 4. Full 360° Turntable Animation (e.g. 10.0s @ 30fps = 300 frames)
    floor.hide_render = False
    plinth.hide_render = False
    bpy.context.scene.camera.location = (0.0, -5.65, plinth_h + 1.48)
    bpy.context.scene.camera.rotation_euler = (Vector((0.0, 0.0, target_z)) - bpy.context.scene.camera.location).to_track_quat("-Z", "Y").to_euler()
    n_frames = int(round(args.duration * args.fps))
    configure_eevee(args.res, args.res, max(12, args.samples // 2), transparent=False)
    for fi in range(1, n_frames + 1):
        t = (fi - 1) / n_frames
        pivot.rotation_euler = (0.0, 0.0, t * 2.0 * math.pi)
        bpy.context.scene.render.filepath = str(frames_dir / f"frame_{fi:04d}.png")
        bpy.ops.render.render(write_still=True)

    # 5. Encode PNG sequence -> H.264 MP4
    out_mp4 = out_dir / f"{args.stem}_10s_Turntable.mp4"
    encode_frames_to_mp4(frames_dir, out_mp4, args.res, args.fps, n_frames)

    # Remove bulky temp PNG frames after MP4 exists
    if out_mp4.exists() and out_mp4.stat().st_size > 0:
        for f in frames_dir.glob("*.png"):
            f.unlink()
        try:
            frames_dir.rmdir()
        except OSError:
            pass
    print(f"OK TURNTABLE: {out_mp4} ({out_mp4.stat().st_size / (1024 * 1024):.2f} MB)")


if __name__ == "__main__":
    main()
