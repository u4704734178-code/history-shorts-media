"""Tighten a narration: shorten every pause between words (gap > max_gap) to keep_gap, optionally
speed it up a little, and rewrite the word timings to match.
Usage: python3 tighten_voice.py in.wav words_raw.json out.wav words_out.json [max_gap=0.28] [keep_gap=0.14] [tempo=1.05]
words json: [[text, start_ms, end_ms], ...] from the transcript."""
import sys, json, subprocess, numpy as np, wave

inp, wj, outp, wout = sys.argv[1:5]
max_gap = float(sys.argv[5]) if len(sys.argv) > 5 else 0.28
keep = float(sys.argv[6]) if len(sys.argv) > 6 else 0.14
tempo = float(sys.argv[7]) if len(sys.argv) > 7 else 1.05
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', inp, '-ac', '1', '-ar', '48000', '/tmp/_tv_in.wav'], check=True)
w = wave.open('/tmp/_tv_in.wav'); sr = w.getframerate()
x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)
words = json.load(open(wj))
pad = 0.04
# segments of speech between big gaps
segs = []
cs, ce = max(0, words[0][1] / 1000 - 0.12), words[0][2] / 1000 + pad
for t, a, b in words[1:]:
    a, b = a / 1000, b / 1000
    if a - ce > max_gap:
        segs.append((cs, ce)); cs = a - pad
    ce = max(ce, b + pad)
segs.append((cs, min(len(x) / sr, ce + 0.35)))
fade = int(0.008 * sr)
pieces, mapping, tpos = [], [], 0.0
for k, (a, b) in enumerate(segs):
    i0, i1 = int(a * sr), int(min(len(x), b * sr))
    seg = x[i0:i1].copy()
    seg[:fade] *= np.linspace(0, 1, fade); seg[-fade:] *= np.linspace(1, 0, fade)
    mapping.append((a, b, tpos))
    pieces.append(seg); tpos += (i1 - i0) / sr
    if k < len(segs) - 1:
        pieces.append(np.zeros(int(keep * sr), np.float32)); tpos += keep
y = np.concatenate(pieces)
wo = wave.open('/tmp/_tv_mid.wav', 'wb'); wo.setnchannels(1); wo.setsampwidth(2); wo.setframerate(sr)
wo.writeframes(np.clip(y, -32768, 32767).astype('<i2').tobytes()); wo.close()
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', '/tmp/_tv_mid.wav', '-af', f'atempo={tempo}', '-ar', '48000', outp], check=True)


def remap(t):
    for a, b, p in mapping:
        if a - 0.2 <= t <= b + 0.2:
            return (p + (min(max(t, a), b) - a)) / tempo
    return t / tempo


out = [[t, int(remap(a / 1000) * 1000), int(remap(b / 1000) * 1000)] for t, a, b in words]
json.dump(out, open(wout, 'w'))
print(f'{len(x) / sr:.2f}s -> {len(y) / sr / tempo:.2f}s, {len(segs)} speech blocks')
