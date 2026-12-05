---
name: claude-code-hooks-anchor
description: 2026-10-20 week-2 anchor "Claude Code Hooks, Clearly Explained" — user picked Hooks over Mac (end-screen promise); facts + script v1 drafted, awaiting approval
metadata:
  type: project
---

The user picked Hooks as the week-2 anchor on 2026-10-20, because the caching video's end screen and pinned comment promise it. The first Mac video ([[macos-lane]]) moves to week 3.
- Facts: `input/claude-code-hooks/facts.md`, pulled from code.claude.com/docs/en/hooks and /hooks-guide. Items marked UNCERTAIN there need re-checking.
- Script v1: `input/claude-code-hooks/script.txt`, 8 sections, about 4:45. Hook: "Your Claude Code will run any command you approve, even rm -rf…" (81 STRONG). The 5 hooks are block-dangerous, Prettier after edits, protect .env, a Notification banner, and SessionStart with the compact matcher.
- Honesty rules: the rm -rf moment is a demo in a throwaway folder, not a real incident. Every hook must actually run on screen, and the block script must be about 10 lines and go in the description.
- Next steps: user approves the script → tmux captures of the real hooks → build from the `prompt-caching-explained` 16:9 kit.
