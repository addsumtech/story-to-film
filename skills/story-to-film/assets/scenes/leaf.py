"""一片枫叶的信 · original artwork and sound cues."""

import numpy as np
from numpy import cos, sin
from PIL import Image, ImageDraw


def artwork(atlas):
    tex = atlas.tex
    # Die cuts for the red leaf, its paler reverse, and the debossed lines.
    from scipy.ndimage import distance_transform_edt

    dim = 1024
    silhouette = Image.new("L", (dim, dim))
    veins = Image.new("L", (dim, dim))
    red = ImageDraw.Draw(silhouette)
    line = ImageDraw.Draw(veins)

    def coord(seq):
        return [
            (round(dim * 0.5 + x * 438), round(dim * 0.5 + y * 438)) for x, y in seq
        ]

    a = [
        (0, -1.067),
        (0.096, -0.802),
        (0.183, -0.868),
        (0.153, -0.655),
        (0.277, -0.703),
        (0.172, -0.288),
        (0.247, -0.31),
        (0.511, -0.638),
        (0.55, -0.496),
        (0.725, -0.595),
        (0.865, -0.64),
        (0.776, -0.396),
        (0.946, -0.394),
        (0.689, -0.139),
        (0.492, -0.05),
        (0.557, 0.014),
        (0.833, -0.019),
        (0.788, 0.103),
        (0.989, 0.164),
        (0.746, 0.297),
        (0.791, 0.372),
        (0.413, 0.369),
        (0.226, 0.387),
        (0.318, 0.536),
        (0.063, 0.438),
        (0, 0.469),
    ]
    pts = coord(a + [(-x, y) for x, y in a[-2:0:-1]])
    red.polygon(pts, 255)
    # Deliberately cut into the uppermost right lobe, visible when the cover closes.
    red.polygon(
        coord([(0.093, -0.958), (0.135, -0.919), (-0.022, -0.881), (0.122, -0.824)]), 0
    )
    red.line(
        coord(
            [(0, 0.39), (0.021, 0.61), (0.005, 0.803), (-0.038, 0.977), (-0.057, 1.039)]
        ),
        fill=255,
        width=16,
        joint="curve",
    )
    line.line(coord([(0, 0.416), (0, -0.983)]), fill=239, width=7)
    for s in (-1, 1):
        for i in range(7):
            y = 0.204 - 0.138 * i
            line.line(
                coord(
                    [(0, y), (s * (0.132 - 0.003 * i), y - 0.16), (s * 0.23, y - 0.294)]
                ),
                fill=109,
                width=2,
            )
        for end in [(0.789, -0.581), (0.88, 0.171), (0.28, 0.508)]:
            line.line(coord([(0, 0.408), (end[0] * s, end[1])]), fill=192, width=5)
            for i in range(1, 6):
                d = i / 6
                x = end[0] * s * d
                y = 0.408 * (1 - d) + end[1] * d
                line.line(
                    coord([(x, y), (x + s * 0.018, y - 0.139)]), fill=139, width=2
                )
                line.line(
                    coord([(x, y), (x + s * 0.169, y - 0.044)]), fill=117, width=2
                )
    m = np.asarray(silhouette) > 128
    dist = distance_transform_edt(m) - distance_transform_edt(~m)
    field = np.stack(
        (
            np.asarray(silhouette),
            np.asarray(veins),
            np.clip(128.0 + dist * 4.0, 0, 255),
        ),
        axis=2,
    ).astype("uint8")
    tex.paste(Image.fromarray(field), (1104, 8))
    # Loose cellulose fibres at several lengths, on the same stock as the endpaper.
    rng = np.random.default_rng(187)
    stock = Image.new("L", (dim, dim), 128)
    draw = ImageDraw.Draw(stock)
    for i in range(51000):
        x, y = rng.uniform(0, dim, 2)
        a = rng.uniform(-np.pi, np.pi)
        l = rng.uniform(1.0, 7.0) if i > 8100 else rng.uniform(5.0, 21.0)
        draw.line(
            [(x, y), (x + np.cos(a) * l, y + np.sin(a) * l)],
            int(rng.uniform(30, 210)),
            1,
        )
    tex.paste(stock, (2192, 8))


def compose(band):
    # Paper ensemble. Friction, a little resonant air and a plucked theme in 3/4.
    def paper(pos, length, power, pan):
        band.hiss(pos, length, 809, 5415, 0.0096 * power, pan, 0.29, 0.58)
        band.hiss(pos, length * 0.87, 137, 718, 0.0123 * power, pan, 0.388, 0.67)
        for j in range(11):
            dt = band.r.uniform(0.01, length * 0.81)
            band.hiss(
                pos + dt,
                band.r.uniform(0.017, 0.084),
                1487,
                7644,
                band.r.uniform(0.0025, 0.009) * power,
                pan,
                0.018,
                0.93,
            )

    for i, when in enumerate(
        [0.35, 1.05, 1.82, 2.367, 3.158, 4.363, 5.468, 6.431, 7.318]
    ):
        paper(
            when,
            0.431 + 0.161 * cos(i * 3.19),
            0.65 if i != 7 else 1.19,
            0.477 * sin(i * 2.92),
        )
    for j, n in enumerate([60, 67, 72]):
        band.swell(0.0 + j * 0.152, n, 3.954, 0.0141, 0.37 * (-1) ** j, 0.729, 0.895)
    for i, ns in enumerate(
        [
            [48, 55, 64],
            [53, 60, 69],
            [52, 59, 67],
            [50, 57, 65],
            [43, 55, 62],
            [48, 55, 64],
            [45, 52, 60],
            [41, 53, 60],
            [43, 50, 59],
            [48, 55, 64],
        ]
    ):
        tm = 0.168 + 1.776 * i
        for j, n in enumerate(ns):
            band.harp(
                tm + 0.295 * j, n, 0.096 - 0.008 * j, -0.33 + 0.297 * j, 1.906, 0.26
            )
        if i in [3, 4, 6, 8]:
            band.swell(tm, ns[1], 2.34, 0.024, -0.13, 0.284, 0.694, "air")
    for j, n in enumerate([79, 76, 74, 72, 69, 67, 69, 72, 74, 76]):
        when = 0.682 + j * 1.77 - 0.268 * sin(j * 1.73)
        band.bell(when, n, 0.043, 1.143, 0.51 * cos(j * 3.141), "wood")
    paper(8.112, 0.939, 0.67, -0.13)
    paper(9.197, 0.57, 0.78, 0.152)
    band.fxdrop(9.412, 1.139, 0.046, 0.01)
    for i in range(3):
        band.hiss(
            9.41 + 0.804 * i,
            1.162,
            433,
            2046,
            0.0082,
            0.29 * sin(i * 2.54),
            0.36,
            0.41,
            0.74,
        )
    band.hiss(12.068, 2.399, 181, 1648, 0.013, -0.07, 0.41, 0.51)
    band.hit(12.912, 141, 0.116, -0.16, 0.486, 0.24, 0.284)
    for j, n in enumerate([60, 64, 67, 72, 76, 79]):
        when = 12.396 + 0.289 * j
        paper(when, 0.259, 0.4, 0.531 * (-1) ** j)
        band.bell(when, n, 0.044, 1.244, 0.52 * (-1) ** j, "ice")
    paper(16.037, 1.302, 0.87, -0.27)
    paper(17.315, 1.332, 1.15, 0.31)
    band.hiss(17.749, 0.769, 81, 1218, 0.023, 0.26, 0.723, 0.262)
    band.hit(18.563, 88, 0.239, 0.159, 0.421, 0.162, 0.62)
    band.hit(18.641, 152, 0.096, 0.18, 0.274, 0.19, 0.38)
    paper(18.571, 0.248, 0.914, 0.181)
