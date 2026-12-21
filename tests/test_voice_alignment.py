"""Offline regression checks. Run with the alignment environment and local weights."""
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import soundfile as sf

SKILL = Path(__file__).resolve().parents[1] / "skills/story-to-film"
# Two separately recorded lines. Keep audio and the model outside this repository.
TAKES = os.getenv("STORY_TO_FILM_TEST_TAKES")
sys.path.insert(0, str(SKILL / "scripts"))
import voice_assemble as voice
from voice_align import AlignmentError, transcript, word_times


class AlignmentTests(unittest.TestCase):
    @unittest.skipUnless(TAKES, "supply two local recordings via STORY_TO_FILM_TEST_TAKES")
    def test_changed_pause_and_stale_timings(self):
        # Compare the same two real takes with a second of extra silence between them.
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            folder = path / "voice"
            folder.mkdir()
            a, b = (voice.load(Path(TAKES) / f"l0{i}.wav") for i in (1, 2))
            lines = []
            for lid, seconds in (("short", .3), ("long", 1.3)):
                lines.append({"id": lid, "text": "假如，把五千多年的中华文明，放进一天。现在，天还没亮。"})
                x = np.concatenate([a, np.zeros(round(seconds * voice.SR)), b])
                sf.write(folder / f"{lid}.wav", x, voice.SR)
                (folder / f"{lid}.words.json").write_text("stale", encoding="utf-8")
            script = {"language": "zh", "sequences": [{"lines": lines}]}
            (path / "script.json").write_text(json.dumps(script), encoding="utf-8")
            with patch("socket.socket.connect", side_effect=AssertionError("online alignment")):
                clock = voice.assemble(path, cap=2.5, gap=.5)
            first, second = clock["lines"]
            self.assertAlmostEqual(second["start"] - first["end"], .5, delta=.001)
            def onset(line, word):
                return next(w["t"] for w in line["words"] if w["w"] == word) - line["start"]
            self.assertAlmostEqual(onset(second, "现") - onset(first, "现"), 1, delta=.16)
            self.assertAlmostEqual(onset(second, "假"), onset(first, "假"), delta=.16)
            for line in clock["lines"]:
                previous = line["start"]
                for w in line["words"]:
                    self.assertTrue(previous <= w["t"] < w["end"] <= line["end"])
                    previous = w["end"]

    def test_edited_reading_and_invalid_boundary(self):
        from types import SimpleNamespace
        text = "AI 12"
        reading, spans = transcript({"text": text}, {"AI": "A I", "12": "十二"})
        parts = [SimpleNamespace(text=w, start_time=k/5, end_time=(k+1)/5)
                 for k, w in enumerate("AI十二")]
        words = word_times(parts, text, reading, spans, 3, 1, 0, 1)
        self.assertEqual(words, [{"w": "AI", "t": 3, "end": 3.4},
                                 {"w": "12", "t": 3.4, "end": 3.8}])
        parts[-1].end_time = parts[-1].start_time
        with self.assertRaises(AlignmentError):
            word_times(parts, text, reading, spans, 3, 1, 0, 1)


if __name__ == "__main__":
    unittest.main()
