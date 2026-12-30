#!/bin/sh


RASPYDARTS_DIR="$(cd "$(dirname "$0")/.." && pwd)"

if [ "$(id -u)" -eq 0 ]; then
	# Launched by root (rc.local) : configuration is in the home of the owner of the game
	USER_HOME="$(getent passwd "$(stat -c %U "$RASPYDARTS_DIR")" | cut -d: -f6)"
else
	USER_HOME="$HOME"
fi

# ~/.raspydarts and raspydarts.cfg, or ~/.pydarts and pydarts.cfg before the renaming
PYDARTS_HOME="${USER_HOME:-/home/pi}/.raspydarts"
if [ ! -d "$PYDARTS_HOME" -a -d "${USER_HOME:-/home/pi}/.pydarts" ]; then
	PYDARTS_HOME="${USER_HOME:-/home/pi}/.pydarts"
fi
PYDARTS_CFG=raspydarts.cfg
if [ ! -s "$PYDARTS_HOME/$PYDARTS_CFG" ]; then
	PYDARTS_CFG=pydarts.cfg
fi
PYDARTS_VIDEOS="$RASPYDARTS_DIR/videos"
# The name of a theme can have spaces (Porsche V2.0 By ...) : every path is quoted
PYDARTS_THEME="`grep '^colorset:' "$PYDARTS_HOME/$PYDARTS_CFG" 2> /dev/null | head -n 1 | cut -d':' -f 2- | tr -d '\r'`"
PYDARTS_THEME_VIDEOS="$PYDARTS_HOME/themes/$PYDARTS_THEME/videos"

# A video of a folder : intro.mp4 / intro.mkv there, else one of its folder intro (at random)
find_intro() {
	if [ -d "$1" ] && [ `find "$1" -maxdepth 1 -type f \( -name "intro.mp4" -o -name "intro.mkv" \) | wc -l` -ge 1 ]; then
		echo "Find in $1" >&2
		find "$1" -maxdepth 1 -type f \( -name "intro.mp4" -o -name "intro.mkv" \) | shuf -n 1
	elif [ -d "$1/intro" ] && [ `find "$1/intro" -maxdepth 1 -type f \( -name "*.mp4" -o -name "*.mkv" \) | wc -l` -ge 1 ]; then
		echo "Find in $1/intro" >&2
		find "$1/intro" -maxdepth 1 -type f \( -name "*.mp4" -o -name "*.mkv" \) | shuf -n 1
	fi
}

# No intro video : no last picture of one (the background of the session, the window of the game :
# the picture of the desktop, see last_picture below)
no_intro() {
	rm -f "$PYDARTS_HOME/cache/intro-fin.png"
	exit 0
}

# No intro video for this theme (Modifier les écrans > Vidéo d'introduction > Aucune)
if [ -s "$PYDARTS_HOME/$PYDARTS_CFG" ] && [ -f "$PYDARTS_THEME_VIDEOS/intro.none" ]; then
	no_intro
fi

video=""
if [ -s "$PYDARTS_HOME/$PYDARTS_CFG" ]; then
	# A video chosen (Modifier les écrans > Vidéo d'introduction > Choisir une vidéo)
	if [ -f "$PYDARTS_THEME_VIDEOS/intro-perso.mp4" ]; then
		video="$PYDARTS_THEME_VIDEOS/intro-perso.mp4"
	elif [ -f "$PYDARTS_THEME_VIDEOS/intro-perso.mkv" ]; then
		video="$PYDARTS_THEME_VIDEOS/intro-perso.mkv"
	else
		video="`find_intro "$PYDARTS_THEME_VIDEOS"`"
	fi
fi

# Else the one of the user, else the one of the game
if [ "$video" = "" ]; then
	video="`find_intro "$PYDARTS_HOME/videos"`"
fi
if [ "$video" = "" ]; then
	video="`find_intro "$PYDARTS_VIDEOS"`"
fi
if [ "$video" = "" ]; then
	no_intro
fi

# Output of the sound, as the game (include/caudio.py) : PipeWire is not started yet, the card
# is used directly. auto (and usb) : a USB sound card when one is plugged, else HDMI
# HDMI : omxplayer only knows the first port. A Raspberry Pi 4 with its screen on the second one (alone in
# the list of the displays) : the card of its HDMI, which the kernel gives to that port
hdmi_output() {
	tv="`tvservice_path`"
	if [ -n "$tv" ]; then
		displays="`$tv -l 2> /dev/null`"
		case "$displays" in
			*"Number 2,"*) ;;
			*"Number 7,"*)
				card="`sed -n 's/^ *\([0-9]*\) \[.*bcm2835_hdmi.*/\1/p' /proc/asound/cards 2> /dev/null | head -n 1`"
				if [ -n "$card" ]; then echo "alsa:plughw:$card,0"; return; fi
				;;
		esac
	fi
	echo hdmi
}
sound_output() {
	output="`grep '^sound_output:' "$PYDARTS_HOME/$PYDARTS_CFG" 2> /dev/null | cut -d':' -f 2 | tr -d ' \r'`"
	# A USB card with a playback (a webcam is a USB card too, with a microphone only). Given to
	# omxplayer by its number : by its name (plughw:CARD=Device, the id of the C-Media adapters),
	# omxplayer cuts it (« Cannot get card index for Dev ») and never ends, the target of the game
	# stayed ignored as long as the intro « played » (include/cscreen.py intro_is_playing)
	usb=""
	for card in /proc/asound/card[0-9]*; do
		if [ -f "$card/usbid" ] && ls -d "$card"/pcm*p > /dev/null 2>&1; then
			usb="${card##*/card}"
			break
		fi
	done
	case "$output" in
		jack) echo local ;;
		hdmi) hdmi_output ;;
		*) if [ -n "$usb" ]; then echo "alsa:plughw:$usb,0"; else hdmi_output; fi ;;
	esac
}

# The volume of the intro : the one of the musics of the games (their intros, sounds/*_intro.ogg,
# include/cscreen.py play_sound), its file being as loud as them (measured : -8.8 LUFS, the musics -9.1)
setting() {
	grep "^$1:" "$PYDARTS_HOME/$PYDARTS_CFG" 2> /dev/null | head -n 1 | cut -d':' -f 2 | tr -d ' \r'
}
volume="`setting soundvolume`"
# The multiplier of the sounds (sound_multiplier) is in no menu now : the game gave its volume to the intro
# (intro_volume) when it converted its settings (include/csounds.py convert). Before that, the first start
# after an update (sounds_start not written yet), as it was
multiplier="`setting sound_multiplier`"
if [ -n "`setting sounds_start`" ]; then multiplier=100; fi
# A volume of its own for the intro (Personnalisation du jeu > Volume de l'intro, 0-100) : instead of
# the one of the game, still under the volume of the system (below)
intro="`setting intro_volume`"
case "$intro" in
	''|*[!0-9]*) ;;
	*) volume="$intro"; multiplier=100 ;;
esac
millibels="`awk -v v="${volume:-100}" -v m="${multiplier:-100}" 'BEGIN { x = v * m / 10000; if (x > 1) x = 1; if (x <= 0.001) { print -6000; exit } printf "%d", log(x) / log(10) * 2000 }' 2> /dev/null`"
millibels="${millibels:-0}"
gain="`awk -v mb="$millibels" 'BEGIN { printf "%.3f", 10 ^ (mb / 2000) }' 2> /dev/null`"

# The general volume of the output (desktop, Volume général of the USB pads) : the game and its
# musics play through PipeWire, which applies it ; omxplayer plays on the card itself, before
# PipeWire starts : without it, the intro was 15 dB louder than the musics (volume of 40 %). The
# game keeps the output it uses and its volume (include/caudio.py : « hdmi -2387 », millibels) :
# taken only when the intro plays on that output (another one, or not known : 0)
system_millibels() {
	case "$1" in
		local) kind=jack ;;
		hdmi) kind=hdmi ;;
		alsa:plughw:*)
			card="${1#alsa:plughw:}"
			if [ -f "/proc/asound/card${card%%,*}/usbid" ]; then kind=usb; else kind=hdmi; fi
			;;
		*) kind="" ;;
	esac
	read -r kept level < "$PYDARTS_HOME/cache/intro-volume" 2> /dev/null
	if [ -n "$kind" ] && [ "$kept" = "$kind" ] && [ "$level" -eq "$level" ] 2> /dev/null; then
		echo "$level"
	else
		echo 0
	fi
}

# What the intro did, in the logs of the game (sent by F9 > Envoyer mes journaux) : its output,
# its volume, what the screen says of its sound at that moment, what omxplayer says
INTRO_LOG="$RASPYDARTS_DIR/logs/intro.log"
intro_log() {
	echo "$*" >> "$INTRO_LOG" 2> /dev/null
}
tvservice_path() {
	command -v tvservice 2> /dev/null || { [ -x /opt/vc/bin/tvservice ] && echo /opt/vc/bin/tvservice; }
}

# The screen turned by the graphic server (portrait, include/corientation.py) : omxplayer draws on
# a layer of the firmware, which is not turned, the video turned as the picture
case "$(sed -n 's/^[[:space:]]*Option[[:space:]]*"Rotate"[[:space:]]*"\([A-Za-z]*\)".*/\1/p' /etc/X11/xorg.conf.d/98-raspydarts-fbdev.conf 2> /dev/null | tail -n 1)" in
	CW|cw) orientation=90 ;;
	UD|ud) orientation=180 ;;
	CCW|ccw) orientation=270 ;;
	*) orientation=0 ;;
esac

# The last picture of the video, for the game (include/cscreen.py paint_startup_picture) : the
# video starts at once and ends before the menu is ready (on a Pi 3 : 24 s of video from 18 s, the
# menu at 46 to 51 s) ; the window of the game, under the video, shows this picture until its menu,
# the end of the video is not seen (the picture of the desktop was seen there). Made by the game
# once its menu is shown (Intro.sh prepare), for the next starts, kept by video (its path and its
# date) : ffmpeg takes 3 s on a Pi 3 (its start alone : 2.7 s), 14 s while the Pi starts, it
# delayed the video as much. A video without it (just chosen) : the picture of the desktop once.
# Also the background of the session (scripts/reglages_systeme.sh, raspydarts-display-setup)
LAST_PICTURES="$PYDARTS_HOME/cache/intro-fin"
last_picture_of() {
	printf '%s/%s.png' "$LAST_PICTURES" "`printf '%s %s' "$1" "$(stat -c %Y "$1" 2> /dev/null)" | md5sum | cut -c 1-16`"
}
if [ "$1" = "prepare" ]; then
	command -v ffmpeg > /dev/null 2>&1 || exit 0
	# The height of the video on the screen, as omxplayer shows it : fitted to the aspect the HDMI link gives,
	# not to the pixels (include/cintropictures.py pixel_aspect ; a screen of 1024 x 600 given as 15/9 : the
	# picture higher than the video seemed to grow at its end). Another screen : the pictures made again
	pixel=1.0
	if [ "$orientation" = 0 ]; then
		pixel="`cd "$RASPYDARTS_DIR" && python3 -m include.cintropictures 2> /dev/null`"
		[ -n "$pixel" ] || pixel="`cat "$LAST_PICTURES/pixels.txt" 2> /dev/null`"
		[ -n "$pixel" ] || pixel=1.0
	fi
	mkdir -p "$LAST_PICTURES" || exit 0
	if [ "$pixel" != "`cat "$LAST_PICTURES/pixels.txt" 2> /dev/null`" ]; then
		rm -f "$LAST_PICTURES"/*.png
		echo "$pixel" > "$LAST_PICTURES/pixels.txt"
	fi
	# (videos of a folder intro : one at random at each start, all of them made)
	case "$video" in
		*/intro/*) videos="`find "$(dirname "$video")" -maxdepth 1 -type f \( -name "*.mp4" -o -name "*.mkv" \)`" ;;
		*) videos="$video" ;;
	esac
	echo "$videos" | while IFS= read -r one; do
		picture="`last_picture_of "$one"`"
		[ -z "$one" ] || [ -s "$picture" ] && continue
		mkdir -p "$LAST_PICTURES" || exit 0
		ffmpeg -v error -y -threads 1 -sseof -0.1 -i "$one" -an -update 1 -vf "format=rgb24,scale=iw:ih*$pixel" "${picture%.png}.tmp.png" < /dev/null \
			&& [ -s "${picture%.png}.tmp.png" ] && mv -f "${picture%.png}.tmp.png" "$picture"
		rm -f "${picture%.png}.tmp.png"
	done
	exit 0
fi
last_picture() {
	picture="`last_picture_of "$video"`"
	if [ -s "$picture" ]; then
		# (copied only when it changes : the game keeps it in the size of the screen while it is not newer)
		cmp -s "$picture" "$PYDARTS_HOME/cache/intro-fin.png" 2> /dev/null \
			|| cp -f "$picture" "$PYDARTS_HOME/cache/intro-fin.png"
		[ "$(id -u)" -eq 0 ] && chown "$(stat -c %u:%g "$PYDARTS_HOME")" "$PYDARTS_HOME/cache/intro-fin.png" 2> /dev/null
	else
		rm -f "$PYDARTS_HOME/cache/intro-fin.png"
	fi
	# The intro of this start, not seen by the game yet : its window opened after the end of the video (a slow
	# start) shows its last picture too (include/cscreen.py intro_not_followed)
	cp -f /proc/sys/kernel/random/boot_id "$PYDARTS_HOME/cache/intro-boot" 2> /dev/null
	# (kept by older versions, which delayed the video so that it ended with the menu)
	rm -f "$PYDARTS_HOME/cache/menu-demarrage" "$PYDARTS_HOME/cache/intro-durees"
}

# omxplayer only exists on Raspbian Buster
if command -v omxplayer > /dev/null 2>&1; then
	last_picture
	output="`sound_output`"
	system="`system_millibels "$output"`"
	millibels="`awk -v a="$millibels" -v b="${system:-0}" 'BEGIN { x = a + b; if (x < -6000) x = -6000; printf "%d", x }'`"
	echo "Intro at $millibels mB (general volume of the output : ${system:-0} mB)" >&2
	mkdir -p "$RASPYDARTS_DIR/logs" 2> /dev/null
	: > "$INTRO_LOG" 2> /dev/null
	[ "$(id -u)" -eq 0 ] && chown "$(stat -c %u:%g "$RASPYDARTS_DIR")" "$INTRO_LOG" 2> /dev/null
	intro_log "Intro du `date '+%Y-%m-%d %H:%M:%S'` (`cut -d' ' -f1 /proc/uptime` s après l'allumage)"
	intro_log "Vidéo : $video"
	intro_log "Sortie : $output (réglage : `setting sound_output`) ; volume du jeu gardé : `cat "$PYDARTS_HOME/cache/intro-volume" 2> /dev/null`"
	intro_log "Volume : $millibels mB (sons ${volume:-100} %, multiplicateur ${multiplier:-100} %, volume général ${system:-0} mB)"
	tv="`tvservice_path`"
	if [ -n "$tv" ]; then
		intro_log "HDMI : `$tv -s 2>&1`"
		intro_log "Son déclaré par l'écran : `$tv -a 2>&1 | tr '\n' ' '`"
	fi
	intro_log "Cartes son : `cat /proc/asound/cards 2> /dev/null | grep '^ *[0-9]' | tr -s ' ' | tr '\n' ';'`"
	# omxplayer which never ends (a sound card it cannot open, busy...) : the game ignores its target
	# while this script runs. Stopped after the length of the video and a margin (timeout passes the
	# signal on to omxplayer.bin, which the script omxplayer starts)
	timeout 600 omxplayer --orientation "$orientation" --vol "$millibels" -o "$output" "$video" >> "$INTRO_LOG" 2>&1 &
	player=$!
	length="`ffprobe -v error -show_entries format=duration -of csv=p=0 "$video" 2> /dev/null | cut -d'.' -f1`"
	case "$length" in
		''|*[!0-9]*) length=60 ;;
	esac
	limit=$((length + 15))
	waited=0
	while kill -0 $player 2> /dev/null && [ $waited -lt $((limit * 2)) ]; do
		sleep 0.5
		waited=$((waited + 1))
	done
	if kill -0 $player 2> /dev/null; then
		intro_log "omxplayer : toujours là après $limit s, arrêté"
		kill $player 2> /dev/null
	fi
	wait $player
	intro_log "omxplayer : fin (code $?) à `cut -d' ' -f1 /proc/uptime` s"
	# PipeWire, started with the session during the video, leaves out a card busy and does not look
	# at it again : the game found no USB output (its sound on HDMI, none on a VGA screen). Told to
	# look at it again, as when it is plugged (include/caudio.py waits for it)
	case "$output" in
		alsa:plughw:*)
			card="${output#alsa:plughw:}"
			udevadm trigger --action=change "/sys/class/sound/card${card%%,*}" 2> /dev/null
			;;
	esac
elif command -v cvlc > /dev/null 2>&1; then
	# The game starts at the same time : it loads behind the video and goes up to its menu
	# in a hidden window, shown as soon as this script is finished (see intro_is_playing
	# in include/cscreen.py)
	cvlc --play-and-exit --fullscreen --video-on-top --no-video-title-show --no-osd --gain "${gain:-1}" "$video" > /dev/null 2>&1 &
	vlc=$!
	if command -v xdotool > /dev/null 2>&1; then
		# VLC needs some time to close after the end of the video, its window is already
		# gone : the script ends with the window, the menu of the game appears at once.
		# Its existence is watched, not its visibility : it is hidden for a moment when
		# going full screen
		i=0
		while [ $i -lt 100 ] && kill -0 $vlc 2> /dev/null && ! xdotool search --class vlc > /dev/null 2>&1
		do
			sleep 0.1
			i=$((i + 1))
		done
		missing=0
		while kill -0 $vlc 2> /dev/null && [ $missing -lt 2 ]
		do
			if xdotool search --class vlc > /dev/null 2>&1
			then
				missing=0
			else
				missing=$((missing + 1))
			fi
			sleep 0.1
		done
	else
		wait $vlc
	fi
fi
