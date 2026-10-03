"""Parameter schema for every model.

The UI builds its forms from this, and the server validates requests against it,
so a control and its limits are declared in exactly one place.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
REFS = REPO / "voices"  # shared voice library: <name>.wav (+ .txt transcript, .json defaults)
KOKORO_DIR = REPO / "tools" / "kokoro"

MAX_CHARS = 5000

# --- Kokoro -----------------------------------------------------------------

_KOKORO_LANG_BY_PREFIX = {
    "a": ("en-us", "American English"),
    "b": ("en-gb", "British English"),
    "e": ("es", "Spanish"),
    "f": ("fr-fr", "French"),
    "h": ("hi", "Hindi"),
    "i": ("it", "Italian"),
    "j": ("ja", "Japanese"),
    "p": ("pt-br", "Portuguese (BR)"),
    "z": ("cmn", "Mandarin"),
}
# Overall grades from the Kokoro v1.0 voice card, where one exists
_KOKORO_GRADES = {
    "af_heart": "A", "af_bella": "A-", "af_nicole": "B-", "bf_emma": "B-",
    "af_aoede": "C+", "af_kore": "C+", "af_sarah": "C+", "am_fenrir": "C+",
    "am_michael": "C+", "am_puck": "C+", "af_alloy": "C", "af_nova": "C",
    "bf_isabella": "C", "bm_fable": "C", "bm_george": "C", "af_sky": "C-",
    "bm_lewis": "D+", "af_jessica": "D", "af_river": "D", "am_echo": "D",
    "am_eric": "D", "am_liam": "D", "am_onyx": "D", "bf_alice": "D",
    "bf_lily": "D", "bm_daniel": "D", "am_santa": "D-", "am_adam": "F+",
}


def _kokoro_voice_names() -> list[str]:
    try:
        import numpy as np

        with np.load(KOKORO_DIR / "voices-v1.0.bin") as pack:
            return sorted(pack.files)
    except Exception:
        return sorted(_KOKORO_GRADES)


def _kokoro_voice_options() -> list[dict]:
    out = []
    for name in _kokoro_voice_names():
        prefix, rest = name[0], name.split("_", 1)[-1]
        lang, lang_label = _KOKORO_LANG_BY_PREFIX.get(prefix, ("en-us", "Other"))
        gender = "Female" if name[1:2] == "f" else "Male"
        grade = _KOKORO_GRADES.get(name)
        out.append(
            {
                "value": name,
                "label": rest.replace("_", " ").title(),
                "group": lang_label,
                "meta": " · ".join(x for x in (gender, lang_label, f"grade {grade}" if grade else None) if x),
                "badge": grade or "",
                "lang": lang,
            }
        )
    return out


KOKORO_LANGS = [
    {"value": "en-us", "label": "English (US)"},
    {"value": "en-gb", "label": "English (UK)"},
    {"value": "es", "label": "Spanish"},
    {"value": "fr-fr", "label": "French"},
    {"value": "it", "label": "Italian"},
    {"value": "pt-br", "label": "Portuguese (BR)"},
    {"value": "hi", "label": "Hindi"},
    {"value": "ja", "label": "Japanese", "meta": "experimental with espeak"},
    {"value": "cmn", "label": "Mandarin", "meta": "experimental with espeak"},
]

# --- Qwen ---------------------------------------------------------------------

QWEN_SPEAKERS = [
    {"value": "ryan", "label": "Ryan", "meta": "Dynamic male, rhythmic drive", "group": "English", "badge": "EN"},
    {"value": "aiden", "label": "Aiden", "meta": "Sunny American male, clear midrange", "group": "English", "badge": "EN"},
    {"value": "vivian", "label": "Vivian", "meta": "Bright, slightly edgy young female", "group": "Chinese", "badge": "ZH"},
    {"value": "serena", "label": "Serena", "meta": "Warm, gentle young female", "group": "Chinese", "badge": "ZH"},
    {"value": "uncle_fu", "label": "Uncle Fu", "meta": "Seasoned male, low mellow timbre", "group": "Chinese", "badge": "ZH"},
    {"value": "dylan", "label": "Dylan", "meta": "Youthful Beijing male", "group": "Chinese", "badge": "ZH"},
    {"value": "eric", "label": "Eric", "meta": "Lively Chengdu male", "group": "Chinese", "badge": "ZH"},
    {"value": "ono_anna", "label": "Ono Anna", "meta": "Playful Japanese female", "group": "Japanese", "badge": "JA"},
    {"value": "sohee", "label": "Sohee", "meta": "Warm Korean female", "group": "Korean", "badge": "KO"},
]
QWEN_LANGS = [
    {"value": "auto", "label": "Auto detect"},
    {"value": "english", "label": "English"},
    {"value": "chinese", "label": "Chinese"},
    {"value": "japanese", "label": "Japanese"},
    {"value": "korean", "label": "Korean"},
    {"value": "german", "label": "German"},
    {"value": "french", "label": "French"},
    {"value": "spanish", "label": "Spanish"},
    {"value": "italian", "label": "Italian"},
    {"value": "portuguese", "label": "Portuguese"},
    {"value": "russian", "label": "Russian"},
    {"value": "beijing_dialect", "label": "Beijing dialect"},
    {"value": "sichuan_dialect", "label": "Sichuan dialect"},
]
QWEN_INSTRUCT_PRESETS = [
    "Calm documentary narrator, measured pace",
    "Excited and fast, high energy hype",
    "Warm, friendly teacher explaining slowly",
    "Whispering, close and intimate",
    "Serious news anchor, crisp and neutral",
    "Sad and quiet, slow delivery",
    "Angry, tense and clipped",
]

# --- Chatterbox -----------------------------------------------------------------

CHATTERBOX_TAGS = [
    "[laugh]", "[chuckle]", "[sigh]", "[gasp]", "[cough]", "[clear throat]", "[sniff]",
    "[groan]", "[shush]", "[whispering]", "[happy]", "[sarcastic]", "[surprised]",
    "[angry]", "[fear]", "[crying]", "[dramatic]", "[narration]", "[advertisement]",
]

SPLIT_OPTIONS = [
    {"value": "none", "label": "Whole text"},
    {"value": "paragraph", "label": "Paragraphs"},
    {"value": "sentence", "label": "Sentences"},
]


def _seed() -> dict:
    return {
        "key": "seed", "type": "seed", "label": "Seed", "default": None,
        "help": "Same seed + same settings = same take. Leave empty for a random seed; the one used is saved in history.",
    }


def _stream_interval(default: float) -> dict:
    return {
        "key": "stream_interval", "type": "slider", "label": "Stream chunk", "min": 0.4, "max": 3.0,
        "step": 0.1, "default": default, "unit": "s",
        "help": "How much audio the model decodes before sending a chunk. Smaller starts playback sooner but costs some speed.",
    }


def _sampling(temp: float, top_k: int, top_k_max: int, top_p: float, rep: float, max_tok: int, max_tok_max: int) -> list[dict]:
    return [
        {"key": "temperature", "type": "slider", "label": "Temperature", "min": 0.05, "max": 1.5, "step": 0.05, "default": temp,
         "help": "Randomness of each sampled token. Lower is steadier and flatter; higher is more expressive and less stable."},
        {"key": "top_p", "type": "slider", "label": "Top-p", "min": 0.1, "max": 1.0, "step": 0.01, "default": top_p,
         "help": "Nucleus sampling: only tokens inside this cumulative probability are considered."},
        {"key": "top_k", "type": "slider", "label": "Top-k", "min": 1, "max": top_k_max, "step": 1, "default": top_k,
         "help": "Only the k most likely tokens are considered at each step."},
        {"key": "repetition_penalty", "type": "slider", "label": "Repetition penalty", "min": 1.0, "max": 2.0, "step": 0.01,
         "default": rep, "help": "Discourages repeating the same audio tokens. Raise it if a take loops or stutters."},
        {"key": "max_tokens", "type": "slider", "label": "Max tokens / segment", "min": 50, "max": max_tok_max, "step": 10,
         "default": max_tok, "help": "Hard cap on audio tokens per text segment. Stops runaway takes."},
    ]


# The few controls each model shows up front; everything else sits under Advanced
BASIC_FIELDS = {
    "kokoro": ["speed"],
    "qwen": ["instruct", "lang", "temperature"],
    "qwen-clone": ["lang", "temperature"],
    "chatterbox": ["tags", "temperature"],
}
# The field the voice picker drives (it is not shown as a form control)
VOICE_FIELD = {"kokoro": "voice", "qwen": "voice", "qwen-clone": "ref", "chatterbox": "ref"}
TAGLINES = {
    "kokoro": "Fast and light. 54 voices in 9 languages.",
    "qwen": "Expressive speakers you can direct with a style prompt.",
    "qwen-clone": "Clones a voice from a short clip and its transcript.",
    "chatterbox": "Natural English, voice cloning and emotion tags.",
}
BADGES = {
    "kokoro": ["Fastest", "54 voices", "Multilingual", "Word timings"],
    "qwen": ["Style prompts", "9 speakers", "10 languages"],
    "qwen-clone": ["Voice cloning", "10 languages"],
    "chatterbox": ["Voice cloning", "Emotion tags", "English"],
}


def build_models() -> dict:
    models = _build_models()
    for mid, spec in models.items():
        spec["tagline"] = TAGLINES.get(mid, "")
        spec["badges"] = BADGES.get(mid, [])
        spec["voice_field"] = VOICE_FIELD.get(mid)
        for g in spec["groups"]:
            for f in g["fields"]:
                if f["key"] in BASIC_FIELDS.get(mid, []):
                    f["basic"] = True
                if f["key"] == VOICE_FIELD.get(mid):
                    f["picker"] = True
    return models


def _build_models() -> dict:
    kokoro_voices = _kokoro_voice_options()
    return {
        "kokoro": {
            "id": "kokoro",
            "name": "Kokoro",
            "full_name": "Kokoro 82M (ONNX)",
            "engine": "onnx",
            "blurb": "Small and fast on CPU. 54 voices across 9 languages, voice blending and word timings.",
            "sample_rate": 24000,
            "progress_exact": True,
            "groups": [
                {"id": "voice", "label": "Voice", "fields": [
                    {"key": "voice", "type": "voice", "label": "Voice", "default": "am_michael", "options": kokoro_voices,
                     "preview": True, "help": "Grades come from the Kokoro voice card; A is the most natural."},
                    {"key": "voice_b", "type": "voice", "label": "Blend with", "default": "", "options": kokoro_voices,
                     "allowEmpty": "No blend", "help": "Mixes the style vectors of two voices."},
                    {"key": "blend", "type": "slider", "label": "Blend amount", "min": 0.0, "max": 1.0, "step": 0.05,
                     "default": 0.3, "showIf": {"voice_b": "!empty"}, "format": "percent",
                     "help": "0 is all the first voice, 1 is all the second."},
                    {"key": "lang", "type": "select", "label": "Language", "default": "en-us", "options": KOKORO_LANGS,
                     "help": "Picks the espeak phonemizer. Match it to the voice's accent."},
                ]},
                {"id": "delivery", "label": "Delivery", "fields": [
                    {"key": "speed", "type": "slider", "label": "Speed", "min": 0.5, "max": 2.0, "step": 0.05,
                     "default": 1.0, "unit": "×", "help": "Speaking rate."},
                    {"key": "sentence_pause", "type": "slider", "label": "Sentence pause", "min": 0.0, "max": 1.5,
                     "step": 0.05, "default": 0.25, "unit": "s", "help": "Silence added after . ! ?"},
                    {"key": "clause_pause", "type": "slider", "label": "Clause pause", "min": 0.0, "max": 1.0,
                     "step": 0.05, "default": 0.1, "unit": "s", "help": "Silence added after , ; :"},
                ]},
                {"id": "advanced", "label": "Advanced", "collapsed": True, "fields": [
                    {"key": "stream_by", "type": "segmented", "label": "Synthesize by", "default": "sentence",
                     "options": [{"value": "sentence", "label": "Sentence"}, {"value": "batch", "label": "510-phoneme batch"}],
                     "help": "Sentence streams audio sooner and gives exact progress. Batch keeps more context per pass."},
                    {"key": "trim", "type": "toggle", "label": "Trim batch edges", "default": True,
                     "help": "Removes the silence Kokoro leaves at the end of each batch so the joins sound natural."},
                    {"key": "continuous", "type": "toggle", "label": "Continuous prosody", "default": False,
                     "help": "Synthesizes overlapping windows so intonation flows across joins. About 1.4× the work, and streams as one chunk."},
                    {"key": "is_phonemes", "type": "toggle", "label": "Text is phonemes", "default": False,
                     "help": "Treat the text box as IPA phonemes and skip the phonemizer."},
                    {"key": "provider", "type": "segmented", "label": "Execution provider", "default": "CPUExecutionProvider",
                     "options": [{"value": "CPUExecutionProvider", "label": "CPU"},
                                 {"value": "CoreMLExecutionProvider", "label": "CoreML"}],
                     "reload": True, "help": "Changing this restarts the Kokoro worker."},
                ]},
            ],
        },
        "qwen": {
            "id": "qwen",
            "name": "Qwen3-TTS",
            "full_name": "Qwen3-TTS CustomVoice 1.7B (bf16, MLX)",
            "engine": "mlx",
            "repos": ["mlx-community/Qwen3-TTS-12Hz-1.7B-CustomVoice-bf16"],
            "blurb": "9 preset speakers with free-text style instructions. 4.5 GB, so it nearly fills an 8 GB Mac.",
            "sample_rate": 24000,
            "token_rate": 12.5,
            "progress_exact": False,
            "groups": [
                {"id": "voice", "label": "Voice", "fields": [
                    {"key": "voice", "type": "voice", "label": "Speaker", "default": "ryan", "options": QWEN_SPEAKERS},
                    {"key": "lang", "type": "select", "label": "Language", "default": "english", "options": QWEN_LANGS},
                    {"key": "instruct", "type": "text", "label": "Style instruction", "default": "", "maxLength": 300,
                     "placeholder": "Optional. Example: calm documentary narrator", "presets": QWEN_INSTRUCT_PRESETS,
                     "help": "Free-text direction for emotion, pace and tone."},
                ]},
                {"id": "sampling", "label": "Sampling", "fields": _sampling(0.9, 50, 200, 1.0, 1.05, 2000, 4096) + [_seed()]},
                {"id": "advanced", "label": "Advanced", "collapsed": True, "fields": [
                    {"key": "split", "type": "segmented", "label": "Split text by", "default": "paragraph", "options": SPLIT_OPTIONS,
                     "help": "Each segment is generated separately. More segments give exact progress and steadier long reads."},
                    {"key": "segment_gap", "type": "slider", "label": "Gap between segments", "min": 0, "max": 1000,
                     "step": 10, "default": 200, "unit": "ms"},
                    _stream_interval(1.0),
                ]},
            ],
        },
        "qwen-clone": {
            "id": "qwen-clone",
            "name": "Qwen3 Clone",
            "full_name": "Qwen3-TTS Base 1.7B (bf16, MLX)",
            "engine": "mlx",
            "repos": ["mlx-community/Qwen3-TTS-12Hz-1.7B-Base-bf16"],
            "blurb": "Clones any voice from a 5–15 s clip plus its transcript (in-context). 10 languages. 4.5 GB.",
            "sample_rate": 24000,
            "token_rate": 12.5,
            "progress_exact": False,
            "groups": [
                {"id": "voice", "label": "Voice", "fields": [
                    {"key": "ref", "type": "ref", "label": "Clone voice from", "default": "", "required": True,
                     "help": "A clean 5–15 s clip of one speaker from voices/. Its transcript (<name>.txt) makes the clone much closer."},
                    {"key": "ref_text", "type": "text", "label": "Reference transcript", "default": "", "maxLength": 1500,
                     "placeholder": "Empty = use voices/<name>.txt",
                     "help": "Exactly what is said in the clip. Empty uses the saved transcript; with neither, only the speaker embedding is used (less exact)."},
                    {"key": "lang", "type": "select", "label": "Language", "default": "auto", "options": QWEN_LANGS},
                ]},
                {"id": "sampling", "label": "Sampling", "fields": _sampling(0.9, 50, 200, 1.0, 1.5, 2000, 4096) + [_seed()]},
                {"id": "advanced", "label": "Advanced", "collapsed": True, "fields": [
                    {"key": "split", "type": "segmented", "label": "Split text by", "default": "sentence", "options": SPLIT_OPTIONS,
                     "help": "Each segment is generated separately against the same reference."},
                    {"key": "segment_gap", "type": "slider", "label": "Gap between segments", "min": 0, "max": 1000,
                     "step": 10, "default": 200, "unit": "ms"},
                    _stream_interval(1.0),
                ]},
            ],
        },
        "chatterbox": {
            "id": "chatterbox",
            "name": "Chatterbox Turbo",
            "full_name": "Chatterbox Turbo (fp16, MLX)",
            "engine": "mlx",
            "repos": ["mlx-community/chatterbox-turbo-fp16", "mlx-community/S3TokenizerV2"],
            "blurb": "English with zero-shot voice cloning from a 5–15 s clip and inline emotion tags.",
            "sample_rate": 24000,
            "token_rate": 25.0,
            "progress_exact": True,
            "groups": [
                {"id": "voice", "label": "Voice", "fields": [
                    {"key": "ref", "type": "ref", "label": "Clone voice from", "default": "",
                     "help": "A clean 5–15 s wav of one speaker. Only the first 15 s are used. Empty uses the built-in voice."},
                    {"key": "tags", "type": "tags", "label": "Emotion tags", "options": CHATTERBOX_TAGS,
                     "help": "Click to insert at the cursor in the text box."},
                ]},
                {"id": "sampling", "label": "Sampling", "fields": _sampling(0.8, 1000, 2000, 0.95, 1.2, 800, 1000) + [
                    {"key": "norm_loudness", "type": "toggle", "label": "Normalize loudness", "default": True,
                     "help": "The model's own loudness normalization of each segment."},
                    _seed(),
                ]},
                {"id": "advanced", "label": "Advanced", "collapsed": True, "fields": [
                    {"key": "split", "type": "segmented", "label": "Split text by", "default": "sentence", "options": SPLIT_OPTIONS,
                     "help": "Sentences are grouped up to about 380 characters, the limit the model handles well."},
                    {"key": "segment_gap", "type": "slider", "label": "Gap between segments", "min": 0, "max": 1000,
                     "step": 10, "default": 120, "unit": "ms"},
                    _stream_interval(1.0),
                ]},
            ],
        },
    }


_CLEAN = {"enabled": True}

# Two groups: the sound-changing clean-up (one master switch, off by default, so a
# take is saved exactly as the model made it) and the export, which always applies
POSTFX_SCHEMA = [
    {"id": "clean", "label": "Clean-up & loudness", "fields": [
        {"key": "enabled", "type": "toggle", "label": "Clean up & normalize takes", "default": False,
         "help": "Off: takes are saved exactly as the model produced them. On: the trim, fades, padding and loudness below are applied."},
        {"key": "trim", "type": "toggle", "label": "Trim leading/trailing silence", "default": True, "showIf": _CLEAN},
        {"key": "trim_db", "type": "slider", "label": "Silence threshold", "min": -70, "max": -20, "step": 1, "default": -50,
         "unit": "dB", "showIf": {"enabled": True, "trim": True}},
        {"key": "pad_ms", "type": "slider", "label": "Padding", "min": 0, "max": 1000, "step": 10, "default": 80, "unit": "ms",
         "showIf": _CLEAN},
        {"key": "fade_in_ms", "type": "slider", "label": "Fade in", "min": 0, "max": 500, "step": 5, "default": 5, "unit": "ms",
         "showIf": _CLEAN},
        {"key": "fade_out_ms", "type": "slider", "label": "Fade out", "min": 0, "max": 1000, "step": 5, "default": 30, "unit": "ms",
         "showIf": _CLEAN},
        {"key": "normalize", "type": "segmented", "label": "Normalize", "default": "lufs", "showIf": _CLEAN,
         "options": [{"value": "none", "label": "Off"}, {"value": "peak", "label": "Peak"}, {"value": "lufs", "label": "Loudness"}]},
        {"key": "lufs", "type": "select", "label": "Loudness target", "default": "-16", "showIf": {"enabled": True, "normalize": "lufs"},
         "options": [{"value": "-14", "label": "-14 LUFS", "meta": "YouTube / Spotify"},
                     {"value": "-16", "label": "-16 LUFS", "meta": "Podcasts / Apple"},
                     {"value": "-19", "label": "-19 LUFS", "meta": "Mono speech"},
                     {"value": "-23", "label": "-23 LUFS", "meta": "EBU R128 broadcast"}]},
        {"key": "peak_db", "type": "slider", "label": "Peak ceiling", "min": -6, "max": 0, "step": 0.1, "default": -1, "unit": "dBTP",
         "showIf": _CLEAN},
    ]},
    {"id": "export", "label": "Export", "fields": [
        {"key": "format", "type": "segmented", "label": "Format", "default": "wav",
         "options": [{"value": "wav", "label": "WAV"}, {"value": "flac", "label": "FLAC"}, {"value": "mp3", "label": "MP3"}]},
        {"key": "sample_rate", "type": "select", "label": "Sample rate", "default": "24000",
         "options": [{"value": "24000", "label": "24 kHz", "meta": "model native"}, {"value": "44100", "label": "44.1 kHz"},
                     {"value": "48000", "label": "48 kHz", "meta": "video"}]},
    ]},
]


def _ref_voice(name: str) -> dict:
    stem = Path(name).stem
    meta = {}
    try:
        meta = json.loads((REFS / f"{stem}.json").read_text())
    except Exception:
        pass
    dur = None
    try:
        import soundfile as sf

        dur = round(sf.info(str(REFS / name)).duration, 1)
    except Exception:
        pass
    has_txt = bool(ref_text(name))
    bits = ["Cloned voice"]
    if dur:
        bits.append(f"{dur:g}s clip")
    bits.append("transcript" if has_txt else "no transcript")
    label = meta.get("name") if isinstance(meta.get("name"), str) and meta["name"].strip() else None
    label = label or stem.replace("-", " ").replace("_", " ").title()
    return {"id": name, "name": label, "desc": " · ".join(bits),
            "group": "Your voices", "kind": "clone", "tags": ["Clone"], "original": f"/refs/{name}",
            "duration": dur, "transcript": has_txt, "defaults": {k: v for k, v in meta.items() if isinstance(v, dict)}}


def voice_catalog(models: dict) -> dict:
    """Every model's selectable voices, in one shape the voice library can list."""
    refs = [_ref_voice(n) for n in ref_clips()]
    out: dict = {}
    for mid, spec in models.items():
        field = VOICE_FIELD.get(mid)
        default = next((f.get("default") for g in spec["groups"] for f in g["fields"] if f["key"] == field), "")
        if mid == "kokoro":
            opts = next(f["options"] for g in spec["groups"] for f in g["fields"] if f["key"] == "voice")
            voices = [{"id": o["value"], "name": o["label"], "desc": o["meta"], "group": o["group"], "kind": "preset",
                       "lang": o["lang"], "badge": o.get("badge", ""),
                       "tags": [x for x in (o["meta"].split(" · ")[0], o["group"]) if x]} for o in opts]
        elif mid == "qwen":
            voices = [{"id": o["value"], "name": o["label"], "desc": o["meta"], "group": f"{o['group']} speakers",
                       "kind": "preset", "badge": o.get("badge", ""), "tags": [o["group"]]} for o in QWEN_SPEAKERS]
        elif mid == "chatterbox":
            voices = [{"id": "", "name": "Built-in voice", "desc": "Chatterbox's default English narrator",
                       "group": "Built-in", "kind": "builtin", "tags": ["Default"]}] + refs
        else:
            voices = list(refs)
            default = default or (refs[0]["id"] if refs else "")
        out[mid] = {"field": field, "default": default, "voices": voices}
    return out


def ref_clips() -> list[str]:
    return sorted(p.name for p in REFS.glob("*.wav")) if REFS.is_dir() else []


_SAFE_NAME = re.compile(r"[^A-Za-z0-9._-]+")


def ref_text(name: str) -> str:
    """Saved transcript of a reference clip (voices/<name>.txt), or ''."""
    txt = REFS / f"{Path(name).stem}.txt"
    return txt.read_text().strip() if txt.is_file() else ""


def safe_ref_name(name: str) -> str:
    stem = _SAFE_NAME.sub("-", Path(name).stem).strip("-.")[:60] or "ref"
    return f"{stem}.wav"


def _fields(groups_or_fields) -> list[dict]:
    if groups_or_fields and "fields" in groups_or_fields[0]:
        return [f for g in groups_or_fields for f in g["fields"]]
    return list(groups_or_fields)


def _visible(field: dict, values: dict) -> bool:
    cond = field.get("showIf")
    if not cond:
        return True
    for key, want in cond.items():
        have = values.get(key)
        if want == "!empty":
            if not have:
                return False
        elif have != want:
            return False
    return True


def clean(fields: list[dict], raw: dict) -> tuple[dict, str | None]:
    """Fill defaults and check every value against its field. Returns (values, error)."""
    out: dict = {}
    for f in _fields(fields):
        key, kind = f["key"], f["type"]
        if kind == "tags":
            continue
        val = raw.get(key, f.get("default"))
        label = f["label"]
        if kind in {"voice", "select", "segmented"}:
            allowed = {str(o["value"]) for o in f["options"]}
            val = "" if val is None else str(val)
            if val == "" and (f.get("allowEmpty") or f.get("default") == ""):
                pass
            elif val not in allowed:
                return out, f"{label}: {val!r} is not one of the options."
        elif kind == "slider":
            try:
                val = float(val)
            except (TypeError, ValueError):
                return out, f"{label} must be a number."
            if not f["min"] - 1e-9 <= val <= f["max"] + 1e-9:
                return out, f"{label} must be between {f['min']} and {f['max']}."
            if isinstance(f["step"], int) and float(f["step"]).is_integer() and float(f["min"]).is_integer():
                val = int(round(val))
        elif kind == "toggle":
            val = bool(val)
        elif kind == "text":
            val = str(val or "").strip()
            if len(val) > f.get("maxLength", 500):
                return out, f"{label} is too long."
        elif kind == "seed":
            if val in (None, ""):
                val = None
            else:
                try:
                    val = int(val)
                except (TypeError, ValueError):
                    return out, "Seed must be a whole number."
                if not 0 <= val < 2**31:
                    return out, "Seed must be between 0 and 2147483647."
        elif kind == "ref":
            val = str(val or "")
            if val and val not in ref_clips():
                return out, "That reference clip is not in voices/."
            if not val and f.get("required"):
                return out, f"{label}: pick a reference clip."
        out[key] = val
    for f in _fields(fields):
        if f["key"] in out and not _visible(f, out):
            out[f["key"]] = f.get("default")
    return out, None


def public_schema(models: dict) -> dict:
    return {"models": models, "postfx": POSTFX_SCHEMA, "max_chars": MAX_CHARS}
