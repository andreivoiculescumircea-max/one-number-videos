# ONE NUMBER video template
1. Edit the narration lines in tts.py (needs the sherpa-onnx Kokoro model: kokoro-multi-lang-v1_0, voice sid=3, speed 1.12). Words missing from lexicon-us-en.txt are skipped; use singular/simple spellings.
2. Run `python3 tts.py` -> voice.wav + meta.json (line timings).
3. Edit SPEC and the scene functions/timings (SC list) in render2.py. Keep: theme 'paper', ticker, caption labels, hard-shadow cards, yellow highlighter.
4. `python3 render2.py paper 0 300 s0.mp4` (repeat for frame ranges), concat with ffmpeg, mux voice (+ optional low boom sfx).
Brand rules: cream #F4EEDC, ink #111, highlight yellow #FFD000, up green #129654, down red #E23442. Fonts: Archivo Black. Never use bright/high-pitched sfx.
