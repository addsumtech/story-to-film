"""Shared frame clock and cut list. All frames are zero-based, out points excluded."""

import json
import math
from fractions import Fraction
from pathlib import Path


def clock(path):
    path = Path(path).resolve()
    edit = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(edit, dict):
        raise ValueError("edit must be a JSON object")
    width, height = edit["size"]
    if any(type(x) is not int or x <= 0 or x % 2 for x in (width, height)):
        raise ValueError("size must be two positive even pixel dimensions")
    rate = Fraction(str(edit["fps"]))
    if rate <= 0:
        raise ValueError("fps must be positive")
    shots = edit["shots"]
    if not isinstance(shots, list) or not shots:
        raise ValueError("shots must be a non-empty list")
    pos = 0
    for shot in shots:
        if not isinstance(shot, dict) or type(shot.get("frames")) is not int or shot["frames"] <= 0:
            raise ValueError("each shot needs an integer frame count > 0")
        shot["start"] = pos
        pos += shot["frames"]
        shot["end"] = pos
        for v in shot.get("focus", [0.5, 0.5]):
            if not 0 <= v <= 1:
                raise ValueError("focus coordinates must be in [0,1]")
        if len(shot.get("focus", [0.5, 0.5])) != 2:
            raise ValueError("focus needs two coordinates")
        seek = float(shot.get("in", 0))
        if not math.isfinite(seek) or seek < 0:
            raise ValueError("in must be a non-negative time in seconds")
    return edit, rate, pos


def read_time(value, rate):
    if value.endswith("f"):
        return int(value[:-1])
    return round(Fraction(value) * rate)
