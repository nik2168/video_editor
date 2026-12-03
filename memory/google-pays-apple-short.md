---
name: google-pays-apple-short
description: 2026-11-01 "Google pays Apple $20B" EM Short, first NATIVE After Effects build (AE MCP + osascript JSX), 39.6 s loop, rendered; topic backlog inside
metadata:
  type: project
---
Picked 2026-10-31 from YT data: the Google geothermal Short ran at 383 views/h and Jensen at 85, while older Shorts managed about 4. The pattern: a famous name, a common belief, and a money mechanism shown as props.
Script v2 is the user's edit. Their unsourced "60–70% keep the default" claim was dropped, the Edge/Bing stat was rejected as off-topic, and the user removed the CTA. The video ends "And that's exactly why…", which loops into "Google pays Apple…".
Built natively in After Effects 2026 because the user asked:
- Connection: the AE MCP server (Dakkshin/after-effects-mcp in ~/tools, panel in the user ScriptUI folder) handles queries. Real building goes through `osascript DoScriptFile` on JSX in src/hyperframes/videos/google-pays-apple/ae/: lib.jsx, base.jsx, s1–s6, end.jsx, sound.jsx, render.jsx and run.sh. Re-running a scene rebuilds only its prefixed layers.
- Sound: build/ae_events.py → kit sound.py → assets/mix-loop.wav. 23 bars at 139.394 bpm make the loop seamless. boost_bars is 1 because the reveals are only 4.7 s apart, and a long sub boom just before a drop masks it for qa.py.
- Output: output/google-pays-apple/{google-pays-apple.mp4,.aep}. The AE render takes ~10 min. Re-mux the audio with ffmpeg rather than re-rendering.
Gotchas:
- Parenting compensates scale, so set scale after parenting.
- DoScriptFile returns nothing; write results to a file.
- Errors pop modal alerts, so wrap scenes in try/catch.
- osascript times out after 2 min, but AE keeps rendering.
- comp.saveFrameToPng gives quarter-res peeks.
Backlog topics: Amazon/AWS profit, Elon didn't found Tesla, internet is underwater, Big Tech nuclear.
**Why:** a data-led topic in the winning lane. **How to apply:** after upload, compare views/h with the two winners. Related: [[explainatory-motion-skill]], [[shorts-safe-zone]], [[google-geothermal-short]].
