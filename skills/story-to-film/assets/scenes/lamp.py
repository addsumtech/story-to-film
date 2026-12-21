"""把日落留在桌上 · original artwork and sound cues."""


def artwork(atlas):
    params = atlas.params
    mark = atlas.mark
    mark("title", params["title"], "thin", 199, 27)
    mark("title2", params["subtitle"], "song", 192, 17)
    mark("tag", "虚构产品 · 概念广告", "reg", 84, 4)


def compose(band):
    # Match cut. Switch to room tone at frame 72. The first felt note lands just after the second detent.
    for p in [-0.76, 0.69]:
        band.hiss(-0.34, 3.472, 75, 644, 0.0081, p, 0.134, 0.38, 0.375)
        band.hiss(0.042, 3.012, 586, 3327, 0.0021, p, 0.32, 0.428, 0.346)
        band.hiss(2.949, 14.98, 69, 536, 0.0024, p, 0.038, 0.109, 0.534)
        for tm in [1.422, 1.731, 2.036]:
            band.hiss(tm, 0.245, 429, 1801, 0.0022, p, 0.54, 0.37)
    band.swell(0.08, 38, 3.258, 0.006, 0.0, 0.732, 0.794, "bass")
    band.swell(3.09, 45, 4.588, 0.0036, 0.0, 0.713, 1.063)
    band.swell(3.18, 52, 4.57, 0.0029, -0.25, 0.847, 0.995)
    band.hiss(4.54, 2.456, 287, 1318, 0.0016, 0.275, 0.43, 0.61)
    for j, pos in enumerate([8.826, 9.967]):
        band.hiss(pos - 0.282, 0.331, 343, 2272, 0.0021, 0.37, 0.19, 0.137)
        band.hit(pos, 237, 0.088, 0.14, 0.055, 0.43, 0.223)
        band.hit(pos + 0.021, 462, 0.057, 0.114, 0.063, 0.432, 0.132)
        band.hiss(pos - 0.003, 0.053, 2100, 5004, 0.011, 0.13, 0.051, 0.82)
    for j, ns in enumerate(
        [
            [41, 48, 57, 60, 64],
            [43, 50, 59, 62],
            [45, 52, 60, 64, 67],
            [48, 55, 60, 62, 67],
        ]
    ):
        start = 10.141 + j * 1.82
        for l, n in enumerate(ns):
            band.harp(
                start + 0.126 * l,
                n,
                0.068 - 0.004 * l,
                -0.335 + 0.146 * l,
                2.381,
                0.234,
            )
            if l in (0, 2):
                band.swell(start, n, 2.16, 0.007, -0.48 + 0.32 * l, 0.396, 0.877, "air")
    for tm in [15.363, 15.545, 15.628]:
        band.hiss(tm, 0.351, 546, 2881, 0.0037, -0.46, 0.213, 0.78)
    band.hit(15.918, 118, 0.094, -0.32, 0.281, 0.084, 0.32)
    band.hit(15.993, 168, 0.042, -0.32, 0.173, 0.22, 0.28)
