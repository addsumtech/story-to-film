"""三圈换一圈 · original artwork and sound cues."""

from numpy import cos, sin


def artwork(atlas):
    mark = atlas.mark
    for j in range(13):
        mark("n" + str(j), str(j), "futura", 92)
    for name, s in [
        ("big", "36 齿"),
        ("small", "12 齿"),
        ("count0", "0 圈"),
        ("count1", "1 圈"),
        ("count2", "2 圈"),
        ("count3", "3 圈"),
    ]:
        mark(name, s, "sans", 108, 4)


def compose(band):
    # 375 ms escapement ticks line up with the teeth in shot three.
    def click(t, i, pan, vol=0.1):
        f = 745 + 133 * (i % 3)
        band.hit(t, f, vol, pan, 0.109, 0.271, 0.31)
        band.hiss(t, 0.071, 1180, 5040, vol * 0.23, pan, 0.02, 0.87)
        band.bell(t + 0.007, 87 + (i % 3) * 5, vol * 0.46, 0.186, pan, "wood")

    for i in range(13):
        click(
            0.052 + 2.17 * (1.0 - (1.0 - i / 13) ** 0.74),
            i,
            -0.22 + 0.18 * cos(i),
            0.114 - 0.003 * i,
        )
    band.gliss(0.01, 1.957, 168, 443, 0.029, -0.14)
    band.hiss(0.034, 2.35, 114, 1108, 0.032, 0, 0.046, 0.79)
    band.hit(2.396, 110, 0.334, 0, 0.388, 0.18, 0.21)
    for j, n in enumerate([57, 62, 69]):
        band.swell(2.43 + j * 0.068, n, 4.24, 0.026, 0.22 * (-1) ** j, 0.724, 1.531)
    band.bell(3.417, 78, 0.151, 1.467, -0.47, "bowl")
    band.bell(4.828, 69, 0.151, 1.612, 0.51, "bowl")
    for i in range(12):
        click(7.0 + (i + 0.5) * 0.375, i, -0.035, 0.133)
        if i % 3 == 0:
            band.harp(
                7.0 + i * 0.375, [45, 50, 53, 57][i // 3], 0.129, -0.246, 1.01, 0.3
            )
    for i in range(36):
        click(12.0 + i / 6.0, i, 0.39 * sin(i * 0.51), 0.068)
    for j in range(3):
        start = 12.0 + 2.0 * j
        for i, n in enumerate([[43, 50, 59], [45, 52, 57], [38, 50, 57]][j]):
            band.swell(start, n, 1.916, 0.029, 0.16 * (i - 1), 0.176, 0.523, "reed")
        band.hit(start + 2.0, 145, 0.2, 0.011, 0.317, 0.172, 0.35)
        band.bell(start + 2.0, [69, 74, 81][j], 0.144, 0.975, 0, "chime")
    for i in range(9):
        click(18.837 + 0.187 * i + 0.012 * i * i, i, 0.14, 0.109 - 0.008 * i)
    for i, n in enumerate([38, 45, 50, 57, 62]):
        band.harp(19.12 + 0.255 * i, n, 0.075, -0.36 + 0.15 * i, 2.68 - i * 0.21, 0.212)
    band.hit(21.317, 114, 0.16, 0.026, 0.478, 0.128, 0.33)
