#!/bin/sh
# run one or more scene scripts in the open After Effects:  ae/run.sh base s1 ...
D="$(cd "$(dirname "$0")" && pwd)"
for s in "$@"; do osascript -e "tell application \"Adobe After Effects 2026\" to DoScriptFile \"$D/$s.jsx\"" >/dev/null && echo "ran $s"; done
