#!/bin/zsh
# Live progress of the running HyperFrames render: frame N/total, %, fps, ETA.
#   src/tools/render-progress.sh [render.log]
# With no argument it picks the newest renders/*.log under src/hyperframes/videos (renders started with `> renders/x.log`).
export LC_ALL=C
cd "${0:A:h}/../.."
LOG=${1:-$(ls -t src/hyperframes/videos/*/renders/*.log 2>/dev/null | head -1)}
[[ -f $LOG ]] || { echo "no render log found (start renders with > renders/NAME.log 2>&1)"; exit 1; }
echo "watching $LOG"
t0=$(date +%s); d0=-1
while :; do
  j=$(tail -c 3000 "$LOG" | tr '\r' '\n' | grep '@hf-progress' | tail -1)
  done_=$(echo "$j" | sed -n 's/.*"done":\([0-9]*\).*/\1/p'); total=$(echo "$j" | sed -n 's/.*"total":\([0-9]*\).*/\1/p'); code=$(echo "$j" | sed -n 's/.*"code":"\([a-z]*\)".*/\1/p')
  now=$(date +%s)
  if [[ -n $done_ && -n $total && $total -gt 0 ]]; then
    (( d0 < 0 )) && { d0=$done_; t0=$now; }
    el=$(( now - t0 )); fps=$( (( el > 0 )) && echo "scale=2; ($done_ - $d0) / $el" | bc || echo 0)
    eta="--"; (( $(echo "$fps > 0" | bc) )) && { s=$(echo "($total - $done_) / $fps" | bc); eta=$(printf "%02d:%02d" $((s/60)) $((s%60))); }
    pct=$(( 100 * done_ / total )); bar=$(printf '%*s' $(( pct / 4 )) '' | tr ' ' '#')
    printf "\r\033[K[%-25s] %3d%%  frame %d/%d  %s fps  ETA %s  (%s)" "$bar" $pct $done_ $total $fps "$eta" "$code"
  else
    printf "\r\033[K%s" "$(tail -c 300 "$LOG" | tr '\r' '\n' | grep -v '^\s*$' | tail -1 | cut -c1-100)"
  fi
  pgrep -f "hyperframes.*render" >/dev/null || { echo "\n✅ render finished: $(tail -c 300 "$LOG" | tr '\r' '\n' | grep -v '^\s*$' | tail -1 | cut -c1-120)"; exit 0; }
  sleep 2
done
