#!/bin/bash
# ============================================================
# RaspyDarts - Reglages du systeme de la borne
# ============================================================
#
# Les reglages du systeme qui evoluent avec RaspyDarts : lances par l'installation
# (scripts/install_on_pi.sh) et par le jeu a son lancement quand sa version a change
# (include/cupdate.py, apply_system_settings) : une borne deja installee les recoit avec
# la mise a jour, sans reinstaller.
#
#   sudo bash /raspydarts/scripts/reglages_systeme.sh [utilisateur]
#
# Chaque reglage est refait a l'identique : sans effet s'il est deja en place. A la fin,
# la version de RaspyDarts reglee est notee dans /var/lib/raspydarts/reglages-systeme.
#
# ============================================================

set -u

PYDARTS=$(cd "$(dirname "$0")/.." && pwd)
TARGET_USER="${1:-${SUDO_USER:-raspydarts}}"
TARGET_HOME="$(getent passwd "$TARGET_USER" | cut -d: -f6)"
STATE=/var/lib/raspydarts/reglages-systeme

ok()   { printf '  \033[32m[+]\033[0m %s\n' "$1"; }
warn() { printf '  \033[33m[!]\033[0m %s\n' "$1"; }

[ "$(id -u)" -eq 0 ] || { echo "A lancer avec sudo."; exit 1; }
[ -n "$TARGET_HOME" ] && [ -d "$TARGET_HOME" ] || { echo "Utilisateur $TARGET_USER inconnu."; exit 1; }

# ------------------------------------------------------------
# Serveur MQTT ouvert au reseau local
# ------------------------------------------------------------
# Raspy2DMD sur une autre machine se connecte au MQTT de la borne (raspydarts.local) pour
# recevoir ses messages. mosquitto 2 (Trixie) n'ecoute que sur la machine elle-meme si rien
# n'est dit ; mosquitto 1 (Buster) ecoutait sur le reseau, sans mot de passe.
# Une seule ecoute par port : deux fichiers qui declarent « listener 1883 » empechent mosquitto
# de demarrer (plus de LED, demarrage lent). L'installation de Raspy2DMD sur la borne pose deja
# la sienne (raspy2dmd.conf) : la notre n'est alors pas mise (constate le 05/11 sur la 4.6.2)
MQTT_CONF=/etc/mosquitto/conf.d/raspydarts.conf
if [ -d /etc/mosquitto/conf.d ]; then
    NEW_MQTT=$(printf '%s\n' \
        '# RaspyDarts (scripts/reglages_systeme.sh) : ecoute sur le reseau local, sans mot de passe,' \
        '# comme sous Buster : Raspy2DMD sur une autre machine recoit les messages de la borne' \
        'listener 1883' \
        'allow_anonymous true')
    OTHER_LISTENER=$(grep -l -E '^[[:space:]]*listener[[:space:]]+1883([[:space:]]|$)' \
        /etc/mosquitto/mosquitto.conf /etc/mosquitto/conf.d/*.conf 2>/dev/null | grep -v -x "$MQTT_CONF" | head -1)
    BEFORE_MQTT=$(cat "$MQTT_CONF" 2>/dev/null)
    if [ -n "$OTHER_LISTENER" ]; then
        rm -f "$MQTT_CONF"
    else
        printf '%s\n' "$NEW_MQTT" > "$MQTT_CONF"
    fi
    if [ "$(cat "$MQTT_CONF" 2>/dev/null)" != "$BEFORE_MQTT" ] || ! systemctl is-active --quiet mosquitto; then
        systemctl reset-failed mosquitto >/dev/null 2>&1
        systemctl restart mosquitto >/dev/null 2>&1
    fi
    if ! systemctl is-active --quiet mosquitto && [ -f "$MQTT_CONF" ]; then
        # Le serveur MQTT ne demarre pas avec notre ecoute : sans elle (LED d'abord)
        rm -f "$MQTT_CONF"
        systemctl reset-failed mosquitto >/dev/null 2>&1
        systemctl restart mosquitto >/dev/null 2>&1
        warn "mosquitto ne demarrait pas avec $MQTT_CONF : retire"
    elif [ -n "$OTHER_LISTENER" ]; then
        ok "Serveur MQTT ouvert au reseau local (par $OTHER_LISTENER)"
    else
        ok 'Serveur MQTT ouvert au reseau local (Raspy2DMD sur une autre machine)'
    fi
else
    warn 'mosquitto absent : MQTT non ouvert au reseau local'
fi

# ------------------------------------------------------------
# Cable reseau direct vers un autre Raspberry (Raspy2DMD)
# ------------------------------------------------------------
# Sur un cable direct, pas de serveur DHCP : dhcpcd (Bullseye et avant) prenait une adresse de
# secours 169.254.x.x, NetworkManager (Bookworm, Trixie) n'en prend aucune. La borne restait sans
# IPv4 sur ce cable, raspydarts.local ne se resolvait pas et Raspy2DMD ne joignait pas son MQTT
# (constate le 28/11/2026 par le projet Raspy2DMD, qui pose le meme reglage de son cote).
# ipv4.link-local=4 (fallback, NetworkManager 1.52 et plus) : 169.254.x.x seulement si le DHCP ne
# repond pas ; sur une box, rien ne change. Valeur par defaut des profils filaires, y compris
# ceux crees plus tard (cloud-init au premier demarrage d'une carte faite depuis l'image)
# autoconnect-retries-default=0 : essais sans fin. Sur un cable direct, chaque essai DHCP echoue au
# bout de 45 s ; apres 4 echecs (valeur par defaut), NetworkManager bloquait le profil ~5 min 45 et
# retirait l'adresse 169.254 : le DMD coupe 5 min toutes les ~8 min (mesure le 04/12/2026 par le
# projet Raspy2DMD, qui fait de meme). Il ne reste qu'un trou de 1-2 s toutes les 45 s, sans effet
# sur MQTT. Cle globale (section [main], refusee dans [connection-...]) : le Wi-Fi est aussi
# reessaye sans fin au lieu d'etre bloque 5 min
NM_CONF=/etc/NetworkManager/conf.d/raspydarts-cable-direct.conf
if [ -d /etc/NetworkManager/conf.d ] && command -v nmcli >/dev/null 2>&1; then
    NM_VERSION=$(nmcli --version 2>/dev/null | grep -o '[0-9]\+\.[0-9]\+' | head -1)
    NM_MAJOR=${NM_VERSION%%.*}
    NM_MINOR=${NM_VERSION#*.}
    if [ -n "$NM_VERSION" ] && { [ "$NM_MAJOR" -gt 1 ] || { [ "$NM_MAJOR" -eq 1 ] && [ "$NM_MINOR" -ge 52 ]; }; }; then
        NEW_NM=$(printf '%s\n' \
            '# RaspyDarts (scripts/reglages_systeme.sh) : adresse 169.254.x.x sur un cable direct' \
            '# (Raspy2DMD sur un autre Raspberry), seulement quand le DHCP ne repond pas' \
            '[connection-raspydarts-cable-direct]' \
            'match-device=interface-name:eth*;interface-name:end*' \
            'ipv4.link-local=4' \
            '' \
            '[main]' \
            'autoconnect-retries-default=0')
        if [ "$(cat "$NM_CONF" 2>/dev/null)" != "$NEW_NM" ]; then
            printf '%s\n' "$NEW_NM" > "$NM_CONF"
            nmcli general reload conf >/dev/null 2>&1
        fi
        ok 'Cable reseau direct : adresse de secours 169.254.x.x sans DHCP, essais sans fin (Raspy2DMD)'
    else
        warn "NetworkManager ${NM_VERSION:-?} : adresse de secours sur cable direct non reglee (1.52 et plus)"
    fi
fi

# ------------------------------------------------------------
# Mode de l'ecran (affichage gere par le firmware)
# ------------------------------------------------------------
# raspydarts-display (scripts/raspydarts_display.py) : mode natif de preference par son numero
# standard, a l'essai jusqu'a la premiere action sur la borne, sortie HDMI forcee
if [ -f /etc/systemd/system/raspydarts-display.service ]; then
    install -m 755 "$PYDARTS/scripts/raspydarts_display.py" /usr/local/bin/raspydarts-display
    ok "Mode de l'ecran : mode standard d'abord, a l'essai, sortie HDMI forcee"
fi

# ------------------------------------------------------------
# Wi-Fi depose sur la carte SD (wifi.txt ou wpa_supplicant.conf)
# ------------------------------------------------------------
# Sous Trixie, wpa_supplicant.conf a la racine de la carte n'est plus lu (NetworkManager) :
# raspydarts-wifi (scripts/raspydarts_wifi.py) le lit au demarrage, avant NetworkManager, ainsi
# que wifi.txt (ssid=, motdepasse=, pays=), en fait des connexions prioritaires, puis l'efface
install -m 755 "$PYDARTS/scripts/raspydarts_wifi.py" /usr/local/sbin/raspydarts-wifi
cat > /etc/systemd/system/raspydarts-wifi.service <<'EOF'
[Unit]
Description=RaspyDarts : Wi-Fi depose sur la partition de demarrage (wifi.txt, wpa_supplicant.conf)
DefaultDependencies=no
After=local-fs.target systemd-rfkill.service
Before=NetworkManager.service network-pre.target
Wants=network-pre.target

[Service]
Type=oneshot
ExecStart=/usr/bin/python3 /usr/local/sbin/raspydarts-wifi

[Install]
WantedBy=multi-user.target
EOF
systemctl daemon-reload
systemctl enable raspydarts-wifi.service >/dev/null 2>&1 \
    && ok 'Wi-Fi depose sur la carte SD : wifi.txt ou wpa_supplicant.conf' || warn 'Wi-Fi depose sur la carte non active'

# ------------------------------------------------------------
# cloud-init arrete apres le premier demarrage de la carte
# ------------------------------------------------------------
# cloud-init applique au premier demarrage les reglages choisis dans Raspberry Pi Imager
# (utilisateur, Wi-Fi, nom, fuseau). Ensuite, il ne fait plus que relire user-data et remettre le
# nom de la machine et /etc/hosts, mais il est sur le chemin du demarrage : la video d'introduction
# commence 3 s plus tard (mesure le 07/12/2026 sur un Pi 3B+ : 16,9 s au lieu de 19,7 s, menu
# 3 s plus tot). Le reseau n'en depend pas (connexions de NetworkManager, raspydarts-network) ;
# le Wi-Fi depose sur la carte passe par raspydarts-wifi.
# raspydarts-cloudinit pose /etc/cloud/cloud-init.disabled une fois le premier demarrage termine
# (boot-finished) : sur une carte faite depuis l'image, cloud-init a donc tourne une fois avec les
# reglages de Imager. scripts/prepare_image.sh retire ce fichier avant de faire l'image
if command -v cloud-init >/dev/null 2>&1 && [ -d /etc/cloud ]; then
    cat > /etc/systemd/system/raspydarts-cloudinit.service <<'EOF'
[Unit]
Description=RaspyDarts : cloud-init arrete apres le premier demarrage de la carte
After=cloud-final.service
ConditionPathExists=/var/lib/cloud/instance/boot-finished
ConditionPathExists=!/etc/cloud/cloud-init.disabled

[Service]
Type=oneshot
ExecStart=/usr/bin/touch /etc/cloud/cloud-init.disabled

[Install]
WantedBy=cloud-init.target
EOF
    # Demande par cloud-init.target, comme cloud-final, et non par multi-user.target : cloud-final
    # demarre apres multi-user.target, systemd retirait ce service pour casser la boucle (vu le
    # 07/12/2026). reenable : retire le lien de multi-user.target de la premiere version
    systemctl daemon-reload
    if systemctl reenable raspydarts-cloudinit.service >/dev/null 2>&1; then
        # Deja demarree une fois : arrete des le prochain demarrage (attend la fin de cloud-init
        # s'il tourne encore, sans bloquer ce script)
        systemctl start --no-block raspydarts-cloudinit.service >/dev/null 2>&1
        ok 'cloud-init arrete apres le premier demarrage (3 s de moins au demarrage)'
    else
        warn 'cloud-init : arret apres le premier demarrage non active'
    fi
fi

# ------------------------------------------------------------
# Son : sans souffle
# ------------------------------------------------------------
# Le firmware ajoute un leger bruit (dither) au son de la sortie analogique : un souffle
# continu entendu par les testeurs de la 4.6.2 (HDMI et adaptateurs HDMI-VGA, qui sortent le son
# par le jack) ; disable_audio_dither=1 le retire (confirme par un testeur). Pris en compte au
# prochain demarrage du Pi
BOOT_CONFIG=/boot/firmware/config.txt
[ -f "$BOOT_CONFIG" ] || BOOT_CONFIG=/boot/config.txt
if [ -f "$BOOT_CONFIG" ]; then
    if grep -q -E '^[[:space:]]*disable_audio_dither=1' "$BOOT_CONFIG"; then
        ok 'Son sans souffle (deja en place)'
    else
        sed -i -E '/^[[:space:]]*#?[[:space:]]*disable_audio_dither=/d' "$BOOT_CONFIG"
        printf '\n[all]\n# RaspyDarts (scripts/reglages_systeme.sh) : pas de souffle sur la sortie son\ndisable_audio_dither=1\n' >> "$BOOT_CONFIG"
        ok 'Son sans souffle (disable_audio_dither=1, au prochain demarrage)'
    fi
else
    warn 'config.txt introuvable : souffle du son non corrige'
fi

# ------------------------------------------------------------
# Ecran de demarrage : logo qui pulse, pourcentage et ce qui se passe (pix.script)
# ------------------------------------------------------------
# Les messages du systeme sont masques et remplaces par un pourcentage d'avancement et une
# phrase qui change en chemin ; « redemarrage » quand la borne redemarre sous l'image
patch_plymouth_script() {
    sed -i '/^# --- RaspyDarts (debut) ---$/,/^# --- RaspyDarts (fin) ---$/d' "$1"
    cat >> "$1" <<'EOF'
# --- RaspyDarts (debut) ---
fun raspydarts_no_status (text) {
}

# Orientation de l'ecran (include/corientation.py, ecrite par le jeu) : en portrait, le serveur
# graphique tourne l'image du jeu, pas celle du demarrage : elle est tournee ici
global.turn = 0;

# L'ecran tel qu'il est vu
fun view_width () {
	if (global.turn == 90 || global.turn == 270)
		return Window.GetHeight ();
	return Window.GetWidth ();
}

fun view_height () {
	if (global.turn == 90 || global.turn == 270)
		return Window.GetWidth ();
	return Window.GetHeight ();
}

# Une image tournee comme l'ecran. Rotate garde la largeur et la hauteur de l'image (il en
# couperait les bouts) : etiree en carre avant, puis remise a ses proportions
fun turned (image) {
	if (global.turn == 0)
		return image;
	if (global.turn == 180)
		return image.Rotate (Math.Pi);
	width = image.GetWidth ();
	height = image.GetHeight ();
	side = width;
	if (height > side)
		side = height;
	angle = Math.Pi / 2;
	if (global.turn == 270)
		angle = - Math.Pi / 2;
	square = image.Scale (side, side);
	square = square.Rotate (angle);
	return square.Scale (height, width);
}

# Une image a sa place : x, y, le coin en haut a gauche de l'image non tournee sur l'ecran tel
# qu'il est vu
fun place (sprite, image, x, y, z) {
	width = image.GetWidth ();
	height = image.GetHeight ();
	sprite.SetImage (turned (image));
	if (global.turn == 90)
		sprite.SetPosition (Window.GetWidth () - y - height, x, z);
	if (global.turn == 270)
		sprite.SetPosition (y, Window.GetHeight () - x - width, z);
	if (global.turn == 180)
		sprite.SetPosition (Window.GetWidth () - x - width, Window.GetHeight () - y - height, z);
	if (global.turn == 0)
		sprite.SetPosition (x, y, z);
}

Plymouth.SetUpdateStatusFunction (raspydarts_no_status);

progress_sprite = Sprite ();
stage_sprite = Sprite ();
global.progress_last = -1;
global.stage_last = "";
global.stage_fixed = 0;

# Ce qui se passe, selon l'avancement : la phrase du palier atteint
STAGE_PERCENT[0] = 0;  STAGE_TEXT[0] = "Réveil du Raspberry…";
STAGE_PERCENT[1] = 15; STAGE_TEXT[1] = "Affûtage des pointes…";
STAGE_PERCENT[2] = 30; STAGE_TEXT[2] = "Alignement des segments de la cible…";
STAGE_PERCENT[3] = 45; STAGE_TEXT[3] = "Échauffement du bras…";
STAGE_PERCENT[4] = 60; STAGE_TEXT[4] = "Recherche des triples 20…";
STAGE_PERCENT[5] = 75; STAGE_TEXT[5] = "Craie et ardoise en place…";
STAGE_PERCENT[6] = 90; STAGE_TEXT[6] = "Dernier coup d'œil à l'oche…";
STAGE_PERCENT[7] = 100; STAGE_TEXT[7] = "Game on !";
STAGE_COUNT = 8;
REBOOT_TEXT = "Petit tour au vestiaire : redémarrage en cours…";

fun show_stage (text) {
	if (text != global.stage_last) {
		global.stage_last = text;
		stage_image = Image.Text (text, 1, 1, 1, 0.85, "Sans 20");
		place (stage_sprite, stage_image, (view_width () - stage_image.GetWidth ()) / 2, view_height () * 0.93, 10000);
	}
}

fun progress_callback (duration, progress) {
	# duration : les secondes ecoulees depuis le debut du demarrage, l'horloge de la pulsation
	global.boot_seconds = duration;
	pulse ();
	percent = Math.Int (progress * 100);
	if (percent > 100)
		percent = 100;
	# Pendant un redemarrage, ni pourcentage ni palier : la phrase du redemarrage seule
	if (percent != global.progress_last && !global.stage_fixed) {
		global.progress_last = percent;
		progress_image = Image.Text (percent + " %", 1, 1, 1, 1, "Sans Bold 28");
		place (progress_sprite, progress_image, (view_width () - progress_image.GetWidth ()) / 2, view_height () * 0.88, 10000);
		stage = 0;
		for (i = 0; i < STAGE_COUNT; i++)
			if (percent >= STAGE_PERCENT[i])
				stage = i;
		show_stage (STAGE_TEXT[stage]);
	}
}

Plymouth.SetBootProgressFunction (progress_callback);

# Redemarrage : annonce par « plymouth display-message » (raspydarts-reboot-message.service)
# quand l'image de demarrage est encore affichee, ou image relancee pour le redemarrage
fun message_callback (text) {
	global.stage_fixed = 1;
	progress_sprite.SetOpacity (0);
	show_stage (text);
}

Plymouth.SetMessageFunction (message_callback);

if (Plymouth.GetMode () == "reboot") {
	global.stage_fixed = 1;
	show_stage (REBOOT_TEXT);
}

# Logo de RaspyDarts eclaire par derriere : sa lumiere (raspydarts_halo.png) pulse. Images
# faites pour un ecran de 1920 pixels de large (scripts/boot_logo.py), a l'echelle de l'ecran
if (Plymouth.GetMode () != "shutdown") {
	logo_scale = view_width () / 1920;
	logo_image = Image ("raspydarts_logo.png");
	logo_image = logo_image.Scale (logo_image.GetWidth () * logo_scale, logo_image.GetHeight () * logo_scale);
	halo_image = Image ("raspydarts_halo.png");
	halo_image = halo_image.Scale (halo_image.GetWidth () * logo_scale, halo_image.GetHeight () * logo_scale);
	logo_x = (view_width () - logo_image.GetWidth ()) / 2;
	logo_y = view_height () * 0.43 - logo_image.GetHeight () / 2;
	halo_sprite = Sprite ();
	place (halo_sprite, halo_image, logo_x - (halo_image.GetWidth () - logo_image.GetWidth ()) / 2,
	       logo_y - (halo_image.GetHeight () - logo_image.GetHeight ()) / 2, -50);
	logo_sprite = Sprite ();
	place (logo_sprite, logo_image, logo_x, logo_y, -40);
}

# Une pulsation en 2,5 s, calculee sur le temps ecoule et non sur le nombre d'images : le
# Raspberry Pi dessine sans carte graphique pendant que tout demarre, il en saute (compter
# les images faisait monter la lumiere au fil du chargement). 12 niveaux de lumiere : elle
# n'est redessinee que quand son niveau change (une dizaine de fois par seconde)
PULSE_PERIOD = 2.5;
PULSE_LEVELS = 12;
REFRESH_RATE = 15;
global.boot_seconds = 0;
global.pulse_level = -1;

fun pulse () {
	if (halo_sprite) {
		phase = 0.5 - 0.5 * Math.Cos (global.boot_seconds * 2 * Math.Pi / PULSE_PERIOD);
		level = Math.Int (phase * PULSE_LEVELS + 0.5);
		if (level != global.pulse_level) {
			global.pulse_level = level;
			halo_sprite.SetOpacity (0.25 + 0.75 * level / PULSE_LEVELS);
		}
	}
}

# Entre deux avancements du demarrage (qui redonnent l'heure exacte), le temps avance d'un
# appel a l'autre
fun pulse_callback () {
	global.boot_seconds = global.boot_seconds + 1 / REFRESH_RATE;
	pulse ();
}

Plymouth.SetRefreshRate (REFRESH_RATE);
Plymouth.SetRefreshFunction (pulse_callback);
# --- RaspyDarts (fin) ---
EOF
    # L'orientation du serveur graphique (ecrite par include/corientation.py) : l'image tournee pareil
    case "$(sed -n 's/^[[:space:]]*Option[[:space:]]*"Rotate"[[:space:]]*"\([A-Za-z]*\)".*/\1/p' /etc/X11/xorg.conf.d/98-raspydarts-fbdev.conf 2>/dev/null | tail -n 1)" in
        CW|cw) TURN=90 ;;
        UD|ud) TURN=180 ;;
        CCW|ccw) TURN=270 ;;
        *) TURN=0 ;;
    esac
    sed -i "s/^global\.turn = [0-9]*;\$/global.turn = $TURN;/" "$1"
}

THEME=/usr/share/plymouth/themes/pix
PLYMOUTH_CONF=/etc/plymouth/plymouthd.conf
PLYMOUTH_DEFAULTS=/usr/share/plymouth/plymouthd.defaults

# Un Raspberry Pi 4 dont l'affichage est gere par le firmware (aucun pilote KMS dans config.txt ;
# pas /dev/dri : a l'installation, le pilote KMS tourne encore)
pi4_firmware_display () {
    grep -q 'Raspberry Pi 4' /proc/device-tree/model 2>/dev/null \
        && ! grep -q -E '^dtoverlay=vc4-f?kms' /boot/firmware/config.txt /boot/config.txt 2>/dev/null
}

if [ -f "$THEME/pix.script" ] && [ -f "$PYDARTS/images/boot_background.png" ]; then
    BEFORE=$(cat "$THEME/splash.png" "$THEME/pix.script" "$THEME"/raspydarts_*.png "$PLYMOUTH_CONF" "$PLYMOUTH_DEFAULTS" 2>/dev/null | md5sum)
    [ -f "$THEME/splash.png.origine" ] || cp "$THEME/splash.png" "$THEME/splash.png.origine" 2>/dev/null
    install -m 644 "$PYDARTS/images/boot_background.png" "$THEME/splash.png"
    for IMAGE in logo halo; do
        [ -f "$PYDARTS/images/boot_$IMAGE.png" ] && install -m 644 "$PYDARTS/images/boot_$IMAGE.png" "$THEME/raspydarts_$IMAGE.png"
    done
    [ -f "$THEME/pix.script.origine" ] || cp "$THEME/pix.script" "$THEME/pix.script.origine"
    patch_plymouth_script "$THEME/pix.script"
    # Delai d'attente des ecrans laisse a sa valeur au demarrage : raccourci dans plymouthd.conf,
    # l'image n'apparaissait plus (ecran gris, 05/11). Retire s'il a ete mis par une version
    # precedente de ce script
    [ -f "$PLYMOUTH_CONF" ] && sed -i '/^DeviceTimeout=0.5$/d' "$PLYMOUTH_CONF"
    # Sans carte DRM, plymouth ne prend /dev/fb0 qu'apres ce delai : les 8 s d'origine finissaient
    # apres la fin du demarrage, le logo n'etait jamais dessine. 5 s : apres l'arrivee de /dev/fb0
    # (avant elle, ecran gris) et avant la fin du demarrage, mesure sur un Pi 4 ; les autres
    # modeles gardent leur valeur. Dans les valeurs par defaut et non dans plymouthd.conf, qui
    # passerait avant les 0.5 s du message de redemarrage (ci-dessous)
    if pi4_firmware_display && [ -f "$PLYMOUTH_DEFAULTS" ]; then
        sed -i 's/^DeviceTimeout=.*/DeviceTimeout=5/' "$PLYMOUTH_DEFAULTS"
    fi
    # L'image de demarrage est embarquee dans l'initramfs : refait seulement si elle a change
    # (environ une minute sur un Pi 3)
    if [ "$(cat "$THEME/splash.png" "$THEME/pix.script" "$THEME"/raspydarts_*.png "$PLYMOUTH_CONF" "$PLYMOUTH_DEFAULTS" 2>/dev/null | md5sum)" != "$BEFORE" ] \
        && command -v update-initramfs >/dev/null; then
        update-initramfs -u >/dev/null 2>&1 || warn "Reconstruction de l'initramfs echouee : image de demarrage precedente gardee"
    fi
    ok "Ecran de demarrage RaspyDarts : pourcentage d'avancement et ce qui se passe"
else
    warn 'Ecran de demarrage non personnalise (theme plymouth pix ou image absente)'
fi

# Redemarrage annonce sur l'image de demarrage. Quand la borne redemarre, l'arret ne dure que
# 3 s et plymouth-reboot.service ne demarre qu'apres l'arret du serveur graphique, une seconde
# avant la fin : son image n'avait pas le temps de venir (ecran noir, mesure le 05/11). Ce
# service, arrete parmi les premiers, relance plymouth en mode redemarrage s'il a quitte (il
# quitte a la fin du demarrage en laissant son image), annonce le redemarrage et attend 7 s :
# l'image met environ 4,5 s a venir sur un Pi 3 (mesure le 05/11), puis reste lisible
cat > /usr/local/sbin/raspydarts-reboot-message <<'EOF'
#!/bin/sh
# RaspyDarts (scripts/reglages_systeme.sh) : « redemarrage en cours » sur l'image de demarrage
systemctl list-jobs 2>/dev/null | grep -q 'reboot\.target' || exit 0
if ! plymouth --ping; then
    if [ ! -e /dev/dri/card0 ]; then
        # Affichage gere par le firmware (pas de carte DRM) : plymouth attend sinon 8 s une
        # carte DRM avant de prendre /dev/fb0. Valeurs par defaut de /run (effacees a chaque
        # demarrage), lues avant celles de /usr/share
        mkdir -p /run/plymouth
        printf '[Daemon]\nTheme=pix\nDeviceTimeout=0.5\n' > /run/plymouth/plymouthd.defaults
    fi
    plymouthd --mode=reboot --attach-to-session && plymouth show-splash
fi
plymouth display-message --text="Petit tour au vestiaire : redémarrage en cours…"
sleep 7
exit 0
EOF
chmod 755 /usr/local/sbin/raspydarts-reboot-message
cat > /etc/systemd/system/raspydarts-reboot-message.service <<'EOF'
[Unit]
Description=RaspyDarts : redemarrage annonce sur l'image de demarrage
# Dependances par defaut : demarre tard, donc arrete parmi les premiers a l'extinction
After=plymouth-start.service

[Service]
Type=oneshot
RemainAfterExit=yes
ExecStart=/bin/true
ExecStop=/usr/local/sbin/raspydarts-reboot-message
TimeoutStopSec=20
# plymouth relance par le script reste jusqu'au redemarrage : systemd ne l'attend pas
KillMode=process

[Install]
WantedBy=multi-user.target
EOF
# Version precedente : plymouth-reboot.service raccourci (remplace par le service ci-dessus)
rm -f /etc/systemd/system/plymouth-reboot.service.d/raspydarts.conf
rmdir /etc/systemd/system/plymouth-reboot.service.d 2>/dev/null
systemctl daemon-reload
systemctl enable raspydarts-reboot-message.service >/dev/null 2>&1 \
    && ok "Redemarrage annonce sur l'image de demarrage" || warn 'Annonce du redemarrage non activee'

# ------------------------------------------------------------
# Bureau : barre en bas, menu reduit, fichiers caches visibles
# ------------------------------------------------------------
# Raccourci RaspyDarts du menu (et du bureau)
if [ -f "$PYDARTS/desktop/Raspydarts.desktop" ]; then
    mkdir -p /usr/local/share/applications
    { sed "s#/raspydarts/#$PYDARTS/#g; s/^Name=.*/Name=RaspyDarts/" "$PYDARTS/desktop/Raspydarts.desktop"
      grep -q '^Categories=' "$PYDARTS/desktop/Raspydarts.desktop" || echo 'Categories=Game;'; } \
        > /usr/local/share/applications/raspydarts.desktop
    chmod 644 /usr/local/share/applications/raspydarts.desktop
fi

# Menu : RaspyDarts, Chromium, Thonny, les parametres du systeme et « Deconnexion » (qui eteint
# ou redemarre). Le menu de la session (prefixe rpd-) est remplace pour cet utilisateur
# seulement
MENU="$TARGET_HOME/.config/menus/rpd-applications.menu"
mkdir -p "$(dirname "$MENU")"
cat > "$MENU" <<'EOF'
<?xml version="1.0"?>
<!-- RaspyDarts (scripts/reglages_systeme.sh) : menu reduit a ce qui sert sur une borne -->
<Menu>
	<Name>Applications</Name>
	<Directory>rpd-applications.directory</Directory>
	<DefaultAppDirs/>
	<DefaultDirectoryDirs/>
	<Include>
		<Filename>raspydarts.desktop</Filename>
		<Filename>chromium.desktop</Filename>
		<Filename>org.thonny.Thonny.desktop</Filename>
		<Filename>rpcc.desktop</Filename>
		<Filename>pishutdown.desktop</Filename>
	</Include>
	<Layout>
		<Filename>raspydarts.desktop</Filename>
		<Separator/>
		<Filename>chromium.desktop</Filename>
		<Filename>org.thonny.Thonny.desktop</Filename>
		<Separator/>
		<Filename>rpcc.desktop</Filename>
		<Separator/>
		<Filename>pishutdown.desktop</Filename>
	</Layout>
</Menu>
EOF

# Le menu en cache est refait a la prochaine ouverture de session
rm -rf "$TARGET_HOME/.cache/menus"

# Barre des taches en bas de l'ecran
PANEL_CONF="$TARGET_HOME/.config/lxpanel-pi/panels/panel"
if [ ! -f "$PANEL_CONF" ] && [ -f /etc/xdg/lxpanel-pi/panels/panel ]; then
    mkdir -p "$(dirname "$PANEL_CONF")"
    cp /etc/xdg/lxpanel-pi/panels/panel "$PANEL_CONF"
fi
if [ -f "$PANEL_CONF" ]; then
    if grep -q '^ *edge=' "$PANEL_CONF"; then
        sed -i 's/^\( *\)edge=.*/\1edge=bottom/' "$PANEL_CONF"
    else
        sed -i '0,/^Global {/s//Global {\n  edge=bottom/' "$PANEL_CONF"
    fi
    # Lanceurs de la barre (navigateur, fichiers, terminal) designes par leur fichier : le
    # panneau les cherche sinon dans le menu, qui ne les contient plus
    for LAUNCHER in x-www-browser.desktop pcmanfm.desktop x-terminal-emulator.desktop; do
        for DIR in /usr/share/raspi-ui-overrides/applications /usr/share/applications; do
            if [ -f "$DIR/$LAUNCHER" ]; then
                sed -i "s#^\( *\)id=\(.*/\)\?$LAUNCHER\$#\1id=$DIR/$LAUNCHER#" "$PANEL_CONF"
                break
            fi
        done
    done
fi

# Fichiers caches visibles dans le gestionnaire de fichiers (la configuration du jeu est
# dans ~/.raspydarts)
PCMANFM_CONF="$TARGET_HOME/.config/pcmanfm/default/pcmanfm.conf"
mkdir -p "$(dirname "$PCMANFM_CONF")"
[ -f "$PCMANFM_CONF" ] || cp /etc/xdg/pcmanfm/default/pcmanfm.conf "$PCMANFM_CONF" 2>/dev/null || printf '[ui]\n' > "$PCMANFM_CONF"
grep -q '^\[ui\]' "$PCMANFM_CONF" || printf '\n[ui]\n' >> "$PCMANFM_CONF"
if grep -q '^show_hidden=' "$PCMANFM_CONF"; then
    sed -i 's/^show_hidden=.*/show_hidden=1/' "$PCMANFM_CONF"
else
    sed -i '0,/^\[ui\]/s//[ui]\nshow_hidden=1/' "$PCMANFM_CONF"
fi
# Un seul agent d'authentification (polkit) dans le bureau X : lxpolkit (bureau LXDE) et celui de
# MATE (installe par Trixie pour son bureau Wayland, pas exclu de LXDE) demarraient tous les deux ;
# celui qui arrivait second ouvrait une fenetre « An authentication agent already exists for the
# given subject » (constate le 22/12/2026). Celui de MATE est exclu de LXDE par une copie de son
# lanceur dans ~/.config/autostart (prioritaire sur celle du systeme) : il reste pour Wayland
MATE_AGENT=/etc/xdg/autostart/polkit-mate-authentication-agent-1.desktop
if [ -f "$MATE_AGENT" ] && command -v lxpolkit >/dev/null 2>&1; then
    mkdir -p "$TARGET_HOME/.config/autostart"
    MATE_COPY="$TARGET_HOME/.config/autostart/polkit-mate-authentication-agent-1.desktop"
    if grep -q '^NotShowIn=' "$MATE_AGENT"; then
        sed 's/^NotShowIn=.*/NotShowIn=GNOME;KDE;LXDE;/' "$MATE_AGENT" > "$MATE_COPY"
    else
        { cat "$MATE_AGENT"; echo 'NotShowIn=LXDE;'; } > "$MATE_COPY"
    fi
fi
# Fenetre de RealVNC (« VNC Connect ») : elle s'ouvrait parfois d'elle-meme par-dessus le jeu et
# prenait les appuis de l'ecran tactile (constate le 29/12/2026). Elle reste derriere le jeu (elle
# prend encore le clavier, rendu au jeu au premier appui sur l'ecran). Dans la copie de
# l'utilisateur du reglage d'Openbox (~/.config/openbox/rpd-rc.xml, lue avant celle du systeme) :
# pris en compte a la prochaine ouverture de session
OPENBOX_SYSTEM=/etc/xdg/openbox/rpd-rc.xml
OPENBOX_CONF="$TARGET_HOME/.config/openbox/rpd-rc.xml"
if [ ! -f "$OPENBOX_CONF" ] && [ -f "$OPENBOX_SYSTEM" ]; then
    mkdir -p "$(dirname "$OPENBOX_CONF")"
    cp "$OPENBOX_SYSTEM" "$OPENBOX_CONF"
fi
if [ -f "$OPENBOX_CONF" ] && ! grep -q 'realvnc-vncserverui-service' "$OPENBOX_CONF"; then
    if grep -q '^[[:space:]]*</applications>' "$OPENBOX_CONF"; then
        sed -i '0,/^[[:space:]]*<\/applications>/s//  <!-- RaspyDarts : la fenetre de RealVNC derriere le jeu -->\n  <application class="realvnc-vncserverui-service" title="RealVNC Server">\n    <layer>below<\/layer>\n    <focus>no<\/focus>\n  <\/application>\n  <\/applications>/' "$OPENBOX_CONF"
        ok 'Fenetre de RealVNC : derriere le jeu'
    else
        warn 'Openbox : fenetre de RealVNC non reglee (fichier inattendu)'
    fi
fi
chown -R "$TARGET_USER:$TARGET_USER" "$TARGET_HOME/.config"
ok 'Bureau : barre en bas, menu RaspyDarts / Chromium / Thonny / Parametres, fichiers caches visibles'

# Pi 5 : pas de processeur video du firmware ni d'omxplayer ; les videos par mpv (par-dessus le
# jeu sans lui prendre le clavier, include/cvideos.py), ajoute aux bornes deja installees
if grep -q -E 'Raspberry Pi 5|Compute Module 5|Raspberry Pi 500' /proc/device-tree/model 2>/dev/null \
        && ! command -v mpv >/dev/null; then
    if DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends mpv >/dev/null 2>&1; then
        ok 'Pi 5 : videos par mpv'
    else
        warn 'Pi 5 : mpv non installe (connexion Internet ?), videos par VLC'
    fi
fi

# Acces proteges par le QR du compte RaspyHub (include/caccess.py) : le QR lu par zbarimg
if ! command -v zbarimg >/dev/null; then
    if DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends zbar-tools >/dev/null 2>&1; then
        ok 'QR des comptes RaspyHub : lus par zbarimg'
    else
        warn 'zbar-tools non installe (connexion Internet ?) : pas de QR pour les acces proteges'
    fi
fi

# Webcam : enregistree par GStreamer avec le processeur video du Pi (son decodeur Motion-JPEG,
# /dev/video10 : Pi 3, Pi 4), un demi-coeur de moins que ffmpeg qui decode par le processeur
# (include/cgstrecorder.py) ; sans ces paquets, ffmpeg comme avant
if [ -e /dev/video10 ] && v4l2-ctl -d /dev/video10 --list-formats-out 2>/dev/null | grep -q "'MJPG'" \
        && ! python3 -c "import gi; gi.require_version('Gst', '1.0')" 2>/dev/null; then
    if DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends gir1.2-gstreamer-1.0 \
            gir1.2-gst-plugins-base-1.0 gstreamer1.0-plugins-good gstreamer1.0-plugins-bad \
            gstreamer1.0-libav gstreamer1.0-alsa >/dev/null 2>&1; then
        ok 'Webcam : enregistree par GStreamer (processeur video du Pi)'
    else
        warn 'Webcam : GStreamer non installe (connexion Internet ?), enregistree par ffmpeg'
    fi
fi
# Sa reserve de memoire (CMA) : 64 Mo ne suffisent pas (le pilote du codec echouait sans cesse a
# allouer, le Pi s'est fige une fois), aucun echec avec 128. Seulement avec 1 Go de memoire au
# moins (pas un Pi Zero 2 W ni un Pi 3 A+ : 512 Mo, ils gardent ffmpeg), une reserve plus petite
# et aucun reglage CMA a soi dans config.txt. Lue au demarrage : le jeu garde ffmpeg jusque-la
if [ -e /dev/video10 ] && [ -f "$BOOT_CONFIG" ] \
        && [ "$(awk '/^MemTotal:/{print $2}' /proc/meminfo)" -ge 900000 ] \
        && [ "$(awk '/^CmaTotal:/{print $2}' /proc/meminfo)" -lt 120000 ] \
        && ! grep -qE '^[^#]*cma' "$BOOT_CONFIG"; then
    printf '\n[all]\n# RaspyDarts : reserve CMA agrandie (webcam par le processeur video du Pi, GStreamer)\ndtoverlay=cma,cma-128\n' >> "$BOOT_CONFIG"
    # Le jeu propose de redemarrer tout de suite (include/cscreen.py reboot_question), une fois
    # (dans le dossier du jeu qui existe : en creer un ferait changer de dossier une ancienne
    # installation en ~/.pydarts, include/cpaths.py user_dir)
    for DOSSIER_JEU in "$TARGET_HOME/.raspydarts" "$TARGET_HOME/.pydarts"; do
        if [ -d "$DOSSIER_JEU" ]; then
            echo cma > "$DOSSIER_JEU/redemarrage-souhaite"
            chown "$TARGET_USER:$TARGET_USER" "$DOSSIER_JEU/redemarrage-souhaite"
            break
        fi
    done
    ok 'Webcam : reserve CMA de 128 Mo (au prochain demarrage, le jeu propose de redemarrer)'
fi

# ------------------------------------------------------------
# Fond pendant l'ouverture de session, sous la video d'introduction
# ------------------------------------------------------------
# Lance par l'ecran de connexion des que le serveur graphique est pret (il efface l'ecran) : la
# derniere image de la video d'introduction (scripts/Intro.sh), vue si la video finit avant que la
# fenetre du jeu soit la (le fond du bureau s'y voyait) ; sans elle, l'image du bureau. Le meme
# que celui de l'installation (scripts/install_on_pi.sh, write_display_setup_script)
DISPLAY_SETUP=/usr/local/bin/raspydarts-display-setup
if [ -f "$DISPLAY_SETUP" ]; then
    cat > "$DISPLAY_SETUP" <<EOF
#!/bin/sh
# RaspyDarts : le fond pendant l'ouverture de session (scripts/install_on_pi.sh, reglages_systeme.sh)
# Reglage d'ecran d'origine de Raspberry Pi OS
[ -x /usr/share/dispsetup.sh ] && /usr/share/dispsetup.sh
if [ -s $TARGET_HOME/.raspydarts/cache/intro-fin.png ] && command -v omxplayer > /dev/null; then
    feh --no-fehbg --bg-max $TARGET_HOME/.raspydarts/cache/intro-fin.png 2> /dev/null
else
    feh --no-fehbg --bg-fill $PYDARTS/images/background_clear.png 2> /dev/null
fi
# pas de curseur de souris sur l'image (le jeu et le bureau ont le leur)
printf '#define b_width 1\n#define b_height 1\nstatic char b_bits[] = { 0x00 };\n' > /tmp/raspydarts-blank.xbm
xsetroot -cursor /tmp/raspydarts-blank.xbm /tmp/raspydarts-blank.xbm 2> /dev/null
exit 0
EOF
    chmod 755 "$DISPLAY_SETUP"
    ok "Fond de l'ouverture de session : derniere image de la video d'introduction"
fi

# ------------------------------------------------------------
# Configuration deposee sur la carte : verifiee au lancement du jeu
# ------------------------------------------------------------
# raspydarts-boot (scripts/install_on_pi.sh) met a sa place le raspydarts.cfg depose sur la partition
# de demarrage d'une borne sans configuration ; il laisse maintenant raspydarts.cfg.a-verifier, que le
# jeu lit pour montrer « Verifions vos parametres ». Les bornes installees avant : leur script complete
BOOT_SCRIPT=/usr/local/sbin/raspydarts-boot
if [ -f "$BOOT_SCRIPT" ]; then
    if grep -q 'raspydarts.cfg.a-verifier' "$BOOT_SCRIPT"; then
        ok 'Configuration deposee verifiee au lancement (deja en place)'
    elif grep -q -E '^[[:space:]]*mv "\$BOOT/\$CFG" "\$USER_DIR/raspydarts\.cfg"$' "$BOOT_SCRIPT"; then
        sed -i -E 's|^([[:space:]]*)mv "\$BOOT/\$CFG" "\$USER_DIR/raspydarts\.cfg"$|&\n\1: > "$USER_DIR/raspydarts.cfg.a-verifier"|' "$BOOT_SCRIPT"
        ok 'Configuration deposee verifiee au lancement'
    else
        warn 'raspydarts-boot : configuration deposee non verifiee au lancement (script inattendu)'
    fi
fi

# Version reglee : le jeu ne relance ce script qu'a la version suivante
mkdir -p "$(dirname "$STATE")"
head -n 1 "$PYDARTS/VERSION" 2>/dev/null > "$STATE"
