"""晚安，收到 · original artwork and sound cues."""


def compose(band):
    params = band.params

    # Two neighbours, their different switches, and a whole night of rain.
    def rain_hiss(at, length, lo, hi, g, *args):
        band.hiss(at, length, lo, hi, g * params["rain"], *args)

    def rain_drop(at, size, g, pan):
        band.fxdrop(at, size, g * params["rain"], pan)

    for p in [-0.73, 0.68]:
        rain_hiss(-0.378, 22.676, 289, 1946, 0.0089, p, 0.018, 0.061, 0.412)
        rain_hiss(-0.43, 22.672, 1266, 9933, 0.0067, p, 0.026, 0.046, 0.251)
        rain_hiss(-0.22, 22.524, 51, 271, 0.0139, p, 0.018, 0.05, 0.605)
        rain_hiss(8.897, 4.239, 2100, 6983, 0.009, p, 0.056, 0.143)
        rain_hiss(8.967, 4.237, 227, 1589, 0.012, p, 0.036, 0.175)
    for i in range(210):
        pos = band.r.uniform(0.01, 21.69)
        pan = band.r.uniform(-1.0, 1.0)
        length = band.r.uniform(0.049, 0.172)
        rain_hiss(
            pos, length, 656, 7462, band.r.uniform(0.004, 0.016), pan, 0.047, 0.79
        )
        if i % 7 == 0:
            rain_drop(
                pos, band.r.uniform(0.27, 0.66), band.r.uniform(0.009, 0.033), pan
            )

    def switch(atX, side, lit):
        g = 0.161 if side < 0 else 0.116
        freq = 462 if side < 0 else 778
        band.hit(atX, freq, g, side, 0.087, 0.46, 0.162)
        band.hit(atX + 0.033, freq * 0.623, g * 0.61, side, 0.17, 0.214, 0.273)
        band.hiss(atX, 0.12, 1481, 4982, 0.024, side, 0.05, 0.89)
        if lit:
            band.bell(atX + 0.02, 69 if side < 0 else 76, 0.045, 1.054, side, "wood")

    for tm in (1.154, 5.316):
        switch(tm, -0.68, False)
        switch(tm + 0.409, -0.68, True)
    for tm in (2.808, 19.405 + params["reply_delay"]):
        switch(tm, 0.58, False)
        switch(tm + 0.381, 0.58, True)
    switch(18.481, 0.464, True)
    switch(21.31, -0.68, False)
    for j, tm in enumerate([0.15, 4.16, 9.524, 13.428, 18.177]):
        notes = [
            [45, 52, 60, 64],
            [41, 48, 55, 64],
            [38, 45, 53, 60],
            [40, 47, 55, 62],
            [45, 52, 60, 64],
        ][j]
        for n, pitch in enumerate(notes):
            if n < 3:
                band.swell(
                    tm + 0.043 * n,
                    pitch,
                    4.52 if j < 4 else 3.76,
                    0.024,
                    -0.32 + 0.231 * n,
                    1.06,
                    1.97,
                )
            if j != 2:
                band.harp(
                    tm + 0.119 * n, pitch, 0.068, -0.362 + 0.242 * n, 2.676, 0.212
                )
    for tm, pit, pn in [
        (1.553, 72, -0.51),
        (3.185, 76, 0.492),
        (5.751, 72, -0.493),
        (17.896, 71, 0.4),
        (19.83 + params["reply_delay"], 76, 0.492),
    ]:
        band.harp(tm, pit, 0.147, pn, 2.134, 0.27)
    for j in range(10):
        tm = 13.285 + 0.436 * j
        pn = 0.476 + 0.104 * (-1) ** j
        g = 0.111 + 0.012 * j
        band.hit(tm, 77.0 + j, g, pn, 0.424, 0.176, 0.5)
        band.hit(tm + 0.096, 136.0, g * 0.442, pn, 0.221, 0.266, 0.75)
        band.hiss(tm + 0.02, 0.232, 517, 1183, 0.029, pn, 0.14, 0.79)
    for j in range(5):
        band.bell(
            17.316 + 0.068 * j, [93, 104, 96, 99, 88][j], 0.058, 0.416, 0.583, "ice"
        )
    band.hit(17.741, 196, 0.192, 0.588, 0.153, 0.52, 0.28)
    band.hit(17.818, 89, 0.23, 0.621, 0.381, 0.19, 0.5)
