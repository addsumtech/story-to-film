"""把雪寄给你 · original artwork and sound cues."""

from numpy import cos


def artwork(atlas):
    params = atlas.params
    mark = atlas.mark
    mark("card", params["title"], "thin", 171, 25)
    mark("window", params["subtitle"], "song", 168, 16)


def compose(band):
    # Chimes in six-eight, felt keys and the little knock of walnut on a wooden table.
    for pan in [-0.6, 0.55]:
        band.hiss(-0.25, 14.2, 285, 2952, 0.0067, pan, 0.14, 0.54, 0.67)
        band.hiss(-0.11, 11.96, 1660, 5970, 0.0021, pan, 0.09, 0.44, 0.76)
    band.bell(1.902, 76, 0.113, 4.01, -0.04, "chime")
    for n in [52, 59, 66]:
        band.swell(0.018, n, 5.047, 0.026, (-1) ** n * 0.33, 1.32, 1.4)
    for j, n in enumerate([83, 88, 90]):
        band.bell(
            [3.48, 4.72, 6.19][j], n, 0.076 - j * 0.004, 2.78, [-0.44, 0.04, 0.49][j]
        )
    for j, notes in enumerate(
        [
            [52, 59, 67],
            [48, 55, 64],
            [50, 57, 66],
            [47, 54, 62],
            [48, 55, 64],
            [45, 52, 60],
            [50, 57, 66],
        ]
    ):
        pos = 3.15 + j * 1.584
        for i, n in enumerate(notes):
            band.harp(
                pos + 0.251 * i, n, 0.064 - (i * 0.009), -0.31 + i * 0.18, 2.57, 0.224
            )
            if i != 1:
                band.swell(
                    pos - 0.21, n, 2.41, 0.024, 0.33 - i * 0.38, 0.62, 0.75, "air"
                )
    for i, n in enumerate([79, 76, 74, 71, 69, 74]):
        band.harp(7.36 + i * 0.789, n, 0.069, 0.26 * cos(i * 1.73), 2.65, 0.28)
    for j, n in enumerate([71, 74, 78, 81, 86]):
        band.bell(11.23 + j * 0.249, n, 0.037, 2.12, 0.32 - j * 0.16)
    band.hit(13.504, 103, 0.123, -0.04, 0.33, 0.19, 0.84)
    band.hit(13.582, 168, 0.053, -0.07, 0.188, 0.27, 0.4)
    band.hiss(13.258, 0.517, 211, 2190, 0.013, -0.04, 0.48, 0.52)
    for j, n in enumerate([43, 50, 59, 62, 69, 74]):
        band.harp(
            14.007 + j * 0.101,
            n,
            0.082 if j < 3 else 0.043,
            -0.43 + 0.155 * j,
            3.16,
            0.34,
        )
        band.swell(13.92 + j * 0.086, n, 3.476, 0.0144, (-1) ** j * 0.37, 0.53, 2.22)
    band.bell(15.03, 79, 0.092, 3.14, 0.03, "chime")
