#!/usr/bin/env bash
# Final loudness master for YouTube: two-pass loudnorm to -14 LUFS / -1 dBTP.
#
#   src/tools/master-loudness.sh <rendered.mp4> <mastered.mp4>
#
# Pass 1 measures, pass 2 applies a linear gain (no pumping). The video stream is
# copied untouched; audio is re-encoded to AAC 256k / 48 kHz with faststart.
set -euo pipefail

usage() { sed -n '2,8p' "$0" | sed 's/^# \{0,1\}//'; exit "${1:-0}"; }
[[ "${1:-}" == "-h" || "${1:-}" == "--help" ]] && usage 0
[[ $# -lt 2 ]] && usage 1

IN="$1"; OUT="$2"
[[ "$(cd "$(dirname "$IN")" && pwd)/$(basename "$IN")" == "$(cd "$(dirname "$OUT")" 2>/dev/null && pwd)/$(basename "$OUT")" ]] \
  && { echo "input and output must differ" >&2; exit 1; }
TARGET="I=-14:TP=-1.0:LRA=7"

read -r I TP LRA TH OFF < <(
  ffmpeg -hide_banner -nostats -i "$IN" -vn -af "loudnorm=$TARGET:print_format=json" -f null - 2>&1 \
    | sed -n '/^{/,/^}/p' \
    | python3 -c 'import json,sys;d=json.load(sys.stdin);print(d["input_i"],d["input_tp"],d["input_lra"],d["input_thresh"],d["target_offset"])'
)
echo "measured: I=$I LUFS  TP=$TP dBTP  LRA=$LRA"

mkdir -p "$(dirname "$OUT")"
ffmpeg -hide_banner -nostats -loglevel error -y -i "$IN" -c:v copy \
  -af "loudnorm=$TARGET:measured_I=$I:measured_TP=$TP:measured_LRA=$LRA:measured_thresh=$TH:offset=$OFF:linear=true,aresample=48000" \
  -c:a aac -b:a 256k -movflags +faststart "$OUT"

printf 'mastered: '
ffmpeg -hide_banner -nostats -i "$OUT" -af ebur128=peak=true -f null - 2>&1 | sed -n '/Summary/,$p' | grep -E "I:|Peak:" | tr -s ' ' | tr '\n' ' '
echo
