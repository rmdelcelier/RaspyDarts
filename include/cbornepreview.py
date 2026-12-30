import subprocess
import threading
from include import caudiomix as mix, cvoicetone

def play(raw, tone, share, tell, rate, channels):
    try:
        sinks=mix.devices('sinks')
        target=mix.destination(sinks, mix.pactl('get-default-sink'), mix.mixer.output)
        if not target or not mix.bluetooth(target):
            raise ValueError('Enceinte Bluetooth déconnectée')
        if target.get('mute') or not any(int(x['value']) for x in target.get('volume',{}).values()):
            raise ValueError('Volume Bluetooth coupé dans Linux')
        if not share:
            raise ValueError('Jeu à 0 % : déplace le curseur vers la gauche')
        if not raw or not any(raw):
            raise ValueError('Le fichier T20.ogg est vide ou silencieux')
        label=target.get('description') or target['name']
        tell('Lecture du triple 20 • '+label)
        payload=cvoicetone.filtered(raw,rate,channels,tone)
        # Lead-in to let a suspended Bluetooth output wake up.
        payload=bytes((rate//2)*channels*2)+payload+bytes((rate//4)*channels*2)
        cmd=['pacat','--playback','--raw','--format=s16ne',f'--channels={channels}',f'--rate={rate}',
             '--client-name=RaspyDarts','--stream-name=Triple 20','--device='+target['name'],
             '--volume='+str(round(65536*(.65*share/100)**(1/3)))]
        r=subprocess.run(cmd,input=payload,capture_output=True,timeout=12)
        if r.returncode:
            raise ValueError(r.stderr.decode(errors='replace').strip() or 'Lecture refusée')
        tell('Lecture terminée • '+label)
    except Exception as exc:
        tell('Erreur : '+str(exc))

_worker = None
def start(tone, share):
    global _worker
    import pygame
    from pathlib import Path
    if _worker and _worker.is_alive():
        return
    rate, fmt, channels = pygame.mixer.get_init()
    if fmt != -16:
        raise ValueError('Format PCM incompatible')
    sample = Path(__file__).resolve().parents[1]/'sounds/T20.ogg'
    raw = pygame.mixer.Sound(str(sample)).get_raw()
    _worker = threading.Thread(target=play,args=(raw,tone,share,print,rate,channels),daemon=True)
    _worker.start()
