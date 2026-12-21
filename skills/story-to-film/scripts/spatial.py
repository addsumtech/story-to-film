#!/usr/bin/env python3
"""Inspect a Blender shot from three angles, then render the same clock in stages."""

import argparse
import json
import math
import os
import shutil
import subprocess
import sys
import time
from fractions import Fraction
from pathlib import Path


def arguments():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("scene", type=Path, help="a self-contained .blend shot with one active camera")
    p.add_argument("stage", choices=("views", "coverage", "layout", "look", "final"))
    p.add_argument("out", type=Path, help="new directory")
    scope = p.add_mutually_exclusive_group()
    scope.add_argument(
        "--at", type=int, nargs="+", help="zero-based frames (default first, middle, last)"
    )
    scope.add_argument(
        "--range", type=int, nargs=2, metavar=("IN", "OUT"), help="render a silent clip, excluding OUT"
    )
    p.add_argument("--target", help="object or empty to follow in side and overhead views")
    p.add_argument("--span", type=float, help="width of the orthographic views, in scene units")
    p.add_argument(
        "--section", type=float, help="show only this depth on either side of target in audit views"
    )
    p.add_argument("--cameras", nargs=3, metavar=("WIDE", "MEDIUM", "CLOSE"),
                   help="coverage or look: compare three scene cameras at the same instant")
    p.add_argument("--camera", help="use this scene camera for layout, look or final")
    p.add_argument("--threads", type=int, default=min(4, os.cpu_count() or 1))
    p.add_argument(
        "--gpu", choices=("METAL", "OPTIX", "CUDA", "HIP", "ONEAPI"), help="Cycles device, default CPU"
    )
    args = p.parse_args()
    if args.cameras and args.stage not in ("coverage", "look"):
        p.error("--cameras applies to coverage and look")
    if args.stage == "coverage" or args.cameras:
        if len(set(args.cameras or [])) != 3 or args.range or args.camera:
            p.error("compare three different --cameras at still frames (--at)")
    if args.camera and args.stage == "views":
        p.error("--camera applies to layout, look and final")
    if args.gpu and args.stage not in ("look", "final"):
        p.error("--gpu applies only to look and final")
    if args.stage == "views":
        if not args.target or not args.span or not math.isfinite(args.span) or args.span < 0.001:
            p.error("views needs --target and a positive --span")
        if args.section is not None and not (0 < args.section < 2 * args.span):
            p.error("--section must be positive and less than twice --span")
        if args.range:
            p.error("use --at for views, --range for a moving shot")
    elif args.target or args.span is not None or args.section is not None:
        p.error("--target, --span and --section apply only to views")
    if args.threads < 1:
        p.error("--threads must be positive")
    if args.out.exists():
        p.error("choose a new output directory")
    if not args.scene.is_file() or args.scene.suffix.lower() != ".blend":
        p.error("expected a .blend file")
    if args.range and not shutil.which("ffmpeg"):
        p.error("install ffmpeg before rendering a clip")
    return args


def frames_for(args, count):
    if args.range:
        start, stop = args.range
        if not 0 <= start < stop <= count:
            raise ValueError(f"expected 0 <= IN < OUT <= {count}")
        return range(start, stop)
    frames = sorted(set(args.at or (0, count // 2, count - 1)))
    if not 0 <= frames[0] <= frames[-1] < count:
        raise ValueError(f"frames must be in 0..{count - 1}")
    return frames


def even(n):
    return max(2, 2 * round(n / 2))


def configure(scene, args):
    r = scene.render
    if not scene.camera or scene.camera.type != "CAMERA":
        raise ValueError("set a shot camera in the scene")
    if any(marker.camera for marker in scene.timeline_markers):
        raise ValueError("split camera cuts into individual shots before inspecting them")
    if r.pixel_aspect_x != r.pixel_aspect_y or r.use_multiview:
        raise ValueError("use square pixels and a single view")
    width, height = r.resolution_x, r.resolution_y
    if args.stage == "final" and (width % 2 or height % 2):
        raise ValueError("set even output dimensions in the shot")
    short = {"views": 270, "coverage": 270, "layout": 360, "look": 540, "final": min(width, height)}[args.stage]
    scale = min(1, short / min(width, height))
    r.resolution_x, r.resolution_y = even(width * scale), even(height * scale)
    r.resolution_percentage = 100
    r.use_border = r.use_sequencer = False
    r.use_compositing = False  # Never write through a project's File Output nodes.
    r.threads_mode, r.threads = "FIXED", args.threads
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    r.image_settings.color_depth = "16" if args.stage == "final" else "8"
    r.image_settings.compression = 15
    r.film_transparent = False
    if args.stage in ("views", "coverage", "layout"):
        r.engine = "BLENDER_WORKBENCH"
        scene.display.render_aa = "FXAA"
        shade = scene.display.shading
        shade.light, shade.color_type = "STUDIO", "MATERIAL"
        shade.show_cavity = True
        shade.cavity_type = "WORLD"
        shade.show_object_outline = False
        r.use_motion_blur = False
    else:
        r.engine = "CYCLES"
        r.use_persistent_data = True
        scene.cycles.device = "CPU"
        scene.cycles.denoising_use_gpu = bool(args.gpu)
        if args.gpu:
            import bpy

            prefs = bpy.context.preferences.addons["cycles"].preferences
            devices = prefs.get_devices_for_type(args.gpu)
            device = next((d for d in devices if d.type == args.gpu), None)
            if device is None:
                raise ValueError(f"no {args.gpu} device found, omit --gpu to use the CPU")
            prefs.compute_device_type = args.gpu
            for item in devices:
                item.use = item.id == device.id
            scene.cycles.device = "GPU"
        if args.stage == "look":
            scene.cycles.samples = min(scene.cycles.samples, 6)
    return (r.resolution_x, r.resolution_y)


def audit_camera(scene, span, size):
    import bpy

    data = bpy.data.cameras.new("Review")
    data.type = "ORTHO"
    data.ortho_scale = span * max(1, size[1] / size[0])
    data.clip_start, data.clip_end = 0.001, span * 6
    camera = bpy.data.objects.new("Review", data)
    scene.collection.objects.link(camera)
    return camera


def board(paths, output):
    from PIL import Image, ImageDraw, ImageFont

    with Image.open(paths[0][1]) as first:
        factor = min(460 / first.width, 300 / first.height, 1)
        w, h = round(first.width * factor), round(first.height * factor)
    # Group rows by instant; the orthographic columns use the same world scale.
    for offset in range(0, len(paths), 12):
        rows = paths[offset : offset + 12]
        sheet = Image.new("RGB", (3 * (w + 6) + 6, (len(rows) // 3) * (h + 26) + 6), "#12161b")
        draw = ImageDraw.Draw(sheet)
        for i, (label, path) in enumerate(rows):
            x, y = 6 + (i % 3) * (w + 6), 6 + (i // 3) * (h + 26)
            draw.text((x + 2, y + 2), label, font=ImageFont.load_default(size=13), fill="#e3eaf3")
            with Image.open(path) as im:
                sheet.paste(im.resize((w, h), Image.Resampling.LANCZOS), (x, y + 20))
        sheet.save(output / f"views-{offset // 12 + 1:02}.png")


def encode(out, start, count, fps, size, threads):
    subprocess.run(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-n",
            "-threads",
            str(threads),
            "-framerate",
            str(fps),
            "-start_number",
            str(start),
            "-i",
            str(out / "main-%06d.png"),
            "-frames:v",
            str(count),
            "-an",
            "-vf",
            "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
            "-c:v",
            "libx264",
            "-threads",
            str(threads),
            "-crf",
            "16",
            "-colorspace",
            "bt709",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-movflags",
            "+faststart",
            str(out / "shot.mp4"),
        ],
        check=True,
    )
    edit = {
        "size": size,
        "fps": str(fps),
        "shots": [{"name": "shot", "frames": count, "file": "shot.mp4"}],
    }
    write_json(out / "edit.json", edit)


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    args = arguments()
    import bpy
    from mathutils import Vector

    bpy.ops.wm.open_mainfile(filepath=str(args.scene.resolve()), load_ui=False, use_scripts=False)
    scene = bpy.context.scene
    options = []
    for name in args.cameras or ([args.camera] if args.camera else []):
        cam = scene.objects.get(name)
        if not cam or cam.type != "CAMERA":
            raise ValueError(f"no such scene camera: {name}")
        options.append(cam)
    if options:
        scene.camera = options[0]
    r = scene.render
    fps = Fraction(r.fps, 1) / Fraction(r.fps_base).limit_denominator(10000)
    frames = frames_for(args, scene.frame_end - scene.frame_start + 1)
    size = configure(scene, args)
    main_camera = scene.camera
    audit = args.stage == "views"
    if audit:
        target = scene.objects.get(args.target)
        if target is None:
            raise ValueError(f"no such target: {args.target}")
        extra = audit_camera(scene, args.span, size)
        if args.section:
            extra.data.clip_start = 2 * args.span - args.section
            extra.data.clip_end = 2 * args.span + args.section
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    report = {
        "scene": args.scene.name,
        "blender": bpy.app.version_string,
        "stage": args.stage,
        "engine": r.engine,
        "size": size,
        "fps": str(fps),
        "first_blender_frame": scene.frame_start,
        "camera": main_camera.name,
        "frames": [],
    }
    if audit:
        report.update(target=target.name, span=args.span, section=args.section)
    angles = {"main": main_camera}
    if args.cameras:
        angles = dict(zip(("wide", "medium", "close"), options))
        report["cameras"] = {k: v.name for k, v in angles.items()}
    if audit:
        angles.update(side=extra, top=extra)
    if r.engine == "CYCLES":
        report.update(samples=scene.cycles.samples, device=args.gpu or "CPU")
    images = []
    for frame in frames:
        scene.camera = main_camera
        scene.frame_set(scene.frame_start + frame)
        start = time.monotonic()
        row = {"frame": frame, "camera_xyz": list(main_camera.matrix_world.translation)}
        if audit:
            center = target.matrix_world.translation.copy()
            row["target_xyz"] = list(center)
        if args.cameras:
            row["angles"] = {k: {"xyz": list(cam.matrix_world.translation), "lens": cam.data.lens}
                             for k, cam in angles.items()}
        for name, camera in angles.items():
            scene.camera = camera
            if audit and name != "main":
                if name == "side":
                    extra.location = center + Vector((2 * args.span, 0, 0))
                    extra.rotation_euler = (math.pi / 2, 0, math.pi / 2)
                else:
                    extra.location = center + Vector((0, 0, 2 * args.span))
                    extra.rotation_euler = (0, 0, 0)
            path = out / f"{name}-{frame:06d}.png"
            r.filepath = str(path)
            if "FINISHED" not in bpy.ops.render.render(write_still=True) or not path.is_file():
                raise RuntimeError(f"missing {path.name}")
            if audit or args.cameras:
                note = "    SECTION" if args.section and name != "main" else ""
                images.append((f"{frame:04d}    {name.upper()}{note}", path))
        row["seconds"] = round(time.monotonic() - start, 3)
        report["frames"].append(row)
        print(f"{args.stage}  {frame}  {row['seconds']}s", flush=True)
    write_json(out / "render.json", report)
    if images:
        board(images, out)
    if args.range:
        encode(out, frames[0], len(frames), fps, size, args.threads)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, RuntimeError, OSError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
