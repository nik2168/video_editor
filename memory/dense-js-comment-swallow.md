---
name: dense-js-comment-swallow
description: "In the one-statement-per-long-line Three.js scene files, a `//` comment added mid-line silently kills the rest of the line; use /* */ and scan"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 3cdd8433-25ad-4f8c-bd71-57d501cc646b
  modified: 2026-11-20T19:31:38.338Z
---

The 3D Short projects (time-freeze, stone-drop, giant-light…) pack many statements on one long line. Adding a `// comment` after one statement by string-replace comments out every statement after it on that line. No syntax error, the page still loads.

**Why:** On 2026-11-20/21 (time-freeze v4) I did this five times. Three in `main.js` were silent: the bright grade, freeze flash and hex lens were off for the whole v4 preview the user reviewed, and later the sun and fill light were never added to the scene (dusk-dark sheets). The user approved v4 with the grade accidentally standard, so that became the look.

**How to apply:** When inserting a comment into an existing line in these files, use `/* … */`, or put the comment on its own line. After any batch of edits run `node --check` on a `.mjs` copy AND grep for `// …; identifier =` style swallowed code. If a render suddenly looks different in brightness or an effect disappears, suspect this first. (My own interpretation: the previous sessions' code already had one such swallow in cast.js, crowd yaw, so check inherited lines too.)
