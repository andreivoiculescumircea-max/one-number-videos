"""One Number video kit - 'Paper Editorial' brand renderer.

A video is a spec (see SPEC.md). Each scene has a `type` from SCENES and
`params`. Scene timing comes from the narration: a scene starts when its
first narration line starts and ends when the next scene starts.

Adding a new scene type: write `def sc_name(L, d, t, dur, p)` that draws on
the RGBA layer L (ImageDraw d) at time t seconds into the scene, then add it
to SCENES. Use the colour constants, F(), text(), card(), fit() helpers so
the look stays on brand. Keep content between y=280 and y=1320 (captions
and YouTube buttons live below), and x between 60 and 1000.
"""
import math, random, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageChops

W, H, FPS = 1080, 1920, 30
CREAM = (244, 238, 220); INK = (17, 17, 17); YEL = (255, 208, 0)
UP = (18, 150, 84); DN = (226, 52, 66); ORG = (240, 120, 40)
MUT = (105, 98, 82); LINE = (205, 196, 172); WHITE = (255, 255, 255); PAN = (255, 255, 255)
COLORS = dict(ink=INK, up=UP, green=UP, down=DN, red=DN, yellow=YEL, orange=ORG, muted=MUT)
FONT_PATHS = ['/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf',
              '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf']
FONT = next((p for p in FONT_PATHS if os.path.exists(p)), None)
_f = {}
def F(sz):
    sz = max(8, int(sz))
    if sz not in _f: _f[sz] = ImageFont.truetype(FONT, sz)
    return _f[sz]
def col(c, default=INK):
    if c is None: return default
    if isinstance(c, str): return COLORS.get(c, default)
    return tuple(c)

cl = lambda x, a=0, b=1: max(a, min(b, x))
def eo(x): x = cl(x); return 1 - (1 - x) ** 3
def eio(x): x = cl(x); return 3 * x * x - 2 * x ** 3
def eb(x, s=1.7): x = cl(x); return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2
lerp = lambda a, b, t: a + (b - a) * t
def mix(c1, c2, t): return tuple(int(lerp(a, b, cl(t))) for a, b in zip(c1, c2))

_meas = ImageDraw.Draw(Image.new('RGB', (4, 4)))
def tw(s, sz): return _meas.textlength(s, font=F(sz))
def fit(s, sz, maxw):
    while sz > 12 and tw(s, sz) > maxw: sz -= 2
    return sz
def text(d, xy, s, sz, fill=INK, anc='mm', maxw=None):
    if maxw: sz = fit(s, sz, maxw)
    d.text(xy, s, font=F(sz), fill=fill, anchor=anc); return sz
def card(d, box, fill=PAN, r=36, sh=INK, off=12, outline=INK, w=7):
    x0, y0, x1, y1 = box
    if x1 - x0 < 4 or y1 - y0 < 4: return
    r = int(min(r, (x1 - x0) / 2, (y1 - y0) / 2))
    if off: d.rounded_rectangle([x0 + off, y0 + off, x1 + off, y1 + off], r, fill=sh)
    d.rounded_rectangle(box, r, fill=fill, outline=outline, width=w)
def hl(d, cx, y, w, h=34):
    d.rectangle([cx - w / 2 - 10, y, cx + w / 2 + 10, y + h], fill=YEL)
def heronum(d, cx, cy, s, sz, fill=INK, maxw=940, under=True):
    sz = fit(s, sz, maxw); w = tw(s, sz)
    if under: hl(d, cx, cy + sz * .2, w, max(18, sz * .17))
    d.text((cx, cy), s, font=F(sz), fill=fill, anchor='mm'); return sz
def flag(d, x, y, stripes, w=120, h=80, vertical=False):
    n = len(stripes)
    for i, c in enumerate(stripes):
        if vertical: d.rectangle([x + i * w / n, y, x + (i + 1) * w / n, y + h], fill=tuple(c))
        else: d.rectangle([x, y + i * h / n, x + w, y + (i + 1) * h / n], fill=tuple(c))
    d.rectangle([x, y, x + w, y + h], outline=INK, width=4)
def fmt(v, dec=0, comma=True):
    s = f'{v:,.{dec}f}' if comma else f'{v:.{dec}f}'
    return s
def countval(p, t, start=.3, dur=1.6, key='value'):
    v = float(p[key]); v0 = float(p.get('from', 0)); k = 1 if p.get('_first') else eo((t - start) / dur)
    return lerp(v0, v, k), k >= 1
def numstr(p, v, key_dec='decimals'):
    return p.get('prefix', '') + fmt(v, p.get(key_dec, 0)) + p.get('suffix', '')
def kicker(d, p, y=330):
    s = p.get('kicker') or p.get('title')
    if not s: return
    fl = p.get('flag')
    if fl:
        sz = fit(s, 66, 760); w = tw(s, sz) + 150; x0 = 540 - w / 2
        flag(d, x0, y - 40, fl, 120, 80); text(d, (x0 + 150, y), s, sz, INK, 'lm')
    else:
        text(d, (540, y), s, 66, INK, maxw=940)
    if p.get('subtitle'): text(d, (540, y + 72), p['subtitle'], 36, MUT, maxw=940)

# ---------------- scenes ----------------
def sc_hero(L, d, t, dur, p):
    """Big number with count-up. params: kicker, subtitle, flag, value, from, prefix, suffix,
    decimals, display (exact string shown when done), unit, color, note, note_at, stamp, stamp_color"""
    kicker(d, p)
    v, done = countval(p, t)
    s = p['display'] if (done and p.get('display')) else numstr(p, v)
    heronum(d, 540, 640, s, 250 * (eb(t / .4) if (t < .4 and not p.get('_first')) else 1) + 1, col(p.get('color')))
    if p.get('unit'): text(d, (540, 830), p['unit'], 54, MUT, maxw=940)
    na = p.get('note_at', min(1.8, max(.5, dur * .45)))
    first = p.get('_first')
    if p.get('note') and (first or t > na):
        a = 1 if first else eb((t - na) / .4); text(d, (540, 960), p['note'], 46 * a + 1, INK, maxw=940)
    sa = p.get('stamp_at', min(2.0, max(.6, dur * .55)))
    if p.get('stamp') and (first or t > sa):
        s2 = 1 if first else eb((t - sa) / .45); sz = fit(p['stamp'], 110, 600); w = tw(p['stamp'], sz) + 80
        cx, cy = 540, 1150
        card(d, [cx - w / 2 * s2, cy - 85 * s2, cx + w / 2 * s2, cy + 85 * s2], fill=col(p.get('stamp_color'), DN), r=50)
        if s2 > .2: text(d, (cx, cy), p['stamp'], sz * s2, WHITE)

def sc_tiles(L, d, t, dur, p):
    """Digits drop into tiles. params: kicker, flag, subtitle, digits ("3,000,000"), unit, note, color"""
    kicker(d, p)
    chars = [c for c in p['digits']]
    n = len(chars); tile = min(p.get('tile', 130), int(900 / max(1, n))); gap = int(tile * .1); tot = n * tile + (n - 1) * gap
    x = 540 - tot / 2; cy = 640
    for i, ch in enumerate(chars):
        k = 1 if p.get('_first') else eb((t - .2 - i * .12) / .45)
        if k > 0:
            yy = cy - (1 - k) * 160
            if ch in ',.':
                text(d, (x + tile / 2, yy + tile * .35), ch, tile * .9, INK)
            else:
                card(d, [x, yy - tile * .62, x + tile, yy + tile * .62], fill=INK, r=tile * .18, sh=YEL, off=8, outline=INK, w=3)
                text(d, (x + tile / 2, yy + 4), ch, tile * .85, YEL if i else col(p.get('color'), DN))
        x += tile + gap
    uy = max(820, cy + tile * .62 + 80)
    if p.get('unit') and (t > .6 or p.get('_first')): text(d, (540, uy), p['unit'], 54, MUT, maxw=940)
    if p.get('note') and t > p.get('note_at', 1.6): text(d, (540, uy + 140), p['note'], 46, INK, maxw=940)

def sc_bars(L, d, t, dur, p):
    """Ranking bars. params: title, subtitle, items [{label, value, display?, highlight?, flag?}],
    unit, sort (default True), max_value, top (y of first row), row_h (max row height), font"""
    kicker(d, p, 320)
    items = list(p['items'])
    if p.get('sort', True): items.sort(key=lambda r: -float(r['value']))
    n = len(items); top, bot = p.get('top', 440), 1290; rh = min(p.get('row_h', 120), (bot - top) / max(1, n)); bh = rh * .62
    fs = p.get('font', 40)
    mx = float(p.get('max_value') or max(float(r['value']) for r in items) or 1)
    lw = p.get('label_w', 250); x0 = 60 + lw + 20; full = 1000 - x0 - 170
    for i, r in enumerate(items):
        y = top + i * rh + rh / 2; k = eo((t - .3 - i * .18) / .9)
        if k <= 0: continue
        hi = r.get('highlight'); c = DN if hi else (UP if p.get('good_is_up') else INK)
        c = col(r.get('color'), c)
        lab = r['label']; text(d, (x0 - 20, y), lab, fs, INK, 'rm', maxw=lw - 10)
        w = max(14, full * float(r['value']) / mx * k)
        d.rounded_rectangle([x0 + 8, y - bh / 2 + 8, x0 + w + 8, y + bh / 2 + 8], 12, fill=INK if not hi else YEL)
        d.rounded_rectangle([x0, y - bh / 2, x0 + w, y + bh / 2], 12, fill=c, outline=INK, width=4)
        if k > .5:
            v = float(r['value']) * k
            s = r.get('display') if (k >= 1 and r.get('display')) else (p.get('prefix', '') + fmt(v, p.get('decimals', 0)) + p.get('suffix', ''))
            text(d, (x0 + w + 22, y), s, fs, INK, 'lm', maxw=170)
    if p.get('unit'): text(d, (540, 1320), p['unit'], 34, MUT, maxw=940)

def _nice(v):
    e = 10 ** math.floor(math.log10(max(v, 1e-9)))
    for m in (1, 1.2, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10):
        if m * e >= v: return m * e
    return 10 * e
def sc_line(L, d, t, dur, p):
    """Line chart drawing itself. params: title, subtitle, points [[label, value]...] (labels shown
    for first/last, plus any with show:true via label_every), unit, stamp, stamp_color, color, ymin"""
    kicker(d, p, 300)
    pts = p['points']; vals = [float(v) for _, v in pts]
    ymin = float(p.get('ymin', 0)); ymax = _nice(max(vals) * 1.08)
    X0, X1, Y0, Y1 = 200, 960, 1180, 470
    card(d, [60, 400, 1020, 1270], r=36)
    for k in range(5):
        v = ymin + (ymax - ymin) * k / 4; y = lerp(Y0, Y1, k / 4)
        d.line([X0, y, X1, y], fill=LINE, width=3); text(d, (X0 - 16, y), fmt(v, 0 if ymax >= 20 else 1), 28, MUT, 'rm', maxw=120)
    n = len(pts); P = [(lerp(X0, X1, i / (n - 1)), lerp(Y0, Y1, (v - ymin) / (ymax - ymin))) for i, v in enumerate(vals)]
    # dense polyline for smooth reveal
    dense = []
    for i in range(n - 1):
        for s in range(12): dense.append((lerp(P[i][0], P[i + 1][0], s / 12), lerp(P[i][1], P[i + 1][1], s / 12)))
    dense.append(P[-1])
    k = eio((t - .4) / min(2.4, max(.8, dur * .55))); m = max(2, int(k * (len(dense) - 1)) + 1); seg = dense[:m]
    c = col(p.get('color'), DN)
    A = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(A).polygon(seg + [(seg[-1][0], Y0), (X0, Y0)], fill=c + (55,))
    L.alpha_composite(A)
    d.line(seg, fill=INK, width=22, joint='curve'); d.line(seg, fill=c, width=11, joint='curve')
    hx, hy = seg[-1]; d.ellipse([hx - 20, hy - 20, hx + 20, hy + 20], fill=YEL, outline=INK, width=6)
    vi = min(n - 1, int(round(k * (n - 1))))
    if p.get('label_idx') is not None:
        # only label the listed (verified) points, pinned where they sit; [idx, "above"|"below", dx (optional px shift)] or idx
        for li in p['label_idx']:
            j, pos = (li, 'above') if isinstance(li, int) else (li[0], li[1])
            dx = 0 if isinstance(li, int) or len(li) < 3 else li[2]
            if (m - 1) / 12 < j - .01: continue
            lab = p.get('value_prefix', '') + fmt(vals[j], p.get('decimals', 0)) + p.get('value_suffix', '')
            lx, ly = cl(P[j][0] + dx, 220, 860), (P[j][1] + 80 if pos == 'below' else max(P[j][1] - 70, 450))
            d.text((lx, ly), lab, font=F(70), fill=INK, anchor='mm', stroke_width=6, stroke_fill=WHITE)
    else:
        lab = p.get('value_prefix', '') + fmt(lerp(vals[0], vals[-1], k) if p.get('interp') else vals[vi], p.get('decimals', 0)) + p.get('value_suffix', '')
        d.text((cl(hx, 220, 860), hy + 80 if (p.get('label_below') and k > .5) else max(hy - 70, 450)), lab, font=F(70), fill=INK, anchor='mm', stroke_width=6, stroke_fill=WHITE)
    every = p.get('label_every', n - 1) or 1
    for i in range(0, n, every):
        text(d, (P[i][0], 1220), str(pts[i][0]), 30, MUT)
    if (n - 1) % every: text(d, (P[-1][0], 1220), str(pts[-1][0]), 30, MUT)
    if p.get('unit'): text(d, (540, 1320), p['unit'], 34, MUT, maxw=940)
    sa = p.get('stamp_at', min(3.0, max(.6, dur * .6)))
    if p.get('stamp') and t > sa:
        s2 = eb((t - sa) / .45); sz = fit(p['stamp'], 110, 520); w = tw(p['stamp'], sz) + 80; cx, cy = p.get('stamp_x', 400), 560
        card(d, [cx - w / 2 * s2, cy - 80 * s2, cx + w / 2 * s2, cy + 80 * s2], fill=col(p.get('stamp_color'), DN), r=50)
        if s2 > .2: text(d, (cx, cy), p['stamp'], sz * s2, WHITE)

def sc_split(L, d, t, dur, p):
    """Two-sided comparison. params: title, subtitle, left/right {label, value, prefix, suffix, decimals,
    display, sub, color, flag}, verdict, verdict_at"""
    kicker(d, p, 320)
    for i, side in enumerate(('left', 'right')):
        q = p[side]; k = 1 if p.get('_first') else eb((t - .2 - i * .35) / .5)
        if k <= 0: continue
        cx = 280 + i * 520; x0, x1 = cx - 210, cx + 210; y0 = 430 + (1 - k) * 120
        card(d, [x0, y0, x1, y0 + 640], fill=PAN if i == 0 else (252, 244, 214), r=40)
        yy = y0 + 70
        if q.get('flag'): flag(d, cx - 60, yy - 40, q['flag'], 120, 80); yy += 90
        text(d, (cx, yy), q['label'], 46, INK, maxw=400)
        v, done = countval(dict(q, _first=p.get('_first')), t - i * .35, .5, 1.4)
        s = q['display'] if (done and q.get('display')) else numstr(q, v)
        heronum(d, cx, y0 + 330, s, 130, col(q.get('color')), maxw=360)
        if q.get('sub'): text(d, (cx, y0 + 470), q['sub'], 34, MUT, maxw=400)
    if t > .9 or p.get('_first'):
        k = 1 if p.get('_first') else eb((t - .9) / .4); r = 50 * k
        d.ellipse([540 - r, 750 - r, 540 + r, 750 + r], fill=YEL, outline=INK, width=6)
        if k > .3: text(d, (540, 752), 'VS', 40 * k, INK)
    if p.get('verdict') and (t > p.get('verdict_at', 2.2) or p.get('_first')):
        vk = 1 if p.get('_first') else eb((t - p.get('verdict_at', 2.2)) / .4)
        text(d, (540, 1180), p['verdict'], 54 * vk + 1, INK, maxw=940)

def _coin(d, x, y, r, fill=YEL, label=None):
    d.ellipse([x - r + 5, y - r * .45 + 5, x + r + 5, y + r * .45 + 5], fill=INK)
    d.ellipse([x - r, y - r * .45, x + r, y + r * .45], fill=fill, outline=INK, width=4)
def _bill(d, x, y, w, h, fill=(46, 200, 140)):
    d.rounded_rectangle([x - w / 2 + 6, y - h / 2 + 6, x + w / 2 + 6, y + h / 2 + 6], 8, fill=INK)
    d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], 8, fill=fill, outline=INK, width=4)
def sc_stack(L, d, t, dur, p):
    """Two stacks of coins/bills. params: title, subtitle, item ('coin'|'bill'), left/right
    {label, count (objects drawn, <=40), value_label, color}, note"""
    kicker(d, p, 320)
    item = p.get('item', 'coin')
    for i, side in enumerate(('left', 'right')):
        q = p[side]; n = int(min(40, q['count'])); cx = 285 + i * 510; base = 1180
        step = 22 if item == 'coin' else 26
        for j in range(n):
            k = 1 if p.get('_first') else eo((t - .3 - i * .25 - j * (1.6 / max(n, 1))) / .35)
            if k <= 0: break
            y = lerp(430, base - j * step, k)
            if item == 'coin': _coin(d, cx, y, 120, col(q.get('color'), YEL))
            else: _bill(d, cx, y, 300, 30, col(q.get('color'), (46, 200, 140)))
        text(d, (cx, 1250), q['label'], 44, INK, maxw=460)
        if q.get('value_label') and (t > 1.0 or p.get('_first')):
            top = base - (n - 1) * step - 90
            card(d, [cx - 170, top - 50, cx + 170, top + 50], fill=INK, sh=YEL, off=8, r=24)
            text(d, (cx, top), q['value_label'], 50, WHITE, maxw=310)
    if p.get('note') and (t > 2.2 or p.get('_first')): text(d, (540, 450), p['note'], 46, INK, maxw=940)

def sc_timeline(L, d, t, dur, p):
    """Vertical timeline. params: title, subtitle, events [{when, text, value?, color?}]"""
    kicker(d, p, 320)
    ev = p['events']; n = len(ev); top, bot = p.get('top', 450), p.get('bot', 1270); gap = (bot - top) / max(1, n - 1) if n > 1 else 0
    x = 230; span = max(.8, (dur - 1.0)) / max(1, n)
    d.line([x, top, x, top + (bot - top) * eio(t / (span * n + .2))], fill=INK, width=8)
    for i, e in enumerate(ev):
        k = eb((t - .2 - i * span) / .45)
        if k <= 0: continue
        y = top + i * gap; c = col(e.get('color'), YEL); r = 26 * k
        d.ellipse([x - r, y - r, x + r, y + r], fill=c, outline=INK, width=5)
        text(d, (x - 50, y), str(e['when']), 42, INK, 'rm', maxw=160)
        ox = (1 - k) * 200
        text(d, (x + 60 + ox, y - (18 if e.get('value') else 0)), e['text'], 40, INK, 'lm', maxw=700)
        if e.get('value'): text(d, (x + 60 + ox, y + 34), e['value'], 36, col(e.get('color'), DN), 'lm', maxw=700)

def sc_reasons(L, d, t, dur, p):
    """Up to 4 reason cards sliding in. params: title, items [str], colors"""
    kicker(d, p, 320)
    items = p['items'][:4]; cols = [DN, ORG, YEL, UP]; n = len(items)
    hgt = 180; gap = 40; tot = n * hgt + (n - 1) * gap; y0 = 430 + (850 - tot) / 2
    span = min(.9, max(.4, (dur - 1.2) / max(1, n)))
    for i, s in enumerate(items):
        k = eb((t - .2 - i * span) / .5)
        if k <= 0: continue
        x = 540 + (1 - k) * 900; y = y0 + i * (hgt + gap) + hgt / 2; c = cols[i % 4]
        card(d, [x - 460, y - hgt / 2, x + 460, y + hgt / 2], r=36)
        d.ellipse([x - 420, y - 55, x - 310, y + 55], fill=c, outline=INK, width=5)
        text(d, (x - 365, y + 3), str(i + 1), 60, INK if c == YEL else WHITE)
        text(d, (x - 270, y), s, 62, INK, 'lm', maxw=700)

def sc_outro(L, d, t, dur, p):
    """Takeaway. params: word, line, button ('FOLLOW +')"""
    word = p.get('word', '')
    if word:
        for k in range(3):
            r = ((t * .5 + k / 3) % 1) * 700
            d.ellipse([540 - r, 560 - r * .5, 540 + r, 560 + r * .5], outline=mix(UP, CREAM, r / 700), width=6)
        heronum(d, 540, 560, word, 240 * eb(t / .6) + 1, col(p.get('color'), UP))
    if p.get('line') and t > .5: text(d, (540, 790), p['line'], 54, INK, maxw=940)
    if t > p.get('button_at', 1.4):
        s = eb((t - p.get('button_at', 1.4)) / .5); b = p.get('button', 'FOLLOW  +')
        card(d, [540 - 320 * s, 1060 - 75 * s, 540 + 320 * s, 1060 + 75 * s], fill=YEL, r=75)
        if s > .2: text(d, (540, 1062), b, 76 * s, INK)

def _spark(n=46, seed=3, crash=.72):
    """Deterministic market-ish path: drifts sideways, then a cliff after `crash` (0-1)."""
    rs = random.Random(seed); v = 0.0; out = []
    for i in range(n):
        x = i / (n - 1)
        if x < crash: v += rs.uniform(-.05, .055)
        else: v -= rs.uniform(.09, .2)
        out.append(v)
    lo, hi = min(out), max(out); return [(o - lo) / (hi - lo or 1) for o in out]

def sc_drop(L, d, t, dur, p):
    """Market crash board: a quote card whose big number counts down, a red % badge and a
    sparkline that falls off a cliff. params: kicker, subtitle, label, value, from, prefix, suffix,
    decimals, display, badge, unit, note, note_at, color, seed"""
    kicker(d, p)
    first = p.get('_first'); c = col(p.get('color'), DN)
    card(d, [60, 460, 1020, 1240], r=40)
    text(d, (110, 535), p.get('label', ''), 46, INK, 'lm', maxw=480)
    if p.get('badge'):
        bk = 1 if first else eb((t - .5) / .4)
        if bk > 0:
            sz = fit(p['badge'], 46, 380); bw = tw(p['badge'], sz) + 90; x1 = 970; cy = 535
            card(d, [x1 - bw * bk, cy - 42, x1, cy + 42], fill=c, r=42, off=8)
            if bk > .6:
                ax = x1 - bw + 34; d.polygon([(ax - 14, cy - 10), (ax + 14, cy - 10), (ax, cy + 14)], fill=WHITE)
                text(d, (ax + 26, cy + 2), p['badge'], sz, WHITE, 'lm')
    d.line([110, 590, 970, 590], fill=LINE, width=4)
    v, done = countval(p, t, .4, 1.8)
    s = p['display'] if (done and p.get('display')) else numstr(p, v)
    heronum(d, 540, 720, s, 210, c, maxw=860)
    if p.get('unit'): text(d, (540, 850), p['unit'], 44, MUT, maxw=860)
    pts = _spark(seed=p.get('seed', 3)); n = len(pts)
    X0, X1, Y0, Y1 = 120, 960, 1120, 910
    P = [(lerp(X0, X1, i / (n - 1)), lerp(Y0, Y1, v)) for i, v in enumerate(pts)]
    k = 1 if first else eio((t - .3) / min(2.0, max(.8, dur * .5)))
    m = max(2, int(k * (n - 1)) + 1); seg = P[:m]
    for gy in (Y1, (Y0 + Y1) / 2, Y0): d.line([X0, gy, X1, gy], fill=LINE, width=2)
    A = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(A).polygon(seg + [(seg[-1][0], Y0 + 10), (X0, Y0 + 10)], fill=c + (50,))
    L.alpha_composite(A)
    d.line(seg, fill=INK, width=16, joint='curve'); d.line(seg, fill=c, width=8, joint='curve')
    hx, hy = seg[-1]; d.ellipse([hx - 16, hy - 16, hx + 16, hy + 16], fill=YEL, outline=INK, width=5)
    na = p.get('note_at', 1.6)
    if p.get('note') and (first or t > na):
        a = 1 if first else eb((t - na) / .4); text(d, (540, 1185), p['note'], 40 * a + 1, INK, maxw=860)

def sc_board(L, d, t, dur, p):
    """Quote-terminal rows: label on the left, value flips in on the right.
    params: title/kicker, subtitle, rows [{label, value, color?, sub?}] (max 4), stamp, stamp_color, stamp_at"""
    kicker(d, p, 320)
    rows = p['rows'][:4]; n = len(rows); hgt = p.get('row_h', 165); gap = 34
    y0 = p.get('top', 470); span = min(.9, max(.35, (dur - 1.5) / max(1, n)))
    for i, r in enumerate(rows):
        k = 1 if p.get('_first') else eb((t - .2 - i * span) / .45)
        if k <= 0: continue
        y = y0 + i * (hgt + gap); x = (1 - k) * -900
        card(d, [60 + x, y, 1020 + x, y + hgt], fill=PAN, r=30)
        d.rectangle([60 + x + 4, y + 4, 60 + x + 26, y + hgt - 4], fill=col(r.get('color'), INK))
        ly = y + hgt / 2 - (16 if r.get('sub') else 0)
        text(d, (110 + x, ly), r['label'], 48, INK, 'lm', maxw=420)
        if r.get('sub'): text(d, (110 + x, ly + 50), r['sub'], 30, MUT, 'lm', maxw=420)
        vk = 1 if p.get('_first') else cl((t - .45 - i * span) / .25)
        if vk > 0:
            sz = fit(r['value'], 72, 430)
            vh = sz * vk
            text(d, (970 + x, y + hgt / 2), r['value'], vh + 1, col(r.get('color'), INK), 'rm')
    sa = p.get('stamp_at', min(dur - .8, .4 + n * span + .3))
    if p.get('stamp') and (p.get('_first') or t > sa):
        s2 = 1 if p.get('_first') else eb((t - sa) / .45); sz = fit(p['stamp'], 90, 760); w = tw(p['stamp'], sz) + 80
        cy = y0 + n * (hgt + gap) + 70
        card(d, [540 - w / 2 * s2, cy - 70 * s2, 540 + w / 2 * s2, cy + 70 * s2], fill=col(p.get('stamp_color'), DN), r=46)
        if s2 > .2: text(d, (540, cy), p['stamp'], sz * s2, WHITE)

def _bar(d, x, y, w, h, fill=YEL, part=1.0):
    """Gold bar seen from the front (trapezoid). part < 1 leaves the right-hand slice as an empty outline."""
    s = h * .28; o = max(3, h * .08); lw = max(2, int(h * .06))
    P = [(x + s, y), (x + w - s, y), (x + w, y + h), (x, y + h)]
    d.polygon([(a + o, b + o) for a, b in P], fill=INK)
    d.polygon(P, fill=fill if part >= 1 else CREAM)
    if part < 1:
        c = x + w * part; top = min(c, x + w - s); yc = y if c <= x + w - s else y + h * (c - (x + w - s)) / s
        d.polygon([(x + s, y), (top, y), (c, yc), (c, y + h), (x, y + h)], fill=fill)
        d.line([c, yc, c, y + h], fill=DN, width=lw + 2)
    d.line(P + [P[0]], fill=INK, width=lw, joint='curve')

def sc_bullion(L, d, t, dur, p):
    """What the same money buys, in gold bars: a grid of `count` bars vs one (partly filled) bar.
    params: kicker, subtitle, then {label, value_label, count (<=100)}, now {label, value_label, part (0-1)}"""
    kicker(d, p); first = p.get('_first')
    a, b = p['then'], p['now']; n = int(min(100, a['count'])); cols = 20
    card(d, [60, 455, 1020, 860], r=36)
    text(d, (100, 515), a['label'], 50, INK, 'lm', maxw=300)
    text(d, (980, 515), a['value_label'], 64, UP, 'rm', maxw=540)
    bw, gx = 38, 6; x0 = 540 - (cols * (bw + gx) - gx) / 2
    for i in range(n):
        if not first and t < .2 + i * .012: break
        _bar(d, x0 + (i % cols) * (bw + gx), 575 + (i // cols) * 52, bw, 32)
    k = 1 if first else eb((t - 1.6) / .45)
    if k > 0:
        y = 910 + (1 - k) * 120
        card(d, [60, y, 1020, y + 330], fill=(252, 244, 214), r=36)
        text(d, (100, y + 60), b['label'], 50, INK, 'lm', maxw=300)
        text(d, (980, y + 60), b['value_label'], 64, DN, 'rm', maxw=540)
        _bar(d, 330, y + 125, 420, 160, part=b.get('part', 1))

def sc_pricetag(L, d, t, dur, p):
    """Old price gets struck out, new price slams in below. params: title, subtitle, old/new
    {label, value, sub}, swap_at, stamp, stamp_color, stamp_at. As scene 0 it is drawn final."""
    if p.get('_first'): t = max(t, 99.0)
    kicker(d, p, 320); sw = p.get('swap_at', 2.0); o, n = p['old'], p['new']
    k = eb((t - .15) / .45)
    if k > 0:
        x = (1 - k) * -900
        P = [(60 + x, 580), (170 + x, 450), (1010 + x, 450), (1010 + x, 710), (170 + x, 710)]
        d.polygon([(a + 12, b + 12) for a, b in P], fill=INK); d.polygon(P, fill=PAN)
        d.line(P + [P[0]], fill=INK, width=7, joint='curve'); d.ellipse([125 + x, 560, 165 + x, 600], fill=CREAM, outline=INK, width=6)
        text(d, (205 + x, 545), o['label'], 48, INK, 'lm', maxw=350)
        if o.get('sub'): text(d, (205 + x, 610), o['sub'], 32, MUT, 'lm', maxw=350)
        sz = text(d, (960 + x, 580), o['value'], 170, INK, 'rm', maxw=380); w = tw(o['value'], sz)
        q = eo((t - sw) / .3)
        if q > 0: d.line([960 - w - 20, 610, lerp(960 - w - 20, 980, q), lerp(610, 550, q)], fill=DN, width=18)
    k = eb((t - sw - .2) / .4)
    if k > 0:
        cy = 910; w, h = 480 * k, 135 * k
        card(d, [540 - w, cy - h, 540 + w, cy + h], fill=YEL, r=36)
        if k > .3:
            text(d, (540, cy - 82 * k), n['label'], 42 * k, INK, maxw=860); text(d, (540, cy + 30 * k), n['value'], 170 * k, INK, maxw=860)
    sa = p.get('stamp_at', sw + 1.6)
    if p.get('stamp') and t > sa:
        s2 = eb((t - sa) / .45); sz = fit(p['stamp'], 110, 700); w = tw(p['stamp'], sz) + 90
        card(d, [540 - w / 2 * s2, 1180 - 80 * s2, 540 + w / 2 * s2, 1180 + 80 * s2], fill=col(p.get('stamp_color'), UP), r=50)
        if s2 > .2: text(d, (540, 1180), p['stamp'], sz * s2, WHITE)

def sc_calendar(L, d, t, dur, p):
    """Tear-off calendar page for one key date. params: title, subtitle, month, day, year, weekday,
    stamp, stamp_color, stamp_at, note, note_at"""
    kicker(d, p, 320); k = eb((t - .1) / .5)
    if k <= 0: return
    y = 450 + (1 - k) * 160
    for j in (2, 1): card(d, [230 + j * 10, y + j * 12, 850 + j * 10, y + 580 + j * 12], r=36, off=0)
    card(d, [230, y, 850, y + 580], r=36)
    d.rounded_rectangle([230, y, 850, y + 130], 36, fill=DN, outline=INK, width=7); d.rectangle([234, y + 90, 846, y + 130], fill=DN)
    d.line([230, y + 130, 850, y + 130], fill=INK, width=7)
    for x in (360, 720): d.rounded_rectangle([x - 14, y - 34, x + 14, y + 34], 14, fill=INK)
    text(d, (540, y + 72), p['month'], 74, WHITE, maxw=540)
    text(d, (540, y + 300), str(p['day']), 270, INK)
    text(d, (540, y + 465), str(p['year']), 80, INK)
    if p.get('weekday'): text(d, (540, y + 532), p['weekday'], 34, MUT)
    sa = p.get('stamp_at', 1.5)
    if t > sa:
        s2 = eb((t - sa) / .4); sz = fit(p['stamp'], 92, 800); w = tw(p['stamp'], sz) + 80; cy = 1138
        card(d, [540 - w / 2 * s2, cy - 72 * s2, 540 + w / 2 * s2, cy + 72 * s2], fill=col(p.get('stamp_color'), INK), sh=YEL, r=30)
        if s2 > .2: text(d, (540, cy), p['stamp'], sz * s2, WHITE)
    na = p.get('note_at', sa + 1)
    if p.get('note') and t > na: text(d, (540, 1255), p['note'], 42 * eb((t - na) / .4) + 1, INK, maxw=940)

def sc_underwater(L, d, t, dur, p):
    """'Underwater' chart: a dashed record line, a path through a few verified key points drawn
    left to right, red fill wherever the path sits below the record, and a years-below-record
    counter; a stamp slams in when the path climbs back over the record.
    params: title, subtitle, record {value, label}, points [{x (e.g. year 2009.2), value, label,
    tag}] (straight segments: key closes only), at [scene-seconds when the path reaches each point], years (counter max), counter_label, stamp,
    stamp_color, draw (seconds to draw the path), note"""
    kicker(d, p, 300)
    first = p.get('_first'); pts = p['points']; rec = float(p['record']['value'])
    xs = [float(q['x']) for q in pts]; vs = [float(q['value']) for q in pts]
    step = _nice(max(vs + [rec]) * 1.12 / 4); ymax = step * 4
    X0, X1, Y0, Y1 = 150, 930, 1170, 640
    card(d, [60, 420, 1020, 1280], r=36)
    for k in range(5):
        y = lerp(Y0, Y1, k / 4); d.line([X0, y, X1, y], fill=LINE, width=2)
        text(d, (X0 - 14, y), fmt(ymax * k / 4 / 1000, 0) + 'K', 26, MUT, 'rm', maxw=80)
    px = lambda x: lerp(X0, X1, (x - xs[0]) / (xs[-1] - xs[0]))
    py = lambda v: lerp(Y0, Y1, v / ymax)
    ry = py(rec)
    at = p.get('at')
    if first: xcur = xs[-1]
    elif at:
        xcur = xs[0]
        for i in range(len(at) - 1):
            if t >= at[i]: xcur = lerp(xs[i], xs[i + 1], eio((t - at[i]) / max(.1, at[i + 1] - at[i])))
    else: xcur = lerp(xs[0], xs[-1], eio((t - .3) / p.get('draw', min(4.5, max(1, dur * .7)))))
    k = (xcur - xs[0]) / (xs[-1] - xs[0])
    seg = []
    for i in range(len(pts) - 1):
        for s in range(40):
            x = lerp(xs[i], xs[i + 1], s / 40)
            if x > xcur: break
            seg.append((px(x), py(lerp(vs[i], vs[i + 1], s / 40))))
        else: continue
        break
    if xcur >= xs[-1]: seg.append((px(xs[-1]), py(vs[-1])))
    if len(seg) < 2: seg = [(px(xs[0]), py(vs[0]))] * 2
    A = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ad = ImageDraw.Draw(A)
    for (xa, ya), (xb, yb) in zip(seg, seg[1:]):
        ad.polygon([(xa, ry), (xb, ry), (xb, max(yb, ry)), (xa, max(ya, ry))], fill=DN + (70,))
    L.alpha_composite(A)
    x = X0
    while x < X1:
        d.line([x, ry, min(x + 26, X1), ry], fill=INK, width=6); x += 44
    rl = p['record'].get('label', '')
    if rl:
        sz = fit(rl, 34, 600); w = tw(rl, sz)
        card(d, [540 - w / 2 - 20, ry - 74, 540 + w / 2 + 20, ry - 22], fill=YEL, r=16, off=6, w=4)
        text(d, (540, ry - 47), rl, sz, INK)
    d.line(seg, fill=INK, width=20, joint='curve'); d.line(seg, fill=DN, width=10, joint='curve')
    for i, q in enumerate(pts):
        if xs[i] > xcur + 1e-6 or not q.get('label'): continue
        qx, qy = px(xs[i]), py(vs[i])
        d.ellipse([qx - 17, qy - 17, qx + 17, qy + 17], fill=YEL, outline=INK, width=6)
        below = qy > ry + 40
        ly = qy + 62 if below else qy - 120
        ax = cl(qx, 265, 850)
        d.text((ax, ly), q['label'], font=F(52), fill=INK, anchor='mm', stroke_width=6, stroke_fill=WHITE)
        if q.get('tag'): d.text((ax, ly + 46), q['tag'], font=F(30), fill=MUT, anchor='mm', stroke_width=5, stroke_fill=WHITE)
    yrs = int(p.get('years', 0))
    if yrs:
        n = yrs if first else min(yrs, int((xcur - xs[0]) + 1e-6))
        lab = p.get('counter_label', 'YEARS BELOW RECORD')
        card(d, [110, 470, 970, 580], fill=INK, r=28, sh=YEL, off=8, w=3)
        text(d, (150, 525), lab, 38, WHITE, 'lm', maxw=600)
        text(d, (930, 527), str(n), 72, YEL, 'rm')
    text(d, (X0, 1220), str(int(xs[0])), 30, MUT, 'lm'); text(d, (X1, 1220), str(int(xs[-1])), 30, MUT, 'rm')
    if p.get('note'): text(d, (540, 1220), p['note'], 26, MUT, maxw=460)
    if p.get('stamp') and k >= 1:
        sa = at[-1] if at else .3 + p.get('draw', min(4.5, max(1, dur * .7)))
        s2 = 1 if first else eb((t - sa) / .45); sz = fit(p['stamp'], 80, 380); w = tw(p['stamp'], sz) + 60
        cx, cy = p.get('stamp_x', 560), p.get('stamp_y', 930)
        card(d, [cx - w / 2 * s2, cy - 70 * s2, cx + w / 2 * s2, cy + 70 * s2], fill=col(p.get('stamp_color'), UP), r=44)
        if s2 > .2: text(d, (cx, cy), p['stamp'], sz * s2, WHITE)

def sc_receipt(L, d, t, dur, p):
    """Shop receipt printing line items, then a big TOTAL and a stamp (works as cover).
    params: title/kicker, subtitle, items [[label, value], ...] (max 12), total_label, total,
    total_color, stamp, stamp_color, stamp_at, row_h, font (row text size, default 34),
    at [scene-seconds per item, then one more for the TOTAL] to sync with narration, stamp_y"""
    kicker(d, p, 320); first = p.get('_first')
    items = p['items'][:12]; n = len(items); rh = p.get('row_h', 47)
    x0, x1, y0 = 150, 930, 450
    yt = y0 + 40 + n * rh + 20; y1 = yt + 150
    k = 1 if first else eo(t / .5); ybot = lerp(y0 + 60, y1, k)
    P = [(x0, y0), (x1, y0), (x1, ybot)]
    zz = 22; xs = x1
    while xs > x0:
        P.append((xs - zz / 2, ybot - 14)); xs -= zz; P.append((max(x0, xs), ybot))
    P.append((x0, y0))
    d.polygon([(a + 12, b + 12) for a, b in P], fill=INK); d.polygon(P, fill=PAN); d.line(P, fill=INK, width=6)
    span = min(.12, max(.05, (dur * .45) / max(1, n)))
    for i, (a, b) in enumerate(items):
        at = p.get('at')
        if not first and t < (at[i] if at else .2 + i * span): break
        y = y0 + 40 + i * rh + rh / 2
        if y > ybot - 30: break
        fs = p.get('font', 34)
        text(d, (x0 + 40, y), a, fs, INK, 'lm', maxw=470)
        text(d, (x1 - 40, y), b, fs, INK, 'rm', maxw=300)
    tk = 1 if first else eb((t - (p['at'][n] if p.get('at') and len(p['at']) > n else .3 + n * span)) / .45)
    if tk > 0 and ybot >= y1 - 1:
        for xx in range(x0 + 30, x1 - 30, 28): d.line([xx, yt - 4, xx + 14, yt - 4], fill=INK, width=4)
        text(d, (x0 + 40, yt + 62), p.get('total_label', 'TOTAL'), 52, INK, 'lm', maxw=260)
        sz = fit(p['total'], 92, 470) * tk + 1
        tw_ = tw(p['total'], sz); hl(d, x1 - 40 - tw_ / 2, yt + 62 + sz * .18, tw_, max(16, sz * .2))
        text(d, (x1 - 40, yt + 62), p['total'], sz, col(p.get('total_color')), 'rm')
    sa = p.get('stamp_at', .5 + n * span + .6)
    if p.get('stamp') and (first or t > sa):
        s2 = 1 if first else eb((t - sa) / .45); sz = fit(p['stamp'], 56, 440); w = tw(p['stamp'], sz) + 60
        cx, cy = x1 - w / 2 + 20, p.get('stamp_y', y1 - 5)
        card(d, [cx - w / 2 * s2, cy - 50 * s2, cx + w / 2 * s2, cy + 50 * s2], fill=col(p.get('stamp_color'), DN), r=30, off=8)
        if s2 > .2: text(d, (cx, cy), p['stamp'], sz * s2, WHITE)

def _gift(d, x, y, s, fill):
    d.rectangle([x, y, x + s, y + s], fill=fill, outline=INK, width=2)
    m = s / 2; r = max(2, s * .14)
    d.rectangle([x + m - r, y, x + m + r, y + s], fill=YEL); d.rectangle([x, y + m - r, x + s, y + m + r], fill=YEL)

def sc_giftgrid(L, d, t, dur, p):
    """Grid of small gift boxes filling up with a running count, then a big total.
    params: title/kicker, subtitle, count (<=400), cols, count_label, value, from, prefix, suffix,
    decimals, display, unit, note, note_at, color, fill_dur"""
    kicker(d, p, 320); first = p.get('_first')
    n = int(min(400, p['count'])); cols = p.get('cols', 28); rows = math.ceil(n / cols)
    cell = min(32, 920 / cols); s = cell - 8; gx0 = 540 - cols * cell / 2 + 3; gy0 = 455
    fd = p.get('fill_dur', 2.4); k = 1 if first else eio((t - .15) / fd); m = int(round(n * k))
    for i in range(m):
        _gift(d, gx0 + (i % cols) * cell, gy0 + (i // cols) * cell, s, (UP, DN)[(i // cols + i) % 2])
    gy1 = gy0 + rows * cell
    text(d, (540, gy1 + 50), f"{m} {p.get('count_label', 'GIFTS')}", 46, INK, maxw=900)
    vk = 1 if first else eo((t - .15 - fd * .3) / (fd * .9))
    v = lerp(float(p.get('from', 0)), float(p['value']), vk)
    sv = p['display'] if (vk >= 1 and p.get('display')) else numstr(p, v)
    heronum(d, 540, gy1 + 190, sv, 180, col(p.get('color')), maxw=900)
    if p.get('unit'): text(d, (540, gy1 + 305), p["unit"], 44, MUT, maxw=900)
    na = p.get('note_at', fd + .8)
    if p.get('note') and (first or t > na):
        a = 1 if first else eb((t - na) / .4); text(d, (540, gy1 + 385), p["note"], 40 * a + 1, INK, maxw=900)

def sc_shrink(L, d, t, dur, p):
    """A banknote whose buying power shrinks: the right part of the bill fades to a hatched ghost
    while a counter falls from `from` to `value` (works as cover). params: kicker/title, subtitle,
    bill (text on the note, e.g. "$100"), part (0-1 kept), value, from, prefix, suffix, decimals,
    display, lost_label, unit, note, note_at, color"""
    kicker(d, p, 320); first = p.get('_first'); c = col(p.get('color'), DN)
    part = cl(float(p.get('part', .5)), .05, 1)
    k = 1 if first else eio((t - .4) / 1.8); keep = lerp(1, part, k)
    x0, x1, y0, y1 = 90, 990, 500, 900; xc = lerp(x0, x1, keep)
    g = (46, 170, 110)
    d.rounded_rectangle([x0 + 12, y0 + 12, xc + 12, y1 + 12], 30, fill=INK)
    if xc < x1 - 4:
        for xx in range(int(xc) + 10, x1, 26): d.line([xx, y0 + 10, xx - 60, y1 - 10], fill=LINE, width=5)
        for xx in range(int(xc) + 6, x1 - 10, 34): d.line([xx, y0, xx + 16, y0], fill=MUT, width=5); d.line([xx, y1, xx + 16, y1], fill=MUT, width=5)
        d.line([x1, y0 + 20, x1, y1 - 20], fill=MUT, width=5)
    d.rounded_rectangle([x0, y0, xc, y1], 30, fill=g, outline=INK, width=7)
    d.rounded_rectangle([x0 + 26, y0 + 26, max(x0 + 60, xc - 26), y1 - 26], 20, outline=(20, 110, 70), width=5)
    mcx = (x0 + xc) / 2; r = min(150, (xc - x0) / 2 - 40)
    if r > 30:
        d.ellipse([mcx - r, 700 - r, mcx + r, 700 + r], fill=(120, 210, 160), outline=INK, width=6)
        text(d, (mcx, 700), p.get('bill', '$100'), r * .78, INK, maxw=2 * r - 20)
    if xc < x1 - 4:
        d.line([xc, y0 - 30, xc, y1 + 30], fill=c, width=10)
        if k > .6 and p.get('lost_label'):
            text(d, ((xc + x1) / 2, 700), p['lost_label'], 40, c, maxw=max(60, x1 - xc - 40))
    vk = 1 if first else eo((t - .4) / 1.8)
    v = lerp(float(p.get('from', 0)), float(p['value']), vk)
    sv = p['display'] if (vk >= 1 and p.get('display')) else numstr(p, v)
    heronum(d, 540, 1050, sv, 190, c, maxw=900)
    if p.get('unit'): text(d, (540, 1170), p['unit'], 44, MUT, maxw=920)
    na = p.get('note_at', 2.4)
    if p.get('note') and (first or t > na):
        a = 1 if first else eb((t - na) / .4); text(d, (540, 1260), p['note'], 44 * a + 1, INK, maxw=920)

def _burger(d, cx, cy, s, k=1.0):
    """Flat burger icon centred at cx,cy, width s, scaled by pop k (0-1)."""
    s = s * k
    if s < 6: return
    w, h = s, s * .82; x0, y0 = cx - w / 2, cy - h / 2; o = max(3, s * .06)
    bun = (232, 160, 60); lw = max(2, int(s * .045))
    # shadow
    d.rounded_rectangle([x0 + o, y0 + h * .05 + o, x0 + w + o, y0 + h + o], int(s * .2), fill=INK)
    # top bun
    d.pieslice([x0, y0, x0 + w, y0 + h * .9], 180, 360, fill=bun, outline=INK, width=lw)
    d.line([x0, y0 + h * .45, x0 + w, y0 + h * .45], fill=INK, width=lw)
    for sx, sy in ((.3, .2), (.5, .13), (.7, .2), (.4, .32), (.6, .32)):
        r = max(1.5, s * .025); d.ellipse([x0 + w * sx - r, y0 + h * sy - r, x0 + w * sx + r, y0 + h * sy + r], fill=CREAM)
    # lettuce, cheese, patty, bottom bun
    d.rounded_rectangle([x0 - s * .03, y0 + h * .47, x0 + w + s * .03, y0 + h * .58], int(s * .05), fill=UP, outline=INK, width=lw)
    d.polygon([(x0 + w * .08, y0 + h * .57), (x0 + w * .92, y0 + h * .57), (x0 + w * .75, y0 + h * .7)], fill=YEL, outline=INK)
    d.rounded_rectangle([x0, y0 + h * .6, x0 + w, y0 + h * .78], int(s * .08), fill=(92, 52, 30), outline=INK, width=lw)
    d.rounded_rectangle([x0 + w * .02, y0 + h * .8, x0 + w * .98, y0 + h], int(s * .1), fill=bun, outline=INK, width=lw)

def sc_burgers(L, d, t, dur, p):
    """What a fixed sum buys: one row per place. Label (+ price sub) left, count tag right, then a row
    of burger icons popping in one by one (works as cover). params: title/kicker, subtitle,
    rows [{label, sub, count (<=8), value_label, color}] (max 4), top, row_h, icon, row_gap,
    tag_font, note, note_at"""
    kicker(d, p, 320); first = p.get('_first')
    rows = p['rows'][:4]; top = p.get('top', 500); rh = p.get('row_h', 240); ic = p.get('icon', 104)
    fs = p.get('tag_font', 52)
    for i, r in enumerate(rows):
        st = .2 + i * p.get('row_gap', .9)
        ka = 1 if first else eo((t - st) / .4)
        if ka <= 0: continue
        y = top + i * rh; x = 60 - (1 - ka) * 400; c = col(r.get('color'), INK)
        sz = text(d, (x, y), r['label'], 50, INK, 'lm', maxw=420)
        if r.get('sub'): text(d, (x + tw(r['label'], sz) + 24, y + 2), r['sub'], 44, c if c != INK else MUT, 'lm', maxw=200)
        n = int(min(8, r['count'])); gap = min(ic + 14, (940 - ic) / max(n - 1, 1)) if n > 1 else 0
        by = y + rh * .45
        for j in range(n):
            kk = 1 if first else eb((t - st - .3 - j * .12) / .3)
            if kk <= 0: break
            _burger(d, 60 + ic / 2 + j * gap, by, ic, cl(kk, 0, 1.15))
        ta = st + .4 + n * .12
        if r.get('value_label') and (first or t > ta):
            vk = 1 if first else eb((t - ta) / .35)
            s = r['value_label']; w = tw(s, fs) + 44; h = fs * .7 * vk
            card(d, [1000 - w, y - h, 1000, y + h], fill=c, sh=YEL, off=7, r=20)
            if vk > .3: text(d, (1000 - w / 2, y + 2), s, fs * min(1, vk), WHITE)
    na = p.get('note_at', 3.5)
    if p.get('note') and (first or t > na):
        a = 1 if first else eb((t - na) / .4); text(d, (540, p.get('note_y', 1240)), p['note'], 50 * a + 1, INK, maxw=920)

SCENES = dict(hero=sc_hero, tiles=sc_tiles, bars=sc_bars, line=sc_line, split=sc_split,
              stack=sc_stack, timeline=sc_timeline, reasons=sc_reasons, outro=sc_outro,
              drop=sc_drop, board=sc_board, bullion=sc_bullion,
              pricetag=sc_pricetag, calendar=sc_calendar, underwater=sc_underwater,
              receipt=sc_receipt, giftgrid=sc_giftgrid, shrink=sc_shrink, burgers=sc_burgers)

# ---------------- chrome ----------------
class Chrome:
    def __init__(self, spec, meta, total):
        self.spec, self.meta, self.total = spec, meta, total
        bg = np.full((H, W, 3), CREAM, np.float32) + np.random.RandomState(7).randn(H, W, 1) * 3.5
        self.bg = Image.fromarray(bg.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(self.bg)
        random.seed(4)
        for _ in range(34):
            x, y, r = random.random() * W, random.random() * H, random.uniform(5, 12)
            d.line([x - r * 2, y, x + r * 2, y], fill=(206, 196, 170), width=4); d.line([x, y - r * 2, x, y + r * 2], fill=(206, 196, 170), width=4)
        self.tick = self._ticker_strip()
    def _ticker_strip(self):
        items = self.spec.get('ticker') or [['ONE NUMBER', '']]
        f = F(34); parts = []
        for a, b in items:
            parts.append((a, b, _meas.textlength(a + '  ' + b, font=f) + 74))
        tot = int(sum(p[2] for p in parts)); im = Image.new('RGB', (tot * 3, 64), INK); d = ImageDraw.Draw(im); x = 0
        for _ in range(3):
            for a, b, w in parts:
                d.text((x, 32), a, font=f, fill=(150, 150, 150), anchor='lm'); aw = _meas.textlength(a + '  ', font=f)
                d.text((x + aw, 32), b, font=f, fill=WHITE, anchor='lm')
                bx = x + aw + _meas.textlength(b, font=f) + 20
                d.polygon([(bx, 40), (bx + 12, 22), (bx + 24, 40)], fill=DN); x += w
        self.tick_w = tot; return im
    def ticker(self, im, t):
        y0 = 150; off = int((t * 130) % self.tick_w)
        im.paste(self.tick.crop((off, 0, off + W, 64)), (0, y0))
        d = ImageDraw.Draw(im); d.line([0, y0, W, y0], fill=YEL, width=3); d.line([0, y0 + 64, W, y0 + 64], fill=YEL, width=3)
        d.rectangle([0, y0 + 3, 290, y0 + 61], fill=YEL); d.text((145, y0 + 32), 'ONE NUMBER', font=F(34), fill=INK, anchor='mm')
    def caption(self, im, t):
        cur = [l for l in self.meta if l['start'] - .05 <= t]
        if not cur: return
        l = cur[-1]
        if t > l['end'] + .5: return
        ws = l['text'].split(); wt = [len(w) + 2 for w in ws]; tot = sum(wt); a, b = l['start'], l['end']; ends = []; acc = 0
        for w in wt: acc += w; ends.append(a + (b - a) * acc / tot)
        ci = next((i for i, e in enumerate(ends) if t < e), len(ws) - 1); c0 = ci // 3 * 3; ch = ws[c0:c0 + 3]
        d = ImageDraw.Draw(im); sz = 88; G = 30
        while sum(tw(w, sz) for w in ch) + G * (len(ch) - 1) > 800: sz -= 4
        st = ends[ci - 1] if ci > 0 else a
        pops = [(1 + .14 * max(0, 1 - (t - st) / .15)) if c0 + j == ci else 1 for j in range(len(ch))]
        wl = [tw(w, sz * pp) for w, pp in zip(ch, pops)]; tot = sum(wl) + G * (len(ch) - 1); x = 540 - tot / 2; cy = 1450
        d.rounded_rectangle([x - 40 + 12, cy - 82 + 12, x + tot + 40 + 12, cy + 82 + 12], 30, fill=YEL)
        d.rounded_rectangle([x - 40, cy - 82, x + tot + 40, cy + 82], 30, fill=INK)
        for j, w in enumerate(ch):
            d.text((x + wl[j] / 2, cy), w, font=F(sz * pops[j]), fill=YEL if c0 + j == ci else WHITE, anchor='mm'); x += wl[j] + G
    def frame_chrome(self, im, t):
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([60, 60, 1020, 72], 6, fill=LINE); d.rounded_rectangle([60, 60, 60 + 960 * cl(t / self.total), 72], 6, fill=INK)
        self.ticker(im, t); self.caption(im, t)
        if self.spec.get('source'): text(d, (540, 1585), self.spec['source'], 28, MUT, maxw=960)

def zoomcam(im, z):
    if z <= 1.001: return im
    return im.transform((W, H), Image.AFFINE, (1 / z, 0, 540 * (1 - 1 / z), 0, 1 / z, 800 * (1 - 1 / z)), resample=Image.BILINEAR)

class Video:
    def __init__(self, spec, meta, total):
        self.spec, self.meta, self.total = spec, meta, total
        self.chrome = Chrome(spec, meta, total)
        starts = {}
        for l in meta: starts.setdefault(l['scene'], l['start'])
        sc = spec['scenes']; self.spans = []
        for i, s in enumerate(sc):
            a = 0.0 if i == 0 else starts.get(i, None)
            if a is None: raise ValueError(f'scene {i} has no narration line')
            b = starts.get(i + 1, total) if i + 1 < len(sc) else total
            self.spans.append((a, b, SCENES[s['type']], dict(s.get('params', {}), _first=(i == 0)), [a + h for h in s.get('hits', [])]))
        self.hits = [(a, .025, 0) for a, *_ in self.spans[1:]]
        for a, b, f, p, hs in self.spans: self.hits += [(h, .05, 18) for h in hs]
    def frame(self, t):
        im = self.chrome.bg.copy(); FD = .25
        for i, (a, b, f, p, _) in enumerate(self.spans):
            last = i == len(self.spans) - 1
            if t < a or (not last and t > b): continue
            ai = 1 if i == 0 else eio((t - a) / FD); ao = 1 if last else eio((b - t) / FD)
            L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); f(L, ImageDraw.Draw(L), max(0, t - a), b - a, p); al = min(ai, ao)
            if al < 1: L.putalpha(L.getchannel('A').point(lambda v: int(v * al)))
            im.paste(L, (0, 70 + int((1 - ai) * 60 - (1 - ao) * 60)), L)
        pz = sum(P * math.exp(-(t - t0) * 7) for t0, P, _ in self.hits if t >= t0)
        im = zoomcam(im, 1.012 + .012 * math.sin(t * .7) + pz)
        ca = sum(16 * math.exp(-(t - t0) * 9) for t0, P, A in self.hits if t >= t0 and A > 0)
        if ca > 1:
            r, g, b = im.split(); im = Image.merge('RGB', (ImageChops.offset(r, int(ca), 0), g, ImageChops.offset(b, -int(ca), 0)))
        sh = sum(A * math.exp(-(t - t0) * 6) * math.sin(t * 70) for t0, P, A in self.hits if t >= t0 and A > 0)
        if abs(sh) > 1: im = ImageChops.offset(im, int(sh), int(sh * .6))
        self.chrome.frame_chrome(im, t)
        return im
