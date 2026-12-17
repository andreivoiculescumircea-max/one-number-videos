"""Narration for One Number Shorts (Kokoro v1.0 via sherpa-onnx).

check_lexicon(lines) -> list of words the voice would silently skip.
synth(lines, out_wav) -> list of {start, end, text, scene} timings.
"""
import os, re, json
import numpy as np

MODEL_DIR = os.environ.get('KOKORO_DIR', os.path.expanduser('~/models/kokoro-multi-lang-v1_0'))
SPEAKER = 3        # af_heart-like female US voice
SPEED = 1.12
GAP = 0.22         # silence between lines (s)
LEAD, TAIL = 0.30, 0.90

_LEX = None
def _lexicon():
    global _LEX
    if _LEX is None:
        _LEX = set()
        with open(os.path.join(MODEL_DIR, 'lexicon-us-en.txt'), encoding='utf-8') as f:
            for line in f:
                _LEX.add(line.split(' ', 1)[0].lower())
    return _LEX

def words(text):
    return [w for w in re.findall(r"[A-Za-z']+", text.lower()) if w.strip("'")]

def check_lexicon(lines):
    lex = _lexicon(); bad = []
    for l in lines:
        t = l['text'] if isinstance(l, dict) else l
        if re.search(r'\d', t):
            bad.append(f'DIGITS in "{t}" (spell numbers as words)')
        for w in words(t):
            if w not in lex and w.strip("'") not in lex:
                bad.append(w)
    return sorted(set(bad))

def synth(lines, out_wav):
    import sherpa_onnx, soundfile as sf
    d = MODEL_DIR + '/'
    cfg = sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(
        kokoro=sherpa_onnx.OfflineTtsKokoroModelConfig(model=d + 'model.onnx', voices=d + 'voices.bin', tokens=d + 'tokens.txt',
            data_dir=d + 'espeak-ng-data', lexicon=d + 'lexicon-us-en.txt', dict_dir=d + 'dict'),
        num_threads=2, provider='cpu'))
    tts = sherpa_onnx.OfflineTts(cfg)
    sr = 24000; parts = [np.zeros(int(LEAD * sr), np.float32)]; t = LEAD; meta = []
    for l in lines:
        g = tts.generate(l['text'], sid=SPEAKER, speed=SPEED)
        a = np.asarray(g.samples, np.float32); sr = g.sample_rate
        # trim leading/trailing near-silence so captions line up
        nz = np.where(np.abs(a) > 0.01)[0]
        if len(nz): a = a[max(0, nz[0] - 600): nz[-1] + 1200]
        meta.append(dict(text=l['text'], scene=l['scene'], start=t, end=t + len(a) / sr))
        parts += [a, np.zeros(int(GAP * sr), np.float32)]; t += len(a) / sr + GAP
    parts.append(np.zeros(int(TAIL * sr), np.float32)); t += TAIL
    sf.write(out_wav, np.concatenate(parts), sr)
    return meta, t, sr
