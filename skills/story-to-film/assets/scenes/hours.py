"""十小时藏在哪 · original artwork and sound cues."""


def artwork(atlas):
    params = atlas.params
    mark = atlas.mark
    macros = atlas.macros
    days = params["days"]
    for j in range(1, days + 1):
        mark("date" + str(j), f"{j:02}", "sans", 64, 1)
    for j in range(1, 13):
        mark("hr" + str(j), str(j), "futura", 60, 1)
    mark("twenty", "20", "futura", 219, 0)
    mark("min", "分钟", "sans", 105, 4)
    mark("one", "1 小时", "sans", 136, 2)
    mark("days", f"{days} 天", "sans", 122, 8)
    mark("sum", f"{days} × 20 = {days * 20} 分钟", "sans", 149, 3)
    mark("total", str(days // 3), "futura", 195, 1)
    mark("hour", "小时", "sans", 117, 4)
    for key, n in [("date", days), ("hr", 12)]:
        macros.append(
            "constant float4 "
            + key
            + "Labels["
            + str(n)
            + "] = {"
            + ",".join("L_" + key + str(j + 1) for j in range(n))
            + "};"
        )


def compose(band):
    params = band.params

    # Bright wood, hand percussion and a single repeated three-note cell.
    def tock(pos, side, power=1.0):
        band.hit(pos, 493 if side > 0 else 365, 0.14 * power, side, 0.17, 0.27, 0.34)
        band.hiss(pos, 0.064, 650, 4800, 0.027 * power, side, 0.01, 0.93)
        band.bell(pos, 72 if side > 0 else 71, 0.031 * power, 0.215, side, "wood")

    tock(0.294, -0.31)
    tock(1.296, 0.31)
    for i, n in enumerate([53, 60, 64, 69]):
        band.harp(
            2.81 + i * 0.097, n, 0.134 - i * 0.015, -0.213 + 0.136 * i, 1.57, 0.39
        )
    days = params["days"]
    cols = 5 if days == 30 else (4 if days == 12 else 6)
    for i in range(days // cols):
        end = 4.32 + ((i + 1) * cols - 1) * params["day_step"] + 0.441
        tock(end, 0.39 * (-1) ** i, 0.74)
        band.harp(end, [53, 57, 60, 64, 67, 69][i], 0.127, 0.123, 1.04, 0.31)
        for j in range(cols):
            band.hiss(
                4.351 + (i * cols + j) * params["day_step"],
                0.128,
                711,
                2458,
                0.012,
                -0.6 + 1.2 * j / (cols - 1),
                0.14,
                0.79,
            )
    for i in range(3):
        t = 8.89 + 0.474 * i
        band.bell(t, [67, 71, 74][i], 0.23, 0.52, -0.44 + 0.41 * i, "wood")
        band.hit(t, 139, 0.18, -0.34 + 0.28 * i, 0.188, 0.23, 0.42)
    for i, key in enumerate([48, 55, 64, 67]):
        band.swell(9.84 + i * 0.071, key, 1.96, 0.044, -0.31 + 0.23 * i, 0.12, 0.65)
    for i in range(days // 3 - 1):
        end = 13.116 + i * params["group_step"]
        pn = (-1) ** i * 0.39
        band.bell(end, [67, 69, 72, 71, 69, 67, 64, 62, 60][i], 0.147, 0.49, pn, "wood")
        band.harp(
            end, [55, 53, 52, 48, 45, 50, 55, 51, 48][i], 0.079, pn * 0.57, 0.765, 0.37
        )
        band.hit(end, 142, 0.123, pn, 0.198, 0.095, 0.12)
    for i, key in enumerate([53, 60, 67, 69]):
        band.harp(17.17 + i * 0.109, key, 0.124, 0.434 * (-1) ** i, 1.881, 0.34)
    tock(18.061, -0.28, 0.9)
    band.bell(18.63, 77, 0.143, 1.46, 0, "chime")
    # The first already assembled dial moves back into the hours chart.
    band.hiss(11.97, 0.942, 342, 2057, 0.0085, -0.35, 0.38, 0.53)
    band.harp(12.17, 55, 0.092, -0.3, 1.119, 0.31)
    band.harp(12.512, 60, 0.069, 0.32, 0.92, 0.21)
