"""Locate motion and banding candidates in an exported film. No quality grades."""

import json
import math
from pathlib import Path
import subprocess
import tempfile

import numpy as np


def runs(mask):
    edges = np.flatnonzero(np.diff(np.r_[False, mask, False])).tolist()
    return list(zip(edges[::2], edges[1::2]))


def movement(cv, a, b):
    """Median motion of tracked features, in screen widths / heights per frame."""
    points = cv.goodFeaturesToTrack(a, maxCorners=100, qualityLevel=.015, minDistance=9)
    if points is None or len(points) < 8:
        return None
    nxt, valid, error = cv.calcOpticalFlowPyrLK(a, b, points, None, winSize=(19, 19), maxLevel=3)
    keep = ((valid != 0) & (error < 18)).ravel()
    delta = (nxt - points).reshape(-1, 2)[keep]
    if len(delta) < max(8, len(points) * .45):
        return None
    center = np.median(delta, axis=0)
    consistent = np.linalg.norm(delta - center, axis=1) < max(.9, np.linalg.norm(center) * .35)
    if sum(consistent) < len(delta) * .62:
        return None
    return float(np.linalg.norm(center / a.shape[::-1]))


def sample_picture(path, size, count, cuts, boxes):
    try:
        import cv2 as cv
    except ImportError as exc:
        raise ValueError("--motion needs opencv-python-headless and numpy") from exc
    cv.setNumThreads(1)
    scale = min(1, 512 / max(size))
    w, h = [max(16, round(d * scale / 8) * 8) for d in size]
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-threads", "3", "-i", str(path),
           "-map", "0:V:0", "-an", "-filter_threads", "2", "-vf", f"scale={w}:{h}:flags=area",
           "-fps_mode", "passthrough", "-pix_fmt", "gray", "-f", "rawvideo", "pipe:1"]
    change, speed, blink = (np.full(count, np.nan) for _ in range(3))
    prev = older = diff = previous_spikes = None
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as pipe:
        try:
            for i in range(count):
                buf = pipe.stdout.read(w * h)
                if len(buf) != w * h:
                    raise ValueError(f"Missing motion frame {i}")
                frame = np.frombuffer(buf, np.uint8).reshape(h, w).copy()
                for item in boxes:
                    if item["role"] != "subject" and item["span"][0] <= i < item["span"][1]:
                        x, y, r, s = item["box"]
                        frame[int(y*h):math.ceil(s*h), int(x*w):math.ceil(r*w)] = 0
                if i in cuts:
                    prev = older = diff = previous_spikes = None
                if prev is not None:
                    # A local return to the previous luminance after one frame can expose
                    # flickering lines. Avoid calling a lone flash or an edit shimmer.
                    now = cv.absdiff(prev, frame)
                    change[i] = cv.mean(now)[0]
                    if older is not None:
                        back = cv.absdiff(older, frame)
                        spikes = (cv.min(now, diff) > 12) & (back < 6)
                        if previous_spikes is not None:
                            # Require repeated reversal in the same pixels. A bright moving
                            # edge should not trigger merely because it crosses a new tile.
                            repeat = (spikes & previous_spikes).astype(np.float32)
                            blocks = cv.resize(repeat, (w // 32 or 1, h // 32 or 1),
                                               interpolation=cv.INTER_AREA)
                            blink[i-1] = blocks.max()
                        previous_spikes = spikes
                    speed[i] = movement(cv, prev, frame)
                    diff = now
                older, prev = prev, frame
            if pipe.stdout.read(1):
                raise ValueError("Motion scan found extra frames")
        finally:
            pipe.stdout.close()
        if pipe.wait():
            raise ValueError("Motion scan failed")
    return change, speed, blink


def analyze(change, speed, blink, times, shots):
    events = []
    for shot in shots:
        start, end = shot["start"], shot["end"]
        ix = slice(start, end)
        delta = change[ix]
        dt = np.diff(times[ix], prepend=np.nan)
        flow = np.divide(speed[ix], dt, out=np.full_like(dt, np.nan), where=dt > 0)

        def mark(kind, a, b, peak, value):
            events.append(dict(kind=kind, span=[start+a, start+b], frame=start+peak,
                               value=round(float(value), 4)))

        for a, b in runs(flow > .95):
            if b - a >= 2 and times[start+b-1] - times[start+a-1] >= .12:
                peak = a + int(flow[a:b].argmax())
                mark("pan", a, b, peak, flow[peak])
        for a, b in runs(blink[ix] >= .055):
            if b - a >= 3:
                peak = a + int(blink[ix][a:b].argmax())
                mark("shimmer", a, b, peak, blink[start+peak])
        # Near-duplicate frames surrounded by movement. Compare both sides *within*
        # the shot. A held title and an isolated editorial pause are legitimate.
        stops = []
        for a, b in runs(delta < .22):
            if a < 2 or b >= len(delta) or times[start+b] - times[start+a] > .18:
                continue
            before = delta[max(1, a-3):a].max()
            after = delta[b:b+3].max()
            if min(before, after) > max(.75, 6 * delta[a:b].max()):
                if stops and times[start+a] - times[start+stops[-1][1]] < .25:
                    stops[-1][1] = b
                    stops[-1][2] += b-a
                else:
                    stops.append([a, b, b-a])
        for a, b, count in stops:
            mark("hold", a, b, a, count)
    return events


def banding(path, times, stride):
    """Read CAMBI on native-sized frames. The filter takes two inputs in no-reference mode."""
    with tempfile.TemporaryDirectory() as loc:
        graph = (f"[0:V:0]select='not(mod(n,{stride}))',setpts=N/TB,split[v][ref];"
                 "[v][ref]libvmaf=feature=name=cambi:log_fmt=json:log_path=scores.json:n_threads=3")
        cmd = ["ffmpeg", "-nostdin", "-v", "error", "-threads", "3", "-i", str(path.resolve()),
               "-filter_complex", graph, "-an", "-fps_mode", "passthrough", "-f", "null", "-"]
        run = subprocess.run(cmd, cwd=loc, capture_output=True, text=True)
        if run.returncode != 0:
            return {"status": "unavailable", "reason": run.stderr[:240]}, []
        try:
            frames = json.loads((Path(loc) / "scores.json").read_text())["frames"]
            data = np.array([record["metrics"]["cambi"] for record in frames], dtype=float)
            if len(data) != len(range(0, len(times), stride)) or not np.isfinite(data).all():
                raise ValueError("unexpected CAMBI sample count or value")
        except (OSError, ValueError, TypeError, KeyError) as exc:
            return {"status": "unavailable", "reason": str(exc)}, []
    events = []
    for a, b in runs(data >= 5.0):
        peak = a + int(data[a:b].argmax())
        events.append(dict(kind="banding", frame=peak*stride, value=round(float(data[peak]), 3),
                           span=[a*stride, (b-1)*stride+1]))
    return dict(status="sampled", stride=stride, samples=len(data), peak=round(float(data.max()), 3)), events


def scan(path, size, fps, times, edit):
    shots = edit["shots"] if edit else [{"start": 0, "end": len(times)}]
    bounds = edit.get("overlays", []) if edit else []
    cuts = {shot["start"] for shot in shots}
    change, speed, blink = sample_picture(path, size, len(times), cuts, bounds)
    events = analyze(change, speed, blink, times, shots)
    cambi, bands = banding(path, times, max(1, round(float(fps) / 2)))
    events.extend(bands)
    for event in events:
        event["seconds"] = round(times[event["frame"]], 4)
    return dict(frames=len(times), tracked_pairs=int(np.isfinite(speed).sum()), cambi=cambi,
                events=sorted(events, key=lambda e: e["frame"]))
