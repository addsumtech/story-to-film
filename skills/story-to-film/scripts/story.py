#!/usr/bin/env python3
"""Resolve picture cues from the final aligned voice or explicit silent actions."""

import argparse
from fractions import Fraction
import json
import math
from pathlib import Path
import sys

from film import clock


def interval(value, total, name):
    if (not isinstance(value, list) or len(value) != 2 or any(type(x) is not int for x in value)
            or not 0 <= value[0] < value[1] <= total):
        raise ValueError(f"{name}: expected frame interval 0 <= first < stop <= {total}")
    return value


def narration(path, offset, fps, total):
    from voice_align import norm

    data = json.loads(path.read_text(encoding="utf-8"))
    lines = {}
    prev = Fraction(0)
    for line in data["lines"]:
        key = line["id"]
        if not isinstance(key, str) or not key.strip() or key in lines:
            raise ValueError(f"Missing or duplicate line id: {key!r}")
        tokens = []
        for word in line["words"]:
            start, end = (Fraction(str(word[t])) for t in ("t", "end"))
            if not prev <= start < end:
                raise ValueError(f"{key}: unordered or empty word time")
            prev = end
            tokens.append((norm(word["w"]), (start + offset) * fps, (end + offset) * fps))
        if not tokens or "".join(w[0] for w in tokens) != norm(line["text"]):
            raise ValueError(f"{key}: missing or stale words, align the edited voice first")
        if tokens[0][1] < 0 or tokens[-1][2] > total:
            raise ValueError(f"{key}: speech outside film, check voice_offset and cut length")
        lines[key] = line["text"], tokens
    if not lines:
        raise ValueError("Empty voice timeline")
    return lines


def phrase_span(line, cue):
    """Find whole aligned words, preserving expansions such as AI -> A I."""
    from voice_align import norm

    text, tokens = line
    needle = norm(cue.get("phrase", text))
    joined = "".join(w[0] for w in tokens)
    starts, ends, pos = {}, {}, 0
    for word, start, end in tokens:
        if word:
            starts[pos] = start
            pos += len(word)
            ends[pos] = end
    hits = [(start, ends[k + len(needle)]) for k, start in starts.items()
            if k + len(needle) in ends and joined.startswith(needle, k)]
    nth = cue.get("nth", 1)
    if not needle or type(nth) is not int or not 1 <= nth <= len(hits):
        raise ValueError(f"{cue['line']}: no aligned match for {needle!r} occurrence {nth}")
    if len(hits) > 1 and "nth" not in cue:
        raise ValueError(f"{cue['line']}: ambiguous phrase {needle!r}, specify nth starting at 1")
    start, stop = hits[nth - 1]
    return [math.floor(start), math.ceil(stop)]


def cues(edit, root, fps, total):
    lines = {}
    if "timeline" in edit:
        lines = narration(root / edit["timeline"], Fraction(str(edit.get("voice_offset", 0))), fps, total)
    specs = list(edit.get("cues", []))
    covered = {s.get("line") for s in specs}
    # Retain unplanned lines for review. Never silently omit them or infer their meaning.
    specs.extend({"line": key} for key in lines if key not in covered)
    result = {}
    for i, spec in enumerate(specs):
        key = spec.get("line")
        name = spec.get("name", key or f"action-{i + 1}")
        if not isinstance(name, str) or not name.strip() or name in result:
            raise ValueError(f"Give each cue a unique name: {name!r}")
        if key is not None:
            if key not in lines or "span" in spec:
                raise ValueError(f"{name}: reference a timeline line and omit span")
            span = phrase_span(lines[key], spec)
            text = lines[key][0]
        else:
            if "phrase" in spec or "nth" in spec:
                raise ValueError(f"{name}: a phrase requires an aligned line")
            span = interval(spec.get("span"), total, name)
            text = ""
        a, b = span
        mode = spec.get("mode", "action" if spec.get("show") or "visible" in spec else "open")
        if mode not in ("action", "mood", "open"):
            raise ValueError(f"{name}: mode must be action, mood or open")
        cue = dict(name=name, line=key, mode=mode, text=text, phrase=spec.get("phrase", text),
                   span=span, show=spec.get("show", ""), timing="unknown")
        if "visible" in spec:
            x, y = interval(spec["visible"], total, name)
            overlap = max(0, min(b, y) - max(a, x))
            cue.update(visible=[x, y], missing_frames=b - a - overlap,
                       timing="covered" if overlap == b - a else "partial" if overlap else "miss")
        result[name] = cue
    return sorted(result.values(), key=lambda cue: cue["span"][0])


def check_overlays(items, total):
    """Compare authored bounds on the same frame, not words guessed from pixels."""
    conflicts = []
    active = []
    for item in sorted(items, key=lambda o: o["span"][0]):
        a, b = interval(item["span"], total, item["name"])
        x, y, r, s = item["box"]
        if not (0 <= x < r <= 1 and 0 <= y < s <= 1):
            raise ValueError(f"{item['name']}: box must be normalized left, top, right, bottom")
        if item["role"] not in ("caption", "label", "subject"):
            raise ValueError("overlay role must be caption, label or subject")
        active = [o for o in active if o["span"][1] > a]
        for other in active:
            if item["role"] == other["role"] == "subject":
                continue
            u, v, p, q = other["box"]
            if max(x, u) < min(r, p) and max(y, v) < min(s, q):
                conflicts.append(dict(span=[a, min(b, other["span"][1])],
                                      names=[other["name"], item["name"]]))
        active.append(item)
    return conflicts


def plan(path, edit, fps, total):
    looks = edit.get("looks", {})
    shots = []
    for i, shot in enumerate(edit["shots"], 1):
        look = shot.get("look")
        if look is not None and look not in looks:
            raise ValueError(f"Shot {i}: undefined look {look!r}")
        row = {k: shot.get(k, "") for k in
               ("name", "first", "action", "result", "next", "camera", "feeling", "sound")}
        a, b = shot["start"], shot["end"]
        hero = shot.get("hero", (a + b - 1) // 2)
        if type(hero) is not int or not a <= hero < b:
            raise ValueError(f"Shot {i}: hero must be an absolute frame within the shot")
        row.update(number=i, span=[a, b], look=look, hero=hero)
        shots.append(row)
    overlays = edit.get("overlays", [])
    return dict(fps=str(fps), frames=total, intent=edit.get("intent", ""), shots=shots, looks=looks,
                cues=cues(edit, path.resolve().parent, fps, total),
                conflicts=check_overlays(overlays, total), bounds_count=len(overlays))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edit", type=Path)
    parser.add_argument("--out", type=Path, required=True, help="new JSON cue sheet")
    args = parser.parse_args()
    data = plan(args.edit, *clock(args.edit))
    with args.out.open("x", encoding="utf-8") as dst:
        json.dump(data, dst, ensure_ascii=False, indent=2, allow_nan=False)
        dst.write("\n")
    print(f"{len(data['shots'])} shots, {len(data['cues'])} cues, {len(data['conflicts'])} overlaps")
    for cue in data["cues"]:
        if cue["mode"] == "action" and cue["timing"] in ("partial", "miss"):
            print(f"{cue['name']}: need {cue['span']}, visible {cue['visible']}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, TypeError, KeyError, ZeroDivisionError) as exc:
        sys.exit(f"story: {exc}")
