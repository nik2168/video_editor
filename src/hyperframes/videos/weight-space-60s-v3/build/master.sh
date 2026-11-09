#!/bin/zsh
# render (voice + sfx) -> output/<slug>/: main with the bed, and a no-music copy for when Content ID blocks it. BED_DB = bed gain.
cd "${0:a:h}/.."; O=../../../../output/weight-space-60s-v3; I=renders/weight-space-60s-v3.mp4; BED_DB=${BED_DB:--12.8}  # v3: +20% on the v2 value of -16
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $I); FO=$(python3 -c "print(max(0,$D-1.5))")
master() {  # $1 filtergraph ending in [m], $2 output
  local L=$(ffmpeg -hide_banner -i $I -i assets/music/me-and-the-devil-bed.wav -filter_complex "$1;[m]loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json[o]" -map '[o]' -f null - 2>&1 | sed -n '/^{/,/^}/p')
  local p=($(echo $L | python3 -c "import json,sys;d=json.load(sys.stdin);print(d['input_i'],d['input_tp'],d['input_lra'],d['input_thresh'],d['target_offset'])"))
  ffmpeg -v error -y -i $I -i assets/music/me-and-the-devil-bed.wav -filter_complex "$1;[m]loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=${p[1]}:measured_TP=${p[2]}:measured_LRA=${p[3]}:measured_thresh=${p[4]}:offset=${p[5]}:linear=true,aresample=48000[o]" -map 0:v -map '[o]' -c:v copy -c:a aac -b:a 192k -movflags +faststart $2
}
master "[1:a]equalizer=f=1500:t=q:w=1:g=-7,equalizer=f=3000:t=q:w=1:g=-7,volume=${BED_DB}dB,afade=t=out:st=${FO}:d=1.5[b];[0:a][b]amix=inputs=2:normalize=0:duration=first[m]" $O/weight-space-60s-v3.mp4
master "[0:a]anull[m]" $O/weight-space-60s-v3-no-music.mp4
