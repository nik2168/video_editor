# Thumbnails · google-geothermal-long-v3

Images copied from ../google-geothermal-long (same licences):
- `fervo-blanford-rig.jpg` — drilling rig at dusk. Honest stand-in, **licence unverified** (same note as v2).
- `pichai-serious-clean.png` — Sundar Pichai, Lukasz Kobus / European Commission, CC BY 4.0. Background removed,
  matte eroded, blue spill fixed, EU-star fragment on the hair edge cleaned.
- `pichai-bright.png` — same Pichai source, brighter/sharper cutout (the one v2's #21 used).
- `earth.jpg` — Apollo 17 "Blue Marble", NASA, public domain.
- `google-logo.png` — trademark of Google LLC, used to identify the company.
- Fonts: Lilita One, Rubik (SIL OFL).

Built with `node shot.cjs <out.png> <page.html>` (1280x720).
The pick is then unsharp-masked: `ffmpeg -i raw.png -vf "unsharp=5:5:0.9:5:5:0.0,eq=contrast=1.05:saturation=1.06" out.png`.
