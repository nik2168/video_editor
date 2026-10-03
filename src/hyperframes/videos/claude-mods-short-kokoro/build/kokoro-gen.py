"""Kokoro (am_michael) variant of the Claude Mods Short voice. Local only, no network.

1. Generate every phrase on its own (clean phrase edges, nothing to cut inside words).
2. Trim leading/trailing silence, keep 20 ms before the first word.
3. Concatenate with long gaps for ONE whisper pass (word starts), then place each phrase so its first
   word lands where the ElevenLabs cut has it (assets/words-eleven.json): the scene timing stays valid.
4. Write the conformed wav + words-kokoro.json (88 words, same order as words-eleven.json).

Usage (from the project folder):
  ../../../../.venv/bin/python build/kokoro-gen.py gen      # phrases + analysis wav
  (run `npx hyperframes transcribe <analysis wav>` in between)
  ../../../../.venv/bin/python build/kokoro-gen.py place    # conformed wav + words json
"""
import json, os, re, subprocess, sys
import numpy as np
import soundfile as sf

ROOT = '/Users/nikhilkoshal/Documents/video_editor'
OUTDIR = f'{ROOT}/input/claude-mods-short/kokoro'
ASSETS = f'{ROOT}/src/hyperframes/videos/claude-mods-short-kokoro/assets'
TOTAL = 34.48
VOICE = 'am_michael'
LEAD = 0.02          # seconds of audio kept before the first word
GAP = 0.9            # silence between phrases in the analysis file

# (script words as they appear in script.txt, text sent to the voice)
PH = [
    ('Claude Code just got mods.', 'Claude Code just got mods.'),
    ('A mod is a tiny TypeScript file that hooks into Claude Code,', 'A mod is a tiny TypeScript file that hooks into Claude Code,'),
    ('a bit like a browser extension.', 'a bit like a browser extension.'),
    ('It can rewrite your prompt,', 'It can rewrite your prompt,'),
    ('block a dangerous command,', 'block a dangerous command,'),
    ('hide secrets from the output,', 'hide secrets from the output,'),
    ('or even change how Claude Code looks.', 'or even change how Claude Code looks.'),
    ('For example,', 'For example,'),
    ('this mod stops Claude from ever editing your dot-env file.', 'this mod stops Claude from ever editing your dot env file.'),
    ('Even slash diff is now built as a mod.', 'Even slash diff is now built as a mod.'),
    ('One warning:', 'One warning:'),
    ('mods run with full access to your machine,', 'Mods run with full access to your machine,'),
    ('so only install ones you trust.', 'so only install ones you trust.'),
    ('Which mod would you build?', 'Which mod would you build?'),
    ('Comment below.', 'Comment below.'),
]
nwords = [len(p[0].split()) for p in PH]
assert sum(nwords) == 88, sum(nwords)

def trim(x, sr):
    amp = np.abs(x)
    thr = 0.006
    idx = np.where(amp > thr)[0]
    a = max(0, idx[0] - int(LEAD * sr))
    b = min(len(x), idx[-1] + int(0.05 * sr))
    return x[a:b]

mode = sys.argv[1]
os.makedirs(OUTDIR, exist_ok=True)

if mode == 'gen':
    from kokoro_onnx import Kokoro
    k = Kokoro(f'{ROOT}/tools/kokoro/kokoro-v1.0.onnx', f'{ROOT}/tools/kokoro/voices-v1.0.bin')
    parts, sr = [], 24000
    for i, (_, spoken) in enumerate(PH):
        x, sr = k.create(spoken, voice=VOICE, speed=1.0, lang='en-us')
        x = trim(np.asarray(x, dtype=np.float32), sr)
        sf.write(f'{OUTDIR}/p{i:02d}.wav', x, sr)
        parts.append(x)
        print(f'p{i:02d}  {len(x) / sr:5.2f}s  {spoken}')
    gap = np.zeros(int(GAP * sr), dtype=np.float32)
    seq, starts, t = [gap], [], GAP
    for x in parts:
        starts.append(t)
        seq += [x, gap]
        t += len(x) / sr + GAP
    sf.write(f'{OUTDIR}/analysis.wav', np.concatenate(seq), sr)
    json.dump({'starts': starts, 'durs': [len(x) / sr for x in parts]}, open(f'{OUTDIR}/analysis.json', 'w'))
    print('analysis.wav written')

elif mode == 'place':
    meta = json.load(open(f'{OUTDIR}/analysis.json'))
    starts, durs = meta['starts'], meta['durs']
    wt = json.load(open(f'{OUTDIR}/analysis-transcript.json'))
    wt = wt if isinstance(wt, list) else wt.get('words', wt)
    eleven = json.load(open(f'{ASSETS}/words-eleven.json'))
    # Eleven first-word time of every phrase
    e_first, n = [], 0
    for c in nwords:
        e_first.append(eleven[n][1]); n += c
    # whisper words per phrase window (relative to the phrase start in the analysis file)
    words_out = []
    delays, tempos = [], []
    n = 0
    for i, (script, _) in enumerate(PH):
        w = script.split()
        lo, hi = starts[i] - 0.3, starts[i] + durs[i] + 0.3
        ws = [x for x in wt if lo <= float(x['start']) <= hi]
        # align script words to whisper words (difflib); matched words keep whisper's time, the rest are interpolated
        import difflib
        norm = lambda t: re.sub(r'[^a-z0-9]', '', t.lower())
        sw = [norm(x) for x in w]
        wn = [norm(x['text']) for x in ws]
        sm = difflib.SequenceMatcher(None, sw, wn, autojunk=False)
        anchor = {}
        for blk in sm.get_matching_blocks():
            for k_ in range(blk.size):
                anchor[blk.a + k_] = max(0.0, float(ws[blk.b + k_]['start']) - starts[i])
        anchor[0] = LEAD
        end_t = durs[i] - 0.12
        weights = [len(x) + 1 for x in w]
        rel = [0.0] * len(w)
        known = sorted(anchor)
        for j in range(len(w)):
            if j in anchor:
                rel[j] = anchor[j]
                continue
            pj = max(k_ for k_ in known if k_ < j)
            nj = min([k_ for k_ in known if k_ > j] + [len(w)])
            t_p = anchor[pj]
            t_q = anchor[nj] if nj < len(w) else end_t
            span = sum(weights[pj:nj])
            rel[j] = t_p + (t_q - t_p) * sum(weights[pj:j]) / span
        for j in range(1, len(w)):                      # keep strictly increasing
            rel[j] = max(rel[j], rel[j - 1] + 0.04)
        matched = len([k_ for k_ in anchor if k_ > 0])
        print(f'  phrase {i:2d}: {matched}/{len(w) - 1} words matched to whisper, rest interpolated')
        rel_words = rel
        delays.append(e_first[i] - LEAD)
        tempos.append(1.0)
        words_out.append((w, rel_words))
    # tempo only where a phrase would overrun the next one
    for i in range(len(PH)):
        nxt = (delays[i + 1] if i + 1 < len(PH) else TOTAL)
        avail = nxt - delays[i] - 0.03
        if durs[i] > avail:
            tempos[i] = durs[i] / avail
            delays[i] = e_first[i] - LEAD / tempos[i]
            assert tempos[i] <= 1.25, (i, tempos[i])
        print(f'p{i:02d} placed {delays[i]:6.3f}-{delays[i] + durs[i] / tempos[i]:6.3f}  next {nxt:6.3f}  tempo {tempos[i]:.3f}')
    fc, inputs = [], []
    for i in range(len(PH)):
        inputs += ['-i', f'{OUTDIR}/p{i:02d}.wav']
        dur_out = durs[i] / tempos[i]
        ms = int(round(delays[i] * 1000))
        fc.append(f'[{i}:a]aresample=48000,aformat=channel_layouts=mono' + (f',atempo={tempos[i]:.4f}' if tempos[i] > 1.0001 else '')
                  + f',afade=t=in:st=0:d=0.006,afade=t=out:st={max(0, dur_out - 0.012):.4f}:d=0.012,adelay={ms}|{ms}[p{i}]')
    fc.append(''.join(f'[p{i}]' for i in range(len(PH))) + f'amix=inputs={len(PH)}:normalize=0:duration=longest[o]')
    out = f'{ROOT}/input/claude-mods-short/audio-kokoro-conformed.wav'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error'] + inputs + ['-filter_complex', ';'.join(fc), '-map', '[o]',
                    '-t', str(TOTAL), '-ar', '48000', '-ac', '1', out], check=True)
    flat = []
    for i, (w, rel) in enumerate(words_out):
        for word, r in zip(w, rel):
            flat.append([word, round(delays[i] + r / tempos[i], 3)])
    assert len(flat) == 88
    json.dump(flat, open(f'{ASSETS}/words-kokoro.json', 'w'))
    print('conformed ->', out, '| words ->', f'{ASSETS}/words-kokoro.json')
