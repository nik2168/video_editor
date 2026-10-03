#!/usr/bin/env bash
# Studio-voice prep for a raw mic recording (MacBook mic → "studio" voice).
#
#   tools/voice-clean.sh <input audio> <output dir> [--no-tighten] [--enhance] [--studio]
#
# Writes into <output dir>:
#   <name>-tight.wav  denoised (DeepFilterNet 3, -D keeps timing exact) and pauses > 0.28 s
#                     tightened. Transcribe THIS file; its word timings drive the edit.
#   <name>-clean.wav  the tight file (AI-enhanced with --enhance), de-essed, -16 LUFS, 24-bit.
#                     HyperFrames plays this and adds its EQ/compression live (data-fx-chain).
#   <name>-studio.wav (--studio) clean + the studio chain baked in: EQ cuts at 160/250/400 Hz,
#                     compressor, clarity + air, -16 LUFS, limiter. For Remotion.
# --enhance   run Resemble Enhance (speech restoration; needs tools/enhance-setup.sh once;
#             ~5 s of CPU per second of audio). Timing is preserved exactly.
# --no-tighten keeps the original pacing.
# Final loudness is set by tools/master-loudness.sh.
set -euo pipefail

usage() { sed -n '2,16p' "$0" | sed 's/^# \{0,1\}//'; exit "${1:-0}"; }
[[ "${1:-}" == "-h" || "${1:-}" == "--help" ]] && usage 0
[[ $# -lt 2 ]] && usage 1

IN="$1"; OUT="$2"; TIGHTEN=1; STUDIO=0; ENHANCE=0
for a in "${@:3}"; do
  case "$a" in --no-tighten) TIGHTEN=0 ;; --studio) STUDIO=1 ;; --enhance) ENHANCE=1 ;; *) echo "unknown option: $a" >&2; exit 1 ;; esac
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

echo "1/5 denoise the raw take (DeepFilterNet 3)"
ffmpeg -hide_banner -loglevel error -y -i "$IN" -af "highpass=f=70" -ar 48000 -ac 1 "$TMP/$NAME.wav"
mkdir -p "$TMP/dfn" && "$TOOLS/deep-filter" -D -a 50 -o "$TMP/dfn" "$TMP/$NAME.wav" >/dev/null 2>&1

echo "2/5 tighten pauses -> $OUT/$NAME-tight.wav"
if [[ $TIGHTEN == 1 ]]; then
  ffmpeg -hide_banner -loglevel error -y -i "$TMP/dfn/$NAME.wav" \
    -af "silenceremove=start_periods=1:start_threshold=-40dB:start_silence=0.08:stop_periods=-1:stop_duration=0.28:stop_threshold=-40dB:stop_silence=0.2" \
    "$OUT/$NAME-tight.wav"
else
  cp "$TMP/dfn/$NAME.wav" "$OUT/$NAME-tight.wav"
fi

SRC="$OUT/$NAME-tight.wav"
if [[ $ENHANCE == 1 ]]; then
  echo "3/5 AI enhance (Resemble Enhance on CPU; takes a few minutes)"
  VENV="$TOOLS/.venv-enhance"
  [[ -x "$VENV/bin/resemble-enhance" ]] || { echo "run tools/enhance-setup.sh first" >&2; exit 1; }
  mkdir -p "$TMP/e_in" "$TMP/e_out" && cp "$SRC" "$TMP/e_in/$NAME.wav"
  RUN="$("$VENV/bin/python" -c 'import resemble_enhance,os;print(os.path.join(os.path.dirname(resemble_enhance.__file__),"model_repo","enhancer_stage2"))')"
  "$VENV/bin/resemble-enhance" "$TMP/e_in" "$TMP/e_out" --device cpu --run_dir "$RUN" >/dev/null 2>&1
  SRC="$TMP/e_out/$NAME.wav"
else
  echo "3/5 (AI enhance skipped; add --enhance)"
fi

echo "4/5 de-ess + level -> $OUT/$NAME-clean.wav"
ffmpeg -hide_banner -loglevel error -y -i "$SRC" -af "aresample=48000,deesser=i=0.6:m=0.6:f=0.5" "$TMP/deessed.wav"
norm16 "$TMP/deessed.wav" "$OUT/$NAME-clean.wav"

FILES=("$OUT/$NAME-tight.wav" "$OUT/$NAME-clean.wav")
if [[ $STUDIO == 1 ]]; then
  echo "5/5 studio chain -> $OUT/$NAME-studio.wav"
  CHAIN="highpass=f=80:p=2,equalizer=f=160:t=q:w=1.0:g=-8,equalizer=f=250:t=q:w=1.4:g=-3,equalizer=f=400:t=q:w=1.3:g=-5"
  CHAIN="$CHAIN,equalizer=f=3000:t=q:w=1.0:g=2,highshelf=f=10000:g=5"
  CHAIN="$CHAIN,acompressor=threshold=-24dB:ratio=3:attack=5:release=100:knee=2.83:makeup=2"
  ffmpeg -hide_banner -loglevel error -y -i "$TMP/deessed.wav" -af "$CHAIN" -ar 48000 "$TMP/studio.wav"
  norm16 "$TMP/studio.wav" "$OUT/$NAME-studio.wav"
  FILES+=("$OUT/$NAME-studio.wav")
fi
for f in "${FILES[@]}"; do
  printf '%-40s %ss  ' "$(basename "$f")" "$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f")"
  ffmpeg -hide_banner -nostats -i "$f" -af ebur128=peak=true -f null - 2>&1 | sed -n '/Summary/,$p' | grep -E "I:|Peak:" | tr -s ' ' | tr '\n' ' '
  echo
done
