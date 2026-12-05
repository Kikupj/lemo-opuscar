"""Pocket TTS voice for Lemo-Opuscar, same interface as core/tts/tts.py:
  <pocket-tts venv>/bin/python tts_pocket.py lines.json out_dir
lines.json = [{"id": ..., "text": ..., "voice": "vhs-cool-guy-voice", "language": "english"}, ...]
  voice: a built-in Pocket TTS voice (alba, marius, ...), a .wav/.mp3/.safetensors path, or the name of a clip
         in $POCKET_VOICES (default ~/voices; .safetensors exports are used first, they load fast). Default: alba.
  language: Pocket TTS model name (default english).
Writes out_dir/<id>.wav (leading/trailing silence trimmed) and out_dir/dur.json, like tts.py.
"""
import json, os, sys
from pathlib import Path
if len(sys.argv) < 3 or sys.argv[1] in ("-h", "--help"):
    print(__doc__); sys.exit(0 if sys.argv[1:2] in (["-h"], ["--help"]) else 2)
import numpy as np, soundfile as sf
from pocket_tts import TTSModel

VOICES = Path(os.environ.get("POCKET_VOICES", Path.home() / "voices")).expanduser()
lines, out = json.load(open(sys.argv[1], encoding="utf-8")), Path(sys.argv[2])

def resolve(v):
    p = Path(v).expanduser()
    if p.suffix and p.exists(): return str(p)
    for ext in (".safetensors", ".wav", ".WAV", ".mp3"):
        if (VOICES / f"{v}{ext}").exists(): return str(VOICES / f"{v}{ext}")
    return v   # built-in voice name (or URL): Pocket TTS resolves it

models, states, dur = {}, {}, {}
out.mkdir(parents=True, exist_ok=True)
for L in lines:
    lang = L.get("language", "english")
    m = models.get(lang) or models.setdefault(lang, TTSModel.load_model(language=lang))
    key = (lang, resolve(L.get("voice") or "alba"))
    if key not in states: states[key] = m.get_state_for_audio_prompt(key[1], truncate=True)
    a = m.generate_audio(states[key], L["text"]).numpy().astype(np.float32).reshape(-1)
    sr = m.sample_rate
    nz = np.where(np.abs(a) > (np.abs(a).max() if len(a) else 0) * .02)[0]
    if len(nz): a = a[max(0, nz[0] - int(.03 * sr)): nz[-1] + int(.08 * sr)]
    else: print("warning: line", L["id"], "is silent", file=sys.stderr)
    sf.write(out / f"{L['id']}.wav", a, sr); dur[L["id"]] = round(len(a) / sr, 3)
    print(L["id"], dur[L["id"]], L["text"])
json.dump(dur, open(out / "dur.json", "w", encoding="utf-8"), indent=1)
