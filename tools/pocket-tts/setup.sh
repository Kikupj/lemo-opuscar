#!/bin/bash
# Cloud setup for Lemo-Opuscar + Pocket TTS. Runs from the folder that holds both checkouts.
set -e
command -v uv >/dev/null || pip install -q uv
if [ -d lemo-opuscar ]; then
  (cd lemo-opuscar && sh plugin/skills/lemo-opuscar/scripts/setup.sh deps voice)
fi
if [ -d pocket-tts ]; then
  cd pocket-tts
  [ -x .venv/bin/python ] || uv venv --quiet --python 3.12 .venv
  uv pip install --quiet --python .venv/bin/python -e ".[audio]" \
    --extra-index-url https://download.pytorch.org/whl/cpu --index-strategy unsafe-best-match \
    || uv pip install --quiet --python .venv/bin/python -e ".[audio]"
  cd ..
fi
