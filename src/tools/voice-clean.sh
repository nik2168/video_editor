#!/usr/bin/env bash
# Voice prep for a raw mic recording or TTS take (MacBook mic → clean, YouTube-level voice).
#
#   src/tools/voice-clean.sh <input audio> <output dir> [--no-tighten] [--pro]
#
# Writes into <output dir>:
#   <name>-tight.wav  denoised (DeepFilterNet 3, -D keeps timing exact) and pauses > 0.28 s
#                     tightened. Transcribe THIS file; its word timings drive the edit.
#   <name>-clean.wav  the tight file, de-essed, -16 LUFS, 24-bit.
#                     HyperFrames plays this and adds its EQ/compression live (data-fx-chain).
# --pro       <name>-pro.wav: auto "sound engineer" (src/tools/voice/pro_voice.py): EQ measured on this voice
#             toward a broadcast-voice curve, compressor, de-ess, -14 LUFS / -1 dBTP. PRO_AMOUNT=0.6 = gentler.
# --no-tighten keeps the original pacing.
# Final loudness is set by src/tools/master-loudness.sh.
set -euo pipefail

usage() { sed -n '2,14p' "$0" | sed 's/^# \{0,1\}//'; exit "${1:-0}"; }
[[ "${1:-}" == "-h" || "${1:-}" == "--help" ]] && usage 0
[[ $# -lt 2 ]] && usage 1

IN="$1"; OUT="$2"; TIGHTEN=1; PRO=0
for a in "${@:3}"; do
  case "$a" in --no-tighten) TIGHTEN=0 ;; --pro) PRO=1 ;; *) echo "unknown option: $a" >&2; exit 1 ;; esac
done
TOOLS="$(cd "$(dirname "$0")" && pwd)"
NAME="$(basename "${IN%.*}")"
mkdir -p "$OUT"
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT

# two-pass linear loudnorm to -16 LUFS (no pumping), then a -1 dB ceiling
norm16() {
  local src="$1" dst="$2" I TP LRA TH OFF
  read -r I TP LRA TH OFF < <(ffmpeg -hide_banner -nostats -i "$src" -af loudnorm=I=-16:TP=-1.5:LRA=7:print_format=json -f null - 2>&1 \
    | sed -n '/^{/,/^}/p' | python3 -c 'import json,sys;d=json.load(sys.stdin);print(d["input_i"],d["input_tp"],d["input_lra"],d["input_thresh"],d["target_offset"])')
  ffmpeg -hide_banner -loglevel error -y -i "$src" \
    -af "loudnorm=I=-16:TP=-1.5:LRA=7:measured_I=$I:measured_TP=$TP:measured_LRA=$LRA:measured_thresh=$TH:offset=$OFF:linear=true,alimiter=limit=0.89:attack=2:release=60:level=false" \
    -ar 48000 -c:a pcm_s24le "$dst"
}

echo "1/3 denoise the raw take (DeepFilterNet 3)"
ffmpeg -hide_banner -loglevel error -y -i "$IN" -af "highpass=f=70" -ar 48000 -ac 1 "$TMP/$NAME.wav"
mkdir -p "$TMP/dfn" && "$TOOLS/deep-filter" -D -a 50 -o "$TMP/dfn" "$TMP/$NAME.wav" >/dev/null 2>&1

echo "2/3 tighten pauses -> $OUT/$NAME-tight.wav"
if [[ $TIGHTEN == 1 ]]; then
  ffmpeg -hide_banner -loglevel error -y -i "$TMP/dfn/$NAME.wav" \
    -af "silenceremove=start_periods=1:start_threshold=-40dB:start_silence=0.08:stop_periods=-1:stop_duration=0.28:stop_threshold=-40dB:stop_silence=0.2" \
    "$OUT/$NAME-tight.wav"
else
  cp "$TMP/dfn/$NAME.wav" "$OUT/$NAME-tight.wav"
fi

SRC="$OUT/$NAME-tight.wav"
echo "3/3 de-ess + level -> $OUT/$NAME-clean.wav"
ffmpeg -hide_banner -loglevel error -y -i "$SRC" -af "aresample=48000,deesser=i=0.6:m=0.6:f=0.5" "$TMP/deessed.wav"
norm16 "$TMP/deessed.wav" "$OUT/$NAME-clean.wav"

FILES=("$OUT/$NAME-tight.wav" "$OUT/$NAME-clean.wav")
if [[ $PRO == 1 ]]; then
  echo "pro: auto EQ + dynamics -> $OUT/$NAME-pro.wav"
  "$TOOLS/../../.venv/bin/python" "$TOOLS/voice/pro_voice.py" "$SRC" "$OUT/$NAME-pro.wav" --no-denoise --amount "${PRO_AMOUNT:-1.0}" | grep "EQ chosen"
  FILES+=("$OUT/$NAME-pro.wav")
fi
for f in "${FILES[@]}"; do
  printf '%-40s %ss  ' "$(basename "$f")" "$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f")"
  ffmpeg -hide_banner -nostats -i "$f" -af ebur128=peak=true -f null - 2>&1 | sed -n '/Summary/,$p' | grep -E "I:|Peak:" | tr -s ' ' | tr '\n' ' '
  echo
done
