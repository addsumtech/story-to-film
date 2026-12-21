"""Pack generated textures, type and the Metal shader for one local scene."""

import math
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter


@lru_cache
def font(style, pixels):
    fonts = Path("/System/Library/Fonts")
    extra = fonts / "Supplemental"
    ping = fonts / "PingFang.ttc"
    if not ping.exists():
        ping = next(
            Path("/System/Library/AssetsV2").glob(
                "com_apple_MobileAsset_Font*/**/PingFang*.ttc"
            ),
            ping,
        )
    name, index = {
        "sans": (ping, 7),
        "reg": (ping, 3),
        "light": (ping, 15),
        "song": (extra / "Songti.ttc", 1),
        "thin": (extra / "Songti.ttc", 3),
        "black": (extra / "Songti.ttc", 0),
        "roman": (extra / "Baskerville.ttc", 0),
        "futura": (extra / "Futura.ttc", 1),
        "mono": (fonts / "SFNSMono.ttf", 0),
    }[style]
    try:
        return ImageFont.truetype(str(name), pixels, index=index)
    except OSError:
        return ImageFont.truetype(str(fonts / "STHeiti Medium.ttc"), pixels, index=1)


def noise():
    """Three repeatable periodic fields for material, turbulence and grain."""
    white = np.random.default_rng(272).normal(size=(1024, 1024))

    def octave(s):
        layer = gaussian_filter(white, s, mode="wrap")
        return layer / layer.std()

    octaves = [octave(2**i) for i in reversed(range(8))]
    smooth = sum(x * 0.59**i for i, x in enumerate(octaves))
    ridged = sum(abs(x) * 0.69**i for i, x in enumerate(octaves))

    def pack(x):
        return np.clip(128 + 44 * (x - x.mean()) / x.std(), 0, 255)

    return Image.fromarray(
        np.stack([pack(a) for a in [smooth, ridged, white]], 2).astype("uint8")
    )


class Atlas:
    """Upper half is reserved for textures. Set type below it in named, padded rectangles."""

    def __init__(self, project, out, params):
        self.project, self.out, self.params = project, out, params
        self.tex = Image.new("RGB", (4096, 4096))
        self.tex.paste(noise(), (0, 0))
        self.x, self.y, self.row = 6, 2054, 0
        self.macros = []

    def mark(self, key, text, style="sans", size=106, spacing=0):
        text = str(text)
        if style == "roman" and not text.isascii():
            style = "song"
        face = font(style, size)
        advances = [face.getlength(c) + spacing for c in text]
        im = Image.new("L", (math.ceil(sum(advances) + size * 1.2), size * 2))
        g = ImageDraw.Draw(im)
        x = size * 0.4
        for char, step in zip(text, advances):
            g.text((x, size * 0.3), char, font=face, fill=255)
            x += step
        box = im.getbbox()
        glyph = im.crop(box) if box else Image.new("L", (2, 2))
        glyph.thumbnail((4050, 1600), Image.Resampling.LANCZOS)
        w, h = glyph.size
        if self.x + w + 18 > 4096:
            self.y += self.row + 18
            self.row = 0
            self.x = 6
        if self.y + h + 8 > 4096:
            raise ValueError(
                "The text atlas is full. Shorten the text or reduce the type size"
            )
        self.tex.paste(glyph, (self.x, self.y))
        self.macros.append(f"#define L_{key} float4({self.x}.,{self.y}.,{w}.,{h}.)")
        self.x += w + 18
        self.row = max(self.row, h)


def build(library, project, out, design, params, entry, size, captions, first):
    atlas = Atlas(project, out, params)
    if hasattr(design, "artwork"):
        design.artwork(atlas)
    lines = [f"#define PX (1.f / {min(size)}.f)"]
    for key in entry.get("colors", {}):
        lines.append(f"#define SC_{key} ink(0x{params[key][1:]})")
    for key in entry.get("controls", {}):
        val = str(params[key]) if key == "days" else f"({float(params[key])}f)"
        lines.append(f"#define SC_{key} {val}")
    if params["scene"] == "hours":
        for key in ("day_step", "group_step"):
            lines.append(f"#define SC_{key} {params[key]}f")
    for i, cap in enumerate(captions):
        atlas.mark(f"cap{i}", cap["text"], "sans", 78, 1)
    lines.extend(atlas.macros)
    lines.append((library / "common.metal").read_text(encoding="utf-8"))
    lines.append((project / "scene.metal").read_text(encoding="utf-8"))
    lines.append("""float3 shade(float2 uv, texture2d<float> a, constant Frame& c, device const float4* buf){
    float2 p=(uv-.5f)*float2(c.width,c.height)/float(min(c.width,c.height));
    float3 col=scene(p,a,c,buf);""")
    if captions:
        y, ht = {
            "moon": (0.392, 0.043),
            "gears": (0.408, 0.044),
            "hours": (0.686, 0.052),
            "clay": (0.677, 0.05),
        }[params["scene"]]
        paper = "true" if params["scene"] == "hours" else "false"
        for i, cap in enumerate(captions):
            a, b = first + cap["start"], first + cap["end"]
            lines.append(
                f"    if(c.frame>={a}u && c.frame<{b}u) col=caption(col,p,a,L_cap{i},{y}f,{ht}f,{paper});"
            )
    lines.append("    return display(col,uv,c);\n}")
    atlas.tex.save(out.parent / "atlas.png", compress_level=1)
    (out.parent / "film.metal").write_text("\n".join(lines) + "\n", encoding="utf-8")
