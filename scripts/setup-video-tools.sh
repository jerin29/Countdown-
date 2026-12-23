#!/usr/bin/env bash
# Reinstalls the video-editing toolchain in a fresh cloud session.
# Usage: bash scripts/setup-video-tools.sh
set -euo pipefail
export UV_TOOL_BIN_DIR=/usr/local/bin

# ffmpeg 7+ (Lemo-Opuscar needs it; Ubuntu ships 6.1). The static build in the
# imageio-ffmpeg wheel on PyPI goes to /usr/local/bin, ahead of the system copy.
tmp=$(mktemp -d)
pip3 download -q --no-deps imageio-ffmpeg -d "$tmp"
python3 -m zipfile -e "$tmp"/imageio_ffmpeg-*.whl "$tmp/whl"
install -m 755 "$(find "$tmp/whl" -name 'ffmpeg-linux-*' -type f | head -1)" /usr/local/bin/ffmpeg
rm -rf "$tmp"

# Video CLIs (HyperFrames, Remotion)
npm install -g hyperframes@latest @remotion/cli@latest

# Download/transcription tools (yt-dlp, OpenAI Whisper + faster-whisper)
uv tool install --upgrade "yt-dlp[default]"
uv tool install --upgrade openai-whisper --with faster-whisper

# earshot (sound for videos). --no-sources takes torch from PyPI, because the
# PyTorch CPU index it asks for is not reachable from every network.
uv tool install --upgrade --no-sources "earshot[mcp] @ git+https://github.com/Leonxlnx/earshot"
# Its two listening models (~1.1 GB, from huggingface.co) download on first use,
# or now with: earshot doctor --fetch

# onetake (Python deps; playwright pinned to match the preinstalled Chromium)
pip3 install --break-system-packages "playwright==1.63.0" numpy scipy Pillow matplotlib opencv-python-headless fonttools brotli

# Lemo-Opuscar: the plugin is enabled in .claude/settings.json; this fetches its
# style library to ~/lemo-opuscar and installs its core packages.
LEMO_SETUP=$(find ~/.claude/plugins -path '*lemo-opuscar/scripts/setup.sh' 2>/dev/null | head -1)
if [ -n "$LEMO_SETUP" ]; then sh "$LEMO_SETUP" && sh "$LEMO_SETUP" deps; fi

# gbro-collage-broll: its shared venv for Gemini video generation
# (also needs GEMINI_API_KEY and an image generator for its stills step)
[ -x ~/hyperframes-projects/.omni-venv/bin/python ] || {
  python3 -m venv ~/hyperframes-projects/.omni-venv
  ~/hyperframes-projects/.omni-venv/bin/python -m pip install --upgrade "google-genai>=2.10.0" "httpx[socks]"
}

# ClaudeAnimationBase (animation-base/): its npm packages
(cd "$(dirname "$0")/../animation-base" && npm install --no-audit --no-fund)

# instagram-agent skills read ~/.claude/instagram (voice.md, swipe.md, log.md):
# keep that folder in the repo so it survives new containers.
REPO=$(cd "$(dirname "$0")/.." && pwd)
mkdir -p ~/.claude && ln -sfn "$REPO/.claude/instagram" ~/.claude/instagram

# Skills (HyperFrames, Remotion, onetake, earshot, real-sound, gbro-collage-broll, ig-*) are committed in .claude/skills,
# so Claude Code loads them automatically from this repo.

ffmpeg -version | head -1; node --version; python3 --version
hyperframes --version; yt-dlp --version; whisper --help | head -1
