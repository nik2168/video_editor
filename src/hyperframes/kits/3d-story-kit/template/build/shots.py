"""Shot list: one visual per narration idea; every asset, 3D mode, card and footage range is used once.

SHOTS[section] = [(anchor, spec), ...]
  anchor  seconds into the section (0 for the first shot) or a phrase spoken EXACTLY ONCE in that section;
          the shot starts on the first word of the phrase and runs until the next shot starts.
  spec    {"kind": ..., options}. "beats": [phrases] inside the shot -> spec["beat_times"] (seconds into the shot).
Quote clips (`# CLIP name` lines in script.txt) are placed by timing.py at their voice holes; style them in CLIP_META.
Full reference for every kind, with copy-paste specs: .claude/skills/3d-story-skill/edit.md
  cam / stock   own footage / stock b-roll: src (under video.json "recordings", or "@file.mp4" from assets/video), in,
                crop [w,h,x,y], framed, grade "thermal", push, audio {gain,...}
  event         muted official event footage: src (in clips_dir), in, dateline [date, place]
  meme          HD meme: src (assets/memes), place right|center|left|full, key True (green screen), bg light|dark, scale
  three         a mode from film/modes.js: mode + its options
  page          a captured source page with highlighted lines: file (config/evidence.json), src "Outlet · date"
  photo         a still on a set: file (under the delivery assets), set light|dark|paper, w, zoom, rot, at, pan, bare
  phrase        one big line: text, marker, dark
  cards         years, transitions, price, burst, trio, budget, recap, chart, throttle, universal, pressure, checks
  chrome (any)  tag "CORNER TAG", cap "bottom caption", marks [{text|circle|arrow|underline, at, ...}] (1920x1080 px)
"""
CAM = ""  # sub-folder of the recordings folder, e.g. "camera/"

SHOTS = {
    "opening": [
        (0, {"kind": "phrase", "text": "Your hook here", "marker": "one red note"}),
        ("the thing itself", {"kind": "three", "mode": "demo", "label": "the hero object", "label2": "on the beat",
                              "beats": ["second idea"]}),
    ],
}

# Quote clips placed at their voice holes: overlays/framing per clip name (file = <clips_dir>/<name>.mp4).
CLIP_META = {
    # "clip-ceo-launch": {"dateline": ["10 NOV 2020", "Launch event · Cupertino"]},
}

# Chapter titles for upload.txt, one per script section, in order.
CHAPTERS = {
    "opening": "The hook",
}
