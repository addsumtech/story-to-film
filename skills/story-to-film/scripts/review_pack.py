"""Offline director's cut sheets and isolated sound-off screening copies."""

import json
import math
import os
from pathlib import Path
import secrets
import subprocess
from urllib.parse import quote

from PIL import Image

ASSETS = Path(__file__).resolve().parents[1] / "assets" / "review"


def render_page(name, path, data):
    html = (ASSETS / name).read_text(encoding="utf-8")
    payload = json.dumps(data, ensure_ascii=False, allow_nan=False).replace("<", "\\u003c")
    path.write_text(html.replace("/*REVIEW_DATA*/", payload), encoding="utf-8")


def screening(path, out, size, overlays):
    """Never include the script, answers, names, audio tracks or edit metadata here."""
    folder = out / "blind"
    folder.mkdir()
    width, height = size
    captions = [item for item in overlays if item["role"] == "caption"]
    filters = []
    for item in captions:
        x, y, r, s = item["box"]
        left, top = int(width*x), int(height*y)
        w, h = math.ceil(width*r)-left, math.ceil(height*s)-top
        a, b = item["span"]
        filters.append(f"drawbox=x={left}:y={top}:w={w}:h={h}:color=black:t=fill:"
                       f"enable='between(n,{a},{b-1})'")
    filters.append("pad=ceil(iw/2)*2:ceil(ih/2)*2")
    subprocess.run([
        "ffmpeg", "-v", "error", "-n", "-nostdin", "-xerror", "-threads", "3", "-i", str(path),
        "-map", "0:V:0", "-an", "-sn", "-dn", "-map_metadata", "-1", "-map_metadata:s:v:0", "-1",
        "-map_chapters", "-1",
        "-filter_threads", "2", "-vf", ",".join(filters), "-fps_mode", "passthrough",
        "-c:v", "libx264", "-preset", "veryfast", "-threads", "4", "-crf", "17",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(folder / "watch.mp4")
    ], check=True)
    token = secrets.token_hex(8)
    render_page("blind.html", folder / "index.html", token)
    return dict(id=token, caption_masks=len(captions))


def frames_for(sheet, info):
    """Keep the shot, its cues and the editorial concerns on the same output clock."""
    rows = []
    for shot in sheet["shots"]:
        a, b = shot["span"]
        shot["stills"] = [a, shot["hero"], b-1]
        if shot["hero"] != (a+b-1)//2:
            rows.append((f"HERO {shot['number']:02d}", shot["stills"]))
    for tag, group in (("CUE", sheet["cues"]), ("BOX", sheet["conflicts"])):
        for i, item in enumerate(group, 1):
            a, b = item["span"]
            item["stills"] = [a, (a+b-1)//2, b-1]
            rows.append((f"{tag} {i:02d}", item["stills"]))
    for event in info.get("motion", {}).get("events", []):
        f = event["frame"]
        event["stills"] = [max(0, f-1), f, min(info["frames"]-1, f+1)]
        rows.append((event["kind"].upper(), event["stills"]))
    return rows


def director(out, sheet, info, source):
    for shot in sheet["shots"]:
        with Image.open(out / "stills" / f"{shot['stills'][1]}.jpg") as im:
            im.thumbnail((112, 112))
            small = im.quantize(5)
            palette = small.getpalette()
            shot["colors"] = ["#%02x%02x%02x" % tuple(palette[i*3:i*3+3])
                              for count, i in sorted(small.getcolors(), reverse=True)]
    for cue in sheet["cues"]:
        if cue["mode"] == "action" and cue["timing"] in ("partial", "miss"):
            info["warnings"].append(f"{cue['name']}: need {cue['span']}, visible {cue['visible']}")
    if sheet["conflicts"]:
        info["warnings"].append(f"Review {len(sheet['conflicts'])} bounding-box overlaps")
    sheet["blind"] = info.get("blind")
    sheet["size"] = info["size"]
    sheet["audio"] = info.get("audio")
    sheet["events"] = info["events"]
    # Local playback for adjacent project folders. Never embed a home directory.
    try:
        relative = Path(os.path.relpath(source.resolve(), out.resolve()))
        if relative.parts.count("..") <= 2 and len(relative.parts) <= 5:
            sheet["media"] = quote(relative.as_posix())
    except ValueError:  # Different Windows drives.
        pass
    sheet["motion"] = info.get("motion")
    sheet["warnings"] = info["warnings"]
    sheet["errors"] = info["errors"]
    (out / "line_ledger.json").write_text(
        json.dumps(sheet, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    render_page("director.html", out / "director.html", sheet)
