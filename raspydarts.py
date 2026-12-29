#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
awesome electronic darts' game
"""

################
# Import pyDarts internal classes and load essentials
################

import sys

# Startup time (several seconds on a Raspberry Pi 3 while it starts up) : modules loaded by
# libraries only for features the game does not use. Each library expects them to be
# missing and does without : pygame finds its data files without pkg_resources and has no
# surfarray without numpy, paho-mqtt has no connect_srv() without dns
for _unused in ('pkg_resources', 'numpy', 'dns', 'dns.resolver'):
    sys.modules.setdefault(_unused, None)

# The command line : a game or a favorite launched at once (include/cdirectplay.py) ; --liste and
# --aide printed, then the end (before anything else is loaded)
from include import cmemory
cmemory.tune()
from include import cdirectplay
from include import cavatars
cli_request = cdirectplay.parse(sys.argv[1:])

import datetime
from time import sleep
import os, os.path

# A fullscreen window minimizes itself as soon as it loses the focus : the game would
# disappear each time a video (played in its own window) takes it
os.environ.setdefault('SDL_VIDEO_MINIMIZE_ON_FOCUS_LOSS', '0')

# The screen is sent as it is to the window. By default, recent versions of SDL send it
# through the graphic card : after a change of screen, a strip at the top kept the
# previous picture until the next drawing
os.environ.setdefault('SDL_FRAMEBUFFER_ACCELERATION', '0')
from copy import deepcopy
import random
import re
from subprocess import Popen

### ajout trophee
from include import ctrophies
from include import cerrors
from include import cpower
from include import cimposed

import threading
from threading import Event

try:
    from include import cconfig
    from include import csounds
    from include import cpaths
    from include import clogs
    from include import cevent
    from include import cfiles

    # Starts logger system, it will filter on a config basis
    logs = clogs.Logs()
    # Load config file
    Config = cconfig.Config(logs)
    # Check local config file existance and create if necessary
    Config.check_config_file()
    # Read config file for main configuration and store it in object data storage
    Config.read_file("SectionGlobals")
    # Read hidden default values
    Config.read_file("SectionAdvanced")
    # Read Config file for keys combination : rpi send a key=>it correspond to a hit
    ConfigKeys = Config.read_file("SectionKeys")
    # Read Config file for rpi configuration
    Config_rpi = Config.read_file("Raspberry")
    # Read Config file for rpi Dart Board Pins configuration
    config_leds = Config.read_file("Raspberry_Leds")
    # Read Config file for LED Target configuration
    config_target_leds = Config.read_file("LEDTarget")
    # Read Config file for Favorites
    config_favorites = Config.read_file("Favorites", none='')
    # Read Config file for events
    config_events = Config.read_file("Events")
    # Read Config file for global options
    config_globals = Config.read_file("SectionGlobals")
    # Read Config file for advanced
    config_advanced = Config.read_file("SectionAdvanced")
    # Read inputs
    config_input = Config.read_file("Raspberry_BoardPinsIns")
    # Read outputs
    config_output = Config.read_file("Raspberry_BoardPinsOuts")
    # Read Config file for camera configuration
    config_camera = Config.read_file("Camera")
    Config.read_file("Gallery")

    ####
    # LOAD colorset
    ####
    # A theme made on another one (clair, made on sombre) : the files it does not have, taken from it
    from include import cthemebase
    cthemebase.complete_all(Config.themes_dir, logs)
    # Through get_value : the name of a renamed theme (remi, sombre ; clear, clair) gives the folder which exists
    colorset_theme = Config.get_value('SectionGlobals', 'colorset')
    # For random files
    File = cfiles.Cfile(Config, logs, theme=colorset_theme)
    logs.info(f"Theme dir is {File.theme_dir}")
    logs.info(f"Personnal dir is {Config.user_dir}")
    logs.info(f"Root dir is {Config.root_dir}")
    # Colorset
    config_colorset = Config.get_colorset(Config.user_dir, colorset_theme)
    # Value for segment color exist ?
    colors_values_for_segments = Config.get_values_segment_colors(config_colorset)
    # Shine little dart
    bg_colors_sending = ""
    if colors_values_for_segments:
        bg_colors_sending = "_".join(colors_values_for_segments)
    else:
        bg_colors_sending = ",".join(color for color in [Config.get_value('SectionAdvanced', 'target-bgcolor1'),
                                                         Config.get_value('SectionAdvanced', 'target-bgcolor2'),
                                                         Config.get_value('SectionAdvanced', 'target-bgcolor3')])
    ####

    # Games' options
    for game in config_advanced['game-options-list'].split(','):
        Config.read_file(f"game-{game.replace(' ', '_')}")

    # Update logs system with loglevel set in config
    logs.set_level(Config.get_value('SectionGlobals', 'debuglevel', 0))

    # The drops of voltage of the Raspberry, in the log
    cpower.start(logs)

    #################################
    # Install additional librairies #
    #    Delete script if succeed   #
    #################################
    # Before the client MQTT and the LED servers : it may install the modules they need
    # (paho-mqtt 2). The screen is not shown yet : the log only

    update_lib = f"{cpaths.ROOT_DIR}/scripts/update_lib.sh"
    if os.path.isfile(update_lib):
        logs.info("================================================================")
        logs.info("Install additional librairies\n")
        code_retour = os.system(f"sh {update_lib}")
        if code_retour == 0:
            logs.info("Install additional librairies succeed !\n")
            os.remove(update_lib)
        else:
            # (gardé : nouvel essai au prochain démarrage)
            logs.error(f"Erreur lors de l'exécution du script (code {code_retour})")
        logs.info("================================================================")

    # dispatcher dispatcher
    subsribers = []
    if config_leds['PIN_STRIPLED'] in ('10', '12', '18', '21'):
        subsribers.append('StripLeds')
    if config_leds['PIN_TARGETLED'] in ('10', '12', '18', '21'):
        subsribers.append('TargetLeds')
    if Config.get_value('SectionAdvanced', 'use-dmd'):
        subsribers.append('Dmd')
    if Config.get_value('SectionAdvanced', 'use-matrix'):
        subsribers.append('Matrix')
    if Config.get_value('SectionAdvanced', 'use-other') or Config.get_value('SectionAdvanced', 'use-hue'):
        subsribers.append('Other')

    mqtt_broker = Config.get_value('SectionAdvanced', 'mqtt-broker')
    logs.debug(f"use-dmd option is set to : {Config.get_value('SectionAdvanced', 'use-dmd')}")
    logs.debug(f"use-matrix option is set to : {Config.get_value('SectionAdvanced', 'use-matrix')}")
    logs.debug(f"use-other option is set to : {Config.get_value('SectionAdvanced', 'use-other')}")
    logs.debug(f"mqtt-broker option is set to : {Config.get_value('SectionAdvanced', 'mqtt-broker')}")

    dispatcher = cevent.Event(logs, config_events, subscribers=subsribers, broker=mqtt_broker)

    # For old versions +> write new config file
    logs.debug(f"target segment colors option is set to : {bg_colors_sending}")
    logs.debug(f"target-bgbrightness option is set to : {Config.get_value('SectionAdvanced', 'target-bgbrightness')}")

except Exception as exception:
    print("[FATAL] Unable to load internal first level dependancies or to create basic instances. Your download seems corrupted. Please download raspydarts again.")
    print(f"[FATAL] Error was {exception}")
    exit(1)

#################
# Start Leds servers
#################

from include import cledservers

led_servers = cledservers.LedServers(logs, Config, dispatcher, mqtt_broker, bg_colors_sending)
led_servers.start(config_leds, config_target_leds)

if Config.file_exists and Config.get_value('SectionAdvanced', 'use-hue'):
    logs.debug("Starting Hue Server")
    hue_log = open('logs/Hue.log', "w", 1)
    cmd = ['python3', f'{cpaths.ROOT_DIR}/addons/Hue_Server.py'
            , f'-host={mqtt_broker}'
            , f'{dispatcher.other_topic}']
    p_hue = Popen(cmd, stdout=hue_log)
    dispatcher.other = True
    logs.debug(f"Launched {' '.join(cmd)}")
elif Config.get_value('SectionAdvanced', 'use-other'):
    dispatcher.other = True
else:
    dispatcher.other = False


logs.debug(f"dispatcher.strip_leds is set to {dispatcher.strip_leds}")
logs.debug(f"dispatcher.target_leds is set to {dispatcher.target_leds}")
logs.debug(f"subsribers is set to {subsribers}")

#################
# Welcome
#################
print("############### Welcome to RaspyDarts ########################")
print("#      A Free, Open-Source and Open-Hardware Darts Game      #")
print("#             Please check the website to know more          #")
print("#               {}               #".format(Config.officialwebsite))
print("#                     or check the Wiki                      #")
print("#         {}         #".format(Config.wiki))
print("#            or use --help for available options             #")
print("##############################################################")

########################
# Create various instances of second layer internal classes
########################
# from include import CBluetooth
from include import craspberry
from include import caudio
from include import cdmd
from include import cvideos
from include import cimages
from include import cupdate
from include import cvoice
#from include import cplayer
from include import cscreen
from include import cparcours
from include import cband
from include import clocale
from include import cclient
from include import cnetconnect
from include import caccount
from include import cresult
from include import creplay
from include import cscores
from include import ccamera
from include import cghost
from include import cjournal
from include import craspyhub
from include import cchat
from include import cspectator
from include import clive
from include import cpresence
from include import cgallery
from include import cthemecatalog

# Create locale instance. A borne not configured yet whose wizard was restarted (the orientation of
# the screen) : the language chosen in it (include/cwizard.py)
if not Config.file_exists:
    try:
        from include import cwizard
        if cwizard.chosen_language():
            Config.config['SectionGlobals']['locale'] = cwizard.chosen_language()
    except Exception as error:    # pylint: disable=broad-except
        logs.error(f"Language of the wizard : not read ({error})")
Lang = clocale.Locale(logs, Config)
# Manage display
font = Config.get_value('SectionGlobals', 'font', False)  # Local players
releasedartstime = int(Config.get_value('SectionGlobals', 'releasedartstime'))# Relase darts delay
wait_event_time = int(Config.get_value('SectionGlobals', 'waitevent_time', False))
t_event = Event()

# The I2C bus (GPIO 2 and 3) as the wiring wants it : off if the target or the buttons use
# GPIO 2 or 3, on for a MCP card (applied at the next start, asked once the screen is shown)
try:
    from include import ci2c
    i2c_change = ci2c.follow_wiring(Config, logs)
except Exception as error:    # pylint: disable=broad-except
    logs.error(f"I2C : wiring not checked ({error})")
    i2c_change = None

# The orientation of the screen asked by raspydarts.cfg (made on the site, put on the SD card) given
# to the system : the Raspberry restarts once the screen shows why
try:
    from include import corientation
    rotation_change = corientation.follow(Config, logs)
except Exception as error:    # pylint: disable=broad-except
    logs.error(f"Orientation of the screen : not checked ({error})")
    rotation_change = None

# The compositor of the desktop lets the game draw straight on the screen (picom
# --unredir-if-possible : every frame of the animations shown) : the bornes installed before
try:
    from include import ccompositor
    ccompositor.follow(logs)
except Exception as error:    # pylint: disable=broad-except
    logs.error(f"Compositor : not checked ({error})")

# Manage raspberry gpio
try:
    rpi = craspberry.Craspberry(logs, Config, config_target_leds, dispatcher, t_event=t_event)
    rpi_error = None
except Exception as exception:
    print(f"[ERROR] {exception}")

    rpi_error = exception
    try:
        rpi = craspberry.Craspberry(logs, Config, config_target_leds, dispatcher, t_event=t_event)
    except Exception as exception:
        print(f"[ERROR] {exception}")

        rpi_error = exception

dispatcher.add_rpi(rpi)

# Manage Raspydarts dmd
dmd = cdmd.Cdmd(logs, dispatcher, File)

# Manage Raspydarts Video Player
video_level = int(Config.get_value('SectionGlobals', 'videos'))
volume = int(Config.get_value('SectionGlobals', 'soundvolume'))
try:
    videosound_multiplier = int(Config.get_value('SectionGlobals', 'videosound_multiplier'))
    if videosound_multiplier < 1 or videosound_multiplier > 5:
        raise('not valid multiplier')
    logs.info(f"Video sound multiplier is set to {videosound_multiplier}")
except:
    videosound_multiplier = 1
    logs.error(f"{Config.get_value('SectionGlobals', 'videosound_multiplier')} is not a valid videosound_multiplier(1-5). Back to 1")

# The volumes of the families of sounds : those never set, taken from the settings of before
# (include/csounds.py)
if csounds.convert(Config) and Config.file_exists:
    logs.info("Sounds : volumes of the families taken from the settings of before")
    Config.write_file()

video_player = cvideos.Videos(logs, File, level=video_level, volume=volume, multiplier=videosound_multiplier)
# (the videos of the game at the volume of their family of sounds, Paramétrage du jeu > Son)
video_player.set_volume(volume, csounds.volume(Config, 'videos') / 100)
image_player = cimages.Images(logs, File, level=video_level)

#display = cscreen.Screen(Config, logs, File, Lang, rpi, dmd, video_player, Font=font, wait_event_time=wait_event_time, t_event=t_event)
display = cscreen.Screen(Config, logs, File, Lang, rpi, dmd, video_player, image_player, Font=font, wait_event_time=wait_event_time)

image_player.set_display(display)

def settings_ahead():
    '''
    What Paramétrage du jeu asks the system (the modes of the screen, the Wi-Fi), asked once
    while the menu shows : the screen opens at once
    '''
    try:
        display.screen_modes()
        from include import cwifi   # pylint: disable=import-outside-toplevel
        cwifi.device()
    except Exception as error:     # pylint: disable=broad-except
        logs.log('WARNING', f"Settings asked ahead : {error}")
threading.Thread(target=settings_ahead, daemon=True).start()

rpi.set_play_sound(display.play_sound)
rpi.set_send_insult(dmd.send_insult)

if rpi_error is not None:
    display.show()
    display.mcp_error(rpi_error)

if i2c_change is not None:
    display.show()
    display.i2c_restart_question(*i2c_change)

if rotation_change is not None:
    display.show()
    display.rotation_restart(*rotation_change)

# Manage Webcam USB
camera = ccamera.Camera(Config, display, logs)
# RaspyHub : presence of the players linked and their messages told (a thread of its own)
cpresence.start(Lang.translate, logs, Config)
# Gallery of the memories on the local network : its own service, kept when the game stops
cgallery.ensure_running(logs)

# Client of Master Server
NetMasterClient = cclient.MasterClient(logs)
# v1.2 SQlite score storage
scores = cscores.Scores(Config, logs)

#####################
# Update librairies #
#####################

if not Config.file_exists and False:
    logs.info("================================================================")
    logs.info("Updating librairies\n")
    display.message(['Updating_librairies'], 0, None, 'middle')
    cmd = f'{cpaths.ROOT_DIR}/scripts/update_tool.sh'
    os.system(cmd)
    logs.info("================================================================")

# Output of the sound : HDMI, jack, USB sound card or automatic (in a thread : PipeWire may come
# after the game)
caudio.apply(Config.get_value('SectionGlobals', 'sound_output', False) or 'auto', logs)

##############
# AUTO UPDATE
##############
game_type = None

display.init_colorset()

version = cupdate.get_version(logs)
# After an update (the game restarted) : the settings of the system of the new version
cupdate.apply_system_settings(logs, version)
# The page Paramétrage of the themes still as delivered : 4 columns, with LED des boutons
from include import cmenus as cmenus_migration
cmenus_migration.migrate_settings_page(logs, os.path.join(cpaths.user_dir(), 'themes'))
# Banque de prénoms in Mes joueurs : its button taken off Paramètres, the others moved up
cmenus_migration.migrate_miscellaneous_page(logs, os.path.join(cpaths.user_dir(), 'themes'))
# The menus read again (they may have been read before, for the screen of the start)
display.menus_read = None

def update_progress(key, unit=''):
    '''
    Progress of the download (unit 'Mo' : bytes shown in Mo) or of the installation of an
    update, under its message : drawn again only when the figure shown changes
    '''
    shown = [None]
    def progress(done, total):
        if unit == 'Mo':
            figure = f"{done * 100 // total} % ({done / 1048576:.0f} / {total / 1048576:.0f} Mo)" if total \
                else f"{done / 1048576:.0f} Mo"
        else:
            # The files installed : a percentage (« 1 / 327 » did not tell how far it was)
            figure = f"{done * 100 // total} %" if total else f"{done}"
        if figure != shown[0]:
            shown[0] = figure
            display.message([f"{Lang.translate(key)} {figure}"], 0, None, 'middle')
    return progress


# An update downloaded in the background (Mise à jour prête : Demander) : installed now,
# before the game loads anything, then the game started again
pending_update = cupdate.load_pending(logs, version)
if pending_update is not None:
    display.message(['updating'], 0, None, 'middle')
    new_version = cupdate.apply_update(logs, pending_update, update_progress('updating'))
    cupdate.clear_pending()
    if new_version is None:
        display.message(['update-failed'], 1500, None, 'middle')
        logs.error("Update waiting : failed")
    else:
        display.message([Lang.translate('Version {version} installée').format(version=new_version), 'restarting'], 1000, 'middle', bg_color='menu-ok')
        version = new_version
        game_type = 'restart'
        logs.info("Update waiting : done")
elif Config.get_value('SectionGlobals', 'check_for_updates', False):
    # In the background : the menu without waiting for the network, asked there once known
    display.start_update_check(version)


def send_stats(*args, **kwargs):
    ''' Statistics of a game, unless refused (Paramètres > Personnalisation > Général) '''
    if Config.get_value('SectionGlobals', 'send_stats', False, None) is not False:
        cupdate.send_infos(logs, *args, **kwargs)


# The borne linked to RaspyHub : the games of its linked players not sent yet (the network down after
# the last game), in the background
craspyhub.send_games_later(version, logs)

# A new version of the theme in use, given with RaspyDarts (Sombre) : asked by the main menu too
if pending_update is None and cthemecatalog.offer_due(display):
    cthemecatalog.start_offer(display)

##############
# INIT
##############

# Strip and target lit out of games (option idle_light) : the colour of each (off : off,
# origin : the colours of the segments)
idle_light_on = bool(Config.get_value('SectionGlobals', 'idle_light'))
idle_strip_color = Config.get_value('SectionGlobals', 'idle_strip_color') or 'white'
idle_target_color = Config.get_value('SectionGlobals', 'idle_target_color') or 'origin'
idle_light_lit = False


def idle_animation(color, target):
    '''
    Animation of the light out of games of a device for this colour option
    '''
    if color == 'off':
        return 'off'
    if color == 'origin' and target:
        return 'Background'
    return f"Light,1,{color},0"


def idle_light(on):
    '''
    Light of the strip and of the target out of games (option idle_light) : on in the menus,
    without the animations of the events (menu, wait...) ; off in a game, in the setup
    screens (LEDs tested one by one) and when leaving. The LED servers keep it (and come back
    to it after an animation tried in the screen of the animations)
    '''
    global idle_light_lit
    if on and idle_light_on:
        dispatcher.quiet = True
        dispatcher.base(target=idle_animation(idle_target_color, True), strip=idle_animation(idle_strip_color, False))
        idle_light_lit = True
    elif idle_light_lit:
        dispatcher.quiet = False
        dispatcher.base(None, None)
        dispatcher.publish('off', limit=['TARGET', 'STRIP', 'OTHER'])
        idle_light_lit = False


# Give translations to object rpi
dispatcher.publish('off', limit=['TARGET', 'STRIP', 'OTHER'])
# The light out of games at once (the animation of the start is then not played)
idle_light(True)
dispatcher.publish('launch', limit=['TARGET', 'STRIP', 'OTHER', 'LIGHT', 'STROBE'])

# Beautiful intro screen
if game_type != 'restart' and rpi_error is None:
    if bool(config_advanced['launch-game-celebration']):
        rpi.light_toys(['LIGHT_CELEBRATION'])
    dmd.send_text(Lang.translate('Welcome'))
    #display.nice_shot(Lang.translate('Welcome'))
    rpi.light_toys(['LIGHT_CELEBRATION'], False)

# If exists, display version's changelog : not just before the restart which follows an update,
# the new version shows it once restarted
if game_type != 'restart':
    display.display_changelog(version)

# Sound volume
if volume:
    display.sound_volume = volume

# Sys requirements check
python_version = f"{sys.version_info[0]}.{sys.version_info[1]}"
if python_version not in Config.supported_python_versions:
    logs.warning(f"Your version of python {python_version} is not known as raspydarts compatible.")
    logs.warning(f"Please execute raspydarts with one of this version of python : {Config.supported_python_versions}.")

# Verbosity
debuglevel = int(Config.get_value('SectionGlobals', 'debuglevel'))
if debuglevel >= 1 and debuglevel <= 4:
    logs.update_facility(debuglevel)

####################
# Calibration Wizard
####################

if not Config.file_exists:
    logs.debug("Launching raspberry input wizard")

    config_done = False
    cancel = 0
    display.show()
    while not config_done:
        if cancel > 2:
            logs.debug("Configuration canceled by user")
            sys.exit(0)

        cancel += 1
        # Display first use wizard
        config_done = display.get_rpi_config()

    game_type = 'restart'

elif (deposit := Config.deposit_changes()) is not None:
    # Configuration put on the SD card while there was one : its new values, or nothing
    if not deposit:
        logs.info("Deposited configuration identical : removed")
        Config.drop_deposit()
    else:
        display.show()
        taken = display.deposit_menu(deposit)
        if taken:
            Config.apply_deposit(deposit)
            display.message([f"{display.lang.translate('config-restart')}"], 2500, None, 'middle', 'big')
            game_type = 'restart'
        elif taken is False:
            logs.info("Deposited configuration refused : removed")
            Config.drop_deposit()

if game_type != 'restart' and Config.file_exists and Config.checks_done() is not None:
    # A configuration put on the SD card : each of its settings checked, changed if needed (the game
    # started again after a change : the screen back, with the lines checked already)
    logs.info("Configuration put on the SD card : Vérifions vos paramètres")
    display.show()
    # (its LED changed : the servers of the LED started again with them, the game goes on)
    display.led_servers = led_servers
    if display.check_settings():
        game_type = 'restart'
    config_leds = Config.read_file("Raspberry_Leds")
    config_target_leds = Config.read_file("LEDTarget")

if game_type != 'restart' and Config.file_exists and display.calibration_needed():
    # Configuration made without the target (page of the web site, target of no known
    # model) : only its segments are asked
    logs.info("No segment of the target calibrated : calibration")
    display.show()
    if display.calibration_only():
        game_type = 'restart'

#####################
# Init some vars
#####################
match_qty = 0  # Count number of matches

# Init vars according to Customization, config else
#solo = int(Config.get_value('SectionGlobals', 'solo'))
# The music at the start of each turn (option nextplayer_music)
nextplayer_music = display.sound_share('next') > 0
print_dartstroke = bool(Config.get_value('SectionGlobals', 'print_dartstroke'))
dmd_player_color = bool(Config.get_value('SectionGlobals', 'dmd_player_color', False))
light_target = bool(Config.get_value('SectionGlobals', 'light_target'))
light_strip = bool(Config.get_value('SectionGlobals', 'light_strip'))
illumination_mode = bool(Config.get_value('SectionGlobals', 'illumination_mode'))
illumination_color = Config.get_value('SectionGlobals', 'illumination_color')
pnj_time = int(Config.get_value('SectionGlobals', 'pnj_time'))
sound_duration = int(Config.get_value('SectionGlobals', 'nextplayer_sound_duration'))
try:
    competition_mode = bool(Config.get_value('SectionGlobals', 'competition_mode'))
except:
    competition_mode = False
# The game in progress counted in the statistics (Statistiques on the screen of the players)
game_counted = True

#logs.debug(f"Solo option is set to : {solo}s")
logs.debug(f"print_dartstroke option is set to : {print_dartstroke}")
logs.debug(f"light_target option is set to : {light_target}")
logs.debug(f"light_strip option is set to : {light_strip}")
logs.debug(f"illumination_mode option is set to : {illumination_mode}")
logs.debug(f"illumination color option is set to : {illumination_color}")
logs.debug(f"idle_light option is set to : {idle_light_on} (strip {idle_strip_color}, target {idle_target_color})")
logs.debug(f"pnj_time option is set to : {pnj_time}ms")
logs.debug(f"nextplayer_sound_duration option is set to : {sound_duration}ms")
logs.debug(f"wait_event_time option is set to : {wait_event_time}ms")

stats_screen = False  # Return value of Stats Screen (start again a new game with same parameters)
netgamename = Config.get_value('SectionAdvanced', 'netgamename', False)  # Game Name

if game_type != 'restart':
    game_type = 'local'

# Mes joueurs (include/cplayersdata.py) : the favorites among the players of the borne, the robots
# and the ghosts taken off the lists (both lists of before put together once)
try:
    from include import cplayersdata
    if cplayersdata.normalize(Config):
        logs.info("Players : favorites and bank of firstnames put together (Mes joueurs)")
except Exception as error:    # pylint: disable=broad-except
    logs.error(f"Players : lists not put together ({error})")
local_players = Config.get_value('Favorites', 'firstnames', False, None, split=',')
# The players of the local games while an online game uses the identity of the account (None : none
# kept aside)
local_before_network = None
players_bank = Config.get_value('SectionAdvanced', 'localplayers', False, split=',')         # Local players
selected_game = Config.get_value('SectionAdvanced', 'selectedgame', False, 'None')            # Selected game
favorite_options = None    # Options of a favorite whose players are chosen at its launch
# Direct launch, at this start only : the command line, else Personnalisation du jeu > Lancement
# direct (its game or favorite, with Joueurs favoris), else the settings of before
# (SectionAdvanced : directplay with prefered_game, or selectedgame)
start_request = cli_request
if start_request is None and bool(Config.get_value('SectionGlobals', 'direct_play', False, False)):
    start_request = cdirectplay.from_setting(Config.get_value('SectionGlobals', 'direct_play_game', False, ''), local_players)
if start_request is None and str(Config.get_value('SectionAdvanced', 'directplay', False, False)) in ('True', '1'):
    old_game = Config.get_value('SectionAdvanced', 'prefered_game', False, '') or \
        Config.get_value('SectionAdvanced', 'selectedgame', False, '')
    if old_game and str(old_game) not in ('False', 'None'):
        start_request = {'game': str(old_game), 'players': local_players, 'options': {}}
# A game of the direct launch : (launch, players), taken by the block FAVORITE of the menus
pending_launch = None
direct_play = False
pref_fun_game = Config.get_value('SectionAdvanced', 'preferedfungame', False, None)
pref_classic_game = Config.get_value('SectionAdvanced', 'preferedclassicgame', False, None)
pref_sport_game = Config.get_value('SectionAdvanced', 'preferedsportgame', False, None)
pref_category = Config.get_value('SectionAdvanced', 'preferedcategory', False, None)
nb_sets = int(Config.get_value('SectionAdvanced', 'nb_sets', False, None))

favorites_players = Config.get_value('Favorites', 'firstnames', False, split=',')

logs.debug(f"firstnames option is set to : {local_players}")
logs.debug(f"localplayers option is set to : {players_bank}")
logs.debug(f"local_players option is set to : {local_players}")
logs.debug(f"selected_game option is set to : {selected_game}")
logs.debug(f"direct launch : {start_request}")
logs.debug(f"pref_fun_game option is set to : {pref_fun_game}")
logs.debug(f"pref_sport_game option is set to : {pref_sport_game}")
logs.debug(f"pref_classic_game option is set to : {pref_classic_game}")
logs.debug(f"pref_category option is set to : {pref_category}")

# The music between the players (next_player) : its channel while it plays, faded out in this
# time (ms) by the first dart of the next player
next_music = None
NEXT_MUSIC_FADE = 800
# « Joueur suivant » this long at most (s) : waited for before the name ; longer, a music, said over it
NEXT_VOICE_LONGEST = 4
# Then this pause (s) before the name
NEXT_VOICE_PAUSE = 0.3
# What a dart of a game waits for, besides the keys of the configuration (SectionKeys) : the others are ignored
PLAYED_KEYS = ('MISS', 'PLAYERBUTTONFIRST', 'PLAYERBUTTON', 'BTN_NEXTPLAYER', 'JOKER', 'DEBUG',
               'BTN_BACK', 'BACKUPBUTTON')
# « Joueur suivant » while it is said (a channel), see NEXT_VOICE_LONGEST
next_voice = None
# The sound of the last dart of a turn (a missed volley mocked) still playing when the turn ends :
# not waited for, faded out by the first dart of the next player (or by the music or the
# announcement of the next player)
turn_end_sound = None

if game_type not in ('restart', 'quit', 'shutdown'):

    # The lists of games ; their logos made once the main menu is shown, while it waits (made
    # here, they took 3 s on a Pi 3 after the intro video : see Screen.plan_logos). Nothing shown
    # meanwhile : the end of the intro video, then the main menu (see Screen.paint_startup_picture)
    display.plan_logos(config_favorites['games'])
    display.show()

    if pref_category is None:
        category = 'classic'
    else:
        category = pref_category

######################
######## SOFTWARE LOOP
######################

versionGame = ''

def match_presence(playing=False):
    '''
    Online game of this borne, as the other players see it : playing or not
    '''
    try:
        # (each borne of the room says it : the server gives the emotes to those which are playing)
        online = bool(playing and net_status is not None and game_type in ('netcreate', 'netjoin'))
        cchat.set_game_activity(display, online,
                                room=netgamename if online else '',
                                game=Game if online else '',
                                server=f'{servername}:{serverport}' if online else '',
                                players=[player.name for player in players] if online else ())
        display.emotes.play(online)
        if not online:
            # RaspyHub (« En direct ») : the game left
            clive.leave()
        # RaspyHub : the players of this borne at the borne (kept after the game until the next
        # one) and the game played, for their friends
        if playing:
            cpresence.set_players([player.name for player in players if player.name not in display.remote_players])
            cpresence.set_game(Game, online)
        else:
            cpresence.set_game(None)
        if online:
            # (until the room is left : on the screen of the winner too)
            display.medias.play(True)
    except Exception as error:
        logs.error(f"Spectators : presence not sent ({error})")

def publish_match():
    '''
    Online game : its state for the spectators (no network here). The salon of the server of the
    games : from the borne which created the game ; RaspyHub (« En direct ») : from each borne,
    with the uid of its own players
    '''
    global spectators_error
    if net_status not in ('YOUAREMASTER', 'YOUARESLAVE') or game_type not in ('netcreate', 'netjoin'):
        return
    try:
        state = cspectator.snapshot(game, players, netgamename, f'{servername}:{serverport}',
                                    actual_round, actual_player, Set + 1, nb_sets)
        if state is None:
            return
        if net_status == 'YOUAREMASTER':
            cspectator.publish(display, state)
        clive.publish(dict(state, game=Game), [player.name for player in players
                                               if player.name not in display.remote_players], logs)
    except Exception as error:
        # Once : this is called at each dart
        if not spectators_error:
            logs.error(f"Spectators : state of the match not sent ({error})")
            spectators_error = True

spectators_error = False

# The game is loaded : show its window, hidden if the intro video was playing
display.show()

# The colour of the players who have left an online game
GONE_COLOR = (95, 95, 100)

def grey_left():
    '''
    The players of an online game who have left : in grey
    '''
    for player in players:
        if player.name in display.left_players:
            player.init_color(GONE_COLOR)

def new_left():
    '''
    Players have left the online game, not said yet
    '''
    return net_client is not None and (net_client.over or any(name not in display.left_players for name in net_client.left))

def left_text(names):
    return Lang.translate('online-left-one' if len(names) < 2 else 'online-left-many').replace('{name}', ', '.join(names))

def say_left():
    '''
    Those who have just left the online game : in grey, and said. True : nobody left to play with, the game ends
    '''
    new = [name for name in net_client.left if name not in display.left_players]
    display.left_players.update(new)
    display.left_last = new or display.left_last
    grey_left()
    if new:
        logs.info(f"Online game : {', '.join(new)} gone, {'it ends' if net_client.over else 'it goes on'}")
    if new and not net_client.over:
        dmd.send_text(left_text(new))
        display.message([left_text(new)], 1500, None, 'middle', 'big')
    return net_client.over

def remote_wait(name):
    '''
    While the dart of a remote player is waited for (Client.wait_someone_play, idle) : the game can be
    left as during a local turn, and after one minute the screen says who is waited for, and the time
    left before the game stops
    '''
    said = [0]

    def board():
        global ClickZones
        ClickZones = game.refresh_game_screen(players, actual_round, game.max_round, game.nb_darts - player_launch + 1,
                            game.nb_darts, game.logo, game.headers, actual_player, OnScreenButtons=config_globals['onscreenbuttons'],
                            Set=Set, MaxSet=nb_sets)

    def idle(waited):
        if net_client.left and new_left():
            say_left()
            board()
            said[0] = 0
        # (the darts of this borne are read too, and forgotten : it is not its turn)
        key = rpi.listen_inputs([], ['GAMEBUTTON', 'VOLUME-UP', 'VOLUME-DOWN', 'VOLUME-MUTE', 'single-click', 'escape'],
                                context='game', timeout=100)
        if key and ClickZones:
            key = display.is_clicked(ClickZones[0], key) or key
        if key in ('escape', 'GAMEBUTTON', 'BTN_CANCEL', 'BTN_GAMEBUTTON'):
            if display.ask_quit_game() is True:
                return True
            board()
            said[0] = 0
        elif key in ('VOLUME-UP', 'VOLUME-DOWN', 'VOLUME-MUTE', 'BTN_VOLUME_UP', 'BTN_VOLUME_DOWN', 'BTN_VOLUME_MUTE'):
            display.adjust_volume(key)
        minutes = int(waited // 60)
        if minutes > said[0]:
            if said[0]:
                board()
            said[0] = minutes
            left = max(1, cclient.SLOW_PLAYER // 60 - minutes)
            # Two lines, one under the other (the texts of one message come one after the other)
            height = int(min(display.res['x'], display.res['y']) / 12)
            for line, text in enumerate((Lang.translate('online-slow-player').replace('{name}', name),
                                         Lang.translate('online-slow-left').replace('{minutes}', str(left)))):
                display.message([text], 0, None, (display.res['y'] - height) // 2 + line * height, height,
                                refresh=False, animate=False)
            display.update_screen()
        return False

    def end():
        # The message taken off before the dart is shown
        if said[0]:
            board()
    idle.end = end
    return idle

def network_lost(error):
    '''
    The server of the games does not answer any more before the game : said, the connection closed
    '''
    logs.error(f"Server of the games lost : {error}")
    net_client.close_connection()
    display.display_background()
    display.message([Lang.translate('network-error')], wait=2500)

def ask_again(replay):
    '''
    After an online game : another one proposed to the others (Rejouer : the same one). Who begins changes (the
    teams of a game played by teams stay the same)
    '''
    order = all_players[1:] + all_players[:1] if isinstance(all_players, list) else None
    replay.propose(Game.replace(' ', '_'), game_options, nb_sets, order, players_allowed)

def players_allowed(count):
    '''
    The game chosen can be played by this number of players
    '''
    try:
        answer = choosed_game.check_players_allowed(count)
        # (some games say their version and their highest number of players too)
        return bool(answer[0] if isinstance(answer, tuple) else answer)
    except Exception:    # pylint: disable=broad-except
        return True

def leave_room():
    '''
    The online game left : the server told, the connection closed
    '''
    display.medias.play(False)
    if display.replay is not None:
        display.replay.stop()
        display.replay = None
    net_client.close_host()
    # (the videos, stopped during an online game)
    video_player.set_level(Config.get_value('SectionGlobals', 'videos'))
    image_player.set_level(Config.get_value('SectionGlobals', 'videos'))

def take_replay():
    '''
    Another game starts in the same room : what its proposal says, as the first one was told by the
    server. False : this borne does not know this game
    '''
    global Game, choosed_game, game_options, nb_sets, all_players, players_count, replay_epoch
    replay, display.replay = display.replay, None
    replay.stop()
    proposal = replay.seen['PROPOSAL']
    name = str(proposal['GAME'])
    module = None
    for folder in ('classic', 'fun', 'sport'):
        if re.fullmatch(r'[\w-]+', name) and os.path.isfile(f'{Config.root_dir}/games/{folder}/{name}.py'):
            module = __import__(f'games.{folder}.{name}', fromlist=['games'])
            break
    if module is None:
        logs.error(f"Online game : {name} is not known by this borne")
        return False
    if Game.replace(' ', '_') != name:
        Game = name
    choosed_game = module
    game_options = dict(proposal['OPTIONS'])
    nb_sets = int(proposal['NBSETS'])
    all_players = list(replay.seen['PLAYERS'])
    players_count = len(all_players)
    replay_epoch = replay.seen['EPOCH']
    net_client.new_game()
    display.game_options = game_options
    display.selected_game = name
    logs.info(f"Online game : {name} again in the same room, {all_players}")
    return True

def show_stats():
    '''
    Statistiques, at the end of a game : the darts of each player, then the records (written in the
    local DB at the end of the game)
    '''
    global stats_screen
    rpi.light_toys(['LIGHT_NEXTPLAYER', 'LIGHT_BACK'], False)
    rpi.light_toys(['LIGHT_NAVIGATE'])

    for player in players :
        try:
            display.heat_map(player.name, player.get_histo())
        except Exception as e:
            logs.error("Problem displaying stats")

    try:
        first = True
        for record in game.game_records:
            # Get Stats for this game only
            stats_data = scores.get_score_table(record, game.game_records[record], True)
            # Display stats for this game
            stats_screen = display.display_records(stats_data, record, scores.game_name, scores.game_options, True)
            # Quit menu
            if stats_screen in ('startagain', 'menu'):
                break
            # Get Stats for this type of game (with same options)
            stats_data = scores.get_score_table(record, game.game_records[record])
            # Display stats for this kind of game
            stats_screen = display.display_records(stats_data, record, scores.game_name, scores.game_options)
            # Quit menu
            if stats_screen in ('startagain', 'menu'):
                break
    except Exception as exception:
        stats_screen = 'escape'
        logs.error(f"Problem displaying Stats table with screen.")
        logs.error(f"DisplayRecords method : {exception}")
        report_error("Tableau des records")

def publish_goals():
    '''
    The segments to hit (and to blink) set by the game, to the LED of the target and the strip.
    The server of the target keeps them and lights them again after an animation (Joueur
    suivant, a dart) ; none : it forgets those of before (nogoal)
    '''
    if rpi.target_leds != '':
        dispatcher.publish('goal', rpi.target_leds, limit=['TARGET', 'STRIP', 'OTHER'])
    else:
        dispatcher.publish('nogoal', limit=['TARGET'])
    if rpi.target_leds_blink != '':
        dispatcher.publish('blink', rpi.target_leds_blink, limit=['TARGET', 'STRIP', 'OTHER'])


def light_turn(player):
    '''
    The target and the strip for a dart : the background of the target, the strip, the segments
    to hit
    '''
    if light_target and game_is_ok_for_color:
        dispatcher.publish('Background', limit=['TARGET', 'STRIP', 'OTHER'])
    if illumination_mode:
        dispatcher.publish('special', f'STRIP:Light, 0.3,{illumination_color}', limit=['TARGET', 'STRIP', 'OTHER'])
    elif light_strip:
        dispatcher.publish('special', f'STRIP:Light, 0.3,{player.color}', limit=['TARGET', 'STRIP', 'OTHER'])
    publish_goals()


def goodbye(servers):
    '''
    Leaving : the LED servers told (they answer when they have ended), then a second more, the animated
    background going on under the last message
    '''
    import threading
    import time
    telling = threading.Thread(target=lambda: dispatcher.publish('quit', ack=True, limit=servers), daemon=True)
    telling.start()
    end = None
    while end is None or time.monotonic() < end:
        if end is None and not telling.is_alive():
            end = time.monotonic() + 1
        try:
            display.bganim.tick()
        except Exception as error:    # pylint: disable=broad-except
            logs.debug(f"Animated background stopped while leaving : {error}")
            telling.join()
            return
        sleep(0.01)


def pre_dart_code(answer):
    '''
    The answer of game.pre_dart_check : a number (4 : this player passes his turn), or a handler
    (Pursuit, Jeu de l'oie) : its number, and its message shown (why he passes : the hotel...).
    The handler was compared to 4 as it was : never equal, the player passed nothing (issue #18 :
    a player overtaken in Pursuit was still called)
    '''
    if not isinstance(answer, dict):
        return answer
    message = answer.get('message')
    if message:
        if isinstance(message, tuple):
            display.message(*message)
        else:
            display.message([message], 2000, None, 'middle', 'big')
    return answer.get('return_code', 0)


def report_error(context):
    '''
    A serious error caught (a game which fails) : its report, shown at the next menu
    '''
    cerrors.record('error', version, context=context,
                   game=globals().get('Game') or globals().get('selected_game'))


# Joueur suivant during « Retirez vos fléchettes » : the same buttons as its wait without a time
NEXT_PLAYER_KEYS = ('PLAYERBUTTON', 'BTN_NEXTPLAYER', 'BTN_VALIDATE')
# Retour while the darts are taken out or Joueur suivant is awaited : the last dart played again
BACK_KEYS = ('BTN_BACK', 'BACKUPBUTTON')


def back_to_last_dart():
    '''
    Retour after the last dart of a turn (« Retirez vos fléchettes », « Appuyez sur Joueur
    suivant ») : the players as before this dart (its backup, game.backup_round at each dart),
    the same dart to throw again, as Retour before the last dart. Before : Joueur suivant then
    Retour, back to the darts of the player before. True : restored (the turn goes on)
    '''
    global players, back_count, post_dart, dart_stroke
    restored = game.restore_round(player_launch)
    if restored is None:
        dmd.send_text(Lang.translate('Not available !'))
        display.message([Lang.translate('Not available !')], None, None, 'middle', 'big')
        logs.error("restore_round unavailable for this game !")
        return False
    logs.debug(f"Retour after the last dart : dart {player_launch} played again")
    players = deepcopy(restored)
    game.refresh_stats(players, actual_round)
    dispatcher.publish('bounce_out', limit=['TARGET', 'STRIP', 'OTHER'])
    dmd.send_text(Lang.translate('Bounce out !'))
    display.message([Lang.translate('Bounce out !')], None, None, 'middle', 'big')
    back_count = 0
    post_dart = 0
    dart_stroke = None
    return True


def apply_play_mode(competition):
    '''
    Mode Compétition or Loisir for the game to come : no animation (the messages too,
    include/cmessageanim.py), no wait of Joueur suivant (the time given to take the darts out,
    1 ms at least : it was 1 ms whatever the setting), short blinking. Applied after the screen
    of the players, and for the favorites and the direct launch, which skip it (they were played
    in Loisir whatever the setting)
    '''
    global releasedartstime    # pylint: disable=global-statement
    display.competition = competition
    if competition:
        video_player.set_level(0)
        image_player.set_level(0)
        releasedartstime = max(1, int(Config.get_value('SectionGlobals', 'releasedartstime')))
        display.set_blinktime(500)
    else:
        display.reset_mode()
        releasedartstime = int(Config.get_value('SectionGlobals', 'releasedartstime'))
        display.set_blinktime(int(Config.get_value('SectionGlobals', 'blinktime')))
        video_player.set_level(video_level)
        image_player.set_level(video_level)
    logs.debug(f"Competition mode : {competition}")
    logs.debug(f"Video : {video_player.level}")
    logs.debug(f"Image : {image_player.level}")
    logs.debug(f"releasedartstime  : {releasedartstime}")


def wait_memories(longest=15.0):
    '''
    The end of a turn (display « Moderne ») : the photos of the memories of this turn (taken in the
    background, a second or two after their dart) shown in the card before the band of « Retirez
    les fléchettes » / « Appuyez sur Joueur suivant » covers it ; two photos : both, one after the
    other. At most longest seconds
    '''
    import time    # pylint: disable=import-outside-toplevel
    busy = getattr(display, 'modern_memory_busy', None)
    if busy is None or camera is None:
        return
    start = time.monotonic()
    waited = False
    while time.monotonic() - start < longest:
        # (a photo still being taken : 3 s at most)
        taking = getattr(camera, 'shots_pending', 0) > 0 and time.monotonic() - start < 3
        if not taking and not busy():
            break
        waited = True
        display.idle_turn()
        time.sleep(0.02)
    if waited:
        logs.debug(f"End of the turn : the memories shown first ({time.monotonic() - start:.1f} s)")


def wait_release(release_time, click_zones=None):
    '''
    « Retirez vos fléchettes » with a time : the inputs read during that time (and not a blind
    wait, which forgot them) ; Joueur suivant ends it at once. The darts planted meanwhile are
    not played (drop_darts after), the other buttons do nothing
    '''
    import time    # pylint: disable=import-outside-toplevel
    end = time.monotonic() + release_time / 1000
    while True:
        left = int((end - time.monotonic()) * 1000)
        if left <= 0:
            return False
        key = rpi.listen_inputs(['num', 'alpha', 'fx'], ['PLAYERBUTTON', 'BACKUPBUTTON', 'single-click'],
                                context='game', timeout=left)
        if key is False:
            return False
        if click_zones:
            clicked = display.is_clicked(click_zones[0], key)
            if clicked:
                key = clicked
        if key in NEXT_PLAYER_KEYS:
            logs.info(f"Retirez vos fléchettes : Joueur suivant pressed ({key}), "
                      f"{max(0, end - time.monotonic()):.1f} s before the end")
            return True
        if key in BACK_KEYS:
            # Retour : the last dart played again (see back_to_last_dart)
            return 'back'
        if key not in (None, ''):
            logs.debug(f"Retirez vos fléchettes : {key} not taken")


try:
    while game_type not in ('restart', 'quit', 'shutdown'):

        # Out of a game : the texts of Raspy2DMD in its colours, the background of the style of
        # score stopped
        dmd.player_color = None
        dmd.game_end()
        rpi.chtimiss.stop()
        # Out of a game : the classic looks (see Screen.set_game_look)
        display.set_game_look(None)

        # An error to report (a crash before this start, a game which failed) : once
        error_report = cerrors.take()
        if error_report:
            try:
                display.error_report_screen(error_report)
            except Exception as error:    # pylint: disable=broad-except
                logs.error(f"Error report not shown : {error}")

        # Init (or reset) network status
        again = stats_screen if display.replay is not None else None
        if again is None:
            net_status = None  # Master or slave
        # Another game of the same room being chosen by this borne (Changer de jeu)
        changing = False
        # An online game being created : its connection (include/cnetconnect.py), its room, the game whose
        # options were chosen (its room left : back to them)
        netlink = None
        net_room = None
        kept_options = None

        # To restore special bg
        display.reset_background()
        #############################
        # NEW MENUS SEQUENCE
        #############################

        ######
        # START AGAIN (possibility to start a new game straight away without using menus again)
        ######

        if again == 'startagain':
            # The next game of the same room : no menu, the others are waited for by the game
            display.stop_sounds()
            stats_screen = False
            if take_replay():
                menu = True
            else:
                display.message([Lang.translate('online-replay-unknown-game')], 3000, 'menu-ko', 'middle', 'big')
                leave_room()
                net_status, menu = None, 'gametype'
        elif again == 'change':
            display.stop_sounds()
            stats_screen = False
            changing = True
            players_count = len(display.replay.players())
            menu = 'gamecategory'
        elif stats_screen == 'startagain':
            # Rejouer : the sounds of the end of the game cut, the next game starts in silence
            display.stop_sounds()
            if game_type == 'local':
                menu = True
                if config_globals['keeporder']:
                    for player in players:
                        player.reset()
                else:
                    # Try to order players depending of game
                    try:
                        # The games give the names shown ; back to what was chosen : a robot
                        # (« Robot 1[NoOb] ») or a ghost would be a player otherwise
                        entries = {player.name: getattr(player, 'entry', player.name) for player in players}
                        local_players = [entries.get(name, name) for name in game.next_game_order(players)]
                        all_players = local_players
                        players_count = len(local_players)
                    except Exception as exception:
                        logs.error("Unable to order players from previous results.")
                        logs.error(f"Error was {exception}")
            elif game_type in ('netjoin', 'netcreate'):
                players_count = len(local_players)
                menu = 'connect' if game_type == 'netjoin' else 'serverlist'

        ###
        ### DIRECT LAUNCH (include/cdirectplay.py) : a game or a favorite without the menus, at
        ### the start (command line, Lancement direct) ; through the block FAVORITE below
        elif game_type == 'local' and start_request is not None:
            request, start_request = start_request, None
            # (its listening starts with the main menu, not shown here)
            cvoice.refresh(display)
            outcome = cdirectplay.resolve(request, display.favorites(), lambda name: Config.read_file(f"game-{name}") or {})
            logs.info(f"Direct launch {request} : {outcome[:2]}")
            if outcome[0] == 'favorite':
                display.menu_target = ('favorite', outcome[1])
                menu = 'players'
            elif outcome[0] == 'game':
                pending_launch = (outcome[1], outcome[2])
                menu = 'players'
            else:
                logs.error(f"Direct launch : {outcome[1]}")
                display.message([f"{Lang.translate('direct-play-unknown')} ({outcome[1]})"], 3000, 'menu-ko', 'middle', 'big')
                menu = 'gametype'
        else:
            menu = 'gametype'

        #######################
        # Menus loop
        #######################
        while menu is not True:

            fast_games_mode = bool(Config.get_value('SectionGlobals', 'fast_games_mode', False))
            only_favorites_games_mode = bool(Config.get_value('SectionGlobals', 'only_favorites_games_mode', False))
            # First screen of the files of menus (start) : the main menu, or the players for
            # a local game (straight to a game or a category). The option fast_games_mode
            # stays first : the players, nothing skipped after them
            start = 'local_game' if fast_games_mode else display.menus().start()
            skip_main = start != 'main'

            # Back to Partie en réseau (menu lobby), not to the main menu
            to_lobby = menu == 'lobby'
            if to_lobby:
                menu = 'mainmenu' if skip_main else 'gametype'
                net_room = None
                if netlink is not None:
                    netlink.close()
                    netlink = None

            ########
            # MAIN MENU - GAME TYPE (LOCAL, NETWORK, NETWORK MANUAL)
            ########
            if (menu == 'gametype' and not skip_main) or (menu == 'mainmenu' and skip_main) :
                rpi.light_toys(['LIGHT_NAVIGATE', 'LIGHT_VALIDATE'])
                rpi.light_toys(['LIGHT_BACK'], False)
                dispatcher.publish('menu', limit=['TARGET', 'STRIP', 'OTHER', 'LIGHT', 'STROBE'])
                # Options of a favorite whose players are chosen at its launch (see FAVORITE)
                favorite_options = None
                game_type = 'network' if to_lobby else display.main_menu()
                if game_type == 'netresume':
                    # A network game waiting in the background (include/cnetwait.py) : its screen
                    # again (resumed, launched, given up or lost : done there as always)
                    if display.net_wait is not None:
                        game_type = display.net_wait.game_type
                        net_status = display.net_wait.status
                        menu = 'starting'
                    else:
                        menu = 'gametype'
                    continue
                if game_type in ('network', 'netjoin', 'netcreate'):
                    game_type = display.network_lobby()
                    if game_type is None:
                        menu = 'mainmenu' if skip_main else 'gametype'
                        continue
                    display.room_creation = game_type == 'netcreate'
                if game_type in ('restart', 'quit', 'shutdown'):
                    rpi.light_toys(['LIGHT_VALIDATE'], False)
                    break
                    
                    
                #### TROPHEES
                elif game_type == 'trophees':
                    try:
                        import sys
                        # On ajoute le dossier des trophées au chemin de recherche Python si besoin
                        #if "/home/pi/trophees" not in sys.path:
                        #    sys.path.append("/home/pi/trophees")
                            
                        import trophees
                        
                        # On lance la fonction principale du module
                        trophees.main(rpi, Lang.translate, display, Config, logs)
                        
                    except Exception as e:
                        print(f"Erreur lors du lancement des trophées : {e}")            
               #### FIN TROPHEES
                            
                elif game_type == 'infos':
                    display.infos_menu(Config)
                elif game_type == 'gallery':
                    display.gallery_menu()
                elif game_type == 'mp3':
                    display.music_menu()
                elif game_type != 'miscellaneous':
                    menu = 'players'
            elif menu == 'gametype' and skip_main :
                    menu = 'players'
                    game_type = 'local'
                    display.menu_target = display.menus().target(start)

            ########
            # FAVORITE (favorite:fav1 in the main menu) : its game at once, with its options and
            # players (no players, list of games nor options)
            ########
            if menu == 'players' and game_type == 'local' and (pending_launch is not None or (display.menu_target is not None
                                                                                             and display.menu_target[0] == 'favorite')):
                if pending_launch is not None:
                    # A game of the direct launch : as a favorite (its options, its players or
                    # the screen of the players)
                    launch, pending_launch = pending_launch, None
                    name = launch[0]['game']
                else:
                    name = display.menu_target[1]
                    display.menu_target = None
                    launch = display.favorite_launch(name, local_players)
                menu = 'mainmenu' if skip_main else 'gametype'
                if launch is not None and launch[1] is None:
                    # Its players chosen first : then its game with its options at once
                    favorite = launch[0]
                    display.menu_target = ('game', f"{favorite['category']}.{favorite['game'].replace('_', ' ')}")
                    favorite_options = favorite['options']
                    menu = 'players'
                elif launch is not None:
                    favorite, favorite_players = launch
                    try:
                        choosed_game = __import__(f"games.{favorite['category']}.{favorite['game']}", fromlist=["games"])
                        allowed = getattr(choosed_game, 'check_players_allowed', lambda count: True)
                        if not allowed(len(favorite_players)):
                            display.message([f"{Lang.translate('bad-numberofplayers')}"], 2500, 'menu-ko', 'middle', 'big')
                        else:
                            Game = favorite['game'].replace('_', ' ')
                            try:
                                versionGame = choosed_game.VERSION
                            except AttributeError:
                                versionGame = ''
                            local_players = favorite_players[:]
                            players_count = len(local_players)
                            cparcours.journey(display)['players'] = list(local_players)
                            # Their colours : the screen of the players, which reads them, is skipped
                            players_favorite_color = Config.get_players_color()
                            nb_sets = int(Config.get_value('SectionAdvanced', 'nb_sets', False, None))
                            selected_game = Game
                            display.selectedgame = Game
                            logs.info(f"Favorite {name} : {Game}, players {local_players}")
                            # The screen of the players skipped : its mode (Compétition) too
                            apply_play_mode(competition_mode)
                            if favorite['options'] or favorite.get('direct'):
                                # Options of the game, those of the favorite over them (the ones
                                # the game does not know any more are left ; a direct launch :
                                # those of the game, or saved for it, no screen of options)
                                game_options = dict(choosed_game.OPTIONS)
                                game_options.update({option: value for option, value in favorite['options'].items()
                                                     if option in game_options})
                                display.game_options = game_options
                                menu = True
                            else:
                                # Without options : its screen of options
                                category = favorite['category']
                                favorite_options = {}
                                menu = 'gameoptions'
                    except Exception as error:    # pylint: disable=broad-except
                        logs.error(f"Favorite {name} not started : {error}")
                        report_error(f"Favori {name}")
                        display.message([Lang.translate('favorite-empty')], 2500, 'menu-ko', 'middle', 'big')

            ########
            # PLAYERS NAMES
            ########
            if menu == 'players':
                display.room_creation = game_type == 'netcreate'
                dispatcher.publish('menu', limit=['TARGET', 'STRIP', 'OTHER', 'LIGHT', 'STROBE'])
                rpi.light_toys(['LIGHT_PLAYERS'])
                rpi.light_toys(['LIGHT_BACK'])
                # Display menu anyway
                nb_sets = int(Config.get_value('SectionAdvanced', 'nb_sets', False, None))
                # Get players favorite color
                players_favorite_color = Config.get_players_color()
                # The sound of the start of the game : chosen and decoded while the players are chosen
                if 'game_start' not in display.prepared_sounds:
                    display.prepare_sound('game_start')

                if game_type in ('netjoin', 'netcreate'):
                    # The players of the local games kept aside : the online game takes the identity
                    # of the account (« 010-ladite ») as its players, which replaced them (Partie
                    # simple then showed that name alone, reported by Dimitri)
                    if local_before_network is None:
                        local_before_network = list(local_players or [])
                    from include.cnetidentity import network_players
                    nb_sets, players_list, competition_mode = network_players(display, players_bank, players_favorite_color,
                                                                               dispatcher.get_colors(), nb_sets)
                else:
                    if local_before_network is not None:
                        # Back to a local game : its players again
                        local_players = local_before_network
                        local_before_network = None
                    # What the journey prepares while waiting (the screen after this one)
                    display.journey_context = {'favorites': config_favorites['games'], 'players': len(local_players or []), 'category': category,
                                               'preferred': {'fun': pref_fun_game, 'classic': pref_classic_game, 'sport': pref_sport_game},
                                               'selected': selected_game}
                    nb_sets, players_list, competition_mode, players_favorite_color = \
                            display.players_menu(local_players, bank=players_bank, sets=nb_sets, competition_mode=competition_mode,
                                                 colors_available = dispatcher.get_colors(), players_color = players_favorite_color)

                if players_list == 'escape' and game_type in ('netjoin', 'netcreate'):
                    menu = 'lobby'
                elif players_list == 'escape':
                    if not skip_main :
                        menu = 'gametype'
                    elif  skip_main :
                        menu = 'mainmenu'
                else:
                    local_players = players_list[::]
                    players_count = len(local_players)  # players_count = Number of players
                    if game_type == 'local':
                        # A name typed there : one of the players of the borne now (Mes joueurs)
                        try:
                            if cplayersdata.add_known(Config, local_players):
                                players_bank = Config.get_value('SectionAdvanced', 'localplayers', False, split=',')
                        except Exception as error:    # pylint: disable=broad-except
                            logs.error(f"Players : new names not kept ({error})")

                    if game_type in ('netjoin', 'netcreate'):
                        menu = 'serverlist'
                    elif game_type == 'local' and display.menu_target is not None:
                        # Button of the main menu (or start) going straight to a game or a category
                        if display.menu_target[0] == 'category':
                            category = display.menu_target[1]
                        menu = 'gamelist'
                    elif game_type == 'local':
                        menu = 'gamecategory'
                rpi.light_toys(['LIGHT_PLAYERS'], False)

                apply_play_mode(competition_mode)

            ########
            # NETWORK USING MASTER SERVER
            ########
            if menu == 'serverlist':  # Server of the online games
                dispatcher.publish('menu', limit=['TARGET', 'STRIP', 'OTHER', 'LIGHT', 'STROBE'])
                if game_type == 'netjoin':
                    net_client = cclient.Client(logs)
                # The server of the online games (SectionGlobals > online-server) : the one
                # whose rooms the lobby listed, where the games are created and joined
                Server = caccount.SERVER
                servername = Server.split(':')[0]
                serverport = 25005
                masterserverport = 25006 #int(Server.split(':')[1])
                serveralias = Server.split('.')[0]
                logs.debug(f"Using {servername}:{masterserverport}")
                menu = 'createorjoin' if game_type == 'netjoin' else 'room'

            if menu == 'room':
                # THE ROOM OF AN ONLINE GAME TO CREATE : public or private, its places ; the connection to the
                # server made meanwhile, the room created once the game and its options are chosen
                if netlink is None:
                    netlink = cnetconnect.Connection(display, servername, serverport)
                cparcours.journey(display)['players'] = list(local_players)
                chosen_room = display.room_choice(netlink, players_count, net_room)
                if chosen_room is None:
                    menu = cparcours.jump(display) or 'players'
                else:
                    net_room = chosen_room
                    menu = 'gamecategory'
                if menu == 'players':
                    netlink.close()
                    netlink = None
                    continue

            if menu == 'createorjoin':
                menu = 'connect'
                if display.lobby_game is not None:
                    # Room chosen in the online games
                    netgamename = str(display.lobby_game.get('GAMENAME'))
                    logs.debug(f"Join the room {netgamename} chosen on {servername}")
                else:
                    logs.debug(f"Get remote game list on {servername}:{masterserverport}")
                    netgamename = display.net_game_list(NetMasterClient, players_count, servername, masterserverport)
                    if netgamename == 'escape':
                        menu = 'lobby'
                        continue

            ########
            # NET CONNECTION
            ########
            # If network, connect to server
            if game_type == 'netjoin' and menu == 'connect':
                if display.lobby_game is not None:
                    from include.crooms import capacity, count
                    room = display.lobby_game
                    free = max(0, capacity(room) - count(room.get('PLAYERS')))
                    if players_count > free:
                        display.message([Lang.translate('online-room-places-left').replace('{free}', str(free))
                                         .replace('{group}', str(players_count))], wait=2500)
                        menu = 'lobby'
                        continue
                logs.debug("Net game requested.")
                releasedartstime = 0 # In case of online game, force the SOLO MODE OFF from config (players must push PLAYERBUTTON every rounds, mandatory)
                try:
                    display.display_background()
                    display.message([Lang.translate('game-client-connecting')], wait=500)
                    net_client.connect_host(servername, serverport)    #int(serverport))
                    # The account of the borne proved to the server of the games (by TLS only)
                    if net_client.secure:
                        from include import caccount
                        net_client.account = caccount.game_ticket(getattr(display, '_lobby_account_session', None))
                    menu = 'net1'
                except Exception as exception:
                    logs.error(f"Unable to reach server : {servername}:{serverport}. Error is {exception}")
                    display.display_background()
                    display.message([Lang.translate('game-client-no-connection')])
                    menu = 'lobby'
                    continue

            if game_type == 'netjoin' and menu == 'net1':
                # The server answers (its version is its own : nothing to compare with the borne's)
                logs.debug("Join {} remote game".format(netgamename))
                try:
                    serverversion = net_client.get_server_version(netgamename)
                except cclient.NetLost as error:
                    network_lost(error)
                    net_status, menu = None, 'lobby'
                    continue
                logs.debug(f'Version of the game server : {serverversion}')
                pin = None
                if (display.lobby_game or {}).get('PRIVATE') is True:
                    pin = display.room_pin(hidden=True)
                    if pin is None:
                        net_client.connexion.close()
                        menu = 'lobby'
                        continue
                replay_epoch = 0  # (the games already played in this room)
                net_status = net_client.join2(netgamename, pin, 'join')
                while net_status in ('PINREQUIRED', 'PINWRONG'):
                    if net_status == 'PINWRONG':
                        display.message([Lang.translate('online-room-pin-wrong')], wait=1500)
                    pin = display.room_pin(hidden=True)
                    if pin is None:
                        break
                    net_status = net_client.join2(netgamename, pin, 'join')
                pin = None
                if net_status not in ('YOUAREMASTER', 'YOUARESLAVE'):
                    display.message([Lang.translate('online-room-pin-locked' if net_status == 'PINLOCKED' else 'online-room-cancelled')],
                                    wait=2000)
                    net_client.close_host()
                    net_status, menu = None, 'lobby'
                    continue
                logs.debug("net_status = {}".format(net_status))
                menu = 'net3'

            if game_type == 'miscellaneous':
                # PREFERENCES
                rpi.light_toys(['LIGHT_BACK'])
                dispatcher.publish('menu', limit=['TARGET', 'STRIP', 'OTHER'])
                Misc = display.miscellaneous((cupdate,config_favorites))

                if Misc == 'escape':
                    if not skip_main :
                        menu = 'gametype'
                    elif  skip_main :
                        menu = 'mainmenu'
                elif Misc == 'restart':
                    game_type = Misc
                else:
                    menu = Misc

                if menu in ('firstnames', 'firstname-bank'):
                    # MES JOUEURS : the players of the borne, the favorites among them (Banque de
                    # prénoms of before : a button of a theme of before opens it too)
                    rpi.light_toys(['LIGHT_PLAYERS'])
                    dispatcher.publish('menu', limit=['TARGET', 'STRIP', 'OTHER'])
                    display.my_players_menu(dispatcher.get_colors())
                    favorites_players = Config.get_value('Favorites', 'firstnames', False, split=',')
                    local_players = favorites_players[::]
                    players_bank = Config.get_value('SectionAdvanced', 'localplayers', False, split=',')
                    players_favorite_color = Config.get_players_color()
                    config_favorites['players_color'] = str(players_favorite_color)
                    # Chosen after an online game : not replaced by the players kept aside
                    local_before_network = None
                    rpi.light_toys(['LIGHT_PLAYERS'], False)

                elif menu == 'games':
                    # FAVORITE GAMES
                    dispatcher.publish('menu', limit=['TARGET', 'STRIP', 'OTHER'])
                    games = display.favorites_games_menu(config_favorites['games'])
                    if games != 'escape':
                        config_favorites['games'] = games
                        Config.write_file()

                elif menu == 'raspy2dmd':
                    # THE DMD DISPLAY RASPY2DMD (installed on this machine)
                    dispatcher.publish('menu', limit=['TARGET', 'STRIP', 'OTHER'])
                    display.raspy2dmd_menu(dispatcher)
                    menu = ''

                elif menu == 'chtimiss':
                    # CHTIMISS : A PIEZO SENSOR COUNTS THE DARTS OUT OF THE TARGET (include/cchtimissmenu.py)
                    from include import cchtimissmenu
                    cchtimissmenu.chtimiss_menu(display)
                    menu = ''

                elif menu == 'autodarts':
                    # AUTODARTS : ITS CAMERAS READ THE DARTS (include/cautodartsmenu.py)
                    dispatcher.publish('menu', limit=['TARGET', 'STRIP', 'OTHER'])
                    from include import cautodartsmenu
                    cautodartsmenu.autodarts_menu(display)
                    menu = ''

                elif menu == 'granboard':
                    # GRANBOARD : Bluetooth electronic dartboard
                    dispatcher.publish('menu', limit=['TARGET', 'STRIP', 'OTHER'])
                    from include import cgranboardmenu
                    result = cgranboardmenu.granboard_menu(display)
                    if result == 'restart':
                        game_type = 'restart'
                    menu = ''

                elif menu == 'voice':
                    # COMMANDE VOCALE : THE GAME LISTENS TO A MICROPHONE (include/cvoicemenu.py)
                    dispatcher.publish('menu', limit=['TARGET', 'STRIP', 'OTHER'])
                    from include import cvoicemenu
                    cvoicemenu.voice_menu(display)
                    menu = ''

                elif menu == 'online-settings':
                    # RÉGLAGES EN LIGNE : ACCOUNT, SERVERS, WEBCAM, EMOTES, STATISTICS (include/conlinemenu.py)
                    dispatcher.publish('menu', limit=['TARGET', 'STRIP', 'OTHER'])
                    from include import conlinemenu
                    conlinemenu.online_menu(display)
                    # (the pseudo of the online games may have been changed there)
                    config_globals = Config.read_file("SectionGlobals")
                    menu = ''

                elif menu == 'setup':
                    # SETUP MENU
                    # The LEDs are tested and set one by one here : no light out of games
                    idle_light(False)
                    # Entering a menu : its animation (Paramétrage and its screens), but not in
                    # the screens setting or testing the LED of the target and of the strip
                    led_screens = ('setup-pinleds', 'setup-leds', 'setup-couleurs-segments', 'test-target')
                    dispatcher.publish('menu', limit=['TARGET', 'STRIP', 'OTHER'])
                    setup = display.setup_menu()

                    while setup != 'escape':
                        if setup in led_screens:
                            dispatcher.publish('off', limit=['TARGET', 'STRIP', 'OTHER'])
                        else:
                            dispatcher.publish('menu', limit=['TARGET', 'STRIP', 'OTHER'])
                        if setup == 'test-buttons':
                            display.test_buttons_menu()

                        elif setup == 'coins':
                            # COIN ACCEPTOR : its settings, behind its password
                            display.coins_menu()

                        elif setup == 'usb-pads':
                            # USB BUTTONS AND KNOBS : programmed, tested, given a button
                            display.usb_pads_menu()

                        elif setup == 'button-leds':
                            # LED OF THE BUTTONS : their states and their blinking
                            display.button_leds_menu()

                        elif setup == 'test-target':
                            display.test_target_menu()

                        elif setup == 'test-toys':
                            display.test_toys_menu()

                        elif setup in ('setup-card', 'setup-target-leds'):
                            # THE CARD AND THE READING OF THE DARTS, THE LED OF THE TARGET : the screens of the wizard
                            display.led_servers = led_servers
                            changed = display.wizard_part('card' if setup == 'setup-card' else 'target_leds')
                            config_leds = Config.read_file("Raspberry_Leds")
                            config_target_leds = Config.read_file("LEDTarget")
                            if changed == 'restart':
                                game_type = 'restart'
                                break

                        elif setup == 'reset':
                            response = display.wait_validation("reinit-question")
                            if response:
                                display.message(['reseting'], 0, None, 'middle')
                                os.rename(Config.configFile, f"{Config.configFile}.back")
                                game_type = 'restart'
                                break

                        elif setup == 'setup-buttons':
                            try:
                                buttons = rpi.gpio.get_defaults()
                            except:
                                buttons = rpi.get_defaults()
                            setupbuttons = display.setup_buttons_menu(Config_rpi, buttons)
                            if setupbuttons != 'escape':
                                Config_rpi = setupbuttons
                                # Inputs of an MCP board given (B0...) : the board must be there ;
                                # buttons only on GPIO of the Raspberry : saved without it
                                mcp_wanted = any(re.fullmatch(r'[A-D][0-7]', str(value or '').strip().upper())
                                                 for value in setupbuttons.values())
                                if not rpi.set_io(setupbuttons) and mcp_wanted:
                                    display.message(['config-noMCP'], None, 'red', 'middle', 'big')
                                else:
                                    rpi.config.set_config('Raspberry', setupbuttons)
                                    Config.write_file()
                                    rpi.apply_gpio_buttons(setupbuttons)

                        elif setup == 'setup-leds':
                            setupleds = ''
                            selY = 1
                            selX = 1
                            Nmoy = 6
                            work = str(config_target_leds)
                            while setupleds != 'escape':
                                if isinstance(setupleds, dict):
                                    config_target_leds = setupleds
                                    rpi.config.set_config('LEDTarget', setupleds)
                                    Config.write_file()
                                    break
                                elif setupleds[0:3:1] == 'try':
                                    # try
                                    leds = setupleds.split('|')[1]
                                    work = setupleds.split('|')[2]
                                    work = f"{setupleds.split('|')[3]}|{work}"
                                    selY = int(setupleds.split('|')[4])
                                    selX = int(setupleds.split('|')[5])
                                    Nmoy = int(setupleds.split('|')[6])
                                    dispatcher.publish('leds', leds, limit=['TARGET', 'STRIP', 'OTHER'])
                                    if setupleds.count('|') != 6:
                                        work = str(config_target_leds)
                                setupleds = display.setup_leds_menu(work, selY, selX, Nmoy)

                        elif setup == 'setup-pinleds':
                            # (each one saved when it is validated ; the LED servers stopped while they are tried)
                            config_leds = display.setup_pinsleds_menu(config_leds, led_servers, config_target_leds)

                        elif setup == 'setup-couleurs-segments':
                            tmp = display.setup_couleurs_segments_menu(dispatcher.get_colors(), dispatcher)
                            if tmp != 'escape':
                                Config.set_value_colorset(File.theme_dir,tmp)
                                color_values = []
                                for (key, value) in tmp:
                                    color_values.append(str(value).replace('(','').replace(')','').replace(' ',''))
                                dispatcher.publish('reload', "|".join(color_values), limit=['TARGET','STRIP','OTHER'])
                                led_servers.colours = '_'.join(color_values)

                        elif setup == 'setup-cam':
                            # Read again : camera_id I may have been set up by the camera at the start
                            tmp = display.setup_cam_menu(Config.read_file("Camera"))
                            if tmp != 'escape':
                                config_camera = tmp
                                rpi.config.set_config('Camera', config_camera)
                                Config.write_file()
                                camera = ccamera.Camera(Config, display, logs)

                        # Back to Paramétrage : its animation again
                        dispatcher.publish('menu', limit=['TARGET', 'STRIP', 'OTHER'])
                        setup = display.setup_menu()
                    idle_light(True)

                elif menu == 'exhibition':
                    # EXHIBITION MODE : on or off, buttons of the main menu shown
                    display.exhibition_menu()

                elif menu == 'edit-screens':
                    # EDITOR OF THE SCREENS : buttons of the menus moved, resized, added, deleted
                    dispatcher.publish('menu', limit=['TARGET', 'STRIP', 'OTHER'])
                    display.edit_screens()
                    # Its theme and its font : those of the screens to come (end of a game...)
                    config_globals = Config.read_file("SectionGlobals")

                elif menu == 'usb-pads':
                    # USB PADS : their keys and knobs, programmed, tested, given a button
                    display.usb_pads_menu()

                elif menu == 'backups':
                    # BACKUP MENU
                    dispatcher.publish('menu', limit=['TARGET', 'STRIP', 'OTHER'])
                    b = display.backup_menu()
                    if b == 'restart':
                        game_type = 'restart'
                        break

                elif menu == 'customization':
                    # CUSTOMIZATION
                    dispatcher.publish('menu', limit=['TARGET', 'STRIP', 'OTHER'])
                    cust = display.customization_menu(Config.config['SectionGlobals'], dispatcher.get_colors())
                    if cust != 'escape':
                        Config.config['SectionGlobals'] = cust
                        Config.write_file()
                        # Resolution of the screen chosen : for the system, at the next start
                        display.screen_mode_apply()
                        # Orientation of the screen changed : for the system, the Raspberry restarted
                        # (a Pi 5, a PC : the screen turned at once, the game started again for its window)
                        if display.rotation_apply() == 'game':
                            game_type = 'restart'
                            break
                        config_globals = Config.read_file("SectionGlobals")
                        video_level = int(Config.get_value('SectionGlobals', 'videos'))
                        video_player.set_level(video_level)
                        image_player.set_level(video_level)
                        video_player.set_volume(int(Config.get_value('SectionGlobals', 'soundvolume')),
                                                csounds.volume(Config, 'videos') / 100)
                        display.sound_volume = int(Config.get_value('SectionGlobals', 'soundvolume'))
                        #solo = int(Config.get_value('SectionGlobals', 'solo'))
                        releasedartstime = int(Config.get_value('SectionGlobals', 'releasedartstime'))
                        nextplayer_music = display.sound_share('next') > 0
                        sound_duration = int(Config.get_value('SectionGlobals', 'nextplayer_sound_duration'))
                        print_dartstroke = bool(Config.get_value('SectionGlobals', 'print_dartstroke'))
                        dmd_player_color = bool(Config.get_value('SectionGlobals', 'dmd_player_color', False))
                        light_target = bool(Config.get_value('SectionGlobals', 'light_target'))
                        light_strip = bool(Config.get_value('SectionGlobals', 'light_strip'))
                        competition_mode = bool(Config.get_value('SectionGlobals', 'competition_mode'))
                        illumination_mode = bool(Config.get_value('SectionGlobals', 'illumination_mode'))
                        illumination_color = Config.get_value('SectionGlobals', 'illumination_color')
                        idle_light_on = bool(Config.get_value('SectionGlobals', 'idle_light'))
                        idle_strip_color = Config.get_value('SectionGlobals', 'idle_strip_color') or 'white'
                        idle_target_color = Config.get_value('SectionGlobals', 'idle_target_color') or 'origin'
                        # The light out of games : on, in its new colours, or off
                        idle_light(False)
                        idle_light(True)

                        caudio.apply(Config.get_value('SectionGlobals', 'sound_output', False) or 'auto', logs)
                        logs.update_facility(int(Config.get_value('SectionGlobals', 'debuglevel')))
                        display.wait_event_time = int(Config.get_value('SectionGlobals', 'waitevent_time'))
                        display.file_class.reset_theme(Config.get_value('SectionGlobals', 'colorset'))
                        display.init_colorset()
                        # The font chosen, over the one of the theme (as at the start), at once
                        display.apply_font()

                elif menu == 'animations':
                    # LEDS ANIMATIONS
                    dispatcher.publish('menu', limit=['TARGET', 'STRIP', 'OTHER'])
                    event = display.animations_menu(dispatcher.get_events())
                    work = ''
                    while event != 'escape':
                        if work != '':
                            animation = dispatcher.string_to_pref(work)
                        else:
                            try:
                                animation = config_events[event].copy()
                            except:
                                dispatcher.publish('menu', limit=['TARGET', 'STRIP', 'OTHER'])
                                animation = None

                        anim = display.event_menu(event, dispatcher.get_strip(), dispatcher.get_target(), dispatcher.get_colors(), animation)
                        
                        if anim[0:3:1] == 'try':
                            if anim.find('hue') >= 0:
                                work = "{" + anim.split('{')[1].split('}|')[0] + "}"
                                for a in anim.split('}|')[1::]:
                                    dispatcher.publish('special', a, limit=['TARGET', 'STRIP', 'OTHER'])
                            else:
                                work = anim.split('|')[1]
                                for a in anim.split('|')[2::]:
                                    dispatcher.publish('special', a, limit=['TARGET', 'STRIP', 'OTHER'])
                        elif anim == 'escape':
                            dispatcher.publish('menu', limit=['TARGET', 'STRIP', 'OTHER'])
                            event = display.animations_menu(dispatcher.get_events(), selected_event=event)
                            work = ''
                        else:
                            # save
                            config_events[event] = dispatcher.string_to_pref(anim)
                            Config.write_file()
                            dispatcher.publish('menu', limit=['TARGET', 'STRIP', 'OTHER'])
                            event = display.animations_menu(dispatcher.get_events(), selected_event=event)
                            work = ''
                if game_type != 'restart':
                    game_type = 'miscellaneous'
                else:
                    break

            # A room of an online game under creation : its other players come later, the games for two
            # players or more can be chosen
            display.room_creation = game_type == 'netcreate' and not changing
            if changing and menu == 'gamecategory':
                cparcours.journey(display)['players'] = display.replay.players()

            if (game_type in ('local', 'netcreate') or changing) and menu == 'gamecategory' and not only_favorites_games_mode:
                # GAME CATEGORY SELECTION
                # Display game category
                dispatcher.publish('menu', limit=['TARGET', 'STRIP', 'OTHER'])

                # Favoris : favorite games, or numbered favorites (with their options)
                # (the entries of Favoris : its card shown only if there are some, with their number)
                # What the journey prepares while waiting (the screen after this one)
                display.journey_context = {'favorites': config_favorites['games'], 'players': len(local_players or []), 'category': category,
                                           'preferred': {'fun': pref_fun_game, 'classic': pref_classic_game, 'sport': pref_sport_game},
                                           'selected': selected_game}
                response = display.game_category_menu(display.favorite_entries(config_favorites['games']), category=category)
                if response == 'escape':
                    menu = 'room' if display.room_creation else 'players'
                    # (a step of the journey touched : back to it)
                    menu = cparcours.jump(display) or menu
                else:
                    category = response
                    if selected_game is None:
                        if category == 'fun':
                            selected_game = f"{pref_fun_game}"
                        elif category == 'classic':
                            selected_game = f"{pref_classic_game}"
                        elif category == 'sport':
                            selected_game = f"{pref_sport_game}"
                        if selected_game is not None:
                            selected_game = selected_game.replace('_', ' ')
                    menu = 'gamelist'
            elif (game_type in ('local', 'netcreate') or changing) and menu == 'gamecategory' and only_favorites_games_mode:
                    menu = 'gamelist'
                    category = 'favoris'

            if (game_type in ('local', 'netcreate') or changing) and menu == 'gamelist':
                # GAME SELECTION
                # Display game choice and option only for game creators (local and netcreate)
                if category == 'favoris':
                    games = display.favorite_entries(config_favorites['games'])
                else:
                    games = display.get_games_list(category)

                target = display.menu_target if game_type == 'local' else None
                if target is not None and target[0] == 'game':
                    # Button going straight to a game : no list of games (which tells the
                    # screen the game chosen : its options are translated with its name)
                    Game = target[1]
                    display.selectedgame = Game.split('.', 1)[1]
                elif category == 'favoris' and len(games) == 0:
                    # (the last favorite taken off in the screen of the options too)
                    display.update_screen(display.message(["no-favs-games"], wait=3000, size='big', refresh=True))
                    Game = 'escape'
                else:
                    dispatcher.publish('menu', limit=['TARGET', 'STRIP', 'OTHER'])
                    if str(display.menus().menu('games').get('layout') or '') not in ('cards', 'journey'):
                        # (the list of always prepares all the logos first ; the screen in rows shows
                        # at once)
                        display.update_screen(display.message(["Loading"], wait=0, refresh=False))
                    # What the journey prepares while waiting (the screen after this one)
                    display.journey_context = {'favorites': config_favorites['games'], 'players': len(local_players or []), 'category': category,
                                               'preferred': {'fun': pref_fun_game, 'classic': pref_classic_game, 'sport': pref_sport_game},
                                               'selected': selected_game}
                    Game = display.game_menu(category, games, config_favorites['games'], players_count, selected_game=selected_game)

                if Game == 'escape':
                    if target is not None:
                        # The categories were skipped : back to the players
                        menu = 'players'
                    elif not only_favorites_games_mode:
                        menu = 'gamecategory'
                    else:
                        menu = 'room' if display.room_creation else 'players'
                        category = ''
                    menu = cparcours.jump(display) or menu
                else:
                    # A numbered favorite of the list Favoris : its game, with its options
                    Game, favorite_slot = display.favorite_entry(Game)
                    if favorite_slot:
                        # Without options ({}) : its screen of options
                        favorite_options = display.favorite_slot_options(favorite_slot, config_favorites['games'])
                    choosed_game = __import__(f"games.{Game.replace(' ', '_')}", fromlist=["games"])
                    Game = Game.split('.')[1]
                    try:
                        versionGame=choosed_game.VERSION
                    except:
                        versionGame='' # not have version number at this time
                    try:
                        sizes = range(max(2, players_count + 1), net_room['capacity'] + 1) if display.room_creation else (players_count,)
                        playersOk = any(choosed_game.check_players_allowed(size) for size in sizes)
                        if not playersOk:
                            # Its favorite's options are not kept for the next game chosen
                            favorite_options = None
                            display.message([f"{Lang.translate('bad-numberofplayers')}"], 2500, 'menu-ko', 'middle', 'big')
                        else:
                            logs.debug(f"Ok, {players_count} players allowed")
                            selected_game = Game
                            menu = 'gameoptions'
                    except:
                        logs.debug(f"KO, cannot check if {players_count} players allowed")
                        selected_game = Game
                        menu = 'gameoptions'

            if (game_type in ('local', 'netcreate') or changing) and menu == 'gameoptions':
                # GAME OPTIONS
                # Display game choice and option only for game creators (local and netcreate)
                default_game_options = choosed_game.OPTIONS
                if debuglevel == 2:
                    try:
                        debug_game_options = choosed_game.DEBUG
                    except:
                        debug_game_options = {} #empty dictionary
                    default_game_options.update(debug_game_options)
                config_game_options = Config.read_file(f"game-{Game.replace(' ', '_')}")  # Take config file Game options if they exists
                if not config_game_options: config_game_options = {}  # Default to empty dict

                old_options = []
                for config_game_option in config_game_options:
                    option_found = False
                    for default_game_option in default_game_options:
                        if config_game_option == default_game_option:
                            option_found = True
                    if not option_found: #pas trouvé
                        old_options.append(config_game_option) #Donc une ancienne option

                if len(old_options) > 0:
                    display.display_background()
                    display.message([Lang.translate('options-old')], 5000, None, 'middle', 'big')
                    for option in old_options: #Nettoyage
                        del config_game_options[option]

                game_options = default_game_options.copy()
                game_options.update(config_game_options)
                if kept_options is not None and kept_options[0] == Game:
                    # (the room of this game left : its options as they were chosen)
                    game_options.update(kept_options[1])
                kept_options = None
                # A match of a tournament with its options imposed : set, locked on the screen of the options
                cimposed.apply(display, Game, game_options if game_type == 'local' else None)

                dispatcher.publish('menu', limit=['TARGET', 'STRIP', 'OTHER'])
                # A favorite (list Favoris, button of the main menu) : no screen of options, its
                # options
                preset = None
                if favorite_options is not None:
                    # A favorite whose players were chosen at its launch, or chosen in the list
                    # Favoris : its options ; without options ({}) : its screen of options
                    preset, favorite_options = favorite_options or None, None
                    display.menu_target = None
                if preset is not None:
                    game_options.update({option: value for option, value in preset.items() if option in game_options})
                    display.game_options = game_options
                    logs.info(f"Favorite game {Game} : its options, no screen of options")
                else:
                    game_options = display.options_menu(game_options, Game.replace(' ', '_'), players_count, versionGame)
                if isinstance(game_options, dict) and display.locked_options:
                    # (whatever way they were chosen : those of the tournament)
                    cimposed.apply(display, Game, game_options)
                    display.game_options = game_options
                display.locked_options = set()
                if game_options == 'escape':
                    # Straight to a game : its list was not shown, back to the players
                    target = display.menu_target if game_type == 'local' else None
                    menu = 'players' if target is not None and target[0] == 'game' else 'gamelist'
                    menu = cparcours.jump(display) or menu
                elif game_type == 'local' and not changing:
                    menu = True
                else:
                    menu = 'net3'


            if changing and menu is not True:
                if menu == 'net3':
                    # Another game for the same room : proposed to the others
                    ask_again(display.replay)
                    outcome = creplay.Panel(display, display.replay).run()
                    if outcome == 'started' and take_replay():
                        changing, menu = False, True
                        continue
                    if outcome == 'change' or (outcome == 'idle' and display.replay.choose() is None):
                        # Given up (by this borne, or the one which was choosing has left) : another game
                        menu = 'gamecategory'
                        continue
                    if outcome != 'leave':
                        display.message([Lang.translate('bad-numberofplayers' if outcome == 'players' else 'online-replay-alone')],
                                        2500, 'menu-ko', 'middle', 'big')
                    leave_room()
                    net_status, changing, menu = None, False, 'gametype'
                    continue
                if menu not in ('gamecategory', 'gamelist', 'gameoptions'):
                    # Back out of the choice of the game : the others are still there
                    answer = creplay.Panel(display, display.replay).ask(
                        Lang.translate('online-replay-give-up'), [(Lang.translate('online-replay-give-up-help'), 'small')],
                        [('leave', Lang.translate('back-to-menu')), ('change', Lang.translate('online-replay-change'))])
                    if answer == 'leave':
                        leave_room()
                        net_status, changing, menu = None, False, 'gametype'
                    else:
                        menu = 'gamecategory'
                    continue

            if display.room_creation and menu == 'net3':
                # The room created on the server, as it was chosen
                releasedartstime = 0 # (players must push PLAYERBUTTON every rounds, mandatory)
                replay_epoch = 0  # (the games already played in this room)
                netgamename = f'game{random.randint(10000, 99999)}'
                net_client = netlink.take()
                netlink = None
                if net_client is not None:
                    net_status = net_client.join2(netgamename, net_room['pin'], 'create')
                    if net_status != 'YOUAREMASTER':
                        logs.error(f"Online game : room not created ({net_status})")
                        net_client.close_connection()
                        net_client = None
                if net_client is None:
                    display.display_background()
                    display.message([Lang.translate('game-client-no-connection')], 2500, 'menu-ko', 'middle', 'big')
                    net_status, menu = None, 'room'
                    continue

            if net_status == 'YOUAREMASTER' and menu == 'net3':
                allowed_counts = getattr(choosed_game, 'check_players_allowed', lambda n: True)
                # (the places chosen, or the most this game can have under them)
                room_capacity = max([n for n in range(max(2, players_count + 1), net_room['capacity'] + 1) if allowed_counts(n)],
                                    default=net_room['capacity'])
                # (the robots of the online games accepted in this room or not : Paramètres > Réglages jeux en ligne)
                robots = str(Config.get_value('SectionGlobals', 'online_robots', False, None)) != 'False'
                result = net_client.send_local_players(local_players, room_capacity, robots=robots)
                if result.get('REQUEST') != 'PLAYERSNAMES' or result.get('MAXPLAYERS') != room_capacity:
                    # (refused for a reason the server tells, as « (robot) » in a name ; else a server of before)
                    refusal = result.get('REQUEST') == 'ROOMREFUSED' and result.get('CODE') not in (None, 'NOANSWER')
                    display.message([display.room_refusal(result) if refusal else Lang.translate('online-room-server-old')], wait=2500)
                    net_client.leave_game(netgamename, local_players, net_status)
                    net_client.close_host()
                    net_status, menu = None, 'room'
                    continue
                # MasterPlayer send game info to server
                # Send Game info (gamename and selected options - can be merged)
                net_client.send_game(Game.replace(' ', '_'))
                net_client.send_options(game_options, choosed_game.NB_DARTS, nb_sets)
                menu = 'starting'
                try:  # Check if it is the right place
                    logs.debug(f"Sending game info to master server {servername}:{masterserverport}")
                    NetMasterClient.connect_master(servername, masterserverport)
                    NetMasterClient.send_game_info(servername, serveralias, serverport, netgamename, Game.replace(' ', '_'), (display.online_session() or {}).get('user', {}).get('username') or config_globals['netgamecreator'], players_count, nb_sets, room_capacity, net_room['private'])
                    NetMasterClient.close_connection()
                except Exception as exception:
                    logs.warning(f"Unable to reach Master Server {servername} on port {masterserverport}. Error was : {exception}")

            """
            Notice Master server that we joined and add local players to game on
            master server
            """
            if net_status == 'YOUARESLAVE' and menu == 'net3':
                try:
                    NetMasterClient.connect_master(servername, masterserverport)
                    NetMasterClient.join_game(netgamename, len(local_players))
                    NetMasterClient.close_connection()
                    menu = 'starting'
                except:
                    logs.warning("Unable to add local players to Master Server")

            if menu == 'starting':
                """
                Network game menu - Starting - If network enabled, all_players (All players names)
                list is updated via network
                """
                # Wait for the choosed game from server (not again when its wait is resumed)
                if net_status == 'YOUARESLAVE' and display.net_wait is None:
                    try:
                        Game = net_client.get_game()
                    except cclient.NetLost as error:
                        network_lost(error)
                        net_status, menu = None, 'lobby'
                        continue
                # Display starting page with a few game info
                resumed = display.net_wait is not None
                all_players = display.starting(net_client, net_status, local_players, netgamename, Game.replace(' ', '_'),
                                               getattr(choosed_game, 'check_players_allowed', lambda n: True) if net_status == 'YOUAREMASTER' else None,
                                               code=net_room['pin'] if net_status == 'YOUAREMASTER' and net_room else None)
                if isinstance(all_players, list):
                    # The avatars of the accounts of the other bornes, fetched while the game starts
                    from include import conlineavatars
                    conlineavatars.fetch([name for name in all_players if name not in local_players], logs)
                if all_players == -2:
                    # READY was rejected: no player names were added by this connection.
                    net_client.close_host()
                    try:
                        NetMasterClient.connect_master(servername, masterserverport)
                        if net_status == 'YOUAREMASTER':
                            NetMasterClient.cancel_game(netgamename)
                        else:
                            NetMasterClient.leave_game(netgamename, len(local_players))
                        NetMasterClient.close_connection()
                    except Exception as error:
                        logs.warning(f"Unable to refresh room count: {error}")
                    net_status, menu = None, 'lobby'
                    continue
                if all_players == 'background':
                    # The wait goes on in the background, followed by the activity indicator : the
                    # menus meanwhile ; the main menu gives it back (netresume)
                    display.net_wait.game_type = game_type
                    menu = 'gametype'
                    continue
                menu = True  # Means that goes on...
                if all_players == [] or all_players == -1:  # Empty network Player List or -1 signal
                    net_client.leave_game(netgamename, local_players, net_status)
                    net_client.close_host()
                    # For Slave players, display the message and wait for Enter to be pressed
                    if not all_players:
                        if net_status != 'YOUAREMASTER':
                            display.message([Lang.translate('master-player-has-left')], 2500, None, 'middle')
                        NetMasterClient.connect_master(servername, masterserverport)
                        NetMasterClient.cancel_game(netgamename)
                        NetMasterClient.close_connection()
                    elif all_players == -1:  # Notice Master server that someone is leaving
                        NetMasterClient.connect_master(servername, masterserverport)
                        NetMasterClient.leave_game(netgamename, len(local_players))
                        NetMasterClient.close_connection()
                    if resumed and not display.room_left:
                        # (waited in the background, given up from a menu)
                        menu = 'gametype'
                    elif net_status == 'YOUAREMASTER' and display.room_left:
                        # Quitter : another room can be joined or created
                        menu = 'lobby'
                    elif net_status == 'YOUAREMASTER' and net_room is not None:
                        # Its room left : back to the options of the game, the server joined again
                        kept_options = (Game, dict(game_options))
                        netlink = cnetconnect.Connection(display, servername, serverport)
                        menu = 'gameoptions'
                    else:
                        menu = 'lobby'
                    net_status = None  # reset Network status if you leave network game
                else:
                    menu = 'net4'
            # If network disabled - local games
            elif net_status is None:
                all_players = local_players  #  In local games, all players are local players
                players_count = len(all_players)  # Refresh count of number of players again

            if net_status == 'YOUARESLAVE' and menu == 'net4':
                # (the game and its options told by the server : at once, the room stays shown)
                players_count = len(all_players)  # Refresh count of number of players again
                try:
                    choosed_game = __import__("games.classic.{}".format(Game.replace(' ', '_')), fromlist=["games"])
                except:
                    try:
                        choosed_game = __import__("games.fun.{}".format(Game.replace(' ', '_')), fromlist=["games"])
                    except:
                        choosed_game = __import__("games.sport.{}".format(Game.replace(' ', '_')), fromlist=["games"])
                try:
                    game_options, nb_sets = net_client.get_options()
                except cclient.NetLost as error:
                    network_lost(error)
                    net_status, menu = None, 'lobby'
                    continue
                display.game_options = game_options
                display.selected_game = Game.replace(' ', '_')
                logs.debug("Starting a network game of {} (with options {} with {} players : {}".format(Game.replace(' ', '_'), game_options, players_count, all_players))
                menu = True

            if net_status == "YOUAREMASTER" and menu == 'net4':
                """ players are ready - game will be launch so we can delete game from master server """
                players_count = len(all_players)  # Refresh count of number of players again
                menu = True
                try:
                    NetMasterClient.connect_master(servername, masterserverport)
                    NetMasterClient.launch_game(netgamename)
                    NetMasterClient.close_connection()
                except Exception as e:
                    logs.warning(f"Unable to reach Master Server {servername} on port {masterserverport} in order to remove game")

        """ END OF MENU LOOP """
        if game_type not in ('restart' ,'quit' ,'shutdown'):
            # Coin acceptor : the game paid for (the local players), or coins asked ; given up :
            # back to the menus
            if not display.coins_pay(Game, game_type, local_players if game_type in ('netjoin', 'netcreate') else all_players):
                if net_status is not None:
                    leave_room()
                stats_screen = False
                continue
            if stats_screen == 'startagain':
                old_player = players[:]
            # Now create players objects
            players = []
            nbcol = int(Config.get_value('SectionGlobals','nbcol'))
            
            for ident in range(0, players_count):
                # Create Player object
                try:
                    players.append(choosed_game.CPlayerExtended(ident, nbcol, interior=Config.get_value('SectionAdvanced','interior')))
                except:
                    players.append(choosed_game.CPlayerExtended(ident, nbcol))
                    
                players[ident].name = all_players[ident]
                players[ident].entry = all_players[ident]  # (« Rejouer » : the robots and ghosts kept)

                if cghost.is_ghost(all_players[ident]):
                    # The ghost of a player (include/cghost.py) : the computer throwing as he does
                    players[ident].computer = True
                    players[ident].level = 3
                    players[ident].ghost = cghost.source_of(all_players[ident])
                    players[ident].name = Lang.translate('ghost-of').replace('{name}', players[ident].ghost)
                else:
                    # A robot : the mark of its level before its name (include/cavatars.py, ROBOT_LEVELS,
                    # the same as the screen of the players) ; a « ] » in the name of a player made him a
                    # robot of level 5
                    level = next((number for number, (mark, _text, _image) in enumerate(cavatars.ROBOT_LEVELS)
                                  if mark in all_players[ident]), None)
                    if level is not None:
                        players[ident].computer = True
                        players[ident].level = level + 1
                        players[ident].name = all_players[ident].replace(cavatars.ROBOT_LEVELS[level][0], '')
            stats_screen = False

            ################
            # MATCH Loop
            ################

            # Match loop ends if match_done is true
            match_done = False
            set_done = False
            set_winner = None
            Set = 0
            Sets = []
            # StartTime / EndTime / winner
            now = datetime.datetime.now()
            Sets.append([Set + 1, now, None, -1, 0, 0])
            play_id = now.strftime("%Y%m%d%H%M%S")

            interrupted = False
            # Round init
            actual_round = 1
            # Player Launch Init
            player_launch = 1
            # Actual Player Init
            actual_player = 0
            # Create Game objects and init var
            display.teaming = False
            try:
                versionGame=choosed_game.VERSION
            except:
                versionGame='' # game has no version at this time
            # A portrait screen : a game without the display « Moderne » drawn in a band 16:9 (its
            # screens are made for landscape) ; before the game is made (some take the size of the
            # screen then), checked after (the game may change its display)
            portrait_ready = getattr(choosed_game, 'PORTRAIT_READY', False)
            if not portrait_ready and str(game_options.get('display', 'classic')) != 'modern':
                cband.enter(display)
            game = choosed_game.Game(display, Game.replace(' ', '_'), players_count, game_options, Config, logs, rpi, dmd, video_player)
            if cband.active() and getattr(game, 'display_mode', 'classic') == 'modern':
                cband.leave(display)
            elif not portrait_ready and getattr(game, 'display_mode', 'classic') != 'modern':
                cband.enter(display)
            # The looks the game asks (hit banner, texts in its strip, modern score table)
            display.set_game_look(game)
            game_is_ok_for_color = game.game_is_ok_for_color
            try:
                playersOk = game.check_players_allowed(players_count)
            except:
                playersOk = False
            if not playersOk:
                cband.leave(display)
                display.message([f"{Lang.translate('bad-numberofplayers')}"], 2500, 'menu-ko', 'middle', 'big')
                if net_status is not None:
                    leave_room()
                # pas le droit de jouer joueurs insuffisant
                last_game_screen = None
                stats_screen = None
                match_done = True
                set_done = True
                interrupted = True
                continue

            # The display of the score on Raspy2DMD for this game (its style, its background)
            if game.display_dmd():
                dmd.game_start(Game.replace(' ', '_'))
            # The screens of the game : the background of the theme, not the one of the menu the
            # game was launched from
            display.backdrop_menu = None
            # Autodarts : the darts of a turn of this game ; what it read before forgotten
            rpi.darts_per_turn = game.nb_darts
            rpi.autodarts_waiting = False
            rpi.autodarts.drop()

            if stats_screen != 'startagain':
                for ident in range(0, players_count):
                    # Override existing color
                    if players[ident].name in players_favorite_color :
                        players[ident].init_color(players_favorite_color[players[ident].name])
                    else:
                        if display.teaming and ident >= int(players_count / 2):
                            players[ident].init_color(players[ident - int(players_count / 2)].color)
                        else:
                            players[ident].init_color(display.colorset[f'player{ident + 1}'])

            try:
                game_theme = game_options['theme']
                if game_theme != 'default':
                    display.file_class.reset_theme(game_theme)
                    display.init_colorset()
            except:
                logs.error(f"No personnalisable theme for {game}")
            display.define_constants(players_count, Font=Config.get_value('SectionGlobals', 'font', False))

            game.dispatcher = dispatcher
            try:
                light_segment = game.light_segment
            except:
                light_segment = True
            try:
                if game_type in ('netjoin', 'netcreate'):
                    display.game_type = 'online'
                else:
                    display.game_type = 'local'
            except:
                pass
            # The players of the other bornes : neither filmed nor photographed by this one
            display.remote_players = {player.name for player in players if player.name not in local_players} \
                if display.game_type == 'online' else set()
            display.left_players, display.left_last = set(), []
            match_presence(True)
            # Dart Stroke Init
            dart_stroke = None
            # Increment the number of Match done
            match_qty += 1
            # The ghosts read their players' darts again (those of the last game counted)
            cghost.forget()
            # The display « Moderne » prepares the avatars of the players in the background
            modern_prepare = getattr(game, 'modern_prepare', None)
            if modern_prepare is not None:
                try:
                    modern_prepare(players)
                except Exception as error:    # pylint: disable=broad-except
                    logs.warning(f"Moderne : avatars not prepared ({error})")
            # Backup of the Hit for a usage in following round
            prev_dart_stroke = None
            back_count = 0
            # Used to store Cheats
            magickey = ""
            handler = game.init_handler()

            # Run handicap
            try:
                game.check_handicap(players)
            except Exception as exception:
                logs.error(f"Handicap failed : {exception}")

            # Store game properties in local DB
            data = {'game_options': ""}
            for opts in game_options:
                data['game_options'] += f"{opts}={game_options[opts]}|"
            data['game_name'] = Game.replace(' ', '_')
            data['nb_players'] = players_count
            game_id = scores.add_game(data)
            logs.debug(f"Local game id is : {game_id}")
            # Reinit leds (no light out of games during the game)
            idle_light(False)
            # LED of the buttons : their state in a game (LED des boutons)
            rpi.button_leds_context(True)
            dispatcher.publish('newgame', limit=['TARGET', 'STRIP', 'OTHER', 'LIGHT', 'STROBE'])
            rpi.target_leds = ''
            rpi.target_leds_blink = ''
            logs.debug("###### NEW GAME #########")
            # Disable videos during online game
            if net_status in ('YOUARESLAVE', 'YOUAREMASTER') or competition_mode:
                video_player.set_level(0)
                image_player.set_level(0)
            intro_done = False
            # Annuler, Retour or Échap pressed during the video of the start : the game left at once
            # (no name announced, no board drawn, no question)
            intro_quit = False
            intro_video = intro_music = None
            played_video = None
            played_sound = None
            next_music = None
            turn_end_sound = None
            # (its end recorded in the statistics by the game, else by this loop : see below) ; the robots,
            # the ghosts and the players of the other bornes not counted in the statistics of this borne
            # Statistiques Non on the screen of the players : the game kept out of the statistics (of the
            # players, of the day, the records, the journal and RaspyHub), its trophies won ; an online game and
            # a match of a tournament always counted (their result is given to the server)
            game_counted = getattr(display, 'stats_counted', True) or net_status is not None \
                or display.tournament_match is not None
            if not game_counted:
                logs.info(f"{Game} : out of the statistics (chosen on the screen of the players)")
            ctrophies.game_started([player.name for player in players if player.computer or cghost.is_ghost(player.name)]
                                   + list(display.remote_players), stats=game_counted)
            # (the figures of its players : the journal of the games, the server of an online game)
            online_result = None
            send_stats(Game, players_count, game_options, Config.rpi_version, "start", competition_mode, play_id, version, set_number=Set + 1, network=game_type in ('netjoin', 'netcreate'))

        else:
            match_done = True
            set_done = True

        # The webcam is recorded during the game only
        if not match_done:
            camera.game_start()
            # The frames of the animated background prepared in the background : paused
            display.bganim.game(True)
            # (a Raspberry of 512 MB : the memory of the menus given to the game)
            display.forget_menus()
            File.remember(True)
            # ChtiMISS : its sensor read during the game
            rpi.chtimiss.start(autodarts=rpi.autodarts.active)
            # The sound of the first next player : chosen and decoded during the first turn, with
            # the ones of the end of the game (a second at least to decode, before the winner)
            display.prepare_sound('next_player', 'winneris', 'winnerare', 'victory', 'set_victory')

        # The video of the start cut by the player, held on its picture until the next screen is drawn
        cut_video = None

        def stop_cut_video():
            global cut_video    # pylint: disable=global-statement
            if cut_video is not None:
                try:
                    cvideos.stop_player(video_player.player, cut_video)
                except Exception as error:    # pylint: disable=broad-except
                    logs.debug(f"Intro video not stopped : {error}")
                cut_video = None

        # Main loop (every input runs a loop - a dart, a button or a click)
        while not match_done:
            while not set_done:
                post_round_handler = game.init_handler()
                rpi.light_toys(['LIGHT_NAVIGATE', 'LIGHT_VALIDATE', 'LIGHT_PLAYERS'], False)
                rpi.light_toys(['LIGHT_NEXTPLAYER'])

                if player_launch == 1 :
                    rpi.light_toys(['LIGHT_BACK'], False)
                else:
                    rpi.light_toys(['LIGHT_BACK'], True)

                if players[actual_player].computer:
                    rpi.light_toys(['LIGHT_LASER'], False)
                else:
                    rpi.light_toys(['LIGHT_LIGHT'])
                    rpi.light_toys(['LIGHT_LASER'])

                ##############
                # Step 1 : The player plays
                ##############
                pre_dart = -1
                post_dart = -1
                post_round = -2
                early_player_button = -1
                missed_dart = -1
                # The player of a borne which has left : his turn passes at once, nothing shown
                turn_gone = net_status is not None and players[actual_player].name in display.left_players
                if display.left_players:
                    grey_left()
                if not intro_done:
                    if File.is_dir('game_start', 'sounds'):
                        played_video = game.play_intro_only_video()
                        played_sound = display.play_sound('game_start')
                    else:
                        played_sound, played_video = game.play_intro()
                    intro_done = True
                    intro_video, intro_music = played_video, played_sound

                # Display debug every round
                logs.debug("###### NEW ROUND #########")
                logs.debug(f"Game Round {actual_round}. Round of player {players[actual_player].name}.\
                                 Dart {player_launch}.")

                # Backup round (the backups of the turn before kept first : Retour at the first dart)
                try :
                    if hasattr(game, 'backup_turn'):
                        game.backup_turn((actual_round, actual_player), player_launch)
                    game.backup_round(players, player_launch)
                except:
                    logs.error("Cannot backup round")
                    pass

                # Pre Play Checks
                if net_status == 'YOUARESLAVE':
                    try:
                        randomval = net_client.get_random(actual_round, actual_player, player_launch)
                        game.set_random(players, actual_round, actual_player, player_launch, randomval)
                    except cclient.YouDraw:
                        logs.info("Online game : the borne which created it has left, this one draws its values")
                        net_status = 'YOUAREMASTER'
                    except Exception as exception:
                        logs.error(f"Problem getting and setting random value from master client : {exception}")
                        # On eteint la cible si besoin
                        dispatcher.publish('off', limit=['TARGET', 'STRIP', 'OTHER'])

                ##############
                # pre_dart - Is a game method that prepares game before each dart
                next_stroke = None
                ##############
                # Its texts in the colour of the player whose turn it is (option)
                # Read at each turn : changed in Paramètres > Afficheur (Raspy2DMD)
                dmd.player_color = players[actual_player].color \
                    if bool(Config.get_value('SectionGlobals', 'dmd_player_color', False)) else None
                pre_dart = pre_dart_code(game.pre_dart_check(players, actual_round, actual_player, player_launch))
                if pre_dart in (2, 3):
                    # The game over before this dart (Incendie : the building fell as the fires grew ; Othello,
                    # Puissance 4 : nothing left to play) : no dart asked, the end at once (a dart more was needed)
                    post_dart = pre_dart
                publish_match()

                # The target lit for this dart before the board (see below)
                turn_lit = False
                if player_launch == 1 and len(magickey) == 0 and pre_dart not in (2, 3, 4) and not turn_gone:
                    # Ring girl / Ring boy of Raspy2DMD : a new one for this volley, then the name
                    dmd.volley_start()
                    # Its text : the name, or what the game adds (Game.dmd_turn_text)
                    dmd_turn_text = game.dmd_turn_text(players, actual_round, actual_player)
                    dmd.send_text(dmd_turn_text)
                    logs.debug(f"Display {dmd_turn_text}")
                    # The display « Moderne » : no band with the name, the card of the player takes the
                    # screen at once (its animation), nothing to wait for
                    modern_display = getattr(game, 'display_mode', None) == 'modern'
                    # (the video of the start plays : the name after it, over its last picture)
                    intro_plays = hasattr(intro_video, 'poll') and intro_video.poll() is None
                    if not intro_plays:
                        display.game_intro_playing = None
                    show_name = handler['announcement'] is None and not modern_display
                    if show_name and not intro_plays:
                        display.message([players[actual_player].name], 0, None, 'middle', 'big')
                    # « Joueur suivant » said (a short sound) : the name after it and a short pause, not over it
                    # (a music between the players goes on under the name, see next_music)
                    if next_voice is not None and next_voice.get_busy():
                        try:
                            said = next_voice.get_sound()
                            length = said.get_length() if said is not None else 0
                        except Exception:    # pylint: disable=broad-except
                            length = 0
                        if 0 < length <= NEXT_VOICE_LONGEST:
                            waited = 0
                            while next_voice.get_busy() and waited < length:
                                sleep(0.02)
                                waited += 0.02
                            sleep(NEXT_VOICE_PAUSE)
                    next_voice = None
                    # A trophy left to show (end of a turn, dart missed) : before the next name
                    ctrophies.show_pending_trophies()
                    # The first player announced once the intro is over (its video, its music), not
                    # over it (30 s at the most : a player of videos which would not end). A dart, a
                    # key or a click cuts the wait : the game never waits deaf
                    def intro_on():
                        # (the last picture of the video put under it once it covers the screen)
                        display.paint_game_intro_picture()
                        return (hasattr(intro_video, 'poll') and intro_video.poll() is None) \
                            or (intro_music is not None and intro_music.get_busy())
                    cut = rpi.wait_while(intro_on, 30)
                    if cut:
                        # The intro cut as it is : not a video still seen and sounds mixed once the
                        # dart is counted and announced. Its picture held, its sound cut, until the next
                        # screen is drawn under it (stop_cut_video) : neither the last picture of the
                        # video nor the screen of the options seen between them
                        display.game_intro_playing = None
                        cut_video = intro_video
                        if not cvideos.pause_player(video_player.player, intro_video):
                            stop_cut_video()
                        if intro_music is not None:
                            intro_music.fadeout(200)
                    else:
                        # (a video shorter than the time to put its last picture)
                        display.paint_game_intro_picture(now=True)
                    intro_video = intro_music = None
                    if cut == 'input':
                        # The button which cut it, read now (kept by wait_while) : one which leaves the
                        # game leaves it at once ; another one only cut the video
                        pressed = rpi.listen_inputs([], ['escape', 'GAMEBUTTON', 'BACKUPBUTTON', 'PLAYERBUTTON', 'enter',
                                                         'space', 'single-click'], context='game', timeout=300)
                        intro_quit = pressed in ('escape', 'GAMEBUTTON', 'BTN_CANCEL', 'BTN_GAMEBUTTON', 'BTN_BACK',
                                                 'BACKUPBUTTON')
                        logs.debug(f"Intro cut by {pressed}{' : the game is left' if intro_quit else ''}")
                    if cut_video is not None and (show_name or intro_quit):
                        # (the name, or « Partie interrompue », comes on the background ; else the board)
                        display.display_background()
                        display.update_screen()
                        stop_cut_video()
                    if show_name and intro_plays and not intro_quit:
                        display.message([players[actual_player].name], 0, None, 'middle', 'big')
                    if not intro_quit:
                        # Play sound for first dart (playername otherwise default) ; not over a dart
                        # just thrown, which is announced (quiet : the round begins all the same, GranBoard
                        # shows its light of the round)
                        display.sound_start_round(players[actual_player].name, quiet=cut == 'dart')
                    if handler['announcement'] is None and not intro_quit:
                        # The segments to hit lit with the name, not after the time to read it
                        # (Practice : a new segment each turn, 1.5 s later) ; a game showing
                        # its own lights after the name (Simon) keeps its order
                        if player_launch <= game.nb_darts and not getattr(game, 'lights_after_announce', False):
                            light_turn(players[actual_player])
                            turn_lit = True
                        # Time to read the name, cut by the first dart
                        if not modern_display:
                            rpi.hold(1.5)

                ##############
                #
                if net_status == 'YOUAREMASTER':
                    try:
                        randomval = game.get_random(players, actual_round, actual_player, player_launch)
                        net_client.send_random(randomval, actual_round, actual_player, player_launch)
                    except Exception as exception:
                        logs.error(f"Problem sending random value to slave clients : {exception}")
                        # On eteint la cible si besoin
                        dispatcher.publish('off', limit=['TARGET', 'STRIP', 'OTHER'])

                if pre_dart in (2, 3, 4) or player_launch > game.nb_darts:
                    # (no board drawn)
                    stop_cut_video()

                # If the player is allowed to play
                if pre_dart not in (2, 3, 4) and player_launch <= game.nb_darts:

                    # PRESSURE / NOPRESSURE (Cricket, Ho One, Ch'ti 501, Mickey : at each dart) : their
                    # animations (nopressure : off on the target, by default) put out the segments
                    # lit with the name of the player ; lit again below
                    pressure_sent = False
                    try :
                        # For Simon game
                        logs.debug("POSTPRE")
                        for element in game.post_pre_dart_check(players, actual_round, actual_player, player_launch):
                            logs.debug(f"POSTPRE : {element}")
                            if element == 'PRESSURE':
                                dispatcher.publish('pressure', limit=['TARGET', 'STRIP', 'OTHER', 'LIGHT', 'STROBE'])
                                pressure_sent = True
                            if element == 'NOPRESSURE':
                                dispatcher.publish('nopressure', limit=['TARGET', 'STRIP', 'OTHER', 'LIGHT', 'STROBE'])
                                pressure_sent = True

                    except:
                        pass

                    # The target lit first, then the board drawn (about 100 ms on a Pi 3) : the
                    # segments to hit shown as soon as the game expects them (already with the
                    # name at the start of a turn, and again after the events of the pressure)
                    if not turn_lit or pressure_sent:
                        light_turn(players[actual_player])

                    # Display board
                    display.turn_name = players[actual_player].name
                    if not turn_gone and not intro_quit:
                        ClickZones = game.refresh_game_screen(players, actual_round, game.max_round, game.nb_darts - player_launch + 1,
                                        game.nb_darts, game.logo, game.headers, actual_player, OnScreenButtons=config_globals['onscreenbuttons'],
                                        Set=Set, MaxSet=nb_sets
                                        )

                    # (the video of the start cut : the board is under it)
                    stop_cut_video()

                    # The segment lit for this dart (once : see below)
                    stroke_lit = None
                    # The player plays !
                    if net_status is None or players[actual_player].name in local_players:
                        # If its a local game or our turn to play in a net game : We read inputs.
                        if net_status is not None:
                            # (the others may leave meanwhile)
                            rpi.on_game = lambda: 'NETLEFT' if new_left() else None
                            net_client.watch()

                        while True:

                            if dart_stroke is not None and isinstance(dart_stroke, str):
                                # Backup this dart_stroke for next round
                                prev_dart_stroke = dart_stroke.upper()
                            else:
                                prev_dart_stroke = dart_stroke

                            # If there is cheating in progress
                            if len(magickey) > 0:
                                ktype = ['num', 'alpha']
                            else:
                                ktype = []

                            ##### INPUT #######
                            if intro_quit:
                                # Left during the video of the start (see above)
                                intro_quit = False
                                dart_stroke = 'GAMEBUTTON'
                                break
                            if next_stroke is not None:
                                # Played while the question to leave was shown
                                dart_stroke, next_stroke = next_stroke, None
                            elif players[actual_player].computer:
                                # PNJ
                                dart_stroke = rpi.listen_inputs(ktype,
                                     ['PLAYERBUTTON', 'GAMEBUTTON', 'BACKUPBUTTON',
                                      'TOGGLEFULLSCREEN', 'resize', 'JOKER', 'CHEAT', 'double-click', 'MISS',
                                      'VOLUME-UP', 'VOLUME-DOWN', 'VOLUME-MUTE', 'enter', 'single-click', 'escape', 'space'],
                                      context='game', timeout=pnj_time, video_process=played_video, sound_process=played_sound)
                                if dart_stroke is False :    # Time out reached : PNJ has to play
                                    if getattr(players[actual_player], 'ghost', None):
                                        # A ghost : at what the game lights, as his player throws
                                        PnJ = cghost.dart(players[actual_player].ghost, rpi.target_leds)
                                    else:
                                        PnJ = game.pnj_score(players, actual_player, players[actual_player].level, player_launch)
                                    if PnJ == 'PNE' or PnJ == 'TB' :    # Simplier to treate TB here than on each game, considered as MISS
                                        dart_stroke = 'MISS'
                                    elif PnJ not in ConfigKeys and PnJ not in PLAYED_KEYS:
                                        # Not on the target (« SNone », « S21 ») : ignored further on, the robot
                                        # waited and drew again, as long as it took (the game seemed stuck)
                                        logs.error(f"{game.game} : the robot threw {PnJ!r}, which is not on the target : missed")
                                        dart_stroke = 'MISS'
                                    else:
                                        dart_stroke = PnJ
                            elif game.time > 0:
                                dart_stroke = rpi.listen_inputs(ktype,
                                     ['PLAYERBUTTON', 'GAMEBUTTON', 'BACKUPBUTTON',
                                      'TOGGLEFULLSCREEN', 'resize', 'JOKER', 'CHEAT', 'double-click', 'MISS',
                                      'VOLUME-UP', 'VOLUME-DOWN', 'VOLUME-MUTE', 'enter', 'single-click', 'escape', 'space', 'special'],
                                      context='game', timeout=game.time, video_process=played_video, sound_process=played_sound)

                                if dart_stroke is False:
                                    logs.debug(f"Timeout {game.time}")
                                    lit_before = (rpi.target_leds, rpi.target_leds_blink)
                                    pre_dart = pre_dart_code(game.pre_dart_check(players, actual_round, actual_player, player_launch))
                                    # The target moved : lit at once, before the board is drawn (about
                                    # 100 ms on a Pi 3, the LED showed the old segment meanwhile). Only
                                    # when it moved : a chrono (Fiesta) ticks every 60 ms, « off » and
                                    # « nogoal » were sent 14 times a second for nothing
                                    if (rpi.target_leds, rpi.target_leds_blink) != lit_before:
                                        if light_target and game_is_ok_for_color:
                                            dispatcher.publish('Background', limit=['TARGET', 'STRIP', 'OTHER'])
                                        else:
                                            dispatcher.publish('off', limit=['TARGET', 'STRIP', 'OTHER'])
                                        publish_goals()
                                        rpi.targets_changed()
                                    publish_match()
                                    ClickZones = game.refresh_game_screen(players, actual_round, game.max_round, game.nb_darts - player_launch + 1,
                                                game.nb_darts, game.logo, game.headers, actual_player, OnScreenButtons=config_globals['onscreenbuttons'],
                                                Set=Set, MaxSet=nb_sets)

                                    continue
                            else:
                                dart_stroke = rpi.listen_inputs(ktype,
                                     ['PLAYERBUTTON', 'GAMEBUTTON', 'BACKUPBUTTON',
                                      'TOGGLEFULLSCREEN', 'resize', 'JOKER', 'CHEAT', 'DEBUG', 'double-click', 'MISS',
                                      'VOLUME-UP', 'VOLUME-DOWN', 'VOLUME-MUTE', 'enter', 'single-click', 'escape', 'space', 'special'],
                                      context='game', chtimiss=True,
                                      events=[(wait_event_time, 'LIGHT', ['LIGHT_NEXTPLAYER']), \
                                              (wait_event_time * 2, 'SOUND', 'snoring'), \
                                              (wait_event_time * 2, 'DMD', 'insults')],
                                      firstname=players[actual_player].name, video_process=played_video, sound_process=played_sound)

                                # Unexpected button pressed
                                if dart_stroke in ('BTN_LEFT', 'BTN_RIGHT', 'BTN_UP', 'BTN_DOWN', 'BTN_CPTPLAYER'):
                                    rpi.strobe_toys(['LIGHT_NAVIGATE', 'LIGHT_VALIDATE'], iterations=2)
                                    continue
                                if dart_stroke == 'BTN_VALIDATE':
                                    dart_stroke = 'MISS'

                            ##### INPUT #######

                            if dart_stroke == 'NETLEFT':
                                if say_left():
                                    # Nobody left to play with
                                    dart_stroke, next_stroke = 'GAMEBUTTON', True
                                    break
                                ClickZones = game.refresh_game_screen(players, actual_round, game.max_round,
                                                game.nb_darts - player_launch + 1, game.nb_darts,
                                                game.logo, game.headers, actual_player, OnScreenButtons=config_globals['onscreenbuttons'],
                                                Set=Set, MaxSet=nb_sets)
                                continue

                            # Check Mouse input first
                            if ClickZones:
                                Clicked = display.is_clicked(ClickZones[0], dart_stroke)
                                if Clicked:
                                    dart_stroke = Clicked

                            # If at this stage dart_stroke is still a tuple, we loop again (clicked on screen)
                            if isinstance(dart_stroke, tuple):
                                logs.debug("Stop clicking nowhere !")
                                continue

                            # Backup turn on first round => NO !!
                            #if dart_stroke in ['BTN_BACK', 'BACKUPBUTTON'] and actual_player == 0 and actual_round == 1 and player_launch == 1:
                            #    logs.warning("Backup Turn is disabled on first round of first player ! Naughty you !")
                            #    continue

                            # Toggle full-screen or resize
                            elif dart_stroke in ['TOGGLEFULLSCREEN', 'resize']:
                                if dart_stroke == 'TOGGLEFULLSCREEN':
                                    display.create_screen(True, Font=Config.get_value('SectionGlobals', 'font', False))
                                else:
                                    display.create_screen(False, rpi.newresolution)
                                ClickZones = game.refresh_game_screen(players, actual_round, game.max_round,
                                                game.nb_darts - player_launch + 1, game.nb_darts,
                                                game.logo, game.headers, actual_player, OnScreenButtons=config_globals['onscreenbuttons'],
                                                Set=Set, MaxSet=nb_sets)

                            # Adjust volume
                            elif dart_stroke in ['BTN_PLUS', 'VOLUME-UP', 'VOLUME-MUTE', 'BTN_VOLUME_UP', 'BTN_MINUS', 'VOLUME-DOWN', 'BTN_VOLUME_DOWN', 'BTN_VOLUME_MUTE']:
                                display.adjust_volume(dart_stroke)
                            # If you hit on keyboard a value, like T20, it is stored in a variable "magickey".
                            # This is great for debugging pyDarts. Or cheating !
                            elif dart_stroke == 'CHEAT':
                                magickey = 'MAGIC!'
                            elif magickey == 'MAGIC!' and dart_stroke in ['S', 'D', 'T', 'R', 's', 'd', 't', 'r' ]:
                                magickey = str(dart_stroke)
                            # Try to override backup button when trying to press a bullseye
                            elif magickey and magickey != 'MAGIC!' and dart_stroke in ['BTN_BACK', 'BACKUPBUTTON', 'BTN_CANCEL']:
                                magickey += 'B'
                            elif dart_stroke in ['escape', 'GAMEBUTTON', 'BTN_CANCEL', 'BTN_GAMEBUTTON'] or (
                                    dart_stroke in ['BTN_BACK', 'BACKUPBUTTON'] and not magickey and
                                    (back_count == 2 or (actual_round == 1 and actual_player == 0 and player_launch == 1))):
                                # This key leaves the game : asked here, before a network game sends it
                                next_stroke = display.ask_quit_game()
                                if next_stroke is True:
                                    break
                                back_count = 0
                                dart_stroke = None
                                ClickZones = game.refresh_game_screen(players, actual_round, game.max_round,
                                                game.nb_darts - player_launch + 1, game.nb_darts,
                                                game.logo, game.headers, actual_player, OnScreenButtons=config_globals['onscreenbuttons'],
                                                Set=Set, MaxSet=nb_sets)
                            elif magickey and magickey != 'MAGIC!' and str(dart_stroke) in ['b', 'B', '0', '1', '2', '3', '4', '5', '6', '7', '8', '9']:
                                magickey += str(dart_stroke)
                            else:
                                # A key which plays nothing (Num Lock, Enter alone, a value typed which is not
                                # on the target) : ignored here. It went back to the start of the dart, and
                                # pre_dart_check drew again what it draws at random (Morpion : new numbers,
                                # the first dart then missed)
                                typed = len(magickey) > 0 and dart_stroke == 'enter'
                                played = magickey.upper() if typed else dart_stroke
                                if not (typed and played[:1] == 'R' and played[1:].isdigit()) \
                                        and played not in ConfigKeys and played not in PLAYED_KEYS:
                                    logs.warning(f"Key {played} ignored : nothing to play with it")
                                    if typed:
                                        magickey = ''
                                    continue
                                # S18, D20... BTN_*
                                break

                        if net_status is not None:
                            rpi.on_game = None
                            net_client.unwatch()

                        if dart_stroke == 'DEBUG': # enterring game debug mode
                            logs.debug(f"Using 'd' key for sending game debug property")
                            # mode debug game uniquement si develloper et game ready
                            if not hasattr(game, 'debug_info'):
                                logs.debug(f"game not ready for using debug mode")
                                continue
                            if game.debug_info is True:
                                logs.debug(f"game use debug mode (True)")
                                if hasattr(game, 'actual_round'):
                                    logs.error(f"game overwrite: actual_round ({actual_round}) = {game.actual_round}")
                                    actual_round = game.actual_round #overwrite actual_round
                                if hasattr(game, 'player_launch'):
                                    logs.error(f"game overwrite: player_launch ({player_launch}) = {game.player_launch}")
                                    player_launch = game.player_launch #overwrite player_launch
                                if hasattr(game,'actual_player'):
                                    logs.error(f"game overwrite: actual_player ({actual_player}) = {game.actual_player}")
                                    actual_player = game.actual_player #overwrite actual_player
                                continue
                            else:
                                logs.debug(f"game don't use debug mode (False)")
                        # If magickey is set and you hit enter - it's validated - similar to JOKER but without random
                        if dart_stroke == 'enter' and len(magickey) > 0:
                            # If you hit R21, it jump directly to round 21, for instance
                            if magickey[:1] in ['r', 'R']:
                                actual_round = int(magickey[1:])
                                logs.debug(f"Jumping to round : {actual_round}")
                                magickey = ''
                                continue
                            # Otherwise we keep what you pressed as a valid hit (cheating)
                            dart_stroke = magickey.upper()
                            logs.debug(f"Not fair to cheat nasty boy ! Get this : {dart_stroke}")
                            magickey = ''

                        # Rewrite by a random hit (when pressing 'r' Joker key)
                        if dart_stroke == 'JOKER':
                            # Transfer ConfigKeys to new list
                            RandList = list(ConfigKeys)
                            # remove buttons from list to prevent missing dart, going back a turn,
                            # skipping a turn or closing game (pop with None arg remove only if exists)
                            if 'PLAYERBUTTON' in RandList:RandList.remove('PLAYERBUTTON')
                            if 'GAMEBUTTON' in RandList:RandList.remove('GAMEBUTTON')
                            if 'BACKUPBUTTON' in RandList:RandList.remove('BACKUPBUTTON')
                            if 'EXTRABUTTON' in RandList:RandList.remove('EXTRABUTTON')
                            if 'SHOCKSENSOR' in RandList:RandList.remove('SHOCKSENSOR')
                            if 'MISSDART' in RandList:RandList.remove('MISSDART')
                            RandList.append('MISS')
                            # Try to choose random value from ConfigKeys
                            try:
                                dart_stroke = random.choice(list(RandList)).upper()
                                logs.debug(f"Looking up for a random hit... Lucky guy ! {dart_stroke}")
                            except Exception as e:
                                dart_stroke = 'S20'
                                logs.warning(f"Unable to get a random hit. Your board is probably not calibrated ! I give you a {dart_stroke}.")
                                logs.debug(f"Looking up for a random hit... Lucky guy ! {dart_stroke}")

                        # What did we play ?
                        logs.debug(f"Input restrained is : {dart_stroke}")

                        # Send dart_stroke to server if player has played. (The game left : the others are told
                        # by the server, and go on ; sent as a dart, it ended their game too)
                        if net_status is not None and not (net_client.leaves and next_stroke is True):
                            ret = net_client.play(actual_round, actual_player, player_launch, dart_stroke)
                            if ret is not None:
                                dart_stroke = 'TIMEOUT'

                    else:
                        # Else its a net game and it's our turn to wait from network !
                        logs.debug("Waiting for remote player (Player {} and Round {})...".format(actual_player, actual_round))
                        remote_idle = remote_wait(players[actual_player].name)
                        dart_stroke = str(net_client.wait_someone_play(actual_round, actual_player, player_launch, idle=remote_idle,
                                                                       name=players[actual_player].name))
                        if dart_stroke not in ('TIMEOUT', 'GAMEBUTTON'):
                            remote_idle.end()
                        if dart_stroke == 'PLAYERGONE':
                            # His borne has left : his darts are missed, on each of the others
                            say_left()
                            turn_gone = True
                            dart_stroke = 'PLAYERBUTTON'

                        if dart_stroke == 'FINALPLAYERBUTTON':
                            dart_stroke = 'PLAYERBUTTON'
                        elif light_segment and not turn_gone:
                            dispatcher.publish('stroke', dart_stroke.upper(), limit=['TARGET', 'STRIP', 'OTHER', 'LIGHT', 'STROBE'])
                            stroke_lit = dart_stroke.upper()

                    if dart_stroke in ['BTN_BACK', 'BACKUPBUTTON'] and back_count < 3:
                        # Simulate BTN_CANCEL or BTN_GAMEBUTTON
                        # 2 x BTN_BACK = BTN_CANCEL
                        # 3 x BTN_BACK = BTN_GAMEBUTTON
                        if actual_round == 1 and actual_player == 0 and player_launch == 1:
                            back_count = 3
                        else:
                            back_count += 1
                        dart_stroke = f"BTN_BACK{back_count}"

                    # GAMEBUTTON button pressed : game interrupted
                    if dart_stroke in ['escape', 'GAMEBUTTON', 'BTN_CANCEL', 'BTN_GAMEBUTTON', 'BTN_BACK3', 'BTN_CANCEL2', 'TIMEOUT']:
                        if dart_stroke == 'TIMEOUT':
                            logs.debug(f"Timeout from player {actual_player}")
                            # Dispacth messages
                            dispatcher.publish('timeout', limit=['TARGET', 'STRIP', 'OTHER'])
                            dmd.send_text(Lang.translate('timeout'))

                            display.message([Lang.translate('timeout')], None, 'menu-ko', 'middle', 'big')
                        else:
                            logs.debug("Who has pushed the Game Button ?")

                            # Dispacth messages
                            dispatcher.publish('interrupt', limit=['TARGET', 'STRIP', 'OTHER'])
                            # (an online game whose others have all left : who)
                            ended = Lang.translate('Game interrupted')
                            if net_status is not None and net_client.over and net_client.left:
                                ended = left_text([name for name in net_client.left if name not in display.left_players]
                                                  or display.left_last or net_client.left)
                            dmd.send_text(ended)

                            display.message([ended], None, 'menu-white', 'middle', 'big', bg_color='menu-warning')

                        # Terminate match
                        match_done = True
                        set_done = True
                        interrupted = True
                        last_game_screen = None
                        send_stats(Game, players_count, game_options, Config.rpi_version, "canceled", competition_mode, play_id, version, set_number=Set + 1, network=game_type in ('netjoin', 'netcreate'))
                        continue

                    # CANCEL button ppressed : back to 1st dart of same player
                    if dart_stroke in ['BTN_CANCEL', 'BTN_BACK2']:
                        logs.debug("Who has pushed the Cancel Button ?")

                        # Dispacth messages
                        dispatcher.publish('round_cancel', limit=['TARGET', 'STRIP', 'OTHER'])
                        dmd.send_text(Lang.translate('Backup Turn !'))
                        display.message([Lang.translate('Backup Turn !')], None, None, 'middle', 'big')

                        try :
                            RestoreSession = game.restore_round(1)
                        except:
                            RestoreSession = None

                        if RestoreSession is not None:
                            players = deepcopy(RestoreSession)
                            game.refresh_stats(players, actual_round)

                        player_launch = 1
                        continue

                    # BACK button ppressed : back to previous dart
                    if dart_stroke in ['BTN_BACK1']:
                        logs.debug("Who has pushed the Back Button ?")
                        # Impossible cases
                        if player_launch == 1 and actual_round == 1 and actual_player == 0:
                            pass

                        try:
                            if player_launch == 1:
                                # Back to the turn of the player before : its backups put back, his last
                                # dart to throw again (the last one he reached : a bust, Joueur suivant early)
                                before = (actual_round - 1, players_count - 1) if actual_player == 0 else (actual_round, actual_player - 1)
                                reached = game.back_to_turn(before) if hasattr(game, 'back_to_turn') else 0
                                RestoreSession = game.restore_round(reached or 1 + (player_launch + 1) % 3)
                            else:
                                reached = 0
                                RestoreSession = game.restore_round(player_launch - 1)
                            if RestoreSession is not None:
                                players = deepcopy(RestoreSession)
                                game.refresh_stats(players, actual_round)

                                # Dispacth messages
                                dispatcher.publish('bounce_out', limit=['TARGET', 'STRIP', 'OTHER'])
                                dmd.send_text(Lang.translate('Bounce out !'))
                                display.message([Lang.translate('Bounce out !')], None, None, 'middle', 'big')

                                logs.debug("restore_round {}, player_launch={}, actual_player={}, actual_round={}".format(1 + (actual_round + 1) % 3,player_launch,actual_player,actual_round))
                                if player_launch == 1:
                                    # Back to last round of previous player : at the dart restored (was left
                                    # at 1 : his darts kept counted and shown, Annuler without effect)
                                    if reached:
                                        player_launch = reached
                                    if actual_player == 0:
                                        # Back to previous round
                                        actual_round -= 1
                                        actual_player = players_count - 1
                                    else:
                                        actual_player -= 1
                                else :
                                    player_launch -= 1

                                del RestoreSession
                        except:
                            dmd.send_text(Lang.translate('Not available !'))
                            display.message([Lang.translate('Not available !')], None, None, 'middle', 'big')
                            logs.error("restore_round unavailable for this game !")
                        continue

                    # INFO : From here the dart_stroke should be something included in config file keys, or it loop again.
                    # Print error and loop again if key has not been found in config file
                    if dart_stroke not in ConfigKeys and dart_stroke not in ('MISS', 'PLAYERBUTTONFIRST', 'PLAYERBUTTON', 'BTN_NEXTPLAYER'):
                        logs.error(f"Key \"{dart_stroke}\" must exists in your local config file and it has not been found. We recommand you to calibrate your board again.")
                        logs.debug("Jumping back to start of the loop.")
                        continue

                    # The music between the players still playing : faded out by the first dart of
                    # this player (its sounds not over it)
                    if next_music is not None:
                        if next_music.get_busy():
                            next_music.fadeout(NEXT_MUSIC_FADE)
                        next_music = None
                    # The sound of the end of the last turn too
                    if turn_end_sound is not None:
                        if turn_end_sound.get_busy():
                            turn_end_sound.fadeout(NEXT_MUSIC_FADE)
                        turn_end_sound = None

                    # EARLY PLAYERBUTTON PRESSED
                    if dart_stroke in ['BTN_NEXTPLAYER', 'PLAYERBUTTON'] and player_launch <= game.nb_darts:
                        logs.debug("You pushed Playerbutton early... Hum !")
                        # (the turn skipped of a player who has left : neither « Raté ! » nor sound of the game)
                        display.quiet = turn_gone
                        try:
                            early_player_button = game.early_player_button(players, actual_player, actual_round)
                            # A game which answers nothing (Batard, Big6, Color, Snooker) : the default,
                            # next player (None was compared to numbers : TypeError, issue #17)
                            if early_player_button is None:
                                early_player_button = 1
                            publish_match()
                        except Exception as error:
                            logs.error(f"EARLYPLAYERBUTTON is not handled properly by this game. Error was {error}")
                            report_error("Joueur suivant avant la 3e fléchette")
                            early_player_button = 1
                        finally:
                            display.quiet = False

                        for i in range(0, game.nb_darts - player_launch):
                            try :
                                game.backup_round(players, player_launch)
                            except:
                                pass
                            # Once the backups reach this dart, the next calls only copy the same
                            # players again at the same place (99 darts in Routine : 0.4 s of copies)
                            if len(getattr(game, 'backups', ())) >= player_launch:
                                break

                        if early_player_button != 0 and post_dart != 3:
                            if releasedartstime == 0 or rpi.autodarts_takeout_next():
                                dart_stroke = 'PLAYERBUTTONFIRST'
                                dart_stroke = 'PLAYERBUTTON'

                    # Other button than BACKUP : reinit counter
                    back_count = 0

                    # Post Darts Checks (len()< 4 : To avoid buttons) / Miss allowed
                    if dart_stroke in ConfigKeys and len(dart_stroke) < 5:
                        threads = []
                        logs.debug(f"You pushed {dart_stroke}")

                        players[actual_player].add_histo(dart_stroke)
                        if not players[actual_player].computer and not magickey and game_counted \
                                and players[actual_player].name not in display.remote_players:
                            # What he aimed at (the segments lit) and where it landed : his ghost learns
                            # (the players of the other bornes : by their own borne ; a game out of the
                            # statistics : not his ghost either)
                            cghost.record(players[actual_player].name, rpi.target_leds, dart_stroke.upper(), logs)
                        # The only count of the darts for the averages (PPD, PPR) : before the game uses them
                        players[actual_player].count_dart()
                        if rpi.input_source not in ('cible', 'autodarts'):
                            players[actual_player].typed_darts += 1
                        ctrophies.dart_thrown()
                        # The darts of the volley seen by the main loop : shown by « Moderne » for the games
                        # which do not record them (Incendie, Morpion, Risk, Tower... : player.darts stays empty)
                        players[actual_player].see_dart(actual_round, player_launch, dart_stroke.upper())
                        # POST DART CHECKS
                        #
                        # Return codes are:
                        #  1 - Jump to next player immediately
                        #  2 - Game is over
                        #  3 - There is a winner (self.winner must hold winner id)
                        #  4 - The player is not allowed to play (jump to next player)
                        logs.debug(f"Key {dart_stroke} found in config file.")
                        # The hit segment blinks as the dart lands : before the game, which may show
                        # something and wait (the time of Chrono zéro in Fiesta...)
                        if light_segment and stroke_lit is None:
                            threads += dispatcher.publish('stroke', dart_stroke.upper(), limit=['TARGET', 'STRIP', 'OTHER', 'STROBE', 'LIGHT'])
                            stroke_lit = dart_stroke.upper()
                        #handler = {'return_code': 0, 'message': None, 'show': None, 'sound': None, 'lights': None,
                        #           'strobe': None, 'speech': None, 'speech_speed': None, 'announcement': None, 'take_shot': None}
                        handler = game.post_dart_check(dart_stroke.upper(), players, actual_round, actual_player, player_launch)
                        publish_match()
                        logs.debug(f"handler received : {handler}")

                        if not hasattr(game, "refresh_game_screen"):
                            display.refresh_scores(players, actual_player, refresh=True)

                        if type(handler) is int:
                            post_dart = handler
                            handler = game.init_handler()
                            handler['post_dart'] = post_dart
                        else:
                            post_dart = handler['return_code']

                        played_sound = None
                        played_video = None

                        if handler['take_shot'] is not None:
                            # Cheeeeese (not for a player of another borne : its own camera does it)
                            if camera is not None and players[actual_player].name not in display.remote_players:
                                try:
                                    camera.action(f"{Game}_{play_id}", f"{players[actual_player].name}_r{actual_round}d{player_launch}_{dart_stroke}")
                                except Exception as ex:
                                    print(f"{ex}")

                        if game.display_dmd():
                            if handler['dmd'] is not None:
                                logs.debug(f"Send dmd : {handler['dmd']}")
                                dmd.send_text(Lang.translate(str(handler['dmd'])))
                            else:
                                logs.debug(f"Send dmd : {player_launch},{dart_stroke}")
                                dmd.send_score(player_launch, dart_stroke)

                        next_handler = True
                        if handler['event'] is not None:
                            next_handler = False
                            threads += dispatcher.publish(handler['event'])
                        else:
                            event = None
                            dartStroke = dart_stroke.upper()
                            if handler['show'] is not None:
                                if all(x == 'T20' for x in handler['show'][0]):
                                    dartStroke = '180'
                            # Already lit before the game (see above) : only a 180 has its own lights
                            if post_dart in [0, 1, 2] and light_segment and dartStroke != stroke_lit:
                                threads += dispatcher.publish('stroke', dartStroke, limit=['TARGET', 'STRIP', 'OTHER', 'STROBE', 'LIGHT'])

                        if handler.get('trophee') is not None and handler['sound'] is not None:
                            # Son optionnel associé au trophée
                            logs.log("DEBUG", f"display.play_sound({handler['sound']})")
                            played_sound = display.play_sound(handler['sound'])
                        
                        
                        
                        if handler['video'] is not None:    # and not competition_mode:
                            logs.debug(f"video_player.play_video({handler['video']}")
                            if not image_player.show_image(handler['video'], handler['sound']):     
                                played_video = video_player.play_video(File.get_full_filename(handler['video'], 'videos'))
                                # Gere le son après la vidéo muette
                                if handler['sound'] is not None:
                                    logs.debug(f"display.play_sound({handler['sound']})")
                                    played_sound = display.play_sound(handler['sound'])

                        elif handler['show'] is not None and not competition_mode:
                            logs.debug(f"video_player.play_show({handler['show'][0]}, {handler['show'][1]}, {handler['show'][2]})")
                            if not image_player.show_image(handler['show'][1], handler['sound']):                                
                                played_video = video_player.play_show(handler['show'][0], handler['show'][1], handler['show'][2])
                                if played_video is None:
                                    if handler['sound'] is not None:
                                        played_sound = display.play_sound(handler['sound'])
                        else:
                            if handler['message'] is not None and len(handler['message']) > 0:
                                display.message([handler['message']], 0, None, 'middle', 'big')

                            if handler['sound'] is not None:
                                logs.debug(f"display.play_sound({handler['sound']})")
                                played_sound = display.play_sound(handler['sound'])
                            elif handler['speech'] is not None:
                                logs.debug(f"speech {handler['speech']} ({handler['speech_speed']})")
                                if handler['speech_speed'] is not None:
                                    display.speech(handler['speech'], speed=handler['speech_speed'])
                                else:
                                    display.speech(handler['speech'])

                        # The trophies once the dart is announced : their window holds the game, and
                        # their sound waits for the end of the announcement (include/ctrophies.py)
                        ### AJOUT TROPHEES
                        if handler.get('trophee') is not None:
                            logs.log("DEBUG", f"Trophée détecté dans le handler : {handler['trophee']}")

                            # Extraction des données et vérification via ctrophies
                            darts, hit, play_special = handler['trophee']
                            round_darts = darts[-3:]

                            # Traitement unitaire immédiat de la fléchette pour les stats et compteurs
                            if hit is not None:
                                ctrophies.process_single_dart(players[actual_player], hit)

                            # Vérification des trophées de volée
                            ctrophies.check_and_unlock_trophies(players[actual_player], round_darts)

                        # (the dart counted in the statistics when the game did not : Color, Tower, Switch...)
                        ctrophies.record_dart_if_missing(players[actual_player], dart_stroke.upper())
                        ctrophies.show_pending_trophies()
                        ### FIN TROPHEES

                        if post_dart != 1:
                            # Winner
                            # Display score in differents ways depending on options
                            if hasattr(game, "display_hit") and callable(game.display_hit):
                                game.display_hit(ClickZones, players, actual_player, player_launch, dart_stroke)
                            else:
                                # (also the dart which wins : its score shown before the winner, Kinito
                                # announced him on 201 instead of 221)
                                if player_launch == game.nb_darts or post_dart == 3:
                                    ClickZones = game.refresh_game_screen(players, actual_round, game.max_round,
                                                game.nb_darts - player_launch, game.nb_darts, game.logo,
                                                game.headers, actual_player, OnScreenButtons=config_globals['onscreenbuttons'],
                                                Set=Set, MaxSet=nb_sets)

                                # Useless if winner or not wanted for the game ; the display « Moderne » plays
                                # its effects instead (the box of the dart, the values : include/cmodern.py)
                                if print_dartstroke and game.display_segment() and post_dart < 3                                         and getattr(game, 'display_mode', 'classic') != 'modern':
                                    if os.path.isfile('{}/{}'.format(Config.dartsStrokeDir, dart_stroke)):
                                        display.message(' ', None, None, 'middle', 'huge', f'valeurs/{dart_stroke}.png')
                                    else:
                                        # The thin strip of a game asking it, else the classic message
                                        display.hit_banner(dart_stroke)

                        if threads is not None and len(threads) > 0:
                            for thread in threads:
                                thread.join()
                    # MISSDART BUTTON PRESSED
                    # early_player_button for Golf
                    elif early_player_button != 4 or dart_stroke == 'MISS':
                        logs.debug(f"Missed that dart : {early_player_button}!")
                        # Show message on Raspydarts dmd : a style of score animated (Moderne,
                        # Chasse aux canards) shows the dart missed (MISS) ; else « Raté ! »
                        if not turn_gone:
                            dmd.send_miss(player_launch, Lang.translate('Missed !'))
                        if light_segment and not turn_gone:
                            dispatcher.publish('miss', dart_stroke.upper(), limit=['TARGET', 'STRIP', 'OTHER'])
                        # A dart really missed (not the ones left when Joueur suivant is pressed) :
                        # the video MISS of the theme if there is one, instead of the sound
                        if dart_stroke == 'MISS' and not competition_mode and video_player.play_event('MISS'):
                            display.muted_sounds = ('miss', 'penality')

                        display.quiet = turn_gone
                        try:
                            players[actual_player].count_dart()
                            ctrophies.dart_thrown()
                            missed_dart = game.miss_button(players, actual_player, actual_round, player_launch)
                            # A game whose dart missed may end the turn (Routine : a drill ended by a Raté,
                            # its 99 darts) : its 1, the next player (the others' 1 is not read : kept so)
                            if getattr(game, 'miss_ends_turn', False) and missed_dart == 1:
                                post_dart = 1
                            ctrophies.record_dart_if_missing(players[actual_player], 'MISS')
                            # (shown in its place by the display « Moderne » : most games do not record it)
                            if hasattr(game, 'modern_record_miss'):
                                game.modern_record_miss(players[actual_player], actual_round, player_launch)
                            publish_match()
                            if hasattr(game, "display_hit") and callable(game.display_hit) and not turn_gone:
                                game.display_hit(ClickZones, players, actual_player, player_launch, 'MISS')

                            if early_player_button > 0 and post_dart != 3:
                                # The other darts missed at once : their « miss » (« penality ») not played again
                                # (the one of the first dart heard : one sound, not one a dart)
                                display.muted_sounds = ('miss', 'penality')
                                try:
                                    for i in range(1, game.nb_darts - player_launch + 1):
                                        if missed_dart == 3:
                                            # The game ended by one of them (Dungeon : the last player alive killed at the
                                            # 2nd or the 3rd one ; its end was lost, the rounds went on without anybody)
                                            break
                                        players[actual_player].count_dart()
                                        ctrophies.dart_thrown()
                                        if game.miss_button(players, actual_player, actual_round, player_launch + i) == 3:
                                            missed_dart = 3
                                        ctrophies.record_dart_if_missing(players[actual_player], 'MISS')
                                        if hasattr(game, 'modern_record_miss'):
                                            game.modern_record_miss(players[actual_player], actual_round, player_launch + i)
                                        publish_match()
                                        if hasattr(game, "display_hit") and callable(game.display_hit) and not turn_gone:
                                            game.display_hit(ClickZones, players, actual_player, player_launch, 'MISS')
                                finally:
                                    display.muted_sounds = ()
                                player_launch = game.nb_darts
                            if player_launch == game.nb_darts and not turn_gone:
                                ClickZones = game.refresh_game_screen(players, actual_round, game.max_round,
                                            game.nb_darts - player_launch, game.nb_darts, game.logo,
                                            game.headers, actual_player, OnScreenButtons=config_globals['onscreenbuttons'],
                                            Set=Set, MaxSet=nb_sets)

                        except Exception as e:
                            logs.error("MISSDART is not handled properly by this game. Error was {}".format(e))
                            report_error("Fléchette ratée")
                            # Show message on screen
                            display.message([Lang.translate('Missed !')], None, None, 'middle', 'big')
                        finally:
                            display.muted_sounds = ()
                            display.quiet = False
                    else:
                        # Go to next_player
                        player_launch = game.nb_darts

                    # ChtiMISS : the darts of a player taken out after his turn, its shocks not counted
                    if (player_launch >= game.nb_darts or post_dart == 1 or early_player_button == 1) and not players[actual_player].computer:
                        rpi.chtimiss.takeout()
                    # Autodarts, its darts taken out = Joueur suivant : the game waits for them, not
                    # the time given to take the darts out (the next player would play with the
                    # darts of the last one still in the target)
                    release_time = 0 if rpi.autodarts_takeout_next() or turn_gone else releasedartstime
                    # The turn ends (not the game) : its memories seen before the band covers the card
                    if post_dart not in (2, 3) and (player_launch == game.nb_darts or post_dart == 1):
                        wait_memories()
                    # DISPLAY RELEASE DARTS IF SOLO ENABLED (the turn ended by the game before the 3rd dart
                    # too : over the score at the 01, a number missed... post_dart 1)
                    if  (release_time > 0
                            and (player_launch == game.nb_darts or post_dart == 1
                                 or (dart_stroke in ('BTN_NEXTPLAYER', 'PLAYERBUTTON') and player_launch < game.nb_darts))
                            and post_dart not in (2,3)):
                        rpi.light_toys(['LIGHT_LASER'], False)
                        dispatcher.publish('release', limit=['TARGET', 'STRIP', 'OTHER'])
                        if release_time > 0:
                            # The game ended the turn at this dart (1 : next player, the 3rd dart of the 01, a
                            # number missed at Bermudes) : the screen was not drawn after it (the wait of
                            # Joueur suivant draws it) : drawn now, its last dart seen under the band
                            # The games with their own animation of the hit (display_hit : '01, Cricket, Chti 501,
                            # Mickey, Bob 27) do not draw the screen after the 3rd dart either
                            if post_dart == 1 or (dart_stroke != 'MISS' and callable(getattr(game, 'display_hit', None))):
                                ClickZones = game.refresh_game_screen(players, actual_round, game.max_round, 0, game.nb_darts, game.logo,
                                            game.headers, actual_player, OnScreenButtons=config_globals['onscreenbuttons'],
                                            Set=Set, MaxSet=nb_sets)
                            dmd.send_text(Lang.translate("release-darts"))
                            # The display « Moderne » : its band with the time left going round
                            modern_press = getattr(display, 'modern_press', None)
                            if not (modern_press is not None and modern_press(Lang.translate('release-darts'), release_time / 1000)):
                                display.message([Lang.translate('release-darts')], 0, None, 'middle', 'big')
                            released = wait_release(release_time, ClickZones)
                            # The darts touched while they are taken out : not those of the next player
                            rpi.drop_darts('while the darts were taken out')
                            if released == 'back' and not players[actual_player].computer \
                                    and early_player_button <= 0 and back_to_last_dart():
                                continue

                    """
                    Need a bit of clarification
                    """
                    # WAIT For Player Button... (MISS AND PLAYERBUTTON are voluntarily absent of this list)
                    if (
                          (net_status is None or players[actual_player].name in local_players)
                          and release_time == 0
                          and (player_launch == game.nb_darts or post_dart == 1 or early_player_button == 1)
                          and post_dart != 2
                          and post_dart != 3
                          or dart_stroke == 'PLAYERBUTTONFIRST'
                       ):
                        dart_stroke = 'PLAYERBUTTONFIRST'
                        rpi.light_toys(['LIGHT_NEXTPLAYER', 'LIGHT_BACK'], False)
                        ClickZones = game.refresh_game_screen(players, actual_round, game.max_round, 0, game.nb_darts, game.logo, game.headers,
                                    actual_player, OnScreenButtons=config_globals['onscreenbuttons'],
                                    Set=Set, MaxSet=nb_sets)

                        if net_status is None:
                            display.press_player(Lang.translate('release-darts-and-press-player'))
                            dispatcher.publish('release', limit=['TARGET', 'STRIP', 'OTHER'])
                        rpi.light_toys(['LIGHT_LASER'], False)
                        # The LED of Joueur suivant while waiting (LED des boutons : N times then
                        # lit, lit, off at once ; blinking and bursts : by the events of the wait)
                        rpi.button_led_wait_start('LIGHT_NEXTPLAYER')

                        # Game context, wait for PLAYERBUTTON only...
                        # (Autodarts : the darts taken out of the target are Joueur suivant)
                        rpi.autodarts_waiting = True
                        back_wanted = False
                        while dart_stroke not in ('PLAYERBUTTON', 'BTN_NEXTPLAYER', 'BTN_VALIDATE') and net_status is None:
                            logs.debug("Waiting for player to push PLAYERBUTTON...")
                            if players[actual_player].computer:
                                logs.debug("Player is computer...")
                                dart_stroke = rpi.listen_inputs(['num', 'alpha', 'fx', 'arrows'],
                                            ['escape', 'GAMEBUTTON', 'PLAYERBUTTON', 'single-click'],
                                                context='game',
                                                timeout=pnj_time, video_process=played_video, sound_process=played_sound
                                            )
                                if dart_stroke is False:
                                    dart_stroke = 'PLAYERBUTTON'
                            else:
                                dart_stroke = rpi.listen_inputs(['num', 'alpha', 'fx', 'arrows'],
                                            ['PLAYERBUTTON', 'BACKUPBUTTON', 'single-click'],
                                            context='game',
                                            events=[(rpi.button_led_period('LIGHT_NEXTPLAYER'), 'STROBE', ['LIGHT_NEXTPLAYER']), (wait_event_time, 'EVENT', 'wait'), \
                                                    (wait_event_time * 2, 'SOUND', 'snoring')], video_process=played_video, sound_process=played_sound)

                            logs.debug(f'dart_stroke = {dart_stroke}')
                            logs.debug(f'ClickZones = {ClickZones}')
                            if ClickZones:
                                Clicked = display.is_clicked(ClickZones[0], dart_stroke)
                                if Clicked:
                                    dart_stroke = Clicked

                            # Retour : the last dart played again, as before the last dart (Joueur suivant,
                            # then Retour, went back to the darts of the player before) ; not after
                            # Joueur suivant pressed early (its other darts were counted as missed)
                            if dart_stroke in BACK_KEYS and not players[actual_player].computer \
                                    and early_player_button <= 0:
                                back_wanted = True
                                break
                            # L'utilisateur demande la fin de la partie sur le joueur ordinateur
                            if dart_stroke == 'TIMEOUT' or (dart_stroke in ('BTN_GAMEBUTTON', 'GAMEBUTTON', 'BTN_CANCEL')
                                                            and display.ask_quit_game() is True):
                                break
                            # The volume, as during the darts
                            if dart_stroke in ('VOLUME-UP', 'VOLUME-DOWN', 'VOLUME-MUTE', 'BTN_VOLUME_UP', 'BTN_VOLUME_DOWN',
                                               'BTN_VOLUME_MUTE'):
                                display.adjust_volume(dart_stroke)
                            if dart_stroke in ('BTN_GAMEBUTTON', 'GAMEBUTTON', 'BTN_CANCEL'):
                                # Not left : the game shown again, the same wait
                                ClickZones = game.refresh_game_screen(players, actual_round, game.max_round, 0, game.nb_darts,
                                                game.logo, game.headers, actual_player, OnScreenButtons=config_globals['onscreenbuttons'],
                                                Set=Set, MaxSet=nb_sets)
                                # (with its band : what is waited for, and Joueur suivant when it is touched)
                                display.press_player(Lang.translate('release-darts-and-press-player'))
                        rpi.autodarts_waiting = False

                        if back_wanted:
                            if back_to_last_dart():
                                continue
                            dart_stroke = 'PLAYERBUTTON'

                        if net_status is not None:
                            if net_client.play(actual_round, actual_player, player_launch, 'FINALPLAYERBUTTON') == 'TIMEOUT':
                                break

                    # OR Wait that the REMOTE player has pushed PLAYERBUTTON (Net game only) (MISS AND PLAYERBUTTON are voluntarily absent of this list)
                    elif (
                             net_status is not None
                             and players[actual_player].name not in local_players
                             and releasedartstime == 0
                             and (player_launch == game.nb_darts or post_dart == 1 or early_player_button == 1)
                             and post_dart != 2
                             and post_dart != 3
                             or dart_stroke == 'PLAYERBUTTONFIRST'
                          ):
                        #game.refresh_game_screen(players, actual_round, game.max_round, 0, game.nb_darts, game.logo, game.headers,
                        #        actual_player, OnScreenButtons=config_globals['onscreenbuttons'],
                        #        Set=Set, MaxSet=nb_sets)
                        if not turn_gone:
                            display.press_player(Lang.translate('press-player-remote'), 'menu-alternate')
                        # Else its a net game and it's our turn to wait from network !
                        logs.debug("Waiting for remote player to push the FINALPLAYERBUTTON...")
                        # Wait to receive PLAYERBUTTON
                        #net_client.wait_someone_play(actual_round, actual_player, player_launch, 'FINALPLAYERBUTTON')
                        # If received, rewrite to PLAYERBUTTON for client
                        dart_stroke = 'PLAYERBUTTON'

                else:
                    # If not allowed to play (pre_dart = 4)
                    # Force BACKUPBUTTON again (double BACKUPTURN) if someone pressed BackupButton and that the previous player is not allowed to play neither
                    if prev_dart_stroke in ['BTN_BACK', 'BACKUPBUTTON']:
                        dart_stroke = prev_dart_stroke
                    else:
                        dart_stroke = 'PLAYERBUTTON'

                dispatcher.publish('off', limit=['TARGET', 'STRIP', 'OTHER'])
                #
                # Step 2 : All the differents possibilities
                #

                logs.debug(f"At this stage, post_dart returns {post_dart}, early_player_button is {early_player_button}, and missed_dart is {missed_dart}")
                logs.debug("Memo: 0: nothing special, 1: jump to next player,  2: game over, 3: victory, 4: current player not allowed to play")

                # Is there a winner after this round ?
                # (also when the game ended the turn before its last dart : a Bull at the first dart of
                # the Bowling, a total out of reach in Target ; at the last round, a round more was played)
                if actual_player + 1 >= players_count and (player_launch >= game.nb_darts or pre_dart == 4
                                                           or post_dart in (1, 4)):
                    # post_round_check return id of winner
                    post_round_handler = game.post_round_check(players, actual_round, actual_player)
                    publish_match()
                    logs.debug(f"At this stage, post_round returns {post_round_handler}")
                    # (None : a draw, as an int : None['return_code'] stopped the game on a tie at Bermuda, Up Down)
                    if post_round_handler is None or type(post_round_handler) is int:
                        post_round = post_round_handler
                        post_round_handler = game.init_handler()
                        post_round_handler['post_round'] = post_round
                    else:
                        post_round = post_round_handler['return_code']

                # Maybe draw
                if post_round is None:
                    best_scores = []
                    set_winner = ""
                    # The players tied : said by the game (Fiesta : the fewest points win), else
                    # the best score
                    tied = game.tied_players(players) if hasattr(game, 'tied_players') else None
                    if tied:
                        set_winner = ",".join(str(name) for name in tied)
                    else:
                        for player in players: best_scores.append(player.score)
                        for player in players:
                            if player.score == max(best_scores):
                                set_winner += ("," if set_winner != "" else "") + str(player.name)
                    set_done = True
                        
                # Victory
                elif post_round >= 0:
                    # Set win : to the winner the game gives (at the round limit, not the last to throw)
                    set_winner = post_round
                    next((p for p in players if p.ident == set_winner), players[actual_player]).sets += 1
                    set_done = True
                    Sets[Set][3] = game.get_player_name(players, set_winner)
                    Sets[Set][5] = game.get_darts_thrown(players, set_winner)

                elif post_dart == 3 or early_player_button == 3 or missed_dart == 3:
                    # Set win
                    set_winner = game.winner
                    next((p for p in players if p.ident == set_winner), players[actual_player]).sets += 1
                    logs.debug("Set won by {}".format(set_winner))
                    set_done = True
                    Sets[Set][3] = game.get_player_name(players, set_winner)
                    Sets[Set][5] = game.get_darts_thrown(players, set_winner)

                # Game Over
                elif post_dart == 2 or early_player_button == 2 or missed_dart == 2 or post_round == -1:
                    logs.debug("Last round reached. No winner ...")

                    # Dispacth messages
                    dispatcher.publish('gameover', limit=['TARGET', 'STRIP', 'OTHER'])
                    dmd.send_text(Lang.translate('last-round-reached'))

                    display.play_sound('whatamess')
                    display.message([Lang.translate('last-round-reached')], None, None, 'middle', 'big')

                    # Terminate match
                    set_done = True
                elif post_round_handler['announcement'] is not None:
                    dmd.send_text(post_round_handler['announcement'])
                    display.message([post_round_handler['announcement']], 0, None, 'middle', 'big')
                    display.speech(post_round_handler['announcement'], speed=post_round_handler['speech_speed'])

                if not match_done and not set_done:
                    # Next hit, please !
                    if not game.free_launch:
                        player_launch += 1

                    # Next Player ?
                    if player_launch > game.nb_darts or post_dart in (1, 4) or dart_stroke == 'PLAYERBUTTON':
                        # The sound of the last dart (a mockery) : not waited for (the next player
                        # waited for its end, several seconds after the time to take the darts out) ;
                        # it goes on until the first dart of the next player, which fades it out
                        if played_sound is not None and played_sound.get_busy():
                            logs.debug("Sound of the end of the turn : not waited for, faded out by the next dart")
                            turn_end_sound = played_sound
                        played_sound = None

                        if not players[actual_player].computer:
                            rpi.light_toys(['LIGHT_LASER'])
                        # dont show/play next player if a player is not allowed to play
                        if pre_dart != 4 and not turn_gone:
                            # The segments of this player : not lit again after the animations
                            dispatcher.publish('nogoal', limit=['TARGET'])
                            dispatcher.publish('nextplayer', players[actual_player].name, limit=['TARGET', 'STRIP', 'OTHER', 'LIGHT', 'STROBE'])
                            # The music or the announcement of the next player : not over the sound
                            # of the end of the turn
                            if turn_end_sound is not None and (handler['announcement'] is not None or nextplayer_music):
                                if turn_end_sound.get_busy():
                                    turn_end_sound.fadeout(NEXT_MUSIC_FADE)
                                turn_end_sound = None
                            if handler['announcement'] is not None:
                                logs.debug(f"announcement {handler['announcement']} ({handler['speech_speed']})")
                                dmd.send_text(handler['announcement'])
                                display.message([handler['announcement']], 0, None, 'middle', 'big')
                                display.speech(handler['announcement'], speed=handler['speech_speed'])
                            elif nextplayer_music:
                                # Not waited for : Joueur suivant takes the strip « Appuyez... » away
                                # and the next player is said at once, the music under it (it stayed
                                # until the end of the music, 11 s on the borne) ; faded out by its
                                # first dart (see next_music)
                                next_music = display.play_sound('next_player', duration=sound_duration)
                                # « Joueur suivant » said, then the name (see sound_start_round) : the voice of the
                                # game with the music of a theme (its folder next_player : musics only)
                                next_voice = next_music
                                if File.is_dir('next_player', 'sounds'):
                                    next_voice = display.play_sound(f'{Config.root_dir}/sounds/next_player.ogg')

                        actual_player += 1
                        player_launch = 1

                        # Coin acceptor, mode time : no time left at the end of the turn, a coin
                        # asked ; none : the game stops
                        if not display.coins_time_up():
                            match_done = True
                            set_done = True
                            interrupted = True
                            last_game_screen = None

                    # Next Round ? - Only jump to next round if there is no victory, no match end (give more accurate stats)
                    if actual_player >= players_count:
                        actual_player = 0
                        actual_round += 1

                elif not interrupted:
                    send_stats(Game, players_count, game_options, Config.rpi_version, "finished", competition_mode, play_id, version, set_number=Set + 1, network=game_type in ('netjoin', 'netcreate'))
                else:
                    send_stats(Game, players_count, game_options, Config.rpi_version, "interrupted", competition_mode, play_id, version, set_number=Set + 1, network=game_type in ('netjoin', 'netcreate'))
                    last_game_screen = None

            # Set Done
            rpi.light_toys(['LIGHT_LASER'], False)
            i = 0
            Sets[Set][2] = datetime.datetime.now()
            Sets[Set][4] = actual_round

            # The winner of the match when the sets played reach their limit : the most sets won (tied : names
            # separated by commas, « Égalité » on the screen of the end)
            match_winner = None
            if nb_sets == 1:
                match_done = True
            else:
                for player in players:
                    if player.sets == nb_sets:
                        match_done = True
                        game.winner = player.ident
                    i += 1
                # Sets drawn (or ended without a winner) gave no set to anyone : at most as many sets as the
                # match takes without any drawn (each player one set short, then the winning one), not for ever
                most_sets = len(players) * (nb_sets - 1) + 1
                if not match_done and not interrupted and Set + 1 >= most_sets:
                    match_done = True
                    best = max(player.sets for player in players)
                    leaders = [player for player in players if player.sets == best]
                    if len(leaders) == 1:
                        match_winner = game.winner = leaders[0].ident
                    else:
                        match_winner = ",".join(str(player.name) for player in leaders)
                    logs.info(f"Match : {Set + 1} sets played (at most {most_sets}), "
                              f"{'won by ' + leaders[0].name if len(leaders) == 1 else 'tie of ' + match_winner} "
                              f"({best} set(s))")

            if not interrupted:
                if set_winner is not None:
                    if type(set_winner) is str and set_winner.find(',') > 0:
                        logs.debug("Draw by {}".format(set_winner))
                    else:
                        Sets[Set][5] = game.get_darts_thrown(players, set_winner)
                        logs.debug("Set {} won by {}".format(Set, game.get_player_name(players, set_winner)))

                # The summary of the game (include/cresult.py) : written in the journal of the games of the
                # borne (include/cjournal.py, the cards of the players) ; an online game : given to the
                # server too (the statistics of the accounts)
                set_result = set_winner
                if match_winner is not None:
                    # From now on the winner of the match (the screen of the end, the journal), not of the last set
                    set_winner = match_winner
                try:
                    if online_result is None:
                        online_result = cresult.OnlineResult(Game.replace(' ', '_'), display.teaming)
                    online_result.add_set(game, players, set_result)
                    if match_done:
                        summary = online_result.make(players, set_winner, nb_sets)
                        # A match of a tournament of RaspyHub chosen in Qui joue ? : said in the game if it was
                        # played as the tournament wants it (its two players, its game or one of its family)
                        tournament = display.tournament_match
                        match_id = None
                        if tournament is not None and net_status is None:
                            same_game = tournament['game'] == Game.replace(' ', '_') if tournament['game'] else \
                                tournament['family'] in ('any', summary.get('family'))
                            if same_game and sorted(player.name for player in players) == sorted(tournament['players']):
                                match_id = tournament['match']
                            if display.menu_target is not None and display.menu_target == tournament.get('target'):
                                display.menu_target = None
                            display.tournament_match = None
                        if game_counted:
                            cjournal.add(summary, players, Game, 'online' if net_status is not None else 'borne',
                                         Sets[0][1], display.remote_players, logs,
                                         getattr(net_client, "remote_uids", None) if net_status is not None else None,
                                         match_id, cimposed.played(game_options),
                                         getattr(net_client, "remote_robots", ()) if net_status is not None else ())
                            # The borne linked to RaspyHub : the game of its linked players sent (include/craspyhub.py)
                            craspyhub.send_games_later(version, logs)
                        if net_status is not None:
                            net_client.send_result(summary)
                except Exception as error:    # pylint: disable=broad-except
                    logs.error(f"Journal / online game : result of {Game} not kept or not sent ({error})")

                if match_done and net_status is not None and net_client.replays:
                    # Another game in the same room : what the others want, followed from now on
                    display.replay = creplay.Replay(logs, net_client, replay_epoch)

                if match_done or nb_sets == 1:
                    # The screen of the end of the game (include/cendscreen.py) : the game, its players, the winner
                    display.end_context = {'game': game, 'players': players, 'winner': set_winner, 'sets': nb_sets,
                                           'again': ask_again}
                    end_context = display.end_context
                    display.end_choice = None
                    # The game counted in the statistics (of the day, of the players) when the game did not
                    # record its end itself (Switch, Tower, Castle... : their darts counted, not their games)
                    try:
                        drawn = set_winner is None or (isinstance(set_winner, str) and ',' in set_winner)
                        ctrophies.record_game_end_if_missing(players, None if drawn else game.get_player_name(players, set_winner), Game)
                        ctrophies.show_pending_trophies()
                    except Exception as error:    # pylint: disable=broad-except
                        logs.error(f"Statistics : end of {Game} not recorded ({error})")
                    # The records of the borne (local DB) : written at the end of every game (not only
                    # when its statistics are looked at), for the players of this borne only
                    try:
                        game.game_stats([player for player in players if player.name not in display.remote_players],
                                        actual_round, scores)
                    except Exception as error:    # pylint: disable=broad-except
                        logs.error(f"Statistics : records of {Game} not written ({error})")
                    # The photo of the last dart (taken in the background) seen before the winner ;
                    # then the QR code of the memories of the game, drawn in the screen of the end
                    camera.wait_last_memory(display.idle_turn)
                    display.end_context['qr'] = camera.qr_later()
                    if set_winner is not None:
                        logs.debug("And the winner is...")
                        if type(set_winner) is str and set_winner.find(',') > 0:
                            # A tie (of the game, or of the match at its limit of sets)
                            txtwinner = "{} : {}".format(Lang.translate('online-result-tied'), set_winner.replace(',', ', '))
                        else:
                            txtwinner = "{} : {}".format(Lang.translate('winner'), game.get_player_name(players, set_winner))

                        #display.message([txtwinner], None, None, 'middle', 'big', bg_color='menu-ok')
                        display.set_end_of_game_winner(txtwinner)
                        dmd.send_text(txtwinner)
                        dispatcher.publish('winner', limit=['TARGET', 'STRIP', 'OTHER', 'LIGHT', 'STROBE'])
                        rpi.light_toys(['LIGHT_CELEBRATION'], delay=int(config_advanced['victory-celebration-delay']))
                        # The video WINNER of the theme if there is one, to its end, then the winner said
                        if not competition_mode:
                            video_player.play_event('WINNER', wait=True)
                        # Said by the screen of the end (Screen.end_screen_menu) : « Et le gagnant est... »
                        # and the music from its first picture, the name when the card of the winner turns
                        if type(set_winner) is str and set_winner.find(',') > 0:
                            display.end_winner_said = set_winner
                        else:
                            display.end_winner_said = game.get_player_name(players, set_winner)
                    else:
                        logs.debug("No winner")
                        display.end_winner_said = None
                        txtwinner = Lang.translate('nowinner')
                        #display.message([txtwinner], None, None, 'middle', 'big', bg_color='menu-warning')
                        display.set_end_of_game_winner(txtwinner)
                        dmd.send_text(txtwinner)

                    if nb_sets > 1:
                        last_game_screen = display.display_sets(Sets, end_of_game=match_done)
                    else:
                        last_game_screen = game.refresh_game_screen(players, actual_round, game.max_round, game.nb_darts - player_launch + 1,
                                game.nb_darts, game.logo, game.headers, actual_player, OnScreenButtons=config_globals['onscreenbuttons'], end_of_game=True)
                    last_game_screen = display.end_choice or last_game_screen
                    # An online game : the statistics, then the screen of the winner again (the others
                    # may ask for another game)
                    while last_game_screen == 'stats' and display.replay is not None:
                        # (over the background of the menus and the whole screen, as after a local game)
                        cband.leave(display)
                        display.reset_background()
                        show_stats()
                        display.end_context = end_context
                        last_game_screen = display.end_of_game_menu()
                    logs.debug(f"You choosed {last_game_screen} nb_sets={nb_sets}")
                    if last_game_screen in ('startagain', 'change'):
                        stats_screen = last_game_screen
                    else:
                        if net_status in ('YOUARESLAVE', 'YOUAREMASTER') or competition_mode:
                            video_player.set_level(Config.get_value('SectionGlobals', 'videos'))
                            image_player.set_level(Config.get_value('SectionGlobals', 'videos'))

                else:
                    if isinstance(set_winner, str):
                        # A set drawn (the game gave None : the names of the best, separated by commas) : said,
                        # no set given (players[set_winner] took a name for a place : TypeError)
                        txtwinner = f"{Lang.translate('online-result-tied')} : {set_winner.replace(',', ', ')}"
                        logs.debug(f"txtwinner = {txtwinner}")
                        dmd.send_text(txtwinner)
                        display.message([txtwinner], 2000, None, 'middle', 'big')
                        set_winner = None
                    if set_winner is not None:
                        # Set won by ...set_winner
                        txtwinner = f"{Lang.translate('setwinneris')} {game.get_player_name(players, set_winner)}"
                        logs.debug(f"txtwinner = {txtwinner}")
                        dispatcher.publish('setwinner', limit=['TARGET', 'STRIP', 'OTHER', 'LIGHT', 'STROBE'])
                        dmd.send_text(txtwinner)
                        rpi.light_toys(['LIGHT_CELEBRATION'], delay=int(config_advanced['set-celebration-delay']))
                        display.set_end_of_game_winner(txtwinner)
                        display.speech(txtwinner)

                        display.play_sound('set_victory', duration=sound_duration)
                        
                        camera.show_qr_code_for_pictures_videos()

                        last_game_screen = game.refresh_game_screen(players, actual_round, game.max_round, game.nb_darts - player_launch + 1,
                            game.nb_darts, game.logo, game.headers, actual_player, OnScreenButtons=config_globals['onscreenbuttons'], endOfSet=[Sets, game.get_player_name(players, set_winner)],
                            Set=Set, MaxSet=nb_sets)
                    else:         
                        camera.show_qr_code_for_pictures_videos()
                        
                        last_game_screen = game.refresh_game_screen(players, actual_round, game.max_round, game.nb_darts - player_launch + 1,
                            game.nb_darts, game.logo, game.headers, actual_player, OnScreenButtons=config_globals['onscreenbuttons'], Set=Set, MaxSet=nb_sets)

                    logs.debug(f"You choosed {last_game_screen} nb_sets={nb_sets}")

                    if net_status == 'YOUAREMASTER':
                        display.display_sets(Sets, end_of_game=match_done)
                    elif net_status == 'YOUARESLAVE':
                        display.display_sets(Sets, end_of_game=match_done, wait=False)
                    else:
                        display.display_sets(Sets, end_of_game=match_done)


                    set_done = False
                    set_winner = None
                    interrupted = False
                    # Round init
                    actual_round = 1
                    # Player Launch Init
                    player_launch = 1
                    # Actual Player Init
                    actual_player = 0
                    # Shutown leds
                    rpi.target_leds = ''
                    rpi.target_leds_blink = ''
                    # Dart Stroke Init
                    dart_stroke = None
                    # Increment the number of Match done
                    match_qty += 1
                    # Backup of the Hit for a usage in following round
                    prev_dart_stroke = None
                    # Increase set
                    Set += 1
                    Sets.append([Set + 1, datetime.datetime.now(), None, -1, 0, 0])

                    logs.debug("config_globals['keeporder']={}".format(config_globals['keeporder']))
                    if not config_globals['keeporder'] or net_status is not None:
                        try:
                            game.next_set_order(players)
                        except Exception as exception:
                            logs.error("Unable to order players from previous results. Error was {exception}")

                    for player in players:
                        player.new_set()
                    if net_status == 'YOUAREMASTER':
                        net_client.next_set(",".join([player.name for player in players]))
                    elif net_status == 'YOUARESLAVE':
                        all_players = net_client.wait_next_set(Set)

            else:
                if net_status in ('YOUARESLAVE', 'YOUAREMASTER') or competition_mode:
                    video_player.set_level(Config.get_value('SectionGlobals', 'videos'))
                    image_player.set_level(Config.get_value('SectionGlobals', 'videos'))
                  
        camera.close_qr_popup()                    
        display.end_context = None
        camera.game_end()
        display.bganim.game(False)
        File.remember(False)
        # (the whole screen again after a game drawn in the band 16:9)
        cband.leave(display)
        
        display.file_class.reset_theme(Config.get_value('SectionGlobals', 'colorset'))
        display.define_constants(True, Font=Config.get_value('SectionGlobals', 'font', False))
        display.init_colorset()
        display.reset_background()
        match_presence(False)
        # Match Done
        if game_type not in ('restart', 'quit', 'shutdown'):
            ###############
            # MATCH IS OVER
            ###############

            # Quit if it was a network game
            logs.debug("This game is over")
            if net_status is not None and (display.replay is None or stats_screen not in ('startagain', 'change')):
                leave_room()

            # On eteint la cible si besoin
            dispatcher.publish('off', limit=['TARGET', 'STRIP', 'OTHER'])
            # Out of the game : the light out of games again
            idle_light(True)
            # LED of the buttons : their state out of games (LED des boutons)
            rpi.button_leds_context(False)

            # The statistics of the game (its records written in the local DB at its end)
            if last_game_screen == 'stats':
                show_stats()
            # A game out of the statistics : its records (written for the screens of its end) taken out again
            if not game_counted:
                scores.forget_game(logs)

            # Exiting if it was direct_play mode and that the user pressed escape
            if stats_screen == 'escape' and direct_play:
                direct_play = False

            # Back to the menus (Menu, after the statistics) : the sounds of the end of the game cut
            # (the music of the winner went on over the menus) ; Rejouer cuts them itself
            if stats_screen not in ('startagain', 'change'):
                display.stop_sounds()

finally:
    # An error (not Quitter, Arret, Redemarrer) : it goes on once this block is done
    crashed = sys.exc_info()[0] is not None
    if crashed and not issubclass(sys.exc_info()[0], (KeyboardInterrupt, SystemExit)):
        # Its report, shown once RaspyDarts.sh has started the game again (include/cerrors.py)
        cerrors.record('crash', version, game=globals().get('Game') or globals().get('selected_game'))
    rpi.gpio_flush()
    # Quit or restart
    led_servers.ended()

    # Leaving : off, whatever the settings of the LED of the buttons
    rpi.light_toys(['LIGHT_NEXTPLAYER', 'LIGHT_BACK', 'LIGHT_CELEBRATION', 'LIGHT_NAVIGATE', 'LIGHT_VALIDATE', 'LIGHT_PLAYERS'], \
            False, raw=True)

    # Leaving : the light out of games off (the LEDs do not stay lit on the desktop)
    idle_light(False)
    # What happens said simply (« Shutting down servers » before a restart to install an update
    # was hardly understood) : a restart for the update, a restart, or leaving
    # (big, with the effect of the messages ; the switching off of the borne or the way back to
    # the desktop said in the language of the game, not « Shutting down servers »)
    try:
        # (over the animated background, which goes on until the end : see goodbye)
        display.bganim.game(False)
        display.bganim.enter('main')
        if game_type == 'restart' and cupdate.load_pending(logs, version) is not None:
            display.message([Lang.translate('update-restarting')], wait=0, refresh=True, size='big')
        elif game_type == 'restart':
            display.message([Lang.translate('restarting')], wait=0, refresh=True, size='big')
        elif game_type == 'shutdown':
            display.message([Lang.translate('leaving-shutdown')], wait=0, refresh=True, size='big')
        else:
            display.message([Lang.translate('leaving-desktop')], wait=0, refresh=True, size='big')
    except Exception:    # pylint: disable=broad-except
        pass

    logs.debug("Sending quit signal to external servers")
    # A background of a style of score still shown : stopped
    dmd.game_end()
    rpi.chtimiss.stop()
    if game_type == 'shutdown':
        # Volontary exit : play leds animation
        goodbye(['TARGET', 'STRIP', 'DMD', 'OTHER'])

    #if display.thread is not None:
     #   display.thread.join()

    if game_type == 'quit':
        if display.fullscreen and debuglevel == 2:
             display.create_screen(True, False)
             display.display_background()
             display.update_screen()
             logs.debug("Actived by debuglevel == 2 : no FULLSCREEN when EXIT")
        goodbye(['TARGET', 'STRIP'])
        logs.debug("Stop TARGETLEDS and STRIPLEDS when EXIT")
        logs.debug("Exit")
        # Sortie forcee : sinon un thread non-daemon encore actif (ex: fondu
        # audio bloque sur le peripherique son) peut empecher Python de se
        # terminer, laissant l'ecran fige sur "Shutting down servers".
        # os._exit() termine immediatement le process et rend la main au
        # wrapper RaspyDarts.sh -> retour au bureau garanti.
        sys.stdout.flush()
        os._exit(0)
    elif game_type == 'shutdown':
        import subprocess
        logs.debug("Shutdown")
        # Default False : get_value gives the default for a value False (« Non » read as Oui) ;
        # the default Oui comes from the default settings (cconfig)
        dmd.shutdown(bool(Config.get_value('SectionGlobals', 'dmd_shutdown', False)))
        # By sudo (given without a password by install_on_pi.sh / install_on_pc.sh) : poweroff alone
        # asks polkit, which may refuse it to a program out of the local session (PC Linux)
        for command in (['sudo', '-n', 'poweroff'], ['poweroff']):
            done = subprocess.run(command, capture_output=True, text=True, check=False)
            if done.returncode == 0:
                break
            logs.error(f"Shutdown : {' '.join(command)} refused ({done.returncode}) {done.stderr.strip()}")
    elif game_type == 'restart':
        try:
            f = open("restart", "w", encoding="utf-8")
            f.write("")
            f.close()
            logs.debug("Restart")
        except:
            logs.debug("Unable to create restart file")

    if crashed:
        # Stopped by an error : its trace in the log, then the same forced exit as Quitter.
        # Without it, a thread still active kept Python running : the window gone, the
        # terminal of RaspyDarts.sh waited for ever (it shows the end of the log)
        import traceback
        traceback.print_exc()
        sys.stdout.flush()
        sys.stderr.flush()
        os._exit(1)
