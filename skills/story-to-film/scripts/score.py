"""Small, offline composing desk for a film. Supply the music and action times in a project script."""

import math
from pathlib import Path
import wave
import numpy as np

SR = 48000
TAU = 2.0 * np.pi


def hz(key):
    return 440.0 * 2.0 ** ((key - 69) / 12.0)


def seconds(length):
    return np.arange(max(1, round(length * SR)), dtype=np.float64) / SR


def gate(t, start, end):
    x = np.clip((t - start) / (end - start), 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


def edges(t, attack, release):
    return gate(t, 0.0, max(0.0001, attack)) * gate(t, t[-1], t[-1] - max(0.0001, release))


def unit(x):
    return x / (np.sqrt(np.mean(x * x)) + 0.00000001)


def band(x, low=30, high=15000):
    n = len(x)
    f = np.fft.rfftfreq(n, 1.0 / SR)
    w = gate(f, low * 0.56, low) * gate(f, min(23999.0, high * 1.32), high)
    return np.fft.irfft(np.fft.rfft(x, n=n) * w, n=n)


def pluck(key, length=2.0, colour=0.56):
    """A struck string. Small inharmonicity, unison beating, a felt attack."""
    t = seconds(length)
    f = hz(key)
    y = np.zeros_like(t)
    for i, lvl in enumerate((1, 0.48, 0.28, 0.14, 0.10, 0.069, 0.045, 0.03, 0.02), 1):
        freq = f * i * np.sqrt(1.0 + i * i * 0.00012)
        if freq > 18000:
            break
        amp = (
            lvl
            * np.exp(-t * (1.34 + 0.21 * i**1.31 + f * 0.00088))
            * (0.41 + colour) ** min(i - 1, 4)
        )
        y += amp * (
            np.sin(TAU * freq * t + i * 0.18) + 0.43 * np.sin(TAU * freq * 1.00125 * t + 0.26 * i)
        )
    return y * edges(t, 0.0035, 0.095) * 0.57


def bowed(key, length, air=0.0):
    t = seconds(length)
    f = hz(key)
    phase = TAU * f * t + 0.12 * np.sin(TAU * (4.66 + air) * t) * gate(t, 0.16, 0.49)
    y = sum(
        np.sin(phase * i + i * i * 0.38) * math.exp(-i * 0.19) / i**0.72
        for i in range(1, 13)
        if f * i < 20000
    )
    return (y * 0.52 + 0.31 * np.sin(phase * 0.9983) + 0.2 * np.sin(phase * 1.002)) * edges(
        t, 0.29, 0.32
    )


def room(x, tail=0.86, amount=0.12):
    """Stereo early reflections and a diffuse, exponentially decaying tail."""
    n = len(x)
    t = seconds(tail)
    rng = np.random.default_rng(283)
    out = x.copy()
    size = 1 << (n + len(t) - 1).bit_length()
    for ch in range(2):
        ir = band(rng.standard_normal(len(t)), 130, 5300)
        ir *= np.exp(-t * 5.6 / tail) * gate(t, 0.022, 0.066)
        ir /= np.linalg.norm(ir) + 1e-8
        for ms, val in [(19 + ch * 4, 0.35), (39 - ch * 6, 0.23), (61 + ch * 3, 0.18)]:
            if round(ms * 48) < len(ir):
                ir[round(ms * 48)] += val
        dry = x[:, ch] * 0.75 + x[:, 1 - ch] * 0.25
        out[:, ch] += (
            amount * np.fft.irfft(np.fft.rfft(ir, size) * np.fft.rfft(dry, size), size)[:n]
        )
    return out


class Score:
    def __init__(self, frames, fps, bpm, seed=1, offset=0.0):
        self.fps = float(fps)
        self.n = round(frames * SR / self.fps)
        self.duration = self.n / SR
        self.period = 60.0 / bpm
        self.offset = offset
        self.random = np.random.default_rng(seed)
        self.tracks = {}

    def at(self, beat):
        return self.offset + beat * self.period

    def at_frame(self, frame):
        return frame / self.fps

    def noise(self, length, low, high):
        return unit(band(self.random.standard_normal(len(seconds(length))), low, high))

    def add(self, name, when, mono, gain, pan=0.0):
        if name not in self.tracks:
            self.tracks[name] = np.zeros((self.n, 2), dtype=np.float32)
        pos = round(when * SR)
        a = max(0, -pos)
        b = min(len(mono), self.n - pos)
        if b <= a:
            return
        if not -1 <= pan <= 1:
            raise ValueError("Pan must be in [-1,1]")
        data = np.asarray(mono[a:b])
        if data.ndim == 1:
            data = data[:, None]
        self.tracks[name][pos + a : pos + b] += gain * data * np.sqrt([1.0 - pan, 1.0 + pan])

    def sum(self):
        if not self.tracks:
            raise ValueError("The score is empty")
        return sum(self.tracks.values())

    def write(self, path, audio, peak=-2.5):
        audio = np.asarray(audio)
        if audio.shape != (self.n, 2) or not np.isfinite(audio).all():
            raise ValueError("Expected finite stereo audio on the film clock")
        maximum = np.max(np.abs(audio))
        if maximum < 1.0e-8:
            raise ValueError("Silent mix")
        if peak is not None:
            audio = audio * (10 ** (peak / 20) / maximum)
        pcm = np.clip(audio * 8388607.0, -8388607.0, 8388607.0).round().astype("<i4")
        packed = pcm.view(np.uint8).reshape(-1, 4)[:, :3].copy()
        with Path(path).open("xb") as raw:
            with wave.open(raw, "wb") as dest:
                dest.setnchannels(2)
                dest.setsampwidth(3)
                dest.setframerate(SR)
                dest.writeframes(packed.tobytes())
