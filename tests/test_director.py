"""Offline cue timing, sound-off review, and picture QA regressions."""

from fractions import Fraction
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/story-to-film/scripts"
sys.path.insert(0, str(SCRIPTS))
from film import clock
import motion_check
import story


class CueTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.path = self.root / "edit.json"
        self.edit = {
            "size": [640, 360], "fps": 30, "timeline": "voice.json", "voice_offset": .4,
            "shots": [{"frames": 120}], "cues": [{"line": "a", "phrase": "AI", "visible": [2, 12]}],
        }
        self.lines = [
            {"id": "a", "text": "看 AI。", "words": [
                {"w": "看", "t": 0, "end": .18}, {"w": "AI", "t": .4, "end": .53}]},
            {"id": "b", "text": "光，光。", "words": [
                {"w": "光", "t": 1, "end": 1.3}, {"w": "光", "t": 2, "end": 2.5}]},
        ]

    def plan(self):
        self.path.write_text(json.dumps(self.edit))
        (self.root/"voice.json").write_text(json.dumps({"lines": self.lines}))
        return story.plan(self.path, *clock(self.path))

    def test_actual_words_and_retiming(self):
        a, b = self.plan()["cues"]
        self.assertEqual((a["span"], a["timing"]), ([24, 28], "miss"))
        self.assertEqual((b["span"], b["timing"], b["mode"]), ([42, 87], "unknown", "open"))
        # The same phrase moves after editing a pause. A stale visual no longer covers it.
        self.edit["cues"][0]["visible"] = [24, 28]
        self.assertEqual(self.plan()["cues"][0]["timing"], "covered")
        self.lines[0]["words"][1].update(t=.5, end=.63)
        self.assertEqual(self.plan()["cues"][0]["missing_frames"], 3)
        self.edit["fps"] = "30000/1001"
        self.assertEqual(self.plan()["cues"][0]["span"], [26, 31])

    def test_repeated_phrase_and_mismatched_transcript(self):
        entry = {"line": "b", "phrase": "光"}
        self.edit["cues"] = [entry]
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            self.plan()
        entry.update(nth=2)
        self.assertEqual(self.plan()["cues"][1]["span"], [72, 87])
        self.lines[0]["text"] = "过期稿"
        with self.assertRaisesRegex(ValueError, "stale"):
            self.plan()

    def test_silent_intent_and_bounds(self):
        self.edit.pop("timeline")
        self.edit["cues"] = [{"span": [2, 33], "mode": "mood", "show": "留白"}]
        self.assertIsNone(self.plan()["cues"][0]["line"])
        self.edit["shots"][0]["hero"] = 120
        with self.assertRaisesRegex(ValueError, "hero"):
            self.plan()

    def test_overlay_overlap_requires_space_and_time(self):
        bound = dict(role="label", name="title", span=[2, 10], box=[.1, .2, .6, .7])
        others = [dict(bound, name="caption", role="caption", span=[9, 12]),
                  dict(bound, name="later", span=[12, 15]),
                  dict(bound, name="adjacent", box=[.6, .5, .8, .7])]
        self.assertEqual(story.check_overlays([bound, *others], 20),
                         [{"span": [9, 10], "names": ["title", "caption"]}])
        with self.assertRaisesRegex(ValueError, "box"):
            story.check_overlays([dict(bound, box=[.1, .2, 2., .7])], 20)


class ScreeningTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def test_blind_video_and_real_thumbnails(self):
        src = self.root / "answer.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=white:s=160x90:r=24:d=1",
                        "-f", "lavfi", "-i", "sine=d=1", "-metadata", "title=Spoiler",
                        "-metadata:s:v:0", "handler_name=Spoiler",
                        "-c:v", "libx264", "-c:a", "aac", str(src)], check=True)
        edit = self.root / "edit.json"
        edit.write_text(json.dumps({"size": [160, 90], "fps": 24,
            "intent": "Spoiler </script>", "shots": [{"frames": 24, "hero": 8}],
            "cues": [{"name": "echo", "mode": "mood", "span": [2, 8], "visible": [15, 23]}],
            "overlays": [{"name": "line", "role": "caption", "span": [5, 10],
                          "box": [0, .5, 1, 1]}]}))
        folder = self.root / "review"
        cmd = [sys.executable, str(SCRIPTS / "review.py"), str(src), "--edit", str(edit),
               "--director", "--blind", "--out", str(folder)]
        subprocess.run(cmd, capture_output=True, check=True)
        ledger = json.loads((folder/"line_ledger.json").read_text())
        self.assertEqual(ledger["cues"][0]["timing"], "miss")
        self.assertFalse(any("echo" in msg for msg in ledger["warnings"]))
        self.assertTrue((folder/"stills/8.jpg").is_file())
        self.assertNotIn("Spoiler </script>", (folder/"director.html").read_text())
        self.assertNotIn("Spoiler", (folder/"blind/index.html").read_text())
        copy = str(folder / "blind/watch.mp4")
        info = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_format",
                                                   "-show_streams", "-of", "json", copy]))
        self.assertNotIn("Spoiler", str(info))
        self.assertEqual([s["codec_type"] for s in info["streams"]], ["video"])
        raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", copy, "-f", "rawvideo",
                                       "-pix_fmt", "gray", "pipe:1"])
        luma = np.frombuffer(raw, dtype=np.uint8).reshape(24, 90, 160)
        self.assertEqual(np.flatnonzero(luma[:, 70, 80] < 10).tolist(), list(range(5, 10)))
        self.assertTrue(np.all(luma[:, 10, 80] > 230))
        self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)

    def test_cambi_detects_gradient(self):
        clip = self.root / "steps.mkv"
        ramp = np.tile((np.arange(1280)*60//1280 + 12).astype(np.uint8), (720, 1))
        subprocess.run(["ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "gray",
                        "-s", "1280x720", "-framerate", "2", "-i", "-", "-pix_fmt", "yuv420p",
                        "-c:v", "ffv1", str(clip)], input=ramp.tobytes()*2, check=True)
        status, events = motion_check.banding(clip, [0., .5], 1)
        if status["status"] == "unavailable" and "libvmaf" in status["reason"]:
            self.skipTest("FFmpeg needs libvmaf with CAMBI")
        self.assertEqual(status["status"], "sampled", status)
        self.assertEqual(status["samples"], 2)
        self.assertEqual(events[0]["kind"], "banding")
        self.assertEqual(events[0]["span"], [0, 2])

    def test_unavailable_cambi_is_not_a_clean_result(self):
        with patch("motion_check.subprocess.run", return_value=subprocess.CompletedProcess(
                [], 1, stderr="No such filter: libvmaf")):
            status, events = motion_check.banding(self.root/"clip.mp4", [0.], 1)
            self.assertEqual((status["status"], events), ("unavailable", []))

    @unittest.skipUnless(importlib.util.find_spec("cv2"), "motion check needs OpenCV")
    def test_motion_and_quiet_controls(self):
        tile = np.random.default_rng(62).integers(45, 175, (45, 180), np.uint8)
        image = tile.repeat(8, axis=0).repeat(8, axis=1)
        def shot(x):
            return image[:, x:x+640].copy()
        frames = [shot(i*2) for i in range(30)] + [shot(i*23) for i in range(30)]
        frames += [shot(i*4) for i in range(30)]
        frames[72:75] = [frames[71]] * 3
        for i in range(30):
            frame = shot(0)
            frame[75:99, 40:177:2] = 50 if i % 2 == 0 else 155
            frames.append(frame)
        frames += [shot(18)] * 30
        clip = self.root/"motion.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "gray", "-s", "640x360",
                        "-framerate", "30", "-i", "-", "-pix_fmt", "yuv420p", "-c:v", "libx264",
                        "-crf", "9", str(clip)], input=b"".join(f.tobytes() for f in frames), check=True)
        shots = [dict(start=k, end=k+30) for k in range(0, len(frames), 30)]
        data = motion_check.scan(clip, [640, 360], Fraction(30),
                                 [f/30 for f in range(len(frames))], {"shots": shots})
        events = {e["kind"]: e for e in data["events"] if e["kind"] != "banding"}
        self.assertEqual(events["hold"]["span"], [72, 75])
        self.assertTrue(30 < events["pan"]["frame"] < 60)
        self.assertTrue(90 < events["shimmer"]["frame"] < 120)
        for e in data["events"]:
            if e["kind"] != "banding":
                self.assertTrue(30 <= e["frame"] < 120, e)


if __name__ == "__main__":
    unittest.main()
