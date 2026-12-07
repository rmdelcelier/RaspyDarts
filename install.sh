#!/bin/bash
# ==============================================================================
# RaspyDarts - Installation depuis GitHub sur un Raspberry Pi neuf, ou un ordinateur sous Linux
# ==============================================================================
#
# Sur Raspberry Pi OS 13 (Trixie) avec bureau, ou un ordinateur sous Debian / Ubuntu avec
# bureau (pour Autodarts ou une cible USB), depuis le compte qui fera tourner RaspyDarts
# (pas root) :
#
#   curl -fsSL https://raw.githubusercontent.com/rmdelcelier/RaspyDarts/main/install.sh | sudo bash
#
# Options (apres "sudo bash -s --") :
#   --version <ref>   etiquette (_v4.6.8), branche ou commit a installer (defaut : la derniere version)
#   --sans-exemple    ne pas installer la configuration d'exemple (~/.raspydarts)
#   --oui             repondre oui aux confirmations
#   --orientation <o> orientation de l'ecran : paysage, gauche (portrait, ecran tourne vers la
#                     gauche) ou droite (tourne vers la droite) ; sans elle, la question est posee
#
#   curl -fsSL https://raw.githubusercontent.com/rmdelcelier/RaspyDarts/main/install.sh | sudo bash -s -- --oui
#
# Telecharge le code (environ 1 Go) et la configuration d'exemple de la release
# "exemple" (environ 400 Mo), puis lance scripts/install_on_pi.sh sur un Raspberry Pi (le meme
# script que l'installation depuis le poste de developpement, install_raspydarts.ps1), sinon
# scripts/install_on_pc.sh.
#
# Le code : l'archive raspydarts-code.tar.gz jointe a chaque release (git archive du commit de
# la version). Un fichier de release se reprend la ou une coupure du reseau l'a arrete ;
# l'archive d'une branche (codeload) est fabriquee a la volee, sans reprise possible : 1 Go
# d'un seul tenant, coupe sur une connexion instable (retour du 05/12/2026 : deux coupures,
# a 245 puis 360 Mo).
# ==============================================================================

set -u

REPO="rmdelcelier/RaspyDarts"
REF=""    # vide : la derniere version (release "Latest")
WITH_EXAMPLE=1
ASSUME_YES=0
ORIENTATION=""
EXAMPLE_URL="https://github.com/$REPO/releases/download/exemple/raspydarts_example.zip"
CODE_ASSET="raspydarts-code.tar.gz"
# Reprises d'un fichier de release coupe ; essais complets de l'archive d'une branche
RESUMES=30
FULL_TRIES=3
WORK_DIR=/var/tmp/raspydarts-install    # pas /tmp : un tmpfs trop petit pour le code
# Code + exemple telecharges, plus les 4 Go demandes par install_on_pi.sh
MIN_FREE_KB=5600000

die() { printf '\n  \033[31m[ERREUR]\033[0m %s\n\n' "$1"; exit 1; }
ok()  { printf '  \033[32m[+]\033[0m %s\n' "$1"; }
size_mb() { local bytes; bytes=$(stat -c %s "$1" 2>/dev/null) || bytes=0; echo $((bytes / 1048576)); }

# Un fichier de release : repris la ou il s'est arrete (coupure, debit nul pendant 1 min,
# connexion perdue). Arret sur une erreur HTTP (fichier absent), ou apres RESUMES coupures de
# suite sans rien recevoir (une connexion lente qui avance va jusqu'au bout).
fetch_resume() {    # url fichier
    local try=0 status before after
    rm -f "$2"
    while :; do
        before=$(size_mb "$2")
        curl -fL -C - --connect-timeout 30 --speed-limit 1024 --speed-time 60 -o "$2" "$1" && return 0
        status=$?
        [ "$status" -eq 22 ] && return 1
        after=$(size_mb "$2")
        [ "$after" -gt "$before" ] && try=0
        try=$((try + 1))
        [ "$try" -le "$RESUMES" ] || return 1
        printf '  Telechargement coupe (erreur %s) : reprise a %s Mo dans 5 s (%s/%s)...\n' \
            "$status" "$(size_mb "$2")" "$try" "$RESUMES"
        sleep 5
    done
}

# L'archive d'une branche ou d'un commit (codeload) : pas de reprise possible, essais complets
fetch_full() {    # url fichier
    local try=1
    while :; do
        rm -f "$2"
        curl -fL --connect-timeout 30 --speed-limit 1024 --speed-time 60 -o "$2" "$1" && return 0
        [ "$try" -lt "$FULL_TRIES" ] || return 1
        printf '  Telechargement coupe a %s Mo : nouvel essai depuis le debut (%s/%s)...\n' \
            "$(size_mb "$2")" "$((try + 1))" "$FULL_TRIES"
        try=$((try + 1))
        sleep 5
    done
}

# Un fichier de release existe-t-il ? (redirection vers le stockage de GitHub suivie)
exists() { curl -fsIL --connect-timeout 30 -o /dev/null "$1"; }

while [ $# -gt 0 ]; do
    case "$1" in
        --version)      [ $# -ge 2 ] || die "--version : indiquez une etiquette, une branche ou un commit."
                        REF="$2"; shift ;;
        --sans-exemple) WITH_EXAMPLE=0 ;;
        --oui)          ASSUME_YES=1 ;;
        --orientation)  [ $# -ge 2 ] || die "--orientation : paysage, gauche ou droite."
                        ORIENTATION="$2"; shift ;;
        *)              die "Option inconnue : $1" ;;
    esac
    shift
done

printf '\n  \033[36m========================================================\n'
printf '    RaspyDarts - Telechargement depuis GitHub (%s)\n' "${REF:-derniere version}"
printf '  ========================================================\033[0m\n\n'

[ "$(id -u)" -eq 0 ] || die "A lancer avec sudo : curl -fsSL ... | sudo bash"
[ -n "${SUDO_USER:-}" ] && [ "$SUDO_USER" != "root" ] \
    || die "A lancer avec sudo depuis le compte qui fera tourner RaspyDarts, pas en root."
command -v curl >/dev/null || die "curl absent."

mkdir -p "$WORK_DIR" || die "Impossible de creer $WORK_DIR"
FREE_KB=$(df --output=avail -k "$WORK_DIR" | tail -1 | tr -d ' ')
[ "$FREE_KB" -ge "$MIN_FREE_KB" ] \
    || die "Espace libre insuffisant : $((FREE_KB / 1024)) Mo ($((MIN_FREE_KB / 1024)) Mo necessaires)."
trap 'rm -rf "$WORK_DIR"' EXIT

CODE="$WORK_DIR/raspydarts.tar.gz"
printf '  Code de RaspyDarts (environ 1 Go)...\n'
if [ -z "$REF" ]; then
    CODE_URL="https://github.com/$REPO/releases/latest/download/$CODE_ASSET"
else
    CODE_URL="https://github.com/$REPO/releases/download/$REF/$CODE_ASSET"
fi
if exists "$CODE_URL"; then
    fetch_resume "$CODE_URL" "$CODE" \
        || die "Telechargement du code interrompu (connexion a Internet instable ?). Relancez la commande."
else
    # Une branche, un commit, ou une release sans l'archive du code : l'archive fabriquee par GitHub
    BRANCH="${REF:-main}"
    printf '  (pas d archive du code pour %s : archive de GitHub, sans reprise possible)\n' "${REF:-la derniere version}"
    fetch_full "https://codeload.github.com/$REPO/tar.gz/$BRANCH" "$CODE" \
        || die "Telechargement du code echoue : $BRANCH introuvable, ou connexion a Internet instable."
fi
ok "Code telecharge ($(size_mb "$CODE") Mo)"

# Le script d'installation, pris dans le code telecharge (meme version) : celui du Raspberry Pi,
# ou celui d'un autre ordinateur (rien de propre au Raspberry : broches, firmware, omxplayer)
if grep -q 'Raspberry Pi' /proc/device-tree/model 2>/dev/null; then
    INSTALLER=install_on_pi.sh
else
    INSTALLER=install_on_pc.sh
    ok "Pas de Raspberry Pi : installation pour un ordinateur ($(uname -m))"
fi
tar -xzf "$CODE" -C "$WORK_DIR" --wildcards --strip-components=2 "*/scripts/$INSTALLER" \
    && [ -f "$WORK_DIR/$INSTALLER" ] || die "scripts/$INSTALLER absent du code (${REF:-derniere version})."

HOME_ARCHIVE="-"
if [ "$WITH_EXAMPLE" = "1" ]; then
    HOME_ARCHIVE="$WORK_DIR/raspydarts_example.zip"
    printf '\n  Configuration d exemple (environ 400 Mo)...\n'
    fetch_resume "$EXAMPLE_URL" "$HOME_ARCHIVE" \
        || die "Telechargement de l'exemple interrompu (connexion a Internet instable ?). Relancez la commande."
    ok "Exemple telecharge ($(size_mb "$HOME_ARCHIVE") Mo)"
fi

YES=""
[ "$ASSUME_YES" = "1" ] && YES="--yes"
# (l'orientation de l'ecran apres --yes : un ancien script d'installation l'ignore)
EXTRA=()
[ -n "$ORIENTATION" ] && EXTRA=(--orientation "$ORIENTATION")
# Les questions se lisent au clavier : l'entree de ce script est le tuyau de curl
if [ -z "$YES" ] && [ -r /dev/tty ] && : < /dev/tty 2>/dev/null; then
    bash "$WORK_DIR/$INSTALLER" "$CODE" "$HOME_ARCHIVE" --ask "${EXTRA[@]}" < /dev/tty
else
    [ -n "$YES" ] || printf '  (pas de clavier : reponses oui)\n'
    bash "$WORK_DIR/$INSTALLER" "$CODE" "$HOME_ARCHIVE" --yes "${EXTRA[@]}"
fi
