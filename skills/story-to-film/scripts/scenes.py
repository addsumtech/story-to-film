#!/usr/bin/env python3
"""List, copy or render Story to Film's editable five-shot Metal scenes."""

import argparse
import importlib.util
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

SCRIPTS = Path(__file__).resolve().parent
LIB = SCRIPTS.parent / "assets" / "scenes"
CATALOG = json.loads((LIB / "catalog.json").read_text(encoding="utf-8"))
FPS = 24


def save(path, value):
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def find_scene(name):
    for i, (slug, entry) in enumerate(CATALOG.items(), 1):
        if name in (slug, str(i), f"{i:02}", entry["title"]):
            return slug
    raise ValueError(f"Unknown scene {name!r}. Run scenes.py list")


def defaults(slug):
    entry = CATALOG[slug]
    params = {"scene": slug, **entry.get("text", {}), **entry.get("colors", {})}
    params.update({key: val[1] for key, val in entry.get("controls", {}).items()})
    if "image" in entry:
        params.update(image=entry["image"], picks=entry["picks"])
    return dict(params, music=1.0, effects=1.0)


def settings(project):
    data = json.loads((project / "scene.json").read_text(encoding="utf-8"))
    if (
        not isinstance(data, dict)
        or not isinstance(data.get("scene"), str)
        or data["scene"] not in CATALOG
    ):
        raise ValueError("scene.json needs a known scene ID")
    slug = data["scene"]
    entry = CATALOG[slug]
    params = defaults(slug)
    unknown = data.keys() - params.keys()
    if unknown:
        raise ValueError(f"Unknown {slug} setting: {', '.join(sorted(unknown))}")
    params.update(data)

    def number(name, x, lo, hi):
        if type(x) not in (int, float) or not lo <= x <= hi:
            raise ValueError(f"{name} must be a number in [{lo}, {hi}]")

    for key, (lo, _, hi) in entry.get("controls", {}).items():
        number(key, params[key], lo, hi)
    for key in ("music", "effects"):
        number(key, params[key], 0, 2)
    for key in entry.get("colors", {}):
        if not isinstance(params[key], str) or not re.fullmatch(
            r"#[0-9A-Fa-f]{6}", params[key]
        ):
            raise ValueError(f"{key} needs a colour like #61acd3")
    for key in entry.get("text", {}):
        text = params[key]
        if not isinstance(text, str) or not text.isprintable() or len(text) > 64:
            raise ValueError(f"{key} must be one short line, up to 64 characters")
    if slug == "palette":
        if not isinstance(params["image"], str):
            raise ValueError("image must be a file path or an empty string")
        if params["image"] and not (project / params["image"]).is_file():
            raise ValueError("Missing image. Resolve its path relative to scene.json")
        points = params["picks"]
        if not isinstance(points, list) or len(points) != 3:
            raise ValueError("picks needs three [x, y] pairs")
        for point in points:
            if not isinstance(point, list) or len(point) != 2:
                raise ValueError("picks needs three [x, y] pairs")
            for xy in point:
                number("pick coordinate", xy, 0, 1)
    if slug == "hours":
        days = params["days"]
        if type(days) is not int or days % 6:
            raise ValueError("days must be 12, 18, 24 or 30")
        # The last wedge and its sound still land at the same instant.
        params["day_step"] = 29 * 0.104 / (days - 1)
        params["group_step"] = 8 * 0.392 / (days // 3 - 2)
    return params


def init(name, project):
    slug = find_scene(name)
    entry = CATALOG[slug]
    project.mkdir(parents=True, exist_ok=False)
    save(project / "scene.json", defaults(slug))
    shutil.copyfile(LIB / f"{slug}.metal", project / "scene.metal")
    shutil.copyfile(LIB / f"{slug}.py", project / "design.py")
    if "narration" in entry:
        lines = [
            {"id": f"l{i:02}", "text": text}
            for i, (_, text) in enumerate(entry["narration"], 1)
        ]
        save(
            project / "script.json",
            {
                "fps": FPS,
                "language": "zh",
                "sequences": [{"name": entry["title"], "lines": lines}],
            },
        )
    print(project / "scene.json")


def timeline(entry, shot):
    """Keep absolute frame numbers for rendering; edit.json starts at frame zero."""
    first = 0
    for i, (seconds, name) in enumerate(entry["shots"], 1):
        count = FPS * seconds
        if not shot or shot == i:
            yield {"number": i, "name": name, "first": first, "frames": count}
        first += count


def render(args):
    project = args.project.resolve(strict=True)
    out = args.out.resolve()
    params = settings(project)
    slug = params["scene"]
    entry = CATALOG[slug]
    shots = list(timeline(entry, args.shot))
    first = shots[0]["first"]
    end = first + sum(s["frames"] for s in shots)
    if args.voice and "narration" not in entry:
        raise ValueError(
            "This scene has no narration script. Use the regular voice workflow for a new track"
        )
    if args.voice and (args.stills or args.silent):
        raise ValueError("--voice needs an audio render")
    if not (
        args.stills or args.silent or args.voice or params["music"] or params["effects"]
    ):
        raise ValueError("Both levels are zero. Use --silent for a silent render")
    if args.out.exists() or args.out.is_symlink():
        raise FileExistsError("Choose a new output directory")
    for cmd in ["swiftc"] if args.stills else ["swiftc", "ffmpeg", "ffprobe"]:
        if not shutil.which(cmd):
            raise ValueError(f"Missing {cmd}. See references/scenes.md")
    from scene_art import build

    # Project files are editable source code. Load only a project you trust.
    spec = importlib.util.spec_from_file_location("scene_design", project / "design.py")
    design = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(design)
    size = [1920, 1080] if args.master else [640, 360]
    if entry["portrait"]:
        size.reverse()
    samples = entry["samples"] if args.master else 1
    out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".scene-", dir=out.parent) as temp:
        work = Path(temp)
        result = work / "result"
        result.mkdir()
        stage = work / "stage"
        subprocess.run(
            ["swiftc", "-O", SCRIPTS / "Stage.swift", "-o", stage], check=True
        )
        captions = []
        if not args.stills and not args.silent:
            from scene_audio import soundtrack

            captions = soundtrack(
                project, result, entry, params, design, shots, args.voice
            )
        build(LIB, project, result, design, params, entry, size, captions, first)
        cmd = [
            stage,
            work / "film.metal",
            work / "atlas.png",
            *map(str, (*size, FPS, samples, first, end)),
        ]
        if args.stills:
            from PIL import Image

            frames = [s["first"] + s["frames"] // 2 for s in shots]
            raw = subprocess.check_output(cmd + list(map(str, frames)))
            stride = size[0] * size[1] * 4
            for i, shot in enumerate(shots):
                im = Image.frombytes(
                    "RGB",
                    tuple(size),
                    raw[i * stride : (i + 1) * stride],
                    "raw",
                    "BGRX",
                )
                im.save(result / f"shot-{shot['number']:02}.png")
        else:
            edit = {
                "size": size,
                "fps": FPS,
                "shots": [{"name": s["name"], "frames": s["frames"]} for s in shots],
            }
            if not args.silent:
                edit["mix"] = "mix.wav"
            save(result / "edit.json", edit)
            film = result / "film.mp4"
            silent = ["--silent"] if args.silent else []
            cut = [
                sys.executable,
                SCRIPTS / "cut.py",
                result / "edit.json",
                film,
                "--bgra",
                "--preset",
                "fast",
                *silent,
            ]
            with subprocess.Popen(cmd, stdout=subprocess.PIPE) as camera:
                try:
                    subprocess.run(
                        cut, stdin=camera.stdout, stdout=subprocess.DEVNULL, check=True
                    )
                finally:
                    camera.stdout.close()
                if camera.wait():
                    raise ValueError("Metal render did not complete")
            subprocess.run(
                [
                    sys.executable,
                    SCRIPTS / "review.py",
                    film,
                    "--edit",
                    result / "edit.json",
                    "--out",
                    result / "review",
                    *silent,
                ],
                check=True,
            )
        if out.exists():
            raise FileExistsError(out)
        result.rename(out)
    print(out if args.stills else out / "film.mp4")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("list", help="show the 11 scenes and 55 shots")
    new = sub.add_parser("init", help="copy a scene to a new editable project")
    new.add_argument("scene", help="scene ID, number or original title")
    new.add_argument("project", type=Path)
    play = sub.add_parser(
        "render", help="run a trusted local project into a new directory"
    )
    play.add_argument(
        "project",
        type=Path,
        help="contains scene.json, scene.metal and executable design.py",
    )
    play.add_argument("out", type=Path)
    play.add_argument(
        "--shot",
        type=int,
        choices=range(1, 6),
        help="render one shot on its original clock",
    )
    play.add_argument(
        "--stills", action="store_true", help="only the midpoint of each selected shot"
    )
    play.add_argument(
        "--master",
        action="store_true",
        help="1080 short edge with scene-specific supersampling",
    )
    sound = play.add_mutually_exclusive_group()
    sound.add_argument("--silent", action="store_true", help="omit music and effects")
    sound.add_argument(
        "--voice",
        action="store_true",
        help="align and mix project voice/lNN.wav or .mp3 takes locally",
    )
    args = parser.parse_args()
    if args.command == "list":
        for i, (slug, entry) in enumerate(CATALOG.items(), 1):
            ratio = "9:16" if entry["portrait"] else "16:9"
            shots = " · ".join(f"{name} {n}s" for n, name in entry["shots"])
            print(f"{i:02} {slug:9} {ratio:5} {entry['title']}   {shots}")
    elif args.command == "init":
        init(args.scene, args.project)
    else:
        render(args)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, ImportError, subprocess.CalledProcessError) as exc:
        sys.exit(f"scenes: {exc}")
