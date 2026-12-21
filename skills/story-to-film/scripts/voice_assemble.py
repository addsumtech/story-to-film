#!/usr/bin/env python3
"""Edit speech, force-align every take locally and export a 48 kHz track, timeline and SRT."""
# Adapted from https://github.com/addsumtech/topic-to-video at 29149f52.
# Copyright (c) 2026 Leo-Lyu, addsumtech. MIT, see LICENSE-topic-to-video.txt.
import argparse
import asyncio
from pathlib import Path
import json
import os
import re
import subprocess
import sys
import tempfile

import numpy as np

from voice_align import AlignmentError, align_line, language_name, load_aligner, transcript

SR = 48000
WIN = int(0.01 * SR)



class AssembleError(Exception):
    pass


def load(path):
    cmd = ["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).copy()


def edit(x, cap, thr=0.006):
    """Trim the edges and cap inner pauses before alignment."""
    if not np.isfinite(x).all():
        raise AssembleError("invalid audio samples")
    idx = np.where(np.abs(x) > thr)[0]
    if not len(idx):
        raise AssembleError("a silent clip")
    a, b = max(0, idx[0] - int(0.03 * SR)), min(len(x), idx[-1] + int(0.08 * SR))
    n = (b - a) // WIN
    loud = np.array([np.max(np.abs(x[a + i * WIN:a + (i + 1) * WIN])) > thr for i in range(n)])
    keep, i = np.ones(b - a, bool), 0
    while i < n:
        if loud[i]:
            i += 1
            continue
        j = i
        while j < n and not loud[j]:
            j += 1
        if (j - i) * WIN > cap * SR:
            s0, s1 = i * WIN + int(cap * SR / 2), j * WIN - int(cap * SR / 2)   # keep cap/2 each side of the pause
            keep[s0:s1] = False
        i = j

    return x[a:b][keep]


def assemble(film_dir, gap=0.35, seam=0.7, end=2.0, cap=0.28, *, aligner=None):
    if aligner is None:
        aligner = load_aligner()
    s = json.loads((Path(film_dir) / "script.json").read_text(encoding="utf-8"))
    lp = Path(film_dir) / "lexicon.json"
    lex = json.loads(lp.read_text(encoding="utf-8")) if lp.is_file() else {}
    pieces, lines, seams, t = [], [], [], 0.0
    for qi, q in enumerate(s["sequences"]):
        if qi:
            t += seam - gap
            seams.append(round(t, 3))
        for line in q["lines"]:
            base = Path(film_dir) / "voice" / line["id"]
            clips = [p for p in (base.with_suffix(".wav"), base.with_suffix(".mp3")) if p.is_file()]
            if len(clips) != 1:
                raise AssembleError(f"{base}: expected exactly one .wav or .mp3 clip")
            clip = clips[0]
            # All providers share this path. Only the edited waveform determines timings.
            t = round(t * SR) / SR
            try:
                x = edit(load(clip), cap)
                words = align_line(aligner, line, x, SR, t, s.get("language"), lex)
            except Exception as exc:
                raise AssembleError(f"{line['id']}: local alignment failed: {exc}") from exc
            stop = t + len(x) / SR
            lines.append({"id": line["id"], "text": line["text"], "start": round(t, 3), "end": round(stop, 3),
                          "words": words})
            pieces.append((t, x))
            t = stop + gap
    dur = max(round(t - gap + end, 3), float(np.ceil(stop * 1000)) / 1000)
    out = np.zeros(int(dur * SR) + SR, np.float32)
    for t0, x in pieces:
        i = int(round(t0 * SR))
        out[i:i + len(x)] += x
    out = out[:int(dur * SR)]
    peak = float(np.max(np.abs(out)))
    if peak > 0.95:
        out *= 0.95 / peak
    os.makedirs(os.path.join(film_dir, "audio"), exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-n", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                    os.path.join(film_dir, "audio", "voice.wav")], input=out.tobytes(), check=True)
    tl = {"fps": s.get("fps", 30), "duration": dur, "lines": lines, "seams": seams,
          "holds": [{"after": lines[-1]["id"], "start": lines[-1]["end"], "end": dur}]}
    with (Path(film_dir) / "timeline.json").open("x", encoding="utf-8") as dest:
        json.dump(tl, dest, indent=1, ensure_ascii=False)
    return tl



async def speak(folder, lines, voice):
    """Optional network service, only for a new, explicitly requested voice track."""
    import edge_tts
    folder.mkdir()
    for line in lines:
        audio = bytearray()
        stream = edge_tts.Communicate(line["spoken"], voice)
        async for part in stream.stream():
            if part["type"] == "audio":
                audio.extend(part["data"])
        if not audio:
            raise AssembleError(f'{line["id"]}: no audio from Edge TTS')
        (folder / (line["id"]+".mp3")).write_bytes(audio)


def local_reference(language):
    """Use a private voice only when the project explicitly declares a matching language."""
    path = Path.home() / ".local/share/story-to-film/preferences.json"
    if not language or not path.is_file():
        return None
    prefs = json.loads(path.read_text(encoding="utf-8")).get("voxcpm2", {})
    tag = str(language).lower().replace("_", "-")
    if tag not in prefs.get("languages", []):
        return None
    wav = prefs.get("ref_audio")
    if not isinstance(wav, str) or not wav.strip():
        raise AssembleError(f"missing voxcpm2.ref_audio in {path}")
    return path.parent / Path(wav).expanduser()


def voxcpm2(folder, lines, reference=None, instruct=None):
    """Render one lossless take per line, with a single model load and no online fallback."""
    if os.path.lexists(folder):
        raise AssembleError(f"{folder} already exists. Choose a fresh project for synthesis.")
    ref = reference.expanduser() if reference else None
    if ref and (not ref.is_file() or ref.suffix.lower() != ".wav"):
        raise AssembleError(f"expected an existing reference WAV, got {ref}")
    default = "~/.local/share/story-to-film/voxcpm2/VoxCPM2-8bit"
    root = Path(os.environ.get("VOXCPM2_MODEL_DIR", default)).expanduser().resolve()
    for name in ("config.json", "model.safetensors", "tokenizer.json"):
        if not (root / name).is_file():
            raise AssembleError(f"missing local VoxCPM2 file {root / name}. See references/workflow.md.")
    if json.loads((root / "config.json").read_text(encoding="utf-8")).get("architecture") != "voxcpm2":
        raise AssembleError(f"expected the MLX VoxCPM2 model at {root}")
    takes = []
    for line in lines:
        if not isinstance(line.get("text"), str) or not line["text"].strip():
            raise AssembleError(f"{line['id']}: missing caption text")
        reading = line.get("spoken", line["text"])
        seed = line.get("seed", 42)
        if not isinstance(reading, str) or not reading.strip():
            raise AssembleError(f"{line['id']}: missing spoken text")
        if type(seed) is not int or not 0 <= seed < 2**32:
            raise AssembleError(f"{line['id']}: seed must be an unsigned 32-bit integer")
        takes.append((line["id"], reading, seed))

    os.environ["HF_HUB_OFFLINE"] = "1"
    try:
        import mlx.core as mx
        import soundfile as sf
        from mlx_audio.tts import load_model
    except ImportError as exc:
        raise AssembleError(f"VoxCPM2 needs the MLX environment in references/workflow.md ({exc})") from exc

    model = load_model(str(root))
    with tempfile.TemporaryDirectory(dir=folder.parent) as tmp:
        stage = Path(tmp) / "voice"
        stage.mkdir()
        for lid, reading, seed in takes:
            mx.random.seed(seed)
            np.random.seed(seed)
            result = next(model.generate(
                text=reading, ref_audio=str(ref) if ref else None, instruct=None if ref else instruct,
                cfg_value=2.0, inference_timesteps=12,
            ), None)
            if result is None:
                raise AssembleError(f"{lid}: VoxCPM2 returned no audio")
            x = np.asarray(result.audio, dtype=np.float32).reshape(-1)
            peak = np.max(np.abs(x), initial=0)
            if not np.isfinite(peak) or peak < 0.006:
                raise AssembleError(f"{lid}: invalid or silent VoxCPM2 audio")
            clip = stage / (lid + ".wav")
            sf.write(clip, .88 * x / max(.024, peak), result.sample_rate, subtype="PCM_24")
            if ref is None:
                ref = clip  # Keep the first synthetic speaker across the remaining lines.
        stage.rename(folder)


def stamp(t):
    h, ms = divmod(round(t*1000), 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    voices = p.add_mutually_exclusive_group()
    voices.add_argument("--edge-voice", help="send the lines to online Edge TTS using this voice")
    voices.add_argument("--voxcpm2", action="store_true", help="render locally with MLX VoxCPM2")
    style = p.add_mutually_exclusive_group()
    style.add_argument("--ref-audio", type=Path, help="reference WAV for --voxcpm2")
    style.add_argument("--instruct", help="voice description for --voxcpm2")
    for key, value in dict(gap=.35, seam=.7, end=2., cap=.28).items():
        p.add_argument("--"+key, type=float, default=value)
    a = p.parse_args()
    if not a.voxcpm2 and (a.ref_audio is not None or a.instruct is not None):
        p.error("--ref-audio and --instruct require --voxcpm2")
    path = a.folder
    if any(os.path.lexists(path/n) for n in ["audio/voice.wav","timeline.json","voice.srt"]):
        p.error("choose a fresh workspace, refusing to overwrite audio, timings or captions")
    if min(a.gap,a.seam,a.end,a.cap)<0 or a.cap==0:
        p.error("negative intervals or a zero cap")
    script = json.loads((path/"script.json").read_text(encoding="utf-8"))
    lines = [line for seq in script["sequences"] for line in seq["lines"]]
    ids = [line["id"] for line in lines]
    if not lines or len(set(ids))!=len(ids) or any(not re.fullmatch(r"[\w-]+",k) for k in ids):
        p.error("provide lines with unique file-safe ids")
    # Check the offline dependency and transcript before creating or sending any takes.
    lp = path / "lexicon.json"
    lex = json.loads(lp.read_text(encoding="utf-8")) if lp.is_file() else {}
    for line in lines:
        try:
            line["spoken"], _ = transcript(line, lex)
            language_name(line.get("language") or script.get("language"), line["spoken"])
        except AlignmentError as exc:
            raise AssembleError(f"{line['id']}: {exc}") from exc
    aligner = load_aligner()
    if a.voxcpm2:
        if a.ref_audio is None and a.instruct is None:
            a.ref_audio = local_reference(script.get("language"))
        voxcpm2(path/"voice", lines, a.ref_audio, a.instruct)
    elif a.edge_voice:
        asyncio.run(speak(path/"voice", lines, a.edge_voice))
    tl = assemble(path,a.gap,a.seam,a.end,a.cap,aligner=aligner)
    with (path/"voice.srt").open("x", encoding="utf-8") as dest:
        for i,line in enumerate(tl["lines"], 1):
            dest.write(f'{i}\n{stamp(line["words"][0]["t"])} --> {stamp(line["words"][-1]["end"])}\n{line["text"]}\n\n')
    print(f'{len(lines)} lines, {tl["duration"]:.3f}s -> {path}')


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, ImportError, AssembleError, AlignmentError, subprocess.CalledProcessError) as exc:
        sys.exit(f"voice_assemble: {exc}")
