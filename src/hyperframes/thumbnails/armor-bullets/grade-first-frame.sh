#!/bin/sh
# thumbnail-3 is the film's own first frame, graded for the grid: lifted blacks, more contrast and
# punch than the film's own dusk-safe grade, and a fine-radius sharpen that crisps the treeline and
# the plate edges without haloing. Source is t4-first-frame.png (snapshot at t=0, captions hidden).
ffmpeg -v error -i t4-first-frame.png -vf \
  "curves=all='0/0.015 0.25/0.27 0.75/0.80 1/1',eq=contrast=1.20:brightness=0.030:saturation=1.32:gamma=1.06,unsharp=3:3:1.45:3:3:0.0" \
  -y t4-first-frame-graded.png
