"""借晚霞三种颜色 · original artwork and sound cues."""

import numpy as np
from PIL import Image, ImageOps


def artwork(atlas):
    params = atlas.params
    tex = atlas.tex
    mark = atlas.mark
    macros = atlas.macros
    # Sample the same 4:5 plate seen under the magnifier, including an optional local image.
    import json

    size = (1122, 1402)
    if params["image"]:
        with Image.open(atlas.project / params["image"]) as src:
            photo = ImageOps.fit(
                ImageOps.exif_transpose(src).convert("RGB"),
                size,
                method=Image.Resampling.LANCZOS,
            )
    else:
        # A self-contained colour study. No image from the original production is needed.
        rng = np.random.default_rng(382)
        y, x = np.mgrid[0 : size[1], 0 : size[0]].astype(np.float32)
        y /= size[1]
        x /= size[0]
        stops = [0, 0.136, 0.3, 0.4, 0.53, 0.542, 0.57, 0.72, 1]
        tones = [
            [62, 66, 117],
            [255, 222, 185],
            [231, 123, 97],
            [255, 143, 66],
            [255, 194, 102],
            [151, 94, 96],
            [75, 65, 89],
            [30, 55, 76],
            [5, 18, 36],
        ]
        sea = np.maximum(y - 0.54, 0)
        foam = np.sin(
            sea * 1431 / (1 + sea * 6)
            + np.cos(x * 73 + 4 * y)
            + 2 * np.sin(127 * x - 61 * y)
            + np.sin(y * 128 + x * 11)
        )
        y0 = (
            y + 0.009 * foam * (y > 0.561) + 0.017 * np.sin(x * 5 + y * 22) * (y < 0.53)
        )
        plate = np.stack(
            [np.interp(y0, stops, channel) for channel in zip(*tones)], axis=-1
        )
        clouds = np.sin(y * 104 + x * 33 + 3 * np.sin(x * 4 + 27 * y)) * 0.5 + 0.5
        plate += (clouds**6 * np.clip(1 - y * 2.7, 0, 1))[..., None] * [24, 17, 18]
        r = np.hypot((x - 0.64) * 0.8, y - 0.491)
        glow = np.exp(-11 * r) + np.clip((0.033 - r) * 800, 0, 1) * 2
        plate += glow[..., None] * [36, 53, 110]
        shore = 0.532 - 0.068 * np.exp(-x * 6) * (
            1 + 0.123 * np.sin(55 * x) + 0.034 * np.sin(240 * x)
        )
        plate[(y > shore) & (y < 0.547) & (x < 0.427)] = [51, 41, 64]
        glint = np.exp(-np.square((x - 0.64) / (0.037 + 0.29 * sea)))
        plate += (
            (sea > 0) * glint * (0.28 + np.maximum(foam, 0) ** 3) * np.exp(-sea * 5.8)
        )[..., None] * [221, 132, 48]
        plate += ((sea > 0) * foam * 8 + rng.normal(0, 1.3, y.shape))[..., None]
        photo = Image.fromarray(np.uint8(np.clip(plate, 0, 255)))
    tex.paste(photo, (1120, 16))
    samples = []
    for j, (u, v) in enumerate(params["picks"]):
        x, y = round(u * (size[0] - 1)), round(v * (size[1] - 1))
        code = "#" + bytes(photo.getpixel((x, y))).hex().upper()
        mark("rgb" + str(j), code, "mono", 85, 2)
        macros.append(f"#define pick{j} float2({x}.5,{y}.5)")
        samples.append({"x": x, "y": y, "hex": code})
    (atlas.out / "samples.json").write_text(
        json.dumps(samples, indent=2) + "\n", encoding="utf-8"
    )
    mark("poster", params["poster"], "black", 309, 39)
    mark("mode", "概念演示", "reg", 77, 4)
    mark("copy", "取色", "reg", 73, 2)
    mark("paint", "应用颜色", "reg", 73, 2)
    mark("source", "原图", "sans", 88, 2)
    mark("result", "海报", "sans", 88, 2)


def compose(band):
    # Foamy surf and three paired sounds. The note returns only when the colour is dropped.
    for pan in [-0.64, 0.62]:
        for i in range(2):
            when = [-0.37, 16.63][i]
            band.hiss(when, 3.941, 97, 639, 0.041, pan, 0.347, 0.603, 0.495)
            band.hiss(when + 0.28, 3.181, 611, 2287, 0.0138, pan, 0.243, 0.702, 0.617)
            band.hiss(when + 0.496, 2.712, 2479, 8053, 0.0067, pan, 0.164, 0.669, 0.387)
    for j, n in enumerate([45, 52, 59]):
        band.swell(
            1.06 + 0.211 * j, n, 4.045, 0.027, 0.137 * j - 0.12, 0.77, 1.184, "air"
        )
    for j, pos in enumerate([3.005, 7.224, 9.907]):
        band.hiss(pos - 0.11, 0.516, 355, 2188, 0.019, -0.378, 0.538, 0.45)
        band.gliss(pos, 0.227, 188, 257, 0.022, -0.32, 0.1)
    for j, k in enumerate([72, 64, 79]):
        pos = [5.366, 8.259, 10.892][j]
        band.bell(pos, k, 0.116, 1.28, -0.212, "wood")
        band.hit(pos, 516, 0.132, -0.26, 0.139, 0.221, 0.18)
        band.harp(pos + 0.036, k + 12, 0.049, 0.047, 1.04, 0.22)
        band.hit(pos + 0.768, 249, 0.077, 0, 0.196, 0.047, 0.23)
        pos2 = [14.831, 13.196, 16.641][j]
        band.bell(pos2, k, 0.093, 1.76, 0.328, "ice")
        band.hit(pos2, 128, 0.152, 0.28, 0.312, 0.129, 0.31)
        band.harp(pos2 + 0.011, k - 12, 0.138, 0.213, 2.16, 0.324)
    for i, n in enumerate([48, 55, 64, 67]):
        band.swell(
            16.656 + 0.053 * i,
            n,
            3.29 - 0.062 * i,
            0.031,
            -0.37 + 0.274 * i,
            0.311,
            1.76,
        )
    for i, n in enumerate([52, 57, 64]):
        band.swell(5.397 + 0.022 * i, n, 6.472, 0.0187, 0.21 * (i - 1), 1.15, 2.346)
