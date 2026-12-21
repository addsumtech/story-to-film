"""潮汐声场 · original artwork and sound cues."""

from numpy import sin


def artwork(atlas):
    params = atlas.params
    mark = atlas.mark
    mark("title", params["title"], "light", 463, 79)
    mark("sub", params["subtitle"], "reg", 108, 21)


def compose(band):
    # 32 beats. Four beats of unaccompanied water, call and response, withdrawal, decay.
    band.fxdrop(0.3125, 0.96, 0.275)
    band.fxdrop(0.439, 0.33, 0.062, -0.21)
    band.fxdrop(0.623, 0.39, 0.048, 0.242)
    for j in range(2, 10):
        band.hit(j, 47.1, 0.42 if j in [2, 4, 6, 8] else 0.29, 0, 1.23, 0.071, 1.44)
    for i, root in enumerate([26, 29, 31, 24]):
        for q, z in enumerate([0, 12, 19, 26]):
            band.swell(
                1.995 + 2 * i + q * 0.013,
                root + z,
                2.187,
                0.061 / (q + 0.7),
                0.21 * q - 0.21,
                0.242,
                0.612,
                "bass" if q < 2 else "air",
            )
    for n in range(7):
        pan = (-1) ** n * 0.63
        start = 2.18 + 0.5 * n
        band.hiss(start, 0.52, 1800, 5300, 0.008, pan, 0.15, 0.82)
        band.harp(
            start + 0.071, [62, 69, 74, 77, 69, 76, 81][n], 0.067, pan, 1.15, 0.52
        )
    for n in range(16):
        beat = 6.0 + n * 0.25
        pan = -0.925 + n * 0.121
        band.bell(
            beat,
            [86, 93, 88, 93, 89, 81, 84, 86][n % 8],
            0.044 if n % 2 else 0.059,
            0.78,
            pan,
        )
        band.gliss(beat, 0.328, 2425 - n * 58, 2762 - n * 52, 0.0074, pan)
        band.hiss(beat, 0.179, 5800, 11900, 0.013, pan, 0.041, 0.88)
    for pan in [-0.89, 0.83]:
        band.hiss(6.02, 2.693, 451, 4269, 0.026, pan, 0.87, 0.19, 0.517)
        band.swell(6.055, 50, 2.53, 0.063, pan, 0.81, 0.18, "reed")
    band.gliss(7.64, 1.03, 81, 429, 0.071)
    band.hit(8.368, 41, 0.39, 0.0, 2.32, 0.076)
    band.hiss(8.362, 1.13, 986, 14220, 0.049, 0.07, 0.01, 0.91)
    for n, root in enumerate([38, 45, 50, 57, 64, 69, 76]):
        band.swell(
            8.38 + 0.09 * n,
            root,
            2.356,
            0.063 - n * 0.006,
            -0.54 + 0.152 * n,
            0.23,
            1.1,
            "reed" if n < 4 else "air",
        )
    for n in range(14):
        beat = 10.0 + n * 0.25
        pitch = [45, 50, 57, 64, 69, 74, 76, 81, 83, 86, 88, 93, 95, 100][n]
        band.bell(beat, pitch, 0.096 - 0.003 * n, 1.91, 0.58 * sin(n * 1.74), "bowl")
        if n % 2 == 0:
            band.hit(beat, 55.0, 0.26 - n * 0.006, 0.0, 0.82, 0.048, 1.0)
    band.swell(10, 38, 3.6, 0.098, 0, 0.432, 0.39, "bass")
    band.hiss(11.98, 1.49, 1774, 9690, 0.034, 0, 0.86, 0.17)
    for n in (50, 57, 64, 81):
        band.bell(13.15, n, 0.082, 2.0, 0.12)
