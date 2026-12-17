"""Build a One Number Short from a spec.

  python3 kit/build.py SPEC.json --check        # lexicon check only
  python3 kit/build.py SPEC.json --sheet        # narration + contact sheet (sheet.png) to inspect
  python3 kit/build.py SPEC.json                # full render -> out/<slug>.mp4 (+ sheet.png)

Env KOKORO_DIR points at the extracted kokoro-multi-lang-v1_0 folder.
"""
import sys, os, json, subprocess, math
from multiprocessing import Process
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voice, onenumber as on
from PIL import Image

def mix_audio(voice_wav, hits, out_wav):
    import soundfile as sf
    v, sr = sf.read(voice_wav, dtype='float32'); n = len(v); fx = np.zeros(n, np.float32)
    def boom(d=1.2):
        t = np.arange(int(d * sr)) / sr; f = 45 + 55 * np.exp(-t * 6)
        return (np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t * 3.4)).astype(np.float32)
    for t0 in hits[:3]:
        b = boom(); i = int(t0 * sr); j = min(n, i + len(b))
        if i < n: fx[i:j] += b[:j - i] * .45
    t = np.arange(n) / sr
    pad = (np.sin(2 * np.pi * 110 * t) + .7 * np.sin(2 * np.pi * 164.8 * t) + .5 * np.sin(2 * np.pi * 220 * t)) * (.6 + .4 * np.sin(2 * np.pi * .15 * t)) * .03
    pad *= np.minimum(1, t / 2) * np.minimum(1, (t[-1] - t) / 1.5)
    out = v + fx + pad.astype(np.float32); pk = np.abs(out).max()
    if pk > .98: out *= .98 / pk
    sf.write(out_wav, out, sr)

def render_range(spec, meta, total, a, b, path):
    vid = on.Video(spec, meta, total)
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{on.W}x{on.H}', '-r', str(on.FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    for i in range(a, b): p.stdin.write(vid.frame(i / on.FPS).tobytes())
    p.stdin.close(); p.wait()

def sheet(spec, meta, total, path, n=20):
    vid = on.Video(spec, meta, total)
    ts = []
    for a, b, *_ in vid.spans: ts += [a + min(.6, (b - a) * .3), a + (b - a) * .8]
    ts = [0.0] + ts[:n - 1]
    S = Image.new('RGB', (270 * 5, 480 * math.ceil(len(ts) / 5)), (40, 40, 40))
    for i, t in enumerate(ts): S.paste(vid.frame(t).resize((270, 480), Image.LANCZOS), (270 * (i % 5), 480 * (i // 5)))
    S.save(path); return ts

def main():
    spec_path = sys.argv[1]; mode = sys.argv[2] if len(sys.argv) > 2 else ''
    spec = json.load(open(spec_path)); work = os.path.join(os.path.dirname(os.path.abspath(spec_path)), 'out'); os.makedirs(work, exist_ok=True)
    for i, s in enumerate(spec['scenes']):
        if s['type'] not in on.SCENES: sys.exit(f'unknown scene type {s["type"]}; have {list(on.SCENES)}')
    missing = voice.check_lexicon(spec['lines'])
    if missing: sys.exit('Rephrase these words (voice would skip them): ' + ', '.join(missing))
    print('lexicon ok')
    if mode == '--check': return
    vw = os.path.join(work, 'voice.wav'); mp = os.path.join(work, 'meta.json')
    meta, total, sr = voice.synth(spec['lines'], vw); json.dump(dict(meta=meta, total=total), open(mp, 'w'), indent=1)
    print(f'narration {total:.1f}s'); [print(f"  {m['scene']} {m['start']:.2f}-{m['end']:.2f} {m['text']}") for m in meta]
    if total > 59: print('WARNING: over 59 s')
    ts = sheet(spec, meta, total, os.path.join(work, 'sheet.png')); print('sheet at', [round(t, 1) for t in ts])
    if mode == '--sheet': return
    nf = int(total * on.FPS); half = nf // 2
    ps = [Process(target=render_range, args=(spec, meta, total, a, b, os.path.join(work, f'part{k}.mp4'))) for k, (a, b) in enumerate([(0, half), (half, nf)])]
    [p.start() for p in ps]; [p.join() for p in ps]
    vid = on.Video(spec, meta, total); mix_audio(vw, [h for h, P, A in vid.hits if A > 0], os.path.join(work, 'mix.wav'))
    with open(os.path.join(work, 'list.txt'), 'w') as f: f.write("file 'part0.mp4'\nfile 'part1.mp4'\n")
    out = os.path.join(work, spec.get('slug', 'video') + '.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', os.path.join(work, 'list.txt'), '-i', os.path.join(work, 'mix.wav'),
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], check=True)
    print('wrote', out, f'{os.path.getsize(out) / 1e6:.1f} MB')

if __name__ == '__main__': main()
