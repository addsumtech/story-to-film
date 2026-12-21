"""Offline Qwen3 forced alignment of edited narration, independent of the TTS provider."""
import json
import math
import os
from pathlib import Path
import platform
import re
import unicodedata

import numpy as np


class AlignmentError(Exception):
    pass


LANGUAGES = dict(zh="Chinese", yue="Cantonese", en="English", de="German", es="Spanish",
                 fr="French", it="Italian", pt="Portuguese", ru="Russian", ko="Korean", ja="Japanese")


def language_name(tag, text):
    key = (tag or "").lower().replace("_", "-")
    if not key:
        if re.search(r"[ぁ-ヿ]", text):
            return "Japanese"
        if re.search(r"[가-힣]", text):
            return "Korean"
        return "Chinese" if re.search(r"[㐀-鿿]", text) else "English"
    if key.startswith("zh-yue"):
        return "Cantonese"
    name = LANGUAGES.get(key.split("-")[0], key.capitalize())
    if name not in LANGUAGES.values():
        raise AlignmentError(f"unsupported alignment language {tag!r}")
    return name


def load_aligner():
    """Only local directories are accepted. Never ask a provider for a reference voice."""
    apple = platform.system() == "Darwin" and platform.machine() == "arm64"
    folder = "Qwen3-ForcedAligner-0.6B" + ("-8bit" if apple else "")
    default = Path.home() / ".local/share/story-to-film/alignment" / folder
    root = Path(os.environ.get("STORY_TO_FILM_ALIGN_MODEL_DIR", default)).expanduser().resolve()
    for name in ("config.json", "model.safetensors", "preprocessor_config.json", "tokenizer_config.json"):
        if not (root / name).is_file():
            raise AlignmentError(f"missing local aligner file {root / name}. See references/workflow.md")
    config = json.loads((root / "config.json").read_text(encoding="utf-8"))
    if config.get("thinker_config", {}).get("model_type") != "qwen3_forced_aligner":
        raise AlignmentError(f"expected Qwen3-ForcedAligner at {root}")
    os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1")
    try:
        import scipy.signal  # Required for 16 kHz resampling, check before synthesis.
        if config.get("quantization"):
            from mlx_audio.stt.utils import load_model
            model = load_model(str(root))
            return lambda x, text, lang: model.generate(audio=x, text=text, language=lang).items
        from qwen_asr import Qwen3ForcedAligner
        model = Qwen3ForcedAligner.from_pretrained(str(root), local_files_only=True)
        return lambda x, text, lang: model.align(audio=(x, 16000), text=text, language=lang)[0].items
    except Exception as exc:
        raise AlignmentError(f"cannot load local aligner at {root}: {exc}. See references/workflow.md") from exc


def norm(text):
    return "".join(c for c in unicodedata.normalize("NFKC", text).casefold() if c.isalnum())


def transcript(line, lex):
    """Map normalized reading positions back to the written form, including expanded numbers."""
    text = line["text"]
    if not isinstance(text, str) or not text.strip():
        raise AlignmentError("missing caption text")
    if not isinstance(lex, dict):
        raise AlignmentError("lexicon.json must map written forms to readings")
    keys = sorted(lex, key=len, reverse=True)
    if any(not k or not isinstance(lex[k], str) or not norm(lex[k]) for k in keys):
        raise AlignmentError("invalid entry in lexicon.json")
    pattern = "|".join((r"(?<![A-Za-z0-9])" if k[0].isascii() and k[0].isalnum() else "")
                       + re.escape(k) +
                       (r"(?![A-Za-z0-9])" if k[-1].isascii() and k[-1].isalnum() else "")
                       for k in keys)
    # Each entry covers a range in the caption. An alias shares one written range.
    spans, parts = [], []
    for m in re.finditer((pattern + "|" if pattern else "") + r".", text, re.S):
        value = lex.get(m[0], m[0])
        parts.append(value)
        spans.extend([m.span()] * len(norm(value)))
    expected = "".join(parts)
    spoken = line.get("spoken", expected)
    if not isinstance(spoken, str) or not norm(spoken) or norm(spoken) != norm(expected):
        raise AlignmentError("spoken differs from the caption. Map changed readings in lexicon.json")
    return spoken, spans


def align_line(aligner, line, audio, rate, start, language, lex):
    """The input is the final edited mono clip. Output times are absolute seconds."""
    from scipy.signal import resample_poly
    duration = len(audio) / rate
    if not 0 < duration <= 30:
        raise AlignmentError("split narration into nonempty clips of at most 30 seconds")
    reading, spans = transcript(line, lex)
    lang = language_name(line.get("language") or language, reading)
    x = resample_poly(audio, 16000, rate).astype("float32")
    # Move the 80 ms prediction grid if a quick syllable collapses to zero.
    # Only the analysis copy changes. Undo both padding and rate in word_times.
    for scale, shift in ((1, 0), (1, .12), (1, .16), (1.2, 0), (1.2, .12), (1.4, 0)):
        retry = bool(shift or scale != 1)
        if retry and duration * scale + shift + .24 > 30:
            continue
        sample = resample_poly(x, round(scale * 10), 10) if scale != 1 else x
        if retry:
            sample = np.pad(sample, (round(shift * 16000), 3840))
        items = aligner(sample, reading.lower() if retry else reading, lang)
        try:
            return word_times(items, line["text"], reading, spans, start, duration, shift, scale)
        except AlignmentError as exc:
            error = exc
    raise error


def word_times(items, text, reading, spans, start, duration, offset, scale):
    if not items or norm("".join(item.text for item in items)) != norm(reading):
        raise AlignmentError("aligner returned missing or mismatched words")
    words, pos, previous_end, right = [], 0, 0., 0
    for item in items:
        size = len(norm(item.text))
        if not size:
            continue
        a = round((float(item.start_time) - offset) / scale, 6)
        b = round((float(item.end_time) - offset) / scale, 6)
        if -.08 <= a < 0:
            a = 0.
        if not (math.isfinite(a) and math.isfinite(b) and previous_end <= a < b <= duration + .10 and a < duration):
            raise AlignmentError(f"invalid local timing for {item.text!r}: {a}..{b} / {duration:.3f}s")
        previous_end = b
        left, end = spans[pos][0], spans[pos + size - 1][1]
        pos += size
        stop = round(start + min(duration, b), 3)
        if left < right:  # More than one spoken unit for a single written alias.
            words[-1]["w"] += text[right:end]
            words[-1]["end"] = stop
        else:
            words.append({"w": text[left:end], "t": round(start + a, 3), "end": stop})
        right = end
    if not words or any(w["end"] <= w["t"] for w in words):
        raise AlignmentError("aligner returned no usable speech interval")
    return words
