---
name: otis-channel
description: "2026-11-15 third channel \"Otis\" (@otisnik): weekly ~5 min 16:9 app/OS/browser reviews (Mac, Windows, software), Rogi/Yabluko style via /paper-mode; first video Vorssaint"
metadata:
  type: project
---

On 2026-11-15 the user planned a third YouTube channel for Mac, Windows, software and browser videos. The refs are Rogi (@rogikai, "This App Fixes MacOS") and Yabluko (@HelloYabluko, "Vorssaint – World's Most Hyped Mac App"), plus `ref_video/rogi_app.mp4`.

- **Name:** **Otis**, handle **@otisnik**. It was free on 11-15; @otis is taken.
  - Rejected along the way: Wayne (@waynenik), Koshal (@koshalnik), Orbik/Tabbo/Kivo, and Japanese-style names (Kozumi, Rokuza, Yumaru, Mozaki).
  - The user wanted a one-word, person-style name that sounds cool.
- **Look:** the paper look from [[paper-mode-skill]]. The logo is a **new O-based mark**; the comet-C stays on Code Nik ([[comet-logo]]). Avoid Otis Elevator styling (blue block letters).
- **Cadence:** one long-form a week, about 5 min, 16:9. No Shorts focus and no intro ident.
- **FINAL logo (11-16) = "Melting O"**: flat black O (white hole) melting into 3 organic drips + 2 falling drops, pure white bg, no colour. Reached after 8 rounds (window-O, wink face, Saturn-ring/3D-gradient versions all rejected; user wants white, simple, flat). Source `src/assets/branding/otis/logo/round8.py` (melting()) + `final.py <outdir>` exports mark(.svg/.png), mark-white, avatar-800, watermark-150, favicon-48; old rounds moved to Trash 11-16 (output/otis-brand = final kit only; round scripts kept in the logo/ source folder). **Banner** `src/assets/branding/otis/banner/index.html`: white bg, black Apple / Windows (4 squares) / Linux Tux (Simple Icons) row, no name (11-16), one grey spaced caps word under each logo: APPS / TIPS / FIXES
- **11-16 recolour:** whole kit (avatar, favicon, banner x4, marks) now paper cream `#ebe2d9` + ink `#141210`, same as comet-avatar; re-run `final.py <abs outdir>` + banner screenshot, crops y509 (desktop 2560x423) / x507 (phone 1546x423).
- **Plan:** `~/.claude/plans/so-will-plan-a-mellow-reddy.md`. Steps: logo concepts, banner + kit, uploader CHANNEL, then the first video (Vorssaint) via /paper-mode with nikhils-personal-voice.

**Why:** the [[macos-lane]] gets its own channel instead of sharing Code Nik.
**Audience (user, 11-21):** Otis is a WORLDWIDE channel, not India-first: prices in US dollars only, no ₹, no India-specific stores. (Code Nik's 91 % India stat in [[publish-timing]] does not apply here.)

**How to apply:** Otis videos now use the /otis-kit-skill skill ([[otis-skill]]), not paper-mode; check that the user has actually created the channel before adding it to the uploader ([[youtube-uploader]]).

**2026-11-17:** local files deleted permanently (output/tropical-nik-brand, otis-brand, paper-icons, nvidia-ceo-exit). Only on YouTube/channel; comet logo regenerable via kits/paper/logo/make_comet.py.
