#!/usr/bin/env python3
"""Finish a frame-locked SDR film from authored shots, a rendered reel, or BGRA on stdin."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from film import clock

FF = ["ffmpeg", "-nostdin", "-hide_banner", "-v", "error", "-xerror"]


def probe(path):
    raw = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path)]
    )
    return json.loads(raw)["streams"]


def check(path, frames):
    video = next(s for s in probe(path) if s["codec_type"] == "video")
    if int(video.get("nb_frames", 0)) != frames:
        raise ValueError(
            f"{path.name}: expected {frames} frames, got {video.get('nb_frames')}. Check the source length and in point."
        )


def assemble(args):
    edit, rate, total = clock(args.edit)
    width, height = edit["size"]
    root = args.edit.resolve().parent
    target = args.out.absolute()
    if target.suffix.lower() != ".mp4":
        raise ValueError("Choose a .mp4 output")
    if target.exists() or target.is_symlink():
        raise FileExistsError("Use a new output path")
    target.parent.mkdir(parents=True, exist_ok=True)
    length = float(total / rate)

    def source(name):
        path = (root / name).resolve(strict=True)
        if not path.is_file():
            raise ValueError("Local files only")
        return str(path)

    audio = None
    if not args.silent:
        audio = source(edit["mix"])
        parts = [s for s in probe(audio) if s["codec_type"] == "audio"]
        if not parts:
            raise ValueError("No audio stream in mix")
        if float(parts[0].get("duration", length)) + 0.015 < length:
            raise ValueError("Mix ends early. Render the tail through the final frame.")
    encode = [
        "-an",
        "-c:v",
        "libx264",
        "-crf",
        str(args.crf),
        "-preset",
        args.preset,
        "-pix_fmt",
        "yuv420p",
        "-colorspace",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-color_range",
        "tv",
        "-video_track_timescale",
        str(rate.numerator * 100),
        "-map_metadata",
        "-1",
    ]

    def normalise(shot, dest, frames):
        still = bool(shot.get("still", False))
        args_in = (
            ["-loop", "1", "-framerate", str(rate)] if still else ["-ss", str(shot.get("in", 0))]
        )
        x, y = shot.get("focus", [0.5, 0.5])
        filt = (
            f"fps={rate},scale={width}:{height}:force_original_aspect_ratio=increase:force_divisible_by=2:"
            f"flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p,"
            f"crop={width}:{height}:clip(iw*{x}-ow/2\\,0\\,iw-ow):clip(ih*{y}-oh/2\\,0\\,ih-oh),setsar=1"
        )
        subprocess.run(
            FF
            + args_in
            + ["-i", source(shot["file"]), "-map", "0:V:0", "-vf", filt, "-frames:v", str(frames)]
            + encode
            + [str(dest)],
            check=True,
        )
        check(dest, frames)

    with TemporaryDirectory(prefix=".cut-", dir=target.parent) as tmp:
        stage = Path(tmp)
        reel = stage / "picture.mp4"
        if args.bgra:
            if "reel" in edit or any("file" in s for s in edit["shots"]):
                raise ValueError("Choose one picture source")
            cmd = FF + [
                "-f",
                "rawvideo",
                "-pix_fmt",
                "bgra",
                "-s",
                f"{width}x{height}",
                "-framerate",
                str(rate),
                "-i",
                "pipe:0",
                "-vf",
                "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1",
            ]
            subprocess.run(cmd + encode + [str(reel)], check=True)
            check(reel, total)
            inputs = ["-i", str(reel)]
        elif "reel" in edit:
            if any("file" in s for s in edit["shots"]):
                raise ValueError("Choose one picture source")
            normalise({"file": edit["reel"]}, reel, total)
            inputs = ["-i", str(reel)]
        else:
            lines = []
            for i, shot in enumerate(edit["shots"]):
                part = stage / f"s{i:05}.mp4"
                normalise(shot, part, shot["frames"])
                lines.append(
                    "file " + part.name + "\nduration %.9f\n" % float(shot["frames"] / rate)
                )
            (stage / "list.txt").write_text("".join(lines), encoding="ascii")
            inputs = ["-f", "concat", "-safe", "1", "-i", str(stage / "list.txt")]
        mux = ["-map", "0:v:0", "-c:v", "copy"]
        if audio:
            inputs += ["-i", audio]
            mux += [
                "-map",
                "1:a:0",
                "-af",
                f"atrim=duration={length:.9f},asetpts=PTS-STARTPTS",
                "-ar",
                "48000",
                "-c:a",
                "aac",
                "-b:a",
                "256k",
            ]
        film = stage / "finished.mp4"
        subprocess.run(
            FF + inputs + mux + ["-map_metadata", "-1", "-movflags", "+faststart", str(film)],
            check=True,
        )
        check(film, total)
        if audio:
            track = next(s for s in probe(film) if s["codec_type"] == "audio")
            if abs(float(track["duration"]) - length) > 0.04:
                raise ValueError("Encoded audio duration mismatch")
        os.link(film, target)  # same filesystem, atomic, never replaces an older export
    print(f"{target}  {width}x{height}  {total} frames  {rate} fps  {length:.3f}s")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("edit", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument(
        "--bgra", action="store_true", help="read the complete picture as raw BGRA frames on stdin"
    )
    p.add_argument("--silent", action="store_true", help="omit all audio, e.g. for a muted test")
    p.add_argument("--crf", type=int, default=16)
    p.add_argument("--preset", default="medium")
    try:
        assemble(p.parse_args())
    except (
        ValueError,
        OSError,
        KeyError,
        TypeError,
        StopIteration,
        ZeroDivisionError,
        subprocess.CalledProcessError,
    ) as exc:
        sys.exit(f"cut: {exc}")
