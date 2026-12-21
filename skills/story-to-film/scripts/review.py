#!/usr/bin/env python3
"""Decode a complete film. Measure its clock and mix, then make a frame-accurate review board."""

import argparse
from bisect import bisect_left
from fractions import Fraction
import json
import math
from pathlib import Path
import re
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont
from film import clock, read_time


def inspect(path, rate, require_audio=True):
    raw = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)]
    )
    meta = json.loads(raw)
    video = next(
        (
            s
            for s in meta["streams"]
            if s["codec_type"] == "video" and not s.get("disposition", {}).get("attached_pic")
        ),
        None,
    )
    audio = next((s for s in meta["streams"] if s["codec_type"] == "audio"), None)
    if not video:
        raise ValueError("No video stream")
    reported = video["avg_frame_rate"]
    fps = Fraction(reported if reported not in ("0/0", "0") else video["r_frame_rate"])
    if fps <= 0:
        raise ValueError("Cannot determine the video clock")
    cmd = [
        "ffmpeg",
        "-nostdin",
        "-hide_banner",
        "-nostats",
        "-xerror",
        "-i",
        str(path),
        "-map",
        "0:" + str(video["index"]),
        "-vf",
        "showinfo=checksum=0,scale=320:-2,blackdetect=d=0.08:pix_th=0.025,freezedetect=n=-55dB:d=1.2",
        "-fps_mode",
        "passthrough",
    ]
    if audio:
        cmd += [
            "-map",
            "0:" + str(audio["index"]),
            "-af",
            "silencedetect=n=-55dB:d=0.65,loudnorm=I=-16:TP=-2:LRA=11:print_format=json",
        ]
    log = subprocess.run(
        cmd + ["-f", "null", "-"], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True
    )
    if log.returncode:
        raise ValueError("Decode failed\n" + log.stderr[-1000:])
    pts = [
        float(x)
        for x in re.findall(r"\bn:\s*\d+\s+pts:\s*-?\d+\s+pts_time:([0-9.eE+-]+)", log.stderr)
    ]
    if not pts:
        raise ValueError("No frames decoded")
    n = len(pts)
    duration = pts[-1] - pts[0] + 1 / float(fps)
    faults, warnings = [], []
    target = float(rate or fps)
    drift = max(abs((t - pts[0]) * target - i) for i, t in enumerate(pts))
    if drift > 0.15:
        (faults if rate else warnings).append(
            f"Frame timestamps deviate by up to {drift:.3f} frames"
        )
    if rate and abs(float(fps) - target) > 0.002:
        faults.append(f"Frame rate {reported}, expected {rate}")
    if str(video.get("nb_frames", "")).isdigit() and int(video["nb_frames"]) != n:
        faults.append("Container frame count differs from decoded frames")
    info = dict(
        size=[video["width"], video["height"]],
        codec=video["codec_name"],
        fps=reported,
        frames=n,
        seconds=round(duration, 5),
        max_clock_error_frames=round(drift, 4),
        first_pts=pts[0],
        pixel_format=video.get("pix_fmt"),
        colors=video.get("color_space", "unspecified"),
    )
    events = [
        s.split("] ", 1)[-1]
        for s in log.stderr.splitlines()
        if re.search(r"(black_start|freeze_(?:start|end|duration)|silence_(?:start|end))[:=]", s)
    ]
    if audio:
        found = re.search(r'\{\s*"input_i"[^{}]+\}', log.stderr)
        if not found:
            raise ValueError(
                "No loudness measurement. Check the soundtrack and FFmpeg loudnorm support."
            )
        levels = json.loads(found[0])

        def value(name):
            x = float(levels[name])
            return x if math.isfinite(x) else None

        peak, integrated = value("input_tp"), value("input_i")
        start = float(audio.get("start_time", 0))
        seconds = float(audio["duration"]) if "duration" in audio else None
        info["audio"] = dict(
            codec=audio["codec_name"],
            channels=audio["channels"],
            sample_rate=int(audio["sample_rate"]),
            lufs=integrated,
            true_peak_dbtp=peak,
            seconds=seconds,
            start=start,
        )
        if seconds is not None:
            skew = round(start + seconds - pts[0] - duration, 5)
            info["audio"]["end_offset_seconds"] = skew
            if abs(skew) > max(0.06, 1.1 / target) or abs(start - pts[0]) > max(0.06, 1.1 / target):
                faults.append("Check audio start or end offset against picture")
        else:
            warnings.append("No declared audio duration. Inspect sync by ear.")
        if peak is None or peak < -65:
            (faults if require_audio else warnings).append("Soundtrack is silent or nearly silent")
        elif peak > -1:
            warnings.append("Limited true-peak headroom after encoding")
        if integrated is None:
            warnings.append("No integrated loudness reading")
    elif require_audio:
        faults.append("No soundtrack. Use --silent for an intentional silent film.")
    if events:
        warnings.append("Review detected black, still or silent intervals in events")
    info.update(errors=faults, warnings=warnings, events=events)
    return info, fps, [t - pts[0] for t in pts]


def overview(times, interval):
    """First available frame in each interval, plus the final frame. Never duplicate a held frame."""
    indices = []
    bucket = -1
    for i, t in enumerate(times):
        current = math.floor(t / interval + 1e-9)  # Keep e.g. 0.3 s in interval 3 at a 0.1 s step.
        if current > bucket:
            indices.append(i)
            bucket = current
    if indices[-1] != len(times) - 1:
        indices.append(len(times) - 1)
    return indices


def sheets(path, out, info, fps, times, edit, at, every, story=None):
    n = info["frames"]
    width, height = info["size"]
    rows = []

    def row(name, frames):
        rows.append((name, [min(n - 1, max(0, i)) for i in frames]))

    if every is not None:
        ix = overview(times, every)
        for i in range(0, len(ix), 3):
            row("SCAN", ix[i : i + 3])
    if edit:
        for k, s in enumerate(edit["shots"]):
            a, b = s["start"], s["end"]
            row(f"SHOT {k + 1:02d}", [a, (a + b - 1) // 2, b - 1])
            if b < n:
                row("CUT", [b - 1, b, b + 1])
    elif every is None:
        ix = [round((n - 1) * i / 11) for i in range(12)]
        for i in range(0, len(ix), 3):
            row("FILM", ix[i : i + 3])
    for v in at:
        i = read_time(v, fps)
        if not v.endswith("f") and info["max_clock_error_frames"] > 0.15:
            # A phone recording may have a variable frame rate.
            t = float(Fraction(v))
            if not 0 <= t < info["seconds"]:
                raise ValueError(f"Outside film: {v}")
            i = min(n - 1, bisect_left(times, t))
            if i and t - times[i - 1] <= times[i] - t:
                i -= 1
        if not 0 <= i < n:
            raise ValueError(f"Outside film: {v}")
        row("DETAIL", [i - 1, i, i + 1])
    if story is not None:
        from review_pack import frames_for

        rows.extend(frames_for(story, info))
        # Keep cue, shot and issue pages near their cuts without buffering the entire film.
        rows.sort(key=lambda item: max(item[1]))
        (out / "stills").mkdir()
    order = sorted({k for _, group in rows for k in group})
    w = 360 if width <= height else 512
    h = max(2, round(w * height / width / 2) * 2)
    sel = "+".join(f"eq(n\\,{i})" for i in order)
    cmd = [
        "ffmpeg",
        "-nostdin",
        "-v",
        "error",
        "-xerror",
        "-i",
        str(path),
        "-map",
        "0:V:0",
        "-an",
        "-vf",
        f"select='{sel}',scale={w}:{h}:flags=lanczos",
        "-fps_mode",
        "passthrough",
        "-pix_fmt",
        "rgb24",
        "-f",
        "rawvideo",
        "pipe:1",
    ]
    step = 3 if height > width else 5
    try:
        font = ImageFont.load_default(size=15)
    except TypeError:
        font = ImageFont.load_default()

    def board_for(group, number, frames):
        board = Image.new("RGB", (3 * w + 32, len(group) * (h + 38) + 8), "#111519")
        pen = ImageDraw.Draw(board)
        for k, (tag, indices) in enumerate(group):
            for j, i in enumerate(indices):
                x, y = 8 + j * (w + 8), 8 + k * (h + 38)
                board.paste(frames[i], (x, y))
                pen.text(
                    (x + 4, y + h + 6),
                    f"{tag}     f{i:04d}    {times[i]:.3f} s",
                    font=font,
                    fill="#e2e9ef",
                )
        board.save(out / f"board-{number:02d}.jpg", quality=94, subsampling=0)

    # Keep only frames still needed by a later sheet, including out-of-order --at requests.
    last = {i: k for k, (_, group) in enumerate(rows) for i in group}
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as reader:
        frames = {}
        pos = 0
        for start in range(0, len(rows), step):
            group = rows[start : start + step]
            end = max(i for _, indices in group for i in indices)
            while pos < len(order) and order[pos] <= end:
                i = order[pos]
                data = reader.stdout.read(w * h * 3)
                if len(data) != w * h * 3:
                    raise ValueError(f"Missing review frame {i}")
                frames[i] = Image.frombytes("RGB", (w, h), data)
                if story is not None:
                    frames[i].save(out / "stills" / f"{i}.jpg", quality=90, subsampling=0)
                pos += 1
            board_for(group, start // step + 1, frames)
            frames = {i: frame for i, frame in frames.items() if last[i] >= start + step}
        reader.stdout.close()
        if reader.wait() != 0:
            raise ValueError("Review extraction failed")
    return order


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("film", type=Path)
    p.add_argument("--out", required=True, type=Path, help="new review directory")
    p.add_argument("--edit", type=Path, help="check this cut list and inspect all cuts")
    p.add_argument("--at", nargs="+", default=[], help="additional moments, e.g. 3.5 110f")
    p.add_argument("--every", type=float, metavar="SECONDS",
                   help="scan a reference at this interval, including its last frame (audio optional without --edit)")
    p.add_argument("--silent", action="store_true", help="allow missing audio")
    p.add_argument("--director", action="store_true", help="shot, lighting and cue review from --edit")
    p.add_argument("--motion", action="store_true", help="scan movement and sample CAMBI (NumPy, OpenCV)")
    p.add_argument("--blind", action="store_true", help="make a separate silent screening copy and recall form")
    args = p.parse_args()
    if args.director and not args.edit:
        p.error("--director requires --edit")
    if args.every is not None and (not math.isfinite(args.every) or args.every <= 0):
        p.error("--every must be a positive, finite number of seconds")
    if args.out.exists():
        raise ValueError("Use a new review directory")
    edit, rate, total = clock(args.edit) if args.edit else (None, None, None)
    story = None
    conflicts = []
    overlays = edit.get("overlays", []) if edit else []
    if args.director:
        from story import plan

        story = plan(args.edit, edit, rate, total)
    elif overlays and (args.blind or args.motion):
        from story import check_overlays

        conflicts = check_overlays(overlays, total)
    reference = args.every is not None and edit is None
    info, fps, times = inspect(args.film.resolve(), rate, not (reference or args.silent))
    if reference:
        info.setdefault("audio", None)
    if edit:
        if info["frames"] != total:
            info["errors"].append(f"Expected {total} frames")
        if info["size"] != edit["size"]:
            info["errors"].append(f"Expected {edit['size']}")
    args.out.mkdir(parents=True, exist_ok=False)
    info["film"] = args.film.name
    if info["errors"] and (args.director or args.motion or args.blind):
        info["warnings"].append("Correct the technical errors before reviewing this cut")
    else:
        if args.motion:
            from motion_check import scan

            motion = info["motion"] = scan(args.film, info["size"], fps, times, edit)
            if story is None:
                motion.update(bounds_count=len(overlays), conflicts=conflicts)
                if conflicts:
                    info["warnings"].append(f"Review {len(conflicts)} bounding-box overlaps")
            if motion["events"]:
                info["warnings"].append(f"Inspect {len(motion['events'])} motion/banding candidates")
            if not motion["tracked_pairs"]:
                info["warnings"].append("No consistent motion tracked for pan speed")
            if motion["cambi"]["status"] != "sampled":
                info["warnings"].append("CAMBI not measured. Inspect gradients manually.")
        if args.blind:
            from review_pack import screening

            info["blind"] = screening(args.film, args.out, info["size"], overlays)
            if not info["blind"]["caption_masks"]:
                info["warnings"].append("Blind copy retains any burned-in text. Check before screening.")
    if info["errors"]:
        story = None
    info["review_frames"] = sheets(args.film.resolve(), args.out, info, fps, times, edit,
                                   args.at, args.every, story)
    if story is not None:
        from review_pack import director

        director(args.out, story, info, args.film)
    if args.every is not None:
        info["review_seconds"] = [round(times[i], 6) for i in info["review_frames"]]
    (args.out / "review.json").write_text(
        json.dumps(info, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(
        json.dumps(
            {k: v for k, v in info.items() if k not in ("review_frames", "review_seconds", "events", "motion")},
            ensure_ascii=False,
        )
    )
    return 1 if info["errors"] else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (
        OSError,
        ValueError,
        KeyError,
        TypeError,
        ZeroDivisionError,
        subprocess.CalledProcessError,
    ) as exc:
        sys.exit(f"review: {exc}")
