"""月亮缺的那一块 · original artwork and sound cues."""

import numpy as np
from numpy import sin
from numpy import square as sq
from PIL import Image
from score import bowed, edges, seconds


def artwork(atlas):
    tex = atlas.tex
    mark = atlas.mark
    """A procedural lunar albedo / tangent-normal atlas. Schematic, with hand placed outlines of the maria."""
    from math import cos, radians

    from scipy.ndimage import gaussian_filter, map_coordinates

    mark("sun", "太阳光", "reg", 97, 7)
    mark("time", "时间压缩", "reg", 97, 8)
    mark("scale", "轨道示意 · 非等比例", "reg", 85, 2)
    mark("earth", "地球", "reg", 88, 5)
    mark("moon", "月球", "reg", 88, 5)
    mark("ph1", "蛾眉月", "song", 115, 8)
    mark("ph2", "上弦月", "song", 115, 8)
    mark("ph3", "盈凸月", "song", 115, 8)
    # The lunar map uses geographic longitude and latitude, in degrees east and north.
    w, h = 2816, 1408
    rng = np.random.default_rng(16198)
    y, x = np.mgrid[:h, :w].astype("float32")

    def field(s):
        hh = max(round(h / s), 2)
        ww = 2 * hh
        z = rng.normal(size=(hh, ww)).astype("float32")
        return map_coordinates(z, [y * hh / h, x * ww / w], order=3, mode="grid-wrap")

    nr = [field(1.97**n) for n in range(9)]
    gran = sum(f * 0.7**j for j, f in enumerate(nr))
    crust = sum(f * 0.85**j for j, f in enumerate(nr[::-1]))
    lat = (0.5 - y / h) * 180
    lon = (x / w - 0.5) * 360

    def area(l, k, rx, ry, tilt):
        a = np.cos(radians(tilt))
        b = np.sin(radians(tilt))
        dx = lon - l
        dy = lat - k
        rr = np.hypot((dx * a + dy * b) / rx, (dy * a - dx * b) / ry)
        return np.clip(2.3 - rr * 1.54 + crust * 0.18 + gran * 0.04, 0, 1)

    mare = np.zeros_like(lat)
    for spec in [
        (-24, 32, 17, 10, 19),
        (-14, 34, 13, 11, 0),
        (-47, 17, 13, 21, -22),
        (-58, -12, 12, 24, 28),
        (-22, -20, 11, 9, -22),
        (-37, -26, 7, 6, 0),
        (-8, 9, 9, 4, 30),
        (17, 27, 10, 10, 12),
        (32, 9, 11, 9, -17),
        (57, 17, 8, 7, 12),
        (52, -6, 8, 11, -19),
        (36, -15, 6, 5, 12),
        (15, 54, 32, 3, -6),
        (-12, 58, 16, 4, 6),
    ]:
        mare = np.maximum(mare, area(*spec))
    base = 0.757 + 0.045 * crust + 0.016 * gran - 0.286 * mare
    elevation = 0.061 * crust + 0.038 * gran + 0.072 * nr[3] + 0.094 * nr[4]
    elevation *= 1.0 - 0.62 * mare

    def impact(l, k, r, alb=1.0):
        x0 = (l / 360 + 0.5) * w
        y0 = (0.5 - k / 180) * h
        r1 = r / max(0.22, cos(radians(k)))
        y1 = max(0, round(y0 - 1.84 * r))
        y2 = min(h, round(y0 + 1.84 * r) + 1)
        x1 = max(0, round(x0 - 1.84 * r1))
        x2 = min(w, round(x0 + 1.84 * r1) + 1)
        s = np.s_[y1:y2, x1:x2]
        d = np.sqrt(((x[s] - x0) / r1) ** 2 + ((y[s] - y0) / r) ** 2)
        d += 0.026 * gran[s] + 0.015 * crust[s]
        rim = np.exp(-(((d - 0.95) / 0.169) ** 2))
        well = np.exp(-((d / 0.778) ** 6))
        hill = np.exp(-((d / 0.23) ** 2))
        talus = np.exp(-(((d - 1.08) / 0.38) ** 2))
        amp = min(1, r * 0.32)
        base[s] += alb * amp * (0.15 * rim - 0.122 * well + 0.068 * talus)
        elevation[s] += amp * r * (0.152 * rim - 0.193 * well + 0.145 * hill)

    for i in range(12846):
        r = min(28, 1.016 * (1.0 + rng.pareto(1.96)))
        l = rng.uniform(-178, 178)
        k = np.degrees(np.arcsin(rng.uniform(-0.97, 0.97)))
        if (
            mare[round((0.5 - k / 180) * h), round((l / 360 + 0.5) * w)] > 0.6
            and rng.uniform() < 0.68
        ):
            continue
        impact(l, k, r)
    for args in [
        (-11, -43, 13),
        (-20, 10, 14),
        (-46, 23, 7),
        (-9, 51, 12),
        (14, -9, 17),
        (-40, -58, 24),
        (35, -22, 16),
        (-2, -5, 10),
        (-3, -9, 8),
        (20, -44, 23),
        (-31, -11, 6),
    ]:
        impact(*args)
    for l, k, n in [(-11, -43, 19), (-20, 10, 22), (-46, 23, 14), (14, -9, 14)]:
        u = lon - l
        v = lat - k
        angle = np.arctan2(v, u)
        rr = np.hypot(u, v)
        rays = (
            np.maximum(
                0, np.cos(angle * n + np.sin(angle * 11.0) * 3.2 + 0.256 * crust)
            )
            ** 14
        )
        base += rays * np.exp(-0.053 * rr) * 0.278
    gy, gx = np.gradient(gaussian_filter(elevation, 0.76))
    pack = np.stack([base, 0.5 + gx * 0.86, 0.5 + gy * 0.86], 2)
    tex.paste(
        Image.fromarray(np.clip(pack * 255.0, 0, 255).astype("uint8")), (1120, 16)
    )


def compose(band):
    # Nocturne. Wind, lakeshore, low strings and four wooden ticks at the four crossings.
    for p in [-0.61, 0.63]:
        for origin in [-0.183, 19.223]:
            length = 5.611 if origin < 0 else 4.875
            band.hiss(origin, length, 190, 1210, 0.014, p, 0.17, 0.43, 0.716)
            band.hiss(origin, length, 1739, 6476, 0.0046, p, 0.112, 0.37, 1.08)
            t = seconds(length)
            lapping = band.noise(length, 330, 1969) * (
                0.06 + 0.93 * sq(sin(t * 2.47 + 1.4 * p))
            )
            band.at("waves", origin, lapping * edges(t, 0.56, 0.98), 0.014, p)
    for p, tm in [(-0.487, 2.915), (0.581, 3.474), (0.167, 20.421), (-0.29, 22.276)]:
        band.fxdrop(tm, 1.32, 0.023, p)
    for j, n in enumerate([38, 45, 50, 57, 64]):
        t = 3.32 + j * 0.198
        band.at(
            "strings",
            t,
            bowed(n, 6.54 - 0.194 * j, 0.1 * j),
            0.043 - j * 0.005,
            0.178 * j - 0.334,
        )
        band.swell(
            t + 0.178,
            n,
            6.32 - 0.214 * j,
            0.037 - j * 0.004,
            0.21 * j - 0.37,
            0.73,
            1.28,
        )
    for j, n in enumerate([50, 53, 57, 62, 69]):
        band.harp(5.056 + j * 0.86, n, 0.055, -0.34 + 0.185 * j, 2.1, 0.23)
    band.hiss(8.67, 1.53, 121, 1917, 0.016, 0.24, 0.43, 0.71)
    for j, n in enumerate([46, 53, 60, 65]):
        band.swell(8.88 + 0.073 * j, n, 5.96, 0.033, -0.281 + 0.212 * j, 0.65, 1.25)
    for j, n in enumerate([65, 69, 72, 77]):
        u = (0.121 + j * np.pi / 12) / 0.99
        tm = 9.55 + (13.926 - 9.55) * (0.5 - np.sin(np.arcsin(1 - 2 * u) / 3))
        band.bell(tm, n, 0.123, 0.663, 0.25 - j * 0.13, "wood")
        band.hit(tm, 273, 0.062, 0.0, 0.172, 0.232, 0.416)
    for j, n in enumerate([43, 50, 55, 62]):
        band.swell(
            13.822 + 0.103 * j,
            n,
            6.627 - j * 0.071,
            0.045,
            0.216 * (-1) ** j,
            0.92,
            1.185,
            "air",
        )
    for j, tm in enumerate([14.702, 16.139, 17.833]):
        band.harp(
            tm,
            [62, 69, 76][j],
            0.154 + j * 0.01,
            -0.273 + j * 0.291,
            3.116,
            0.25 + 0.157 * j,
        )
        band.bell(tm + 0.019, [74, 81, 88][j], 0.041, 2.79, -0.23 + 0.34 * j)
    for j, n in enumerate([38, 45, 50, 57, 62]):
        band.swell(
            19.126 + 0.074 * j,
            n,
            4.68 - 0.125 * j,
            0.039,
            -0.45 + 0.2 * j,
            0.751,
            2.518,
        )
        band.harp(19.679 + 0.11 * j, n, 0.066, 0.33 - j * 0.16, 3.41, 0.21)
