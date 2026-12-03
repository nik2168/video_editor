---
name: edit-only-what-asked
description: "On the user's own script, \"grammar check + facts\" means keep their lines and wording; a \"one line\" voice means ONE generate call for the whole script"
metadata:
  node_type: memory
  type: feedback
  originSessionId: d762a1d9-fc17-4cac-8556-b7f42721b311
  modified: 2026-11-22T14:21:32.952Z
---

When the user hands over their own script and asks for a grammar check plus facts, keep every sentence and its wording. Fix only spelling, grammar and the facts they marked. Don't rewrite lines, reorder them or cut them. If a line looks factually shaky, say so in one sentence and leave it as they wrote it.

When they ask for the voice "in one complete line, comma separated", join the whole script into one line and run ONE generate call. Never per-line takes, because each part sounds different.

**Why:** 2026-11-22 on [[black-hole-hands-short]], I rewrote their "but that is not actually true" line and made the voice per line. Both drew complaints.
**How to apply:** for any user-written script or voice request, do the narrow edit and ask before going wider. See [[voice-single-take]], [[ref-script-flow]].
