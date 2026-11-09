"""Parameter schema for every model.

The UI builds its forms from this, and the server validates requests against it,
so a control and its limits are declared in exactly one place.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from engines import kokoro_engine

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[2]
REFS = REPO / "src" / "assets" / "voices"  # shared voice library: <name>.wav (+ .txt transcript, .json defaults)

MAX_CHARS = 5000

# --- Qwen ---------------------------------------------------------------------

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
# Chatterbox Multilingual (v2 checkpoint): mlx_audio chatterbox SUPPORTED_LANGUAGES
CHATTERBOX_ML_LANGS = [{"value": v, "label": l} for v, l in [
    ("hi", "Hindi"), ("en", "English"), ("ar", "Arabic"), ("da", "Danish"), ("de", "German"), ("el", "Greek"),
    ("es", "Spanish"), ("fi", "Finnish"), ("fr", "French"), ("he", "Hebrew"), ("it", "Italian"), ("ja", "Japanese"),
    ("ko", "Korean"), ("ms", "Malay"), ("nl", "Dutch"), ("no", "Norwegian"), ("pl", "Polish"), ("pt", "Portuguese"),
    ("ru", "Russian"), ("sv", "Swedish"), ("sw", "Swahili"), ("tr", "Turkish"), ("zh", "Chinese"),
]]

# Ming-3.0-tts: tts_tasks._TARGET_LANGUAGE_NAMES (no Hindi)
MING_LANGS = [{"value": v, "label": v.title()} for v in
              ["english", "chinese", "japanese", "korean", "german", "french", "spanish"]]
# Its English built-in voices (cookbooks/instruction_en.md); the voice picker sends them as "ip:<name>"
MING_BUILTINS = {"ip:US_Emma": ("US Emma", "Female, American. Assistants, narration, product voice"),
                 "ip:UK_George": ("UK George", "Male, British. Audiobooks, formal announcements"),
                 "ip:UK_Charlotte": ("UK Charlotte", "Female, British. Audiobooks, measured narration")}


QWEN_SIZES = {
    "1.7b-8bit": "mlx-community/Qwen3-TTS-12Hz-1.7B-Base-8bit",
    "0.6b-8bit": "mlx-community/Qwen3-TTS-12Hz-0.6B-Base-8bit",
}


def repos_for(models: dict, mid: str, params: dict | None) -> list[str]:
    if mid == "qwen-clone":
        return [QWEN_SIZES.get((params or {}).get("size"), QWEN_SIZES["1.7b-8bit"])]
    return models[mid]["repos"]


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
         "default": rep, "help": "Discourages repeating the same audio tokens. Raise it if a take loops or stutters. "
                               "Qwen cloning ignores anything under 1.5: mlx-audio floors it at 1.5 for reference "
                               "prefills (max(repetition_penalty, 1.5) in qwen3_tts.py)."},
        {"key": "max_tokens", "type": "slider", "label": "Max tokens / segment", "min": 50, "max": max_tok_max, "step": 10,
         "default": max_tok, "help": "Hard cap on audio tokens per text segment. Stops runaway takes."},
    ]


# The few controls each model shows up front; everything else sits under Advanced
BASIC_FIELDS = {
    "qwen-clone": ["size", "lang", "temperature"],
    "chatterbox-ml": ["lang", "exaggeration", "temperature"],
    "ming": ["lang", "style", "cfg"],
    "kokoro": ["speed"],
}
# The field the voice picker drives (it is not shown as a form control)
VOICE_FIELD = {"qwen-clone": "ref", "chatterbox-ml": "ref", "ming": "ref", "kokoro": "ref"}
TAGLINES = {
    "qwen-clone": "Clones a voice from a short clip and its transcript.",
    "chatterbox-ml": "Voice cloning in 23 languages, including Hindi.",
    "ming": "Clones a voice, or uses a built-in or described one. No Hindi.",
    "kokoro": "54 preset voices in 9 languages. Fast, clean, no cloning.",
}
BADGES = {
    "qwen-clone": ["Voice cloning", "10 languages"],
    "chatterbox-ml": ["Voice cloning", "Hindi", "23 languages"],
    "ming": ["Voice cloning", "Voice design", "7 languages"],
    "kokoro": ["54 preset voices", "Hindi", "Fast"],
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
    return {
        "qwen-clone": {
            "id": "qwen-clone",
            "name": "Qwen3 Clone",
            "full_name": "Qwen3-TTS Base (MLX, 1.7B 8-bit)",
            "engine": "mlx",
            "repos": ["mlx-community/Qwen3-TTS-12Hz-1.7B-Base-8bit"],
            "blurb": "Clones any voice from a 5–15 s clip plus its transcript (in-context). 10 languages.",
            "sample_rate": 24000,
            "token_rate": 12.5,
            "progress_exact": False,
            "groups": [
                {"id": "voice", "label": "Voice", "fields": [
                    {"key": "ref", "type": "ref", "label": "Clone voice from", "default": "", "required": True,
                     "help": "A clean 5–15 s clip of one speaker from src/assets/voices/. Its transcript (<name>.txt) makes the clone much closer."},
                    {"key": "ref_text", "type": "text", "label": "Reference transcript", "default": "", "maxLength": 1500,
                     "placeholder": "Empty = use src/assets/voices/<name>.txt",
                     "help": "Exactly what is said in the clip. Empty uses the saved transcript; with neither, only the speaker embedding is used (less exact)."},
                    {"key": "lang", "type": "select", "label": "Language", "default": "auto", "options": QWEN_LANGS},
                    {"key": "size", "type": "select", "label": "Model size", "default": "1.7b-8bit", "options": [
                        {"value": "1.7b-8bit", "label": "1.7B 8-bit (best)"},
                        {"value": "0.6b-8bit", "label": "0.6B 8-bit (fast)"}],
                     "help": "0.6B loads faster and uses less RAM; 1.7B is closer to the voice. Switching reloads the model."},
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
        "chatterbox-ml": {
            "id": "chatterbox-ml",
            "name": "Chatterbox Multilingual",
            "full_name": "Chatterbox Multilingual (fp16, MLX)",
            "engine": "mlx",
            "repos": ["mlx-community/chatterbox-fp16", "mlx-community/S3TokenizerV2"],
            "blurb": "23 languages including Hindi, with zero-shot voice cloning from a 5–15 s clip. 2.6 GB.",
            "sample_rate": 24000,
            "token_rate": 25.0,
            "progress_exact": False,
            "groups": [
                {"id": "voice", "label": "Voice", "fields": [
                    {"key": "ref", "type": "ref", "label": "Clone voice from", "default": "",
                     "help": "A clean 5–15 s wav of one speaker. It can be in any language. Empty uses the built-in voice."},
                    {"key": "lang", "type": "select", "label": "Language", "default": "hi", "options": CHATTERBOX_ML_LANGS,
                     "help": "The language of the text. Hindi reads Devanagari best."},
                    {"key": "exaggeration", "type": "slider", "label": "Exaggeration", "min": 0.25, "max": 2.0, "step": 0.05,
                     "default": 0.5, "help": "Emotion intensity. 0.5 is neutral; higher is more dramatic and faster."},
                    {"key": "cfg_weight", "type": "slider", "label": "CFG weight", "min": 0.0, "max": 1.0, "step": 0.05,
                     "default": 0.5, "help": "How closely it follows the text and reference. Lower it (about 0.3) for a slower, calmer pace, or 0 to reduce the reference's accent."},
                ]},
                {"id": "sampling", "label": "Sampling", "fields": [
                    {"key": "temperature", "type": "slider", "label": "Temperature", "min": 0.05, "max": 1.5, "step": 0.05,
                     "default": 0.8, "help": "Lower is steadier and flatter; higher is more expressive and less stable."},
                    {"key": "top_p", "type": "slider", "label": "Top-p", "min": 0.1, "max": 1.0, "step": 0.01, "default": 1.0,
                     "help": "Nucleus sampling: only tokens inside this cumulative probability are considered."},
                    {"key": "min_p", "type": "slider", "label": "Min-p", "min": 0.0, "max": 0.5, "step": 0.01, "default": 0.05,
                     "help": "Drops tokens less likely than this fraction of the top token."},
                    {"key": "repetition_penalty", "type": "slider", "label": "Repetition penalty", "min": 1.0, "max": 2.0,
                     "step": 0.01, "default": 1.2, "help": "Raise it if a take loops or stutters."},
                    {"key": "max_tokens", "type": "slider", "label": "Max tokens / segment", "min": 50, "max": 1000,
                     "step": 10, "default": 1000, "help": "Hard cap on audio tokens per text segment. Stops runaway takes."},
                    _seed(),
                ]},
                {"id": "advanced", "label": "Advanced", "collapsed": True, "fields": [
                    {"key": "split", "type": "segmented", "label": "Split text by", "default": "sentence", "options": SPLIT_OPTIONS,
                     "help": "Sentences are grouped up to about 300 characters."},
                    {"key": "segment_gap", "type": "slider", "label": "Gap between segments", "min": 0, "max": 1000,
                     "step": 10, "default": 150, "unit": "ms"},
                    _stream_interval(1.0),
                ]},
            ],
        },
        "kokoro": {
            "id": "kokoro",
            "name": "Kokoro",
            "full_name": "Kokoro v1.0 (ONNX, 82M)",
            "engine": "onnx",
            "repos": ["kokoro-onnx"],
            "blurb": "Small, fast preset-voice model (no cloning). One sentence per call, so word drops are rare. Needs `make models` once.",
            "sample_rate": 24000,
            "token_rate": 25.0,
            "progress_exact": False,
            "groups": [
                {"id": "voice", "label": "Voice", "fields": [
                    {"key": "ref", "type": "ref", "label": "Voice", "default": "am_puck", "builtins": kokoro_engine.voice_ids(),
                     "help": "One of Kokoro's preset voices. The voice's prefix sets the language (a=US, b=UK, h=Hindi...)."},
                    {"key": "speed", "type": "slider", "label": "Speed", "min": 0.5, "max": 1.5, "step": 0.01, "default": 1.0,
                     "help": "1.0 is natural. Use about 0.94 for dense passages, 1.1 for a brisker read."},
                ]},
                {"id": "advanced", "label": "Advanced", "collapsed": True, "fields": [
                    {"key": "split", "type": "segmented", "label": "Split text by", "default": "sentence", "options": SPLIT_OPTIONS,
                     "help": "Sentences are generated one at a time (Kokoro drops words on long inputs)."},
                    {"key": "segment_gap", "type": "slider", "label": "Gap between segments", "min": 0, "max": 1000,
                     "step": 10, "default": 250, "unit": "ms"},
                ]},
            ],
        },
        "ming": {
            "id": "ming",
            "name": "Ming 3.0",
            "full_name": "Ming-3.0-tts 0.5B (PyTorch on MPS)",
            "engine": "torch",
            "repos": ["inclusionAI/Ming-3.0-tts-0.5b"],
            "blurb": "inclusionAI, MIT. Clones from a clip plus its transcript, has 3 English built-in voices, or designs a voice "
                     "from a description. Runs in its own PyTorch worker; slower than the MLX models (about 6 s per second of audio on the M1).",
            "sample_rate": 44100,
            "token_rate": 25.0,
            "progress_exact": False,
            "groups": [
                {"id": "voice", "label": "Voice", "fields": [
                    {"key": "ref", "type": "ref", "label": "Voice", "default": "", "builtins": list(MING_BUILTINS),
                     "help": "A clip from src/assets/voices/ to clone, a built-in voice, or none to design one from the description."},
                    {"key": "ref_text", "type": "text", "label": "Reference transcript", "default": "", "maxLength": 1500,
                     "placeholder": "Empty = use src/assets/voices/<name>.txt",
                     "help": "Exactly what is said in the clip. Empty uses the saved transcript."},
                    {"key": "lang", "type": "select", "label": "Language", "default": "english", "options": MING_LANGS,
                     "help": "Used when cloning. Built-in and designed voices follow the text."},
                    {"key": "style", "type": "text", "label": "Describe the voice", "maxLength": 500, "showIf": {"ref": ""},
                     "default": "A calm, warm male narrator with clear diction and a medium pace.",
                     "help": "Voice design: used when no voice is picked. Say gender, age, tone and pace."},
                ]},
                {"id": "sampling", "label": "Sampling", "fields": [
                    {"key": "cfg", "type": "slider", "label": "Guidance (CFG)", "min": 1.0, "max": 4.0, "step": 0.1, "default": 2.0,
                     "help": "How strongly it follows the text and voice. Higher is clearer and closer; too high sounds forced."},
                    {"key": "sigma", "type": "slider", "label": "Sigma", "min": 0.0, "max": 1.0, "step": 0.05, "default": 0.25,
                     "help": "Noise in the flow-matching head. Higher varies the delivery more."},
                    {"key": "temperature", "type": "slider", "label": "Temperature", "min": 0.0, "max": 1.0, "step": 0.05,
                     "default": 0.0, "help": "0 is Ming's default (steady). Raise it for more variety between takes."},
                    _seed(),
                ]},
                {"id": "advanced", "label": "Advanced", "collapsed": True, "fields": [
                    {"key": "split", "type": "segmented", "label": "Split text by", "default": "sentence", "options": SPLIT_OPTIONS,
                     "help": "Each segment is generated separately. Ming also splits long text on its own."},
                    {"key": "segment_gap", "type": "slider", "label": "Gap between segments", "min": 0, "max": 1000,
                     "step": 10, "default": 200, "unit": "ms"},
                ]},
            ],
        },
    }


_CLEAN = {"enabled": True}
_LEVEL = {"level": True}

# Independent steps, applied in this order to the raw take: voice (denoise, pro voice),
# clean-up (trim, fades, padding) and level (loudness). All are off by
# default, so a take is saved exactly as the model made it. Export always applies.
# Old records and settings without `level` are mapped by postfx.resolve().
POSTFX_SCHEMA = [
    {"id": "repair", "label": "Voice", "fields": [
        {"key": "denoise", "type": "toggle", "label": "Remove background noise", "default": False,
         "help": "Takes out hiss, hum and room sound (DeepFilterNet). A few seconds per take."},
        {"key": "denoise_db", "type": "slider", "label": "Max noise reduction", "min": 10, "max": 100, "step": 1,
         "default": 50, "unit": "dB", "showIf": {"denoise": True},
         "help": "Lower keeps more of the original sound; 100 removes as much noise as it can."},
        {"key": "pro", "type": "toggle", "label": "Pro voice (sounds like a good mic)", "default": False,
         "help": "Listens to this voice and sets bass, mids and treble for it (less boom and mud, clearer words), "
                 "evens out loud and quiet words, and softens harsh 's' sounds. About 1 s per take. Best with "
                 "background noise removal on."},
        {"key": "pro_amount", "type": "segmented", "label": "Strength", "default": "1", "showIf": {"pro": True},
         "options": [{"value": "1", "label": "Full"}, {"value": "0.6", "label": "Gentle"}],
         "help": "Gentle applies 60% of the tone correction; both sound clean, Full is a bit more polished."},
    ]},
    {"id": "clean", "label": "Trim & fades", "fields": [
        {"key": "enabled", "type": "toggle", "label": "Trim silence and add fades", "default": False,
         "help": "Trims leading/trailing silence, adds short fades and padding."},
        {"key": "trim", "type": "toggle", "label": "Trim leading/trailing silence", "default": True, "showIf": _CLEAN},
        {"key": "trim_db", "type": "slider", "label": "Silence threshold", "min": -70, "max": -20, "step": 1, "default": -50,
         "unit": "dB", "showIf": {"enabled": True, "trim": True}},
        {"key": "pad_ms", "type": "slider", "label": "Padding", "min": 0, "max": 1000, "step": 10, "default": 80, "unit": "ms",
         "showIf": _CLEAN},
        {"key": "fade_in_ms", "type": "slider", "label": "Fade in", "min": 0, "max": 500, "step": 5, "default": 5, "unit": "ms",
         "showIf": _CLEAN},
        {"key": "fade_out_ms", "type": "slider", "label": "Fade out", "min": 0, "max": 1000, "step": 5, "default": 30, "unit": "ms",
         "showIf": _CLEAN},
    ]},
    {"id": "level", "label": "Loudness", "fields": [
        {"key": "level", "type": "toggle", "label": "Set loudness", "default": False,
         "help": "Turns a take that is too loud down, and one that is too quiet up, to the target."},
        {"key": "normalize", "type": "segmented", "label": "Mode", "default": "lufs", "showIf": _LEVEL,
         "options": [{"value": "lufs", "label": "Whole take"}, {"value": "dynamic", "label": "Even out"},
                     {"value": "peak", "label": "Peak"}],
         "help": "Whole take: one gain change. Even out: also evens quiet and loud parts inside the take. Peak: loudest sample to the ceiling."},
        {"key": "lufs", "type": "select", "label": "Loudness target", "default": "-16",
         "showIf": {"level": True, "normalize": "!peak"},
         "options": [{"value": "-14", "label": "-14 LUFS", "meta": "YouTube / Spotify"},
                     {"value": "-16", "label": "-16 LUFS", "meta": "Podcasts / Apple"},
                     {"value": "-19", "label": "-19 LUFS", "meta": "Mono speech"},
                     {"value": "-23", "label": "-23 LUFS", "meta": "EBU R128 broadcast"}]},
        {"key": "peak_db", "type": "slider", "label": "Peak ceiling", "min": -6, "max": 0, "step": 0.1, "default": -1, "unit": "dBTP",
         "showIf": _LEVEL},
    ]},
    {"id": "export", "label": "Export", "fields": [
        {"key": "format", "type": "segmented", "label": "Format", "default": "wav",
         "options": [{"value": "wav", "label": "WAV"}, {"value": "flac", "label": "FLAC"}, {"value": "mp3", "label": "MP3"}]},
        {"key": "sample_rate", "type": "select", "label": "Sample rate", "default": "24000",
         "options": [{"value": "24000", "label": "24 kHz", "meta": "model native"}, {"value": "44100", "label": "44.1 kHz"},
                     {"value": "48000", "label": "48 kHz", "meta": "video"}]},
    ]},
]


def ref_meta(name: str) -> dict:
    """A voice's sidecar (src/assets/voices/<name>.json): display name, language, per-model defaults."""
    try:
        meta = json.loads((REFS / f"{Path(name).stem}.json").read_text())
    except Exception:
        return {}
    return meta if isinstance(meta, dict) else {}


def ref_lang(name: str) -> str:
    return "hi" if ref_meta(name).get("lang") == "hi" else "en"


def _ref_voice(name: str) -> dict:
    stem = Path(name).stem
    meta = ref_meta(name)
    dur = None
    try:
        import soundfile as sf

        dur = round(sf.info(str(REFS / name)).duration, 1)
    except Exception:
        pass
    has_txt = bool(ref_text(name))
    lang = ref_lang(name)
    bits = ["Cloned voice"] + (["Hindi"] if lang == "hi" else [])
    if dur:
        bits.append(f"{dur:g}s clip")
    if lang != "hi":
        bits.append("transcript" if has_txt else "no transcript")
    label = meta.get("name") if isinstance(meta.get("name"), str) and meta["name"].strip() else None
    label = label or stem.replace("-", " ").replace("_", " ").title()
    return {"id": name, "name": label, "desc": " · ".join(bits),
            "group": "Your voices", "kind": "clone", "tags": ["Clone"], "original": f"/refs/{name}",
            "lang": lang, "duration": dur, "transcript": has_txt, "defaults": {k: v for k, v in meta.items() if isinstance(v, dict)}}


def voice_catalog(models: dict) -> dict:
    """Every model's selectable voices, in one shape the voice library can list."""
    refs = [_ref_voice(n) for n in ref_clips()]
    out: dict = {}
    for mid, spec in models.items():
        field = VOICE_FIELD.get(mid)
        default = next((f.get("default") for g in spec["groups"] for f in g["fields"] if f["key"] == field), "")
        if mid == "chatterbox-ml":
            voices = [{"id": "", "name": "Built-in voice", "desc": "Chatterbox's default narrator",
                       "group": "Built-in", "kind": "builtin", "tags": ["Default"]}] + refs
        elif mid == "ming":
            voices = [{"id": vid, "name": name, "desc": desc, "group": "Built-in", "kind": "builtin", "tags": ["Built-in"]}
                      for vid, (name, desc) in MING_BUILTINS.items()]
            voices += [{"id": "", "name": "Designed voice", "desc": "Made from the description under Voice",
                        "group": "Built-in", "kind": "builtin", "tags": ["Design"]}] + refs
            default = next((r["id"] for r in refs if r["lang"] != "hi"), "ip:US_Emma")  # Ming has no Hindi
        elif mid == "kokoro":
            voices = []
            for vid in kokoro_engine.voice_ids():
                name, group, desc = kokoro_engine.describe(vid)
                voices.append({"id": vid, "name": name, "desc": desc, "group": group, "kind": "builtin", "tags": ["Preset"]})
            voices.sort(key=lambda v: (v["group"] != "Kokoro · American", v["group"], v["name"]))
            default = "am_puck"
        else:
            voices = list(refs)
            default = default or (refs[0]["id"] if refs else "")
        out[mid] = {"field": field, "default": default, "voices": voices}
    return out


def ref_clips() -> list[str]:
    return sorted(p.name for p in REFS.glob("*.wav")) if REFS.is_dir() else []


_SAFE_NAME = re.compile(r"[^A-Za-z0-9._-]+")


def ref_text(name: str) -> str:
    """Saved transcript of a reference clip (src/assets/voices/<name>.txt), or ''."""
    if ref_lang(name) == "hi":
        # small.en turns Hindi into fake English, and Qwen then parrots the clip; clone from the speaker embedding
        return ""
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
        elif isinstance(want, str) and want.startswith("!") and want != "!empty":
            if have == want[1:]:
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
            if val and val not in ref_clips() and val not in f.get("builtins", []):
                return out, "That reference clip is not in src/assets/voices/."
            if not val and f.get("required"):
                return out, f"{label}: pick a reference clip."
        out[key] = val
    for f in _fields(fields):
        if f["key"] in out and not _visible(f, out):
            out[f["key"]] = f.get("default")
    return out, None


def public_schema(models: dict) -> dict:
    return {"models": models, "postfx": POSTFX_SCHEMA, "max_chars": MAX_CHARS}
