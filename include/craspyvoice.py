import os, json, subprocess, re
from pathlib import Path
CFG = Path.home()/'.config/raspyvoice/commands.json'
LABELS = ['Mickey', '301', 'Practice', 'Cricket']

def menu_button(buttons):
    b = {'id':'raspyvoice','action':'raspyvoice','text':'RaspyVoice','style':'classic','place_free':True}
    # Explicit positions in custom themes: find an unused rectangle, without moving existing buttons.
    places = [x.get('place') for x in buttons if isinstance(x.get('place'),dict)]
    if places:
        try:
            rects = [(float(x['x']),float(x['y']),float(x['width']),float(x['height'])) for x in places]
            for x in (.72,.38,.02):
                for y in (.88,.78,.68,.58,.48,.38,.28,.18):
                    w,h=.25,.075
                    if all(x+w<=a or a+c<=x or y+h<=d or d+e<=y for a,d,c,e in rects):
                        b['place']={'x':x,'y':y,'width':w,'height':h}; return b
        except (ValueError,TypeError,KeyError): pass
    return b

def choose(screen,title,entries):
    items=[{'id':str(i),'action':str(i),'text':label} for i,label in enumerate(entries)]
    items.append({'id':'back','action':'back','text':'Retour','shortcut':'escape','footer':'left'})
    return screen.run_menu('raspyvoice_config',items,items,title=title).get('action')

def settings_menu(screen):
    try:
        settings=json.loads(CFG.read_text())
        settings.setdefault('favorites',{})
        while True:
            favs=screen.favorites().numbered()
            names={slot:f['game'] for slot,f in favs}
            labels=['Reconnaissance : '+('Active' if settings.get('enabled',False) else 'Inactive'), 'Micro : '+settings.get('microphone','default')]
            labels += [name+' : '+names.get(settings['favorites'].get('fav'+str(i)), 'Non configure') for i,name in enumerate(LABELS,1)]
            labels += ['Tester le micro','Commandes vocales','Enregistrer']
            action=choose(screen,'RaspyVoice V4.1',labels)
            if action=='back': return
            if action=='0': settings['enabled']=not settings.get('enabled',False)
            elif action=='1':
                output=subprocess.run(['arecord','-l'],capture_output=True,text=True,timeout=5).stdout
                devices=['default']
                for card,dev in re.findall(r'(?:card|carte)\s+(\d+):.*?(?:device|périphérique)\s+(\d+):',output):
                    devices.append('plughw:'+card+','+dev)
                a=choose(screen,'Microphone',devices)
                if a!='back': settings['microphone']=devices[int(a)]
            elif action in ('2','3','4','5'):
                slots=['']+[slot for slot,_ in favs]
                a=choose(screen,'Choisir un favori',['Desactive']+[slot+' : '+f['game'] for slot,f in favs])
                if a!='back':
                    key='fav'+str(int(action)-1); slot=slots[int(a)]
                    if slot: settings['favorites'][key]=slot
                    else: settings['favorites'].pop(key,None)
            elif action=='6':
                # Non-invasive test: show the latest audio level reported by the running recognizer.
                try:
                    status=json.loads((CFG.parent/'micro.json').read_text())
                    import time
                    msg='Niveau micro : '+str(status['level'])+' %' if time.time()-status['time']<3 else 'Micro inactif'
                except (OSError,ValueError,KeyError): msg='Micro inactif'
                screen.message([msg,'Parlez puis relancez le test.'],2500,None,'middle')
            elif action=='7':
                choose(screen,'Dire Fléchettes puis...', ['Joueur suivant / Annuler / Raté','Menu principal','Monte le son / Baisse le son / Coupe le son','Lance un Mickey / Lance trois cent un','Lance un entraînement / Lance un cricket','Change de thème / Relance le logiciel'])
            elif action=='8':
                tmp=CFG.with_suffix('.tmp'); tmp.write_text(json.dumps(settings,indent=2)); os.replace(tmp,CFG)
                screen.message(['RaspyVoice : réglages enregistrés'],1500,None,'middle'); return
    except Exception as exc:
        screen.logs.error('RaspyVoice: '+str(exc))
        screen.message(['RaspyVoice : erreur de configuration'],2000,None,'middle')


REQUEST = Path.home() / '.raspyvoice_favorite.json'

def installed():
    return CFG.is_file() and (Path.home() / 'raspyvoice/bin/python').is_file()

def request_pending():
    return REQUEST.is_file()

def take_request():
    import time
    try:
        raw = REQUEST.read_text(encoding='utf-8')
        REQUEST.unlink()
        settings = json.loads(CFG.read_text(encoding='utf-8'))
        if not settings.get('enabled', False):
            return None
        voice = json.loads(raw)
        slot = voice.get('slot')
        if slot not in ('restart_software_v32', 'theme_next') + tuple(f'fav{i}' for i in range(1, 10)):
            return None
        if 0 <= time.time() - float(voice.get('time', 0)) <= 3:
            return slot
    except (OSError, ValueError, TypeError, AttributeError):
        pass
    return None
