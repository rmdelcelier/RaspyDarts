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

# No intro video for this theme (Modifier les écrans > Vidéo d'introduction > Aucune)
if [ -s "$PYDARTS_HOME/$PYDARTS_CFG" ] && [ -f "$PYDARTS_THEME_VIDEOS/intro.none" ]; then
	exit 0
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
	exit 0
fi

# Output of the sound, as the game (include/caudio.py) : PipeWire is not started yet, the card
# is used directly. auto (and usb) : a USB sound card when one is plugged, else HDMI
sound_output() {
	output="`grep '^sound_output:' "$PYDARTS_HOME/$PYDARTS_CFG" 2> /dev/null | cut -d':' -f 2 | tr -d ' \r'`"
	# A USB card with a playback (a webcam is a USB card too, with a microphone only)
	usb=""
	for card in /proc/asound/card[0-9]*; do
		if [ -f "$card/usbid" ] && ls -d "$card"/pcm*p > /dev/null 2>&1; then
			usb="`cat "$card/id"`"
			break
		fi
	done
	case "$output" in
		jack) echo local ;;
		hdmi) echo hdmi ;;
		*) if [ -n "$usb" ]; then echo "alsa:plughw:CARD=$usb"; else echo hdmi; fi ;;
	esac
}

# The volume of the intro : the one of the musics of the games (their intros, sounds/*_intro.ogg,
# include/cscreen.py play_sound : volume of the sounds × their multiplier, 1 at most), its file
# being as loud as them (measured : -8.8 LUFS, the musics -9.1)
setting() {
	grep "^$1:" "$PYDARTS_HOME/$PYDARTS_CFG" 2> /dev/null | head -n 1 | cut -d':' -f 2 | tr -d ' \r'
}
volume="`setting soundvolume`"
multiplier="`setting sound_multiplier`"
millibels="`awk -v v="${volume:-100}" -v m="${multiplier:-100}" 'BEGIN { x = v * m / 10000; if (x > 1) x = 1; if (x <= 0.001) { print -6000; exit } printf "%d", log(x) / log(10) * 2000 }' 2> /dev/null`"
millibels="${millibels:-0}"
gain="`awk -v mb="$millibels" 'BEGIN { printf "%.3f", 10 ^ (mb / 2000) }' 2> /dev/null`"

# The general volume of the output (desktop, Volume général of the USB pads) : the game and its
# musics play through PipeWire, which applies it ; omxplayer plays on the card itself, before
# PipeWire starts : without it, the intro was 15 dB louder than the musics (volume of 40 %). Read
# where WirePlumber keeps it for the next start : the volume of the route of the default output
# (alsa_output.<card>.<profile> -> alsa_card.<card>:output:...), linear (0.064 : -23.9 dB). In
# millibels, 0 if unknown (no PipeWire : a PC, an old system), -6000 if muted
system_millibels() {
	state="${USER_HOME:-/home/pi}/.local/state/wireplumber"
	sink="`sed -n 's/^default\.configured\.audio\.sink=//p' "$state/default-nodes" 2> /dev/null | head -n 1`"
	card="${sink#alsa_output.}"
	card="${card%.*}"
	if [ -z "$sink" ] || [ "$card" = "$sink" ]; then
		echo 0
		return
	fi
	grep -F "alsa_card.$card:output:" "$state/default-routes" 2> /dev/null | grep -F channelVolumes | head -n 1 \
		| awk '{ if ($0 ~ /"mute": *true/) { print -6000; exit }
			v = $0; sub(/.*"channelVolumes": *\[ */, "", v); sub(/[^0-9.].*/, "", v)
			if (v == "") { print 0; exit } v += 0
			if (v <= 0.001) { print -6000; exit } printf "%d\n", log(v) / log(10) * 2000; exit }
			END { if (NR == 0) print 0 }'
}

# The screen turned by the graphic server (portrait, include/corientation.py) : omxplayer draws on
# a layer of the firmware, which is not turned, the video turned as the picture
case "$(sed -n 's/^[[:space:]]*Option[[:space:]]*"Rotate"[[:space:]]*"\([A-Za-z]*\)".*/\1/p' /etc/X11/xorg.conf.d/98-raspydarts-fbdev.conf 2> /dev/null | tail -n 1)" in
	CW|cw) orientation=90 ;;
	UD|ud) orientation=180 ;;
	CCW|ccw) orientation=270 ;;
	*) orientation=0 ;;
esac

# The video ends when the game shows its menu : a video which ends sooner leaves its picture of
# waiting on the screen (the picture of the desktop, include/cscreen.py paint_startup_picture),
# 2.5 s measured on a Pi 3 once the start got faster (cloud-init stopped). Its start delayed by
# what is missing : the latest menu of the 6 last starts (written by the game once its menu is on the
# screen, include/cscreen.py main_menu_drawn ; 38.5 to 43.3 s on the same Pi 3), minus the length of the
# video (measured when it was played before). A start much longer than the others (more than 6 s after
# the shortest : the first one after an update, 51 s for 44 s) is not counted
DURATIONS="$PYDARTS_HOME/cache/intro-durees"
uptime_now() {
	cut -d' ' -f1 /proc/uptime
}
menu_time="$(awk '$1 > 0 && $1 < 120' "$PYDARTS_HOME/cache/menu-demarrage" 2> /dev/null | sort -n | awk 'NR == 1 { first = $1 } $1 <= first + 6 { last = $1 } END { print last }')"
# (the file : a line by video, its length, a tab, its path)
duration="$(awk -F '\t' -v v="$video" '$2 == v { d = $1 } END { print d }' "$DURATIONS" 2> /dev/null)"
# A video never played (a new theme, an update, a video chosen) : the length of its file, + 1 s for
# omxplayer to open it (21.6 s played in 22.9 and 24.0 s) ; without it, no delay : the desktop seen
# 1.5 s at the first start with the intro of Sombre v5. Not kept : the played length replaces it
estimate="$duration"
if [ -z "$estimate" ] && command -v ffprobe > /dev/null 2>&1; then
	estimate="$(ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 "$video" 2> /dev/null \
		| awk '$1 > 0 { printf "%.1f", $1 + 1; exit }')"
fi
delay="$(awk -v m="$menu_time" -v d="$estimate" -v t="$(uptime_now)" 'BEGIN { if (m == "" || d == "") { print 0; exit } x = m - (t + d) + 0.5; if (x < 0) x = 0; if (x > 8) x = 8; printf "%.1f", x }')"
if [ "$delay" != "0" ] && [ "$delay" != "0.0" ]; then
	echo "Intro delayed by $delay s (menu at $menu_time s, video of $estimate s${duration:+ played}${duration:- from its file})" >&2
	sleep "$delay"
fi

# The length of the video, kept for the next start : the shortest seen (omxplayer opens more or
# less slowly as the start loads the Pi : 23.5 to 25.9 s measured for the same video), so that it
# does not end before the menu ; a length far from it (another video under the same name) replaces it
keep_duration() {
	length="$(awk -v a="$1" -v b="$(uptime_now)" -v d="$duration" 'BEGIN { x = b - a; if (d != "" && d < x && x - d < 5) x = d; printf "%.1f", x }')"
	mkdir -p "$PYDARTS_HOME/cache" 2> /dev/null || return
	{ awk -F '\t' -v v="$video" '$2 != v' "$DURATIONS" 2> /dev/null; printf '%s\t%s\n' "$length" "$video"; } > "$DURATIONS.new" \
		&& mv -f "$DURATIONS.new" "$DURATIONS"
	[ "$(id -u)" -eq 0 ] && chown "$(stat -c %u:%g "$PYDARTS_HOME")" "$PYDARTS_HOME/cache" "$DURATIONS" 2> /dev/null
}

# omxplayer only exists on Raspbian Buster
if command -v omxplayer > /dev/null 2>&1; then
	started="`uptime_now`"
	system="`system_millibels`"
	millibels="`awk -v a="$millibels" -v b="${system:-0}" 'BEGIN { x = a + b; if (x < -6000) x = -6000; printf "%d", x }'`"
	echo "Intro at $millibels mB (general volume of the output : ${system:-0} mB)" >&2
	omxplayer --orientation "$orientation" --vol "$millibels" -o "`sound_output`" "$video"
	keep_duration "$started"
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
