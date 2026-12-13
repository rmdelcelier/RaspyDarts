#!/usr/bin/env python3
import fcntl
from pathlib import Path
import argparse
import sys
import struct
import os
import json
import subprocess
import time
from vosk import Model, KaldiRecognizer, SetLogLevel

lock = open(os.path.expanduser('~/.raspyvoice.lock'), 'a')
try:
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
except BlockingIOError:
    raise SystemExit('RaspyVoice est deja actif.')
os.nice(max(0, 10-os.nice(0)))
SetLogLevel(-1)
commands = {}
def add(phrases, key, label):
    for wake in ('fléchettes', 'fléchette'):
        for phrase in phrases:
            commands[wake+' '+phrase] = (key, label)
add(['joueur suivant'], 'space', 'Joueur suivant')
add(['annuler', 'annule le dernier tir'], 'b', 'Annulation')
add(['raté', 'tir manqué'], 'm', 'Tir manqué')
add(['menu principal', 'retour au menu', 'retour au menu principal', 'annule la partie'], 'quit_game', 'Retour au menu principal')
add(['augmente le volume', 'monte le son'], 'plus', 'Volume +')
add(['baisse le volume', 'baisse le son'], 'minus', 'Volume -')
add(['coupe le son'], 'u', 'Bascule muet')
add(['lance un mickey', 'lance mickey', 'lance un miquet', 'jeu préféré'], 'fav1', 'Mickey')
add(['lance trois cent un', 'lance un trois cent un', 'lance un trois cent', 'lance un trois cents un'], 'fav2', '301')
add(['lance un entraînement', 'lance entraînement', 'lance practice'], 'fav3', 'Practice')
add(['lance un cricket', 'lance cricket'], 'fav4', 'Cricket')
add(['change de thème', 'thème suivant'], 'theme_next', 'Theme suivant')
add(['redémarre le jeu', 'relance le jeu', 'relance le logiciel', 'redémarre le logiciel'], 'restart_software', 'Redemarrage du logiciel')
# Les favoris sont choisis par le proprietaire, jamais ecrases.
config_path = os.path.expanduser('~/.config/raspyvoice/commands.json')
with open(config_path, encoding='utf-8') as stream:
    settings = json.load(stream)
stamp = os.stat(config_path).st_mtime_ns
while not settings.get('enabled', False):
    time.sleep(1)
    if os.stat(config_path).st_mtime_ns != stamp:
        os.execv(sys.executable, [sys.executable, __file__])
for phrase, (key, label) in list(commands.items()):
    if key.startswith('fav'):
        slot = settings['favorites'].get(key)
        if slot not in tuple('fav'+str(i) for i in range(1,10)):
            del commands[phrase]
        else:
            commands[phrase] = (slot, label)
model = Model(os.path.expanduser('~/vosk-model-small-fr-0.22'))
rec = KaldiRecognizer(model, 16000, json.dumps(list(commands)+['[unk]'], ensure_ascii=False))
micro = subprocess.Popen(['arecord','-D',settings.get('microphone','default'),'-q','-t','raw','-f','S16_LE','-r','16000','-c','1'], stdout=subprocess.PIPE)
last = 0
last_level = 0
reload_config = False
print('RaspyVoice V4.1 pret. Ctrl+C pour arreter.', flush=True)
try:
    while True:
        if os.stat(config_path).st_mtime_ns != stamp:
            reload_config = True
            break
        data = micro.stdout.read(8000)
        if data and time.monotonic()-last_level > 0.5:
            level = min(100, int(max(abs(v[0]) for v in struct.iter_unpack('<h',data[:len(data)//2*2]))*100/32768))
            status=Path(config_path).parent/'micro.json'
            tmp=status.with_suffix('.tmp'); tmp.write_text(json.dumps({'level':level,'time':time.time()})); os.replace(tmp,status)
            last_level=time.monotonic()
        if not data:
            print('Microphone arrete.', flush=True)
            break
        if not rec.AcceptWaveform(data):
            continue
        phrase = json.loads(rec.Result()).get('text','')
        if phrase:
            print('Entendu :', phrase, flush=True)
        if phrase not in commands or time.monotonic()-last <= 3:
            continue
        key, label = commands[phrase]
        if not key:
            print(label + ' : raccourci favori non configure.', flush=True)
            continue
        try:
            title = subprocess.check_output(['xdotool','getactivewindow','getwindowname'], text=True).strip()
            if not title.lower().startswith('raspydarts'):
                print('RaspyDarts doit etre au premier plan.', flush=True)
                continue
            if key == 'restart_software':
                path = os.path.expanduser('~/.raspyvoice_favorite.json')
                with open(path + '.tmp', 'w', encoding='utf-8') as stream:
                    json.dump({'slot': 'restart_software_v32', 'time': time.time()}, stream)
                os.replace(path + '.tmp', path)
                print('Relance du logiciel : menu principal uniquement.', flush=True)
            elif key in ('theme_next',) + tuple('fav'+str(i) for i in range(1,10)):
                path = os.path.expanduser('~/.raspyvoice_favorite.json')
                with open(path + '.tmp', 'w', encoding='utf-8') as stream:
                    json.dump({'slot': key, 'time': time.time()}, stream)
                os.replace(path + '.tmp', path)
                print('Demande de favori : menu principal uniquement.', flush=True)
            elif key == 'quit_game':
                window = subprocess.check_output(['xdotool', 'getactivewindow'], text=True).strip()
                subprocess.run(['xdotool', 'key', 'g'], check=True)
                time.sleep(0.8)
                if subprocess.check_output(['xdotool', 'getactivewindow'], text=True).strip() == window:
                    subprocess.run(['xdotool', 'key', 'g'], check=True)
            else:
                subprocess.run(['xdotool','key',key], check=True)
            print('Commande envoyee : '+label, flush=True)
            last = time.monotonic()
        except (OSError, subprocess.SubprocessError) as exc:
            print('Erreur clavier :', exc, flush=True)
except KeyboardInterrupt:
    pass
finally:
    micro.terminate()
    micro.wait()

if reload_config:
    os.execv(sys.executable, [sys.executable, __file__])
