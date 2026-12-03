---
name: synthetic-flag-off
description: 2026-10-19 user's decision — never tick YouTube "altered or synthetic content" for our videos (narration is the creator's own cloned voice); default is now off in config.json, yt.py and the Uploads tab
metadata:
  type: feedback
---

On 2026-10-19 the user said: "don't select altered voice by AI, as its my own voice ... also make it off by default for every video".

What changed: `src/tools/youtube-upload/config.json` now has `containsSyntheticMedia: false`, `yt.check_fields` defaults to False, and the Uploads tab checkbox is unticked unless the config says `true`. The upload kits' NOTES say "Altered/synthetic content: NO".

**Why:** the narration is a clone of the user's own voice, and this is their channel's call.

**How to apply:** leave the flag off by default. Since 2026-11-26: off for every voice, TTS included; do not raise it again ([[ai-voice-disclosure]]).
