"""Compose original scene scores, place final recordings, and export the selected interval at 48 kHz."""

import json
import subprocess

import numpy as np
import soundfile as sf
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import butter, sosfilt
from score import SR, TAU, Score, band, edges, gate, hz, pluck, room, seconds

sin, cos, E, sq = np.sin, np.cos, np.exp, np.square


class Orchestra:
    def __init__(self, params, seconds, seed):
        self.params = params
        self.s = Score(seconds * 24, 24, 120, seed=seed)
        self.at = self.s.add
        self.r = self.s.random
        self.noise = self.s.noise

    def bell(self, at, key, g=0.12, length=3.0, pan=0, kind="ice"):
        parts, amps, decays = {
            "ice": (
                [1, 2.017, 2.756, 4.223, 5.356, 7.271],
                [1, 0.37, 0.23, 0.087, 0.061, 0.033],
                [1, 2, 3.1, 4.6, 6.0, 7.0],
            ),
            "bowl": (
                [1, 1.004, 2.69, 4.81, 7.112],
                [0.86, 0.72, 0.43, 0.19, 0.075],
                [1.1, 1.17, 2.0, 3.1, 4.33],
            ),
            "wood": (
                [1, 2.782, 5.411, 7.03],
                [1, 0.38, 0.19, 0.085],
                [1.46, 3.0, 4.5, 4.6],
            ),
            "chime": (
                [1, 2.0, 3.016, 3.943, 5.699, 6.291],
                [1, 0.48, 0.25, 0.39, 0.083, 0.05],
                [0.86, 1.35, 3.0, 2.0, 4.9, 5.7],
            ),
        }[kind]
        t = seconds(length)
        f = hz(key)
        x = sum(
            v * sin(TAU * f * m * t + 0.13 * n) * E(-4.0 * t * u / length)
            for n, (m, v, u) in enumerate(zip(parts, amps, decays))
            if m * f < 15900
        )
        x += self.noise(length, 333, 6700) * 0.061 * E(-68 * t)
        self.at("notes", at, x * edges(t, 0.004, 0.09), g, pan)

    def swell(
        self, at, key, length, g=0.05, pan=0, attack=0.45, release=0.44, style="air"
    ):
        t = seconds(length)
        f = hz(key)
        vibr = 0.061 * sin(TAU * (3.51 + pan * 0.17) * t) * gate(t, 0.11, 0.67)
        ph = TAU * f * t + vibr
        v = (
            sin(ph)
            + 0.47 * sin(0.9973 * ph)
            + 0.33 * sin(ph * 1.0053 + 0.652)
            + 0.17 * sin(2.002 * ph + 0.33)
        )
        if style == "air":
            air = self.noise(length, 0.9 * f, 2.3 * f) * 0.042
            v += air + 0.12 * sin(ph * 3.0)
        elif style == "reed":
            v += (
                0.27 * sin(ph * 2)
                + 0.14 * sin(ph * 3)
                + 0.14 * sin(ph * 5)
                + 0.09 * sin(ph * 7 + 0.25 * ph / f)
            )
        elif style == "brass":
            v += sum(
                (0.68 / i**0.52)
                * sin(ph * i + 0.45 * i)
                * gate(t, 0, length * i / 15.0)
                for i in range(2, 13)
            )
            v = np.tanh(v * 0.95) * 1.5
        elif style == "bass":
            v = (
                sin(ph + 0.28 * sin(ph * 2.0)) * 1.3
                + 0.3 * sin(ph * 0.998)
                + 0.15 * sin(2.01 * ph)
            )
        self.at(
            "score",
            at,
            v * edges(t, attack, release) * (0.9 + 0.1 * cos(0.71 * TAU * t + 0.5)),
            g,
            pan,
        )

    def harp(self, at, key, g=0.12, pan=0, length=2.7, c=0.45):
        self.at("notes", at, pluck(key, length, c), g, pan)

    def hiss(
        self, at, length, lo, hi, g=0.01, pan=0, rise=0.14, fall=0.73, breathe=0.0
    ):
        t = seconds(length)
        a = self.noise(length, lo, hi)
        if breathe:
            a *= 0.25 + 0.76 * sq(
                sin(t * breathe + sin(t * breathe * 2.17) * 0.46 + pan * 2.0)
            )
        self.at("foley", at, a * edges(t, rise * length, fall * length), g, pan)

    def hit(self, at, f=54.0, g=0.24, pan=0, length=1.0, snap=0.12, drop=2.0):
        t = seconds(length)
        y = TAU * f * (t + 0.035 * (1.0 - E(-59.0 * t)) * drop * 0.63)
        sound = (
            sin(y)
            + 0.28 * sin(y * 2.0 + 0.67) * E(-6.3 * t)
            + 0.165 * sin(y * 3.1) * E(-24.0 * t)
        ) * E(-6.8 * t / length)
        sound += self.noise(length, 182, 4909) * E(-121.0 * t) * snap
        self.at("action", at, sound * edges(t, 0.0015, 0.012), g, pan)

    def gliss(self, at, length, f0, f1, g=0.05, pan=0, harm=0.07):
        t = seconds(length)
        phase = TAU * np.cumsum(f0 * (f1 / f0) ** (t / length)) / SR
        self.at(
            "action",
            at,
            (sin(phase) + harm * sin(2.01 * phase))
            * edges(t, length * 0.11, length * 0.6),
            g,
            pan,
        )

    def fxdrop(self, at, sz=1.0, g=0.24, pan=0.0):
        t = seconds(0.88 * sz) / sz
        phase = TAU * (382 * t + 488 * t * t + 77 * (t - 0.009 * (1 - E(-t / 0.009))))
        drum = (sin(phase) + 0.22 * sin(2.17 * phase)) * E(-17.8 * t)
        drum += 0.35 * sin(TAU * (99 * t + 14.0 * t * t)) * E(-12.0 * t)
        drum += 0.18 * self.noise(0.88 * sz, 592, 5946) * E(-49.0 * t)
        self.at("action", at, drum * edges(t, 0.003, 0.07), g, pan)

    def mix(self, ambience):
        for name, track in self.s.tracks.items():
            key = "music" if name in ("strings", "score", "notes") else "effects"
            track *= self.params[key]
        master = self.s.sum()
        t = seconds(self.s.duration)
        slug = self.params["scene"]
        if slug == "tide":
            master *= gate(t, 13.50, 13.39)[:, None]
        elif slug == "harbor":
            dark = gate(t, 8.1, 9.29) * gate(t, 11.71, 10.58)
            hp = sosfilt(
                butter(2, 183, btype="highpass", fs=SR, output="sos"), master, axis=0
            )
            master += dark[:, None] * (hp * 0.79 - master)
        elif slug == "snow":
            low = sosfilt(butter(2, 1110, fs=SR, output="sos"), master, axis=0)
            master += (gate(t, 7.24, 9.85) * gate(t, 14.1, 12.1))[:, None] * (
                low * 0.79 - master
            )
        master = room(master, *ambience)
        master = np.stack([band(channel, 31, 17500) for channel in master.T], axis=1)
        return master * edges(t, 0.023, 0.37)[:, None]


def timed_captions(line, words, first, stop):
    """Split on punctuation using aligned written word boundaries. Times are output-local."""
    from voice_align import norm

    text = line["text"]
    # Keep short sentences intact; do not divide a word or pronunciation alias.
    length = len(norm(text))
    boundary = 0
    ends = []
    for ch in text:
        boundary += len(norm(ch))
        if ch in "，。！？、；,.!?" and length > 12 and 0 < boundary < length:
            ends.append(boundary)
    groups = []
    pos = 0
    for word in words:
        pos += len(norm(word["w"]))
        if not groups or groups[-1][2]:
            groups.append([[], 0, False])
        group = groups[-1]
        group[0].append(word)
        group[1] += len(norm(word["w"]))
        group[2] = (pos in ends and group[1] >= 4 and length - pos >= 3) or (
            group[1] >= 13 and length - pos >= 4
        )
    if pos != length:
        raise ValueError(f"{line['id']}: aligned text does not match the caption")
    # Retain punctuation and spacing from the displayed text.
    cursor = 0
    for i, (items, count, _) in enumerate(groups):
        begin = cursor
        while cursor < len(text) and count:
            count -= len(norm(text[cursor]))
            cursor += 1
        while cursor < len(text) and not norm(text[cursor]):
            cursor += 1
        label = text[begin:cursor].strip().rstrip("，。；、,;")
        start = max(first, round(items[0]["t"] * 24) - 1)
        end = min(stop, round(items[-1]["end"] * 24) + 4)
        if i + 1 < len(groups):
            end = min(end, round(groups[i + 1][0][0]["t"] * 24) - 1)
        if end <= start:
            raise ValueError(f"{line['id']}: no space for caption")
        yield {"text": label, "start": start, "end": end}


def record(project, out, entry, params, shots, count):
    """Always align edited samples, never import timestamps or read user voice preferences."""
    from voice_align import AlignmentError, align_line, load_aligner
    from voice_assemble import AssembleError, edit, load, stamp

    script = json.loads((project / "script.json").read_text(encoding="utf-8"))
    lex = project / "lexicon.json"
    lexicon = json.loads(lex.read_text(encoding="utf-8")) if lex.exists() else {}
    lines = [line for seq in script["sequences"] for line in seq["lines"]]
    if [line["id"] for line in lines] != [f"l{i:02}" for i in range(1, 6)]:
        raise ValueError("script.json needs five lines, l01 through l05")
    speech = np.zeros(count)
    timeline = []
    captions = []
    aligner = None
    for shot in shots:
        index = shot["number"] - 1
        line = lines[index]
        offset, original = entry["narration"][index]
        if (
            params.get("days", 30) != 30
            and index in (1, 3, 4)
            and line["text"] == original
        ):
            raise ValueError(
                "days changed. Update the narration in script.json and record the new figures"
            )
        files = [project / "voice" / (line["id"] + ext) for ext in [".wav", ".mp3"]]
        found = [p for p in files if p.is_file()]
        if len(found) != 1:
            raise ValueError(
                f"Expected exactly one take for voice/{line['id']}.wav or .mp3"
            )
        try:
            x = edit(load(found[0]), 0.31)
            first = shot["first"] - shots[0]["first"]
            stop = first + shot["frames"]
            delay = min(
                round(SR * offset),
                shot["frames"] * SR // 24 - len(x) - round(0.07 * SR),
            )
            if delay < 0:
                raise ValueError(
                    f"{line['id']}: recording exceeds shot. Shorten and re-record the line"
                )
            pos = first * SR // 24 + delay
            fade = min(round(0.003 * SR), len(x) // 2)
            if fade:
                x[:fade] *= np.linspace(0.0, 1.0, fade)
                x[-fade:] *= np.linspace(1.0, 0.0, fade)
            x *= min(0.161 / max(0.003, np.mean(x * x) ** 0.5), 0.965 / max(abs(x)))
            if aligner is None:
                aligner = load_aligner()
            words = align_line(
                aligner, line, x, SR, pos / SR, script.get("language"), lexicon
            )
        except (AlignmentError, AssembleError) as exc:
            raise ValueError(f"{line['id']}: local alignment failed: {exc}") from exc
        speech[pos : pos + len(x)] = x
        timeline.append(
            {
                "id": line["id"],
                "text": line["text"],
                "start": pos / SR,
                "end": (pos + len(x)) / SR,
                "words": words,
            }
        )
        captions.extend(timed_captions(line, words, first, stop))
    (out / "timeline.json").write_text(
        json.dumps(
            {"fps": 24, "lines": timeline, "captions": captions},
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    (out / "film.srt").write_text(
        "\n".join(
            f"{i}\n{stamp(c['start'] / 24)} --> {stamp(c['end'] / 24)}\n{c['text']}\n"
            for i, c in enumerate(captions, 1)
        ),
        encoding="utf-8",
    )
    sf.write(out / "narration.wav", speech, SR, subtype="PCM_24")
    return speech, captions


def normalize(master, out):
    if not np.isfinite(master).all() or np.max(np.abs(master)) < 1.0e-8:
        raise ValueError(
            "Empty or invalid soundtrack. Check music/effects levels or use --silent"
        )
    master /= max(0.0001, np.mean(master**2) ** 0.5) * 8.1
    pre = out.parent / "pre.wav"
    sf.write(pre, 0.874 * np.tanh(master * 1.12), SR, subtype="PCM_24")
    effect = "loudnorm=I=-15.3:LRA=10:TP=-2.5"
    args = ["ffmpeg", "-nostdin", "-hide_banner", "-i", pre, "-af"]
    meta = subprocess.run(
        args + [effect + ":print_format=json", "-f", "null", "-"],
        capture_output=True,
        check=True,
    ).stderr.decode()
    val = json.loads(meta[meta.rindex("{") : meta.rindex("}") + 1])
    measured = ":".join(
        f"measured_{m}={val['input_' + i]}"
        for m, i in [("I", "i"), ("TP", "tp"), ("LRA", "lra"), ("thresh", "thresh")]
    )
    filt = f"{effect}:{measured}:offset={val['target_offset']}:linear=true,aresample={SR},apad=whole_len={len(master)},atrim=end_sample={len(master)}"
    target = out / "mix.wav"
    subprocess.run(
        args
        + [filt, "-ar", str(SR), "-c:a", "pcm_s24le", target, "-loglevel", "error"],
        check=True,
    )
    if sf.info(target).frames != len(master):
        raise ValueError("Unexpected mix duration")


def soundtrack(project, out, entry, params, design, shots, with_voice):
    # Render the full score so reverberation, pickups and random cues survive a single-shot export.
    start = shots[0]["first"] * SR // 24
    count = sum(shot["frames"] for shot in shots) * SR // 24
    captions = []
    if with_voice:
        speech, captions = record(project, out, entry, params, shots, count)
    orchestra = Orchestra(
        params, sum(shot[0] for shot in entry["shots"]), entry["seed"]
    )
    design.compose(orchestra)
    master = orchestra.mix(entry["room"])[start : start + count]
    if with_voice:
        voice = band(speech, 76.0, 15500.0)
        env = maximum_filter1d(abs(voice), size=9691)
        voice /= 1 + gate(env, 0.2, 0.8) * 0.24
        duck = 1.0 - 0.42 * gate(maximum_filter1d(abs(voice), size=16361), 0.008, 0.29)
        duck = uniform_filter1d(duck, int(0.151 * SR))
        master *= 0.031 / (np.mean(master**2) ** 0.5 + 1e-7)
        master = master * duck[:, None] + voice[:, None]
    if len(shots) == 1:
        master *= edges(np.arange(count) / SR, 0.012, 0.02)[:, None]
    normalize(master, out)
    return captions
