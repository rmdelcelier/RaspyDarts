#!/bin/bash
set -euo pipefail
[ "$(id -u)" != 0 ] || { echo "Lancer sans sudo"; exit 1; }
base=$(cd "$(dirname "$0")" && pwd)
[ ! -e "$HOME/raspyvoice" ] && [ ! -e "$HOME/.config/raspyvoice" ] && [ ! -e "$HOME/raspyvoice.py" ] || { echo "Installation existante : migration manuelle requise."; exit 1; }
sudo apt-get install -y python3-venv alsa-utils xdotool wget unzip patchelf
python3 -m venv "$HOME/raspyvoice"
"$HOME/raspyvoice/bin/pip" install vosk==0.3.45
if ! "$HOME/raspyvoice/bin/python" -c 'import vosk'; then
    find "$HOME/raspyvoice" -name libvosk.so -exec patchelf --clear-execstack {} \;
    "$HOME/raspyvoice/bin/python" -c 'import vosk'
fi
if [ ! -d "$HOME/vosk-model-small-fr-0.22" ]; then
    tmp=$(mktemp -d)
    trap 'rm -rf "$tmp"' EXIT
    wget -O "$tmp/model.zip" https://alphacephei.com/vosk/models/vosk-model-small-fr-0.22.zip
    unzip -q "$tmp/model.zip" -d "$HOME"
fi
mkdir -p "$HOME/.config/raspyvoice" "$HOME/.config/autostart"
printf '%s\n' '{"enabled":false,"microphone":"default","favorites":{}}' > "$HOME/.config/raspyvoice/commands.json"
cat > "$HOME/.config/autostart/raspyvoice.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=RaspyVoice
Exec="$HOME/raspyvoice/bin/python" "$base/raspyvoice.py"
Terminal=false
EOF
echo 'RaspyVoice installe, desactive par defaut. Reouvrir la session puis activer dans Divers.'
