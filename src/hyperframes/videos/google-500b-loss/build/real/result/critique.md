# Critique, round 1

| axis | score | basis |
|---|---|---|
| hook | 10.0 | first sound at 2.55s; the first event of the project's list is at 2.55s (nothing is declared earlier, so nothing earlier needs a sound) |
| sync | 9.7 | 29/30 sounds on their frame (peaks, arrivals, or first onsets for clicks) |
| coverage | n/a | 37 cues for 37 declared events (the list is the reference; runs and clusters are thinned on purpose) |
| pacing | 10.0 | 4.4 weighted events per 10 s, longest silence 5.0 s; 1 runs of typing/ticks count once (13 sounds) |
| variety | 10.0 | 24 source recordings, 24 families in 24 sounds (runs and interface sounds not counted) |
| hierarchy | 7.9 | 5.2 dB between the loud and the quiet sounds |
| headroom | 10.0 | true peak -1.3 dBTP |
| loudness | 9.5 | final -15.4 LUFS is 1.4 dB UNDER the original (-14.0); where the original sounds the film is -1.4 dB: the ducking, the level match or the ceiling took it |
| balance | 10.0 | median event peak -9 dB vs the original around it, big sounds -8 dB (whole-track gap +9 LU) |
| mono | 10.0 | the SFX track loses 0.3 dB when folded to mono (0 = the channels agree, 3 = unrelated, 6+ = parts cancel); 0 of 37 sounds lose more than 6 dB; the film loses 0.1 LU in mono against 0.0 LU for the original (+0.1 added) |

**FIX**: lowest axis 7.9 (every axis must reach 8; ok to show)

Three worst problems, fix only these, re-render, run again:
1. loudness: the film came out 1.4 dB quieter than its original (-14.0 LUFS); --target-lufs -14 brings it back (a lighter --voice-depth, a lower sfx level, or --ceiling-db if the limiter took it)
2. hierarchy: all sounds sit within 5.2 dB; make the big moments clearly bigger and the small ticks quieter
3. sync: 'pop x0.80' at 40.73s peaks -14 ms from the moment

Listen to these 5 moments, on headphones and then once on a phone speaker. This script cannot hear: they are the places where the numbers above are least certain, and none of them says that it sounds good:
  1.    2.55s  'whoosh': the first sound of the film: the hook. Listen for: does it land with the picture at once, and is it clearly there under the music or the voice?
  2.   28.18s  'thump x0.60': brought 6 dB down to the perceived level of its role; also '' at 28.03s: the busiest two seconds (13 sounds). Listen for: a sound brought down that far can get lost: does it still carry its moment? / is every sound still distinct, or does it turn to mud?
  3.   33.85s  'coins': the highest peak of the film (-3 dBFS before the master). Listen for: is it big without hurting on headphones, and does the music under it pump?
  4.   40.73s  'pop x0.80': its peak sits -14 ms from the moment; the quietest by perceived loudness among the sounds that are not ticks. Listen for: does it feel early or late against the picture? / can it be heard at all?
  5.   43.89s  'pop x0.80': its attack was moved 320 ms so that it lands on the moment. Listen for: does the lead-in still read as part of the sound?
  (--listen-out FILE.wav cuts them into one file of the film's own sound)

Still to judge by eye on review.png: character fit (each sound suits its picture), cleanliness (no mud in the low end under music/voice, nothing masks speech), taste (designed, not sprayed on).

---

# Critique, round 2

| axis | score | basis |
|---|---|---|
| hook | 10.0 | first sound at 2.55s; the first event of the project's list is at 2.55s (nothing is declared earlier, so nothing earlier needs a sound) |
| sync | 9.7 | 29/30 sounds on their frame (peaks, arrivals, or first onsets for clicks) |
| coverage | n/a | 37 cues for 37 declared events (the list is the reference; runs and clusters are thinned on purpose) |
| pacing | 10.0 | 4.4 weighted events per 10 s, longest silence 5.0 s; 1 runs of typing/ticks count once (13 sounds) |
| variety | 10.0 | 24 source recordings, 24 families in 24 sounds (runs and interface sounds not counted) |
| hierarchy | 7.9 | 5.2 dB between the loud and the quiet sounds |
| headroom | 10.0 | true peak -1.1 dBTP |
| loudness | 9.5 | final -15.4 LUFS is 1.4 dB UNDER the original (-14.0); where the original sounds the film is -1.4 dB: the ducking, the level match or the ceiling took it |
| balance | 10.0 | median event peak -10 dB vs the original around it, big sounds -8 dB (whole-track gap +9 LU) |
| mono | 10.0 | the SFX track loses 0.3 dB when folded to mono (0 = the channels agree, 3 = unrelated, 6+ = parts cancel); 0 of 37 sounds lose more than 6 dB; the film loses 0.0 LU in mono against 0.0 LU for the original (+0.0 added) |

**FIX**: lowest axis 7.9 (every axis must reach 8; ok to show)

Three worst problems, fix only these, re-render, run again:
1. loudness: the film came out 1.4 dB quieter than its original (-14.0 LUFS); --target-lufs -14 brings it back (a lighter --voice-depth, a lower sfx level, or --ceiling-db if the limiter took it)
2. hierarchy: all sounds sit within 5.2 dB; make the big moments clearly bigger and the small ticks quieter
3. sync: 'pop x0.80' at 40.73s peaks -14 ms from the moment

Listen to these 5 moments, on headphones and then once on a phone speaker. This script cannot hear: they are the places where the numbers above are least certain, and none of them says that it sounds good:
  1.    2.55s  'whoosh': the first sound of the film: the hook. Listen for: does it land with the picture at once, and is it clearly there under the music or the voice?
  2.   28.18s  'thump x0.60': brought 6 dB down to the perceived level of its role; also '' at 28.03s: the busiest two seconds (13 sounds). Listen for: a sound brought down that far can get lost: does it still carry its moment? / is every sound still distinct, or does it turn to mud?
  3.   33.85s  'coins': the highest peak of the film (-2 dBFS before the master). Listen for: is it big without hurting on headphones, and does the music under it pump?
  4.   40.73s  'pop x0.80': its peak sits -14 ms from the moment; the quietest by perceived loudness among the sounds that are not ticks. Listen for: does it feel early or late against the picture? / can it be heard at all?
  5.   43.89s  'pop x0.80': its attack was moved 320 ms so that it lands on the moment. Listen for: does the lead-in still read as part of the sound?
  (--listen-out FILE.wav cuts them into one file of the film's own sound)

Still to judge by eye on review.png: character fit (each sound suits its picture), cleanliness (no mud in the low end under music/voice, nothing masks speech), taste (designed, not sprayed on).