#!/bin/sh
# Installs or repairs the environment for the transcribe skill. Safe to run again.
# Needs a Mac with Apple Silicon and python3. No Homebrew needed: ffmpeg comes as a Python package.
set -e
SKILL_DIR="$(cd "$(dirname "$0")" && pwd)"
VENV="$HOME/.local/share/transcribe/venv"
[ -x "$VENV/bin/python" ] || python3 -m venv "$VENV"
"$VENV/bin/pip" install -q --disable-pip-version-check -U mlx-whisper imageio-ffmpeg
mkdir -p "$HOME/.local/bin"
cat > "$HOME/.local/bin/transcribe" <<WRAP
#!/bin/sh
exec "$VENV/bin/python" -I "$SKILL_DIR/transcribe.py" "\$@"
WRAP
chmod +x "$HOME/.local/bin/transcribe"
echo "OK: the 'transcribe' command is in ~/.local/bin. The models (~3 GB + ~1.6 GB) download on the first transcription."
case ":$PATH:" in *":$HOME/.local/bin:"*) ;; *) echo "Add ~/.local/bin to your PATH, for example: echo 'export PATH=\"\$HOME/.local/bin:\$PATH\"' >> ~/.zshrc" ;; esac
