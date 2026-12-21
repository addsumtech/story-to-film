"""成器 · original artwork and sound cues."""

import numpy as np
from numpy import cos, sin
from PIL import Image
from score import TAU, edges, seconds


def artwork(atlas):
    params = atlas.params
    tex = atlas.tex
    mark = atlas.mark
    for key, s in [
        ("dry", "阴干"),
        ("bisque", "素烧"),
        ("glaze", "浸釉"),
        ("fire", "再入窑"),
        ("end", "冷却后"),
    ]:
        mark(key, s, "song", 106, 11)
    mark("pot", params["title"], "thin", 219, 37)
    # Sparse lines of crazing below the translucent glaze, periodic in longitude.
    from scipy.spatial import cKDTree

    rng = np.random.default_rng(815)
    dim = 1024
    points = rng.uniform(0, dim, (975, 2))
    yy, xx = np.mgrid[:dim, :dim]
    coords = np.stack((xx.ravel(), yy.ravel()), axis=1)
    dst, idx = cKDTree(points, boxsize=dim).query(coords, k=2)
    cells = np.exp(-(((dst[:, 0] - dst[:, 1]) / 1.05) ** 2))
    col = np.stack(
        [cells, rng.random(len(points))[idx[:, 0]], rng.random(len(cells))], axis=1
    )
    tex.paste(
        Image.fromarray((col.reshape(dim, dim, 3) * 255).astype("uint8")), (1104, 8)
    )


def compose(band):
    # Wood-and-clay room. The wheel, clay slip and trimming rasp have different spectra.
    for pan in [-0.62, 0.53]:
        band.hiss(-0.33, 14.656, 79, 349, 0.029, pan, 0.12, 0.067, 0.398)
        band.hiss(0.23, 10.674, 1547, 6582, 0.008, pan, 0.121, 0.113, 1.381)
    w = seconds(14.6)
    ph = TAU * (53.0 * w + 1.098 * sin(0.32 * w) + 0.137 * sin(4.24 * w))
    band.at(
        "wheel",
        0,
        (sin(ph) * 0.066 + 0.038 * sin(2.0 * ph) + 0.013 * sin(4.1 * ph))
        * edges(w, 0.55, 0.68),
        0.81,
    )
    for i in range(16):
        atx = 0.417 + i * 0.648
        band.hiss(atx, 0.632, 433, 1631, 0.021, -0.38 + 0.128 * cos(i), 0.392, 0.612)
        if i in (0, 4, 6, 10):
            band.fxdrop(atx + 0.194, 1.082, 0.046, 0.27)
    for i, n in enumerate([50, 45, 48, 43]):
        start = 0.006 + 4.653 * i
        band.swell(start, n, 5.62, 0.044, -0.16, 1.22, 1.671, "air")
        band.swell(start + 0.44, n + 7, 5.27, 0.024, 0.316, 0.943, 1.15, "air")
    for i, n in enumerate([62, 69, 72, 69, 65, 62, 60, 57]):
        band.harp(2.415 + i * 1.619, n, 0.134, (-1) ** i * 0.248, 2.876, 0.181)
    band.hiss(9.11, 1.635, 167, 941, 0.035, 0.38, 0.423, 0.463, 1.71)
    band.hiss(11.31, 2.471, 598, 5386, 0.03, 0.438, 0.19, 0.21, 6.493)
    for i in range(36):
        band.hiss(
            11.474 + i * 0.058,
            0.039,
            1453,
            5772,
            0.016 + 0.012 * cos(i / 3.5),
            0.41,
            0.051,
            0.783,
        )
    band.hit(13.725, 278, 0.143, 0.18, 0.321, 0.237, 0.37)
    for i, t in enumerate([14.01, 15.041, 15.957]):
        band.bell(t, [62, 65, 69][i], 0.106, 1.465, 0.32 - 0.37 * i, "bowl")
    band.hiss(16.185, 1.152, 342, 1598, 0.029, 0, 0.151, 0.74)
    band.fxdrop(16.987, 0.828, 0.123, -0.122)
    band.fxdrop(17.228, 0.578, 0.077, 0.219)
    for pn in [-0.626, 0.59]:
        band.hiss(17.323, 1.58, 173, 1725, 0.059, pn, 0.11, 0.33)
        for j in range(18):
            pos = band.r.uniform(17.44, 18.704)
            band.hiss(
                pos, 0.041, 1748, 5893, band.r.uniform(0.013, 0.068), pn, 0.045, 0.854
            )
    band.hit(18.689, 54, 0.513, 0.01, 0.711, 0.235, 1.11)
    band.hit(18.773, 113, 0.24, -0.14, 0.48, 0.184, 0.32)
    for j, n in enumerate([45, 50, 57, 62, 69]):
        band.swell(
            18.795 + j * 0.081,
            n,
            4.079 - 0.079 * j,
            0.037,
            0.169 * j - 0.37,
            0.78,
            1.93,
            "air",
        )
        band.harp(19.048 + j * 0.181, n, 0.081, -0.28 + 0.122 * j, 2.859, 0.227)
    band.bell(21.743, 74, 0.120, 1.64, -0.06, "bowl")
