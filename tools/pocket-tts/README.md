# Pocket TTS in the cloud

Runs this library next to a checkout of [pocket-tts](https://github.com/Kikupj/pocket-tts), with Pocket TTS as the voice engine.

- `setup.sh`: run from the folder that holds both checkouts (`lemo-opuscar/` and `pocket-tts/`). Installs this library's core and voice tiers and a CPU-only Pocket TTS venv in `pocket-tts/.venv`. Idempotent; use it as a cloud environment's setup script.
- `tts_pocket.py`: drop-in for `core/tts/tts.py` (same `lines.json` → `<id>.wav` + `dur.json`), run with the Pocket TTS venv:
  `../pocket-tts/.venv/bin/python tools/pocket-tts/tts_pocket.py lines.json out/`
  A line's `voice` is a built-in voice (`alba`, `marius`…), an audio or `.safetensors` path, or a clip name in `$POCKET_VOICES` (default `~/voices`).

Network: the model downloads from Hugging Face (`huggingface.co`, `*.hf.co`). Cloning your own voice clips uses the gated model: accept the terms at https://huggingface.co/kyutai/pocket-tts and set `HF_TOKEN`. Built-in voices work without it.

`ffmpeg` 7+ is still needed for `mux.sh` (Ubuntu 24.04 ships 6.1).
