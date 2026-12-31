# One Number video kit

One command turns a JSON spec into a finished Short (1080x1920, 30 fps, voice, captions, ticker, brand look, sound).

```bash
pip install sherpa-onnx soundfile numpy pillow --break-system-packages
mkdir -p ~/models && cd ~/models && curl -sL -o k.tar.bz2 https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/kokoro-multi-lang-v1_0.tar.bz2 && tar xjf k.tar.bz2
export KOKORO_DIR=~/models/kokoro-multi-lang-v1_0
python3 kit/build.py work/spec.json --check   # words the voice would skip
python3 kit/build.py work/spec.json --sheet   # narration + work/out/sheet.png (look at it!)
python3 kit/build.py work/spec.json           # work/out/<slug>.mp4  (~30 s to render)
```

## Spec

```json
{
 "slug": "2026-12-18-iphone-hours",
 "source": "Sources: Apple price lists, ILO wage data (Dec 2026)",
 "ticker": [["IPHONE 17", "$799"], ["SWISS HOURS", "20"], ["..", ".."]],
 "lines": [ {"scene": 0, "text": "..."}, {"scene": 1, "text": "..."} ],
 "scenes": [ {"type": "hero", "params": {...}, "hits": [2.0]} ]
}
```

- `lines`: the narration, 25-32 s total. Every scene needs at least one line; a scene lasts from its first line to the next scene's first line. Numbers must be written as words ("nine hundred thirty-eight"); build.py refuses digits and any word the voice can't say.
- `hits`: optional seconds-into-scene for a camera punch + low boom (use 1-3 per video, on the big reveals).
- Scene 0 is drawn in its final state from frame 1 (hero now shows its note and stamp there too), so it doubles as the Short's cover: put the hook there.
- Colours: "ink", "up"/"green", "down"/"red", "yellow", "orange", "muted".
- `flag`: list of stripe colours, e.g. [[255,205,0],[0,36,125],[207,20,43]] (horizontal stripes).

## Scene types (params)

| type | what it shows | params |
|---|---|---|
| hero | one big number counting up | kicker, subtitle, flag, value, from, prefix, suffix, decimals, display, unit, color, note, note_at, stamp, stamp_color, stamp_at |
| tiles | digits dropping into black tiles | kicker, flag, subtitle, digits (string, e.g. "3,000,000"), unit, note, color |
| bars | ranking bars (max 8 rows) | title, subtitle, items [{label, value, display, highlight, color}], prefix, suffix, decimals, unit, sort, max_value, good_is_up, top, row_h, font, label_w (label column px, default 250) (for few, chunky rows) |
| line | line chart drawing itself | title, subtitle, points [[label, value], ...], value_prefix, value_suffix, decimals, unit, stamp, stamp_color, stamp_x, stamp_at, color, ymin, label_every, label_below (value label under the dot in the 2nd half, for falling lines), label_idx (pin value labels only on these point indices, e.g. [50, [69, "below"], [70, "above", 160]] (optional 3rd item = x shift px, to clear a steep line): use when only some points are verified-quotable) |
| split | two cards, A vs B | title, subtitle, left/right {label, value, prefix, suffix, decimals, display, sub, color, flag}, verdict, verdict_at |
| stack | two piles of coins or bills (works as cover) | title, subtitle, item ("coin"/"bill"), left/right {label, count (<=40 coins, <=21 bills fit), value_label, color}, note |
| timeline | vertical timeline | title, subtitle, events [{when, text, value, color}] (max 6) |
| reasons | up to 4 numbered cause cards | title, items [str] |
| outro | takeaway word + follow button | word, line, color, button, button_at |
| drop | market quote card: big number counts (up or down), red ▼ badge, sparkline falling off a cliff | kicker, subtitle, label, value, from, prefix, suffix, decimals, display, badge, unit, note, note_at, color, seed |
| board | quote-terminal rows, label left / value flips in right (max 4) | title, subtitle, rows [{label, value, color, sub}], row_h, top, stamp, stamp_color, stamp_at |
| bullion | grid of gold bars (then) vs one partly filled bar (now) | kicker, subtitle, then {label, value_label, count <=100}, now {label, value_label, part 0-1} |
| pricetag | old price tag struck out, new price slams in (works as cover) | title, subtitle, old {label, value, sub}, new {label, value}, swap_at, stamp, stamp_color, stamp_at |
| calendar | tear-off calendar page for one key date | title, subtitle, month, day, year, weekday, stamp, stamp_color, stamp_at, note, note_at |
| underwater | dashed record line, path through a few verified key points with red fill while below it, years-below-record counter, stamp when it climbs back (works as cover) | title, subtitle, record {value, label}, points [{x (year, e.g. 2009.19), value, label, tag}], at [scene-seconds per point, to sync with narration], years, counter_label, stamp, stamp_color, stamp_x, stamp_y, note |
| receipt | shop receipt: up to 12 line items print, dashed rule, big highlighted TOTAL, stamp on the torn edge (works as cover) | title, subtitle, items [[label, value], ...], total_label, total, total_color, stamp, stamp_color, stamp_at, row_h |
| giftgrid | grid of small gift boxes (<=400) filling with a running count, then a big counted total | title, subtitle, count, cols, count_label, value, from, prefix, suffix, decimals, display, unit, note, note_at, color, fill_dur |
| shrink | a banknote whose buying power shrinks: right part fades to a hatched ghost while a counter falls (works as cover) | kicker, subtitle, bill, part (0-1 kept), value, from, prefix, suffix, decimals, display, lost_label, unit, note, note_at, color |
| burgers | what a fixed sum buys: one row per place, label + price left, count tag right, burger icons pop in (works as cover) | title, subtitle, rows [{label, sub, count <=8, value_label, color}] (max 4), top, row_h, icon, row_gap, tag_font, note, note_at, note_y |

New scene types: add a `sc_<name>(L, d, t, dur, p)` function to onenumber.py and register it in SCENES. Keep content between y 280-1320 and x 60-1000 (captions, source line and YouTube buttons are below). Use F(), text(), card(), heronum(), fit() and the colour constants so the brand stays identical.

## Brand rules (do not change)
Cream #F4EEDC paper, ink #111111, yellow #FFD000, green #129654, red #E23442, Archivo Black only. Ticker with ONE NUMBER block on top, black caption label with the spoken word in yellow, hard black offset shadows, yellow highlighter under hero numbers. Sound: voice + up to 3 low booms + very quiet pad. Never chimes, dings or whooshes.
