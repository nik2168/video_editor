# Critique, round 1

| axis | score | basis |
|---|---|---|
| hook | 10.0 | first sound at 4.70s; the first event of the project's list is at 4.70s (nothing is declared earlier, so nothing earlier needs a sound) |
| sync | 9.8 | 58/59 sounds on their frame (peaks, arrivals, or first onsets for clicks) |
| coverage | n/a | 90 cues for 102 declared events (the list is the reference; runs and clusters are thinned on purpose) |
| pacing | 8.0 | 8.1 weighted events per 10 s, longest silence 4.7 s; 2 runs of typing/ticks count once (14 sounds) |
| variety | 1.0 | 62 source recordings, 40 families in 76 sounds (runs and interface sounds not counted) |
| hierarchy | 10.0 | 13.5 dB between the loud and the quiet sounds |
| headroom | 10.0 | true peak -1.1 dBTP |
| loudness | 8.8 | final -16.1 LUFS is 2.0 dB UNDER the original (-14.1); where the original sounds the film is -2.1 dB: the ducking, the level match or the ceiling took it |
| balance | 10.0 | median event peak -7 dB vs the original around it, big sounds -6 dB (whole-track gap +10 LU) |
| mono | 10.0 | the SFX track loses 0.3 dB when folded to mono (0 = the channels agree, 3 = unrelated, 6+ = parts cancel); 0 of 90 sounds lose more than 6 dB; the film loses 0.0 LU in mono against 0.0 LU for the original (+0.0 added) |

**FIX**: lowest axis 1.0 (every axis must reach 8; ok to show)

Three worst problems, fix only these, re-render, run again:
1. variety: 46266 is the source of 3 sounds (27.12s, 28.71s, 43.86s); a slice or a pitch step does not make it another sound
2. variety: 212967 is the source of 3 sounds (12.12s, 14.13s, 1:07.41); a slice or a pitch step does not make it another sound
3. loudness: the film came out 2.0 dB quieter than its original (-14.1 LUFS); --target-lufs -14 brings it back (a lighter --voice-depth, a lower sfx level, or --ceiling-db if the limiter took it)

Listen to these 5 moments, on headphones and then once on a phone speaker. This script cannot hear: they are the places where the numbers above are least certain, and none of them says that it sounds good:
  1.    4.70s  'whoosh': the first sound of the film: the hook. Listen for: does it land with the picture at once, and is it clearly there under the music or the voice?
  2.   13.78s  'thump': brought 6 dB down to the perceived level of its role. Listen for: a sound brought down that far can get lost: does it still carry its moment?
  3.   20.08s  'thump x0.90': the highest peak of the film (-2 dBFS before the master). Listen for: is it big without hurting on headphones, and does the music under it pump?
  4.   36.92s  'pop x0.80': its attack was moved 320 ms so that it lands on the moment. Listen for: does the lead-in still read as part of the sound?
  5.   52.84s  'pop x0.80': its peak sits -18 ms from the moment. Listen for: does it feel early or late against the picture?
  (--listen-out FILE.wav cuts them into one file of the film's own sound)

Still to judge by eye on review.png: character fit (each sound suits its picture), cleanliness (no mud in the low end under music/voice, nothing masks speech), taste (designed, not sprayed on).