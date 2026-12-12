#!/bin/sh
# Bibliotheque des LED (rpi_ws281x) : la version publiee ne connait pas les Raspberry Pi recents
# (Pi 3 A+ Rev 1.1...) et refuse d'y allumer les LED. Son module est recompile ici avec la liste a
# jour (sources : addons/ws281x, sans Internet). Rien n'est fait si la liste est deja a jour.
# Les cartes SD passent d'un Pi a l'autre : fait sur tous, pas seulement sur ceux qui en ont besoin.
set -e

SOURCES="$(cd "$(dirname "$0")/.." && pwd)/addons/ws281x"
MODULE="$(sudo python3 -c 'import _rpi_ws281x; print(_rpi_ws281x.__file__)')"

# Le dernier modele ajoute a la liste (0xf03115, Pi 4 B 3 Go) est-il dans le module ?
connu() {
    python3 -c "import sys; sys.exit(0 if bytes.fromhex('1531f000') in open(sys.argv[1], 'rb').read() else 1)" "$1"
}

if connu "$MODULE"; then
    exit 0
fi

INCLUDE="$(python3 -c 'import sysconfig; print(sysconfig.get_paths()["include"])')"
if ! command -v gcc >/dev/null 2>&1 || [ ! -f "$INCLUDE/Python.h" ]; then
    sudo DEBIAN_FRONTEND=noninteractive timeout 300 apt-get update -qq || true
    sudo DEBIAN_FRONTEND=noninteractive timeout 600 apt-get install -y -qq gcc libc6-dev python3-dev
fi

TRAVAIL="$(mktemp -d)"
trap 'rm -rf "$TRAVAIL"' EXIT
NOM="$(basename "$MODULE")"
(cd "$SOURCES" && gcc -O2 -w -shared -fPIC -I. -I"$INCLUDE" -o "$TRAVAIL/$NOM" \
    rpi_ws281x_wrap.c lib/dma.c lib/mailbox.c lib/pcm.c lib/pwm.c lib/rpihw.c lib/ws2811.c -lm)

# Essaye avant de remplacer celui en place (pose a cote puis renomme : jamais de module a moitie ecrit)
connu "$TRAVAIL/$NOM"
PYTHONPATH="$TRAVAIL" python3 -c 'import sys, _rpi_ws281x as m; m.ws2811_init; sys.exit(0 if m.__file__.startswith(sys.argv[1]) else 1)' "$TRAVAIL"
sudo install -m 755 -o root -g root "$TRAVAIL/$NOM" "$MODULE.neuf"
sudo mv -f "$MODULE.neuf" "$MODULE"
echo 'Bibliotheque des LED : Raspberry Pi recents ajoutes'
