"""赤沙港 · original artwork and sound cues."""

from numpy import exp as E
from numpy import sin
from score import TAU, edges, seconds


def artwork(atlas):
    params = atlas.params
    mark = atlas.mark
    mark("title", params["title"], "song", 306, 68)
    mark("roman", params["subtitle"], "roman", 86, 6)


def compose(band):
    # Radio call in A, propulsion hum, granular sand gust, a three-note answer in wide stereo.
    for pan in [-0.68, 0.68]:
        band.hiss(-0.6, 21.1, 67, 444, 0.046, pan, 0.07, 0.105, 0.733)
        band.hiss(-0.2, 20.46, 349, 2613, 0.013, pan, 0.02, 0.097, 0.879)
        band.hiss(1.1, 18.95, 4100, 9250, 0.0026, pan, 0.16, 0.19, 0.312)
    for j, sn in enumerate([26, 33, 38, 45]):
        band.swell(
            -0.4 + 0.23 * j,
            sn,
            5.31,
            0.082 - 0.011 * j,
            (-1) ** j * 0.31,
            0.81,
            1.05,
            "reed" if j > 1 else "bass",
        )

    def radio(pos, pitch, pan):
        t = seconds(0.231)
        beep = sin(
            TAU * pitch * (t + 0.22 * (0.014 * (1.0 - E(-t * 81.0))))
            + 0.26 * sin(TAU * pitch * 2 * t)
        )
        band.at("radio", pos, beep * edges(t, 0.014, 0.094), 0.092, pan)
        band.hiss(pos - 0.056, 0.41, 490, 4783, 0.018, pan, 0.11, 0.76)
        band.hit(pos - 0.035, 514, 0.056, pan, 0.142, 0.5, 1.3)

    radio(1.72, 880, 0.42)
    band.hiss(2.38, 1.77, 216, 4306, 0.064, -0.46, 0.72, 0.28)
    band.hit(3.962, 43, 0.41, 0.01, 1.81, 0.02, 2.31)
    for j, base in enumerate([26, 33, 40, 50, 53]):
        band.swell(
            3.58 + 0.11 * j,
            base,
            4.583,
            0.092 - 0.009 * j,
            -0.42 + 0.175 * j,
            0.82,
            0.95,
            "brass",
        )
    for j in range(7):
        n = 4.12 + j * 0.537
        pan = sin(j * 0.84) * 0.58
        band.harp(n, [45, 50, 57, 62, 65, 69, 64][j], 0.077, pan, 1.81, 0.32)
        if j in [0, 1, 3, 6]:
            band.gliss(n, 0.583, 86.0, 237.0, 0.043, pan, 0.24)
            band.hiss(n, 0.316, 793, 3923, 0.039, pan, 0.02, 0.91)
            band.hit(n, 176, 0.12, pan, 0.315, 0.4, 0.77)
    for i in range(55):
        start = 3.9 + band.r.uniform(0.0, 4.0)
        length = band.r.uniform(0.029, 0.089)
        band.hiss(
            start,
            length,
            2128,
            7818,
            band.r.uniform(0.005, 0.023),
            band.r.uniform(-0.85, 0.85),
            0.048,
            0.88,
        )
    band.swell(7.27, 26, 4.689, 0.081, 0.0, 0.45, 0.69, "bass")
    band.hiss(7.64, 3.738, 117, 931, 0.121, -0.13, 0.41, 0.72)
    band.gliss(8.5, 1.861, 121.0, 62.0, 0.051, -0.3)
    for j, pn in enumerate([-0.65, 0.65]):
        band.hiss(9.581 + j * 0.16, 1.977, 232, 2112, 0.052, pn, 0.61, 0.48)
        band.hiss(10.513 + j * 0.063, 1.41, 611, 6152, 0.029, pn, 0.43, 0.5)
    band.hit(11.77, 35.0, 0.34, 0.0, 1.17, 0.021, 1.8)
    for j, base in enumerate([31, 38, 43, 50, 57, 62, 71]):
        band.swell(
            11.507 + 0.118 * j,
            base,
            5.81 - 0.109 * j,
            0.097 / (0.93 + j * 0.268),
            -0.59 + 0.187 * j,
            1.01,
            1.32,
            "brass" if j < 5 else "air",
        )
    for j in range(3):
        radio(13.21 + 0.514 * j, [659.26, 783.99, 880.0][j], [-0.57, 0.58, 0.05][j])
    for i, sn in enumerate([52, 59, 62, 69]):
        band.harp(15.08 + 0.17 * i, sn, 0.095, -0.35 + 0.19 * i, 2.52, 0.36)
    band.hiss(16.91, 2.24, 394, 2384, 0.036, 0.19, 0.52, 0.67)
    for i in range(4):
        band.hit(17.81 + i * 0.237, 90 - i * 10, 0.076, 0.246, 0.26, 0.26, 0.65)
        band.hiss(17.76 + i * 0.249, 0.378, 571, 3333, 0.029, 0.13, 0.162, 0.773)
    band.gliss(17.69, 1.36, 176.0, 72.0, 0.034, 0.25, 0.18)
