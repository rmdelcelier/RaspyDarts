#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Page « Joueurs » of the local site of the borne (served by include/cgallery.py, same port, same key
and password) : a phone on the same network, from the QR code of « Modifier le joueur », gives a
player his avatar :
    Photo     taken with the phone or chosen in it, placed in the circle (moved, zoomed)
    Dessiner  drawn with a finger in the circle
    Avatars   chosen among those of the game, or among his photos and drawings
Sent at once to the borne (~/.raspydarts/avatars.json, his images in ~/.raspydarts/avatars/, see
include/cavatars.py) : the screen of the players shows it.

The phone makes the square of 512 x 512 (canvas) ; the borne makes it round and keeps it. Taking a
photo in the page itself would need HTTPS : the camera of the phone is opened by the input of a file.

Addresses :
    /joueurs                   the players known (bank of names, favorites)
    /joueurs/<name>            the page of a player
    /joueurs-img/<cat>/<file>  an avatar of the game
    /joueurs-own/<file>        an image of a player
    POST /joueurs/<name>/photo   the image (PNG or JPEG) as body
    POST /joueurs/<name>/avatar  avatar=<cat>/<file> or own:<file>
"""

import configparser
import html
import io
import json
import os
import urllib.parse

from include import cavatars, cpaths

# The largest image accepted from a phone (its canvas sends about 300 Kio)
MAX_UPLOAD = 12 * 1024 * 1024
MAX_NAME = 40

STYLE = """
*{box-sizing:border-box}
body{margin:0;font-family:sans-serif;background:#141414;color:#eee}
header{padding:12px 16px;background:#202020;display:flex;gap:12px;align-items:center}
header a{color:#eee;text-decoration:none;font-weight:bold}
h1{font-size:1.2em;margin:0}
.warning{background:#7a2b1e;padding:8px 16px}
.current{display:flex;align-items:center;gap:14px;padding:14px 16px}
.current img{width:84px;height:84px;border-radius:50%;background:#333}
.tabs{display:flex;gap:6px;padding:0 16px}
.tabs button{flex:1;padding:12px 6px;font-size:1em;border:0;border-radius:8px 8px 0 0;background:#262626;color:#bbb}
.tabs button.on{background:#333;color:#fff;font-weight:bold}
.panel{display:none;background:#333;margin:0 16px 16px;padding:14px;border-radius:0 0 8px 8px}
.panel.on{display:block}
.stage{position:relative;width:100%;max-width:420px;margin:0 auto;touch-action:none}
.stage canvas{width:100%;height:auto;display:block;border-radius:50%;background:#222}
.ring{position:absolute;inset:0;border-radius:50%;box-shadow:0 0 0 3px #fff inset;pointer-events:none}
.row{display:flex;flex-wrap:wrap;gap:8px;align-items:center;justify-content:center;margin:12px 0}
.row button,.row label.button{background:#555;color:#fff;border:0;border-radius:6px;padding:10px 14px;font-size:1em}
.row button.send{background:#2e7d32;font-weight:bold;width:100%;max-width:420px;padding:14px}
.row input[type=range]{width:100%;max-width:420px}
.row .swatch{width:36px;height:36px;border-radius:50%;border:3px solid #333;padding:0}
.row .swatch.on{border-color:#fff}
.row .size{width:44px;height:44px;border-radius:50%;background:#555;border:3px solid #333;padding:0;display:flex;align-items:center;justify-content:center}
.row .size.on{border-color:#fff}
.size span{display:block;background:#fff;border-radius:50%}
.tool.on{outline:3px solid #fff}
.hint{color:#bbb;font-size:.9em;text-align:center;margin:8px 0}
.status{text-align:center;font-weight:bold;min-height:1.4em}
.status.ok{color:#7ddc7d}.status.ko{color:#ff8a80}
h2{font-size:1em;margin:16px 0 6px;border-bottom:1px solid #555;padding-bottom:4px}
.avatars{display:grid;grid-template-columns:repeat(auto-fill,minmax(72px,1fr));gap:8px}
.avatars button{border:0;padding:0;background:none;border-radius:50%}
.avatars img{width:100%;aspect-ratio:1;border-radius:50%;display:block;border:3px solid transparent}
.avatars button.on img{border-color:#fff}
.players a{display:flex;align-items:center;gap:12px;padding:10px 16px;color:#eee;text-decoration:none;border-bottom:1px solid #262626}
.players img{width:56px;height:56px;border-radius:50%;background:#333}
input[type=file]{display:none}
"""

COLOURS = ('#000000', '#ffffff', '#e53935', '#fb8c00', '#fdd835', '#43a047', '#00acc1', '#1e88e5', '#8e24aa',
           '#f06292', '#8d6e63', '#f5c99b', '#9e9e9e', '#1b5e20', '#0d47a1', '#4a148c')

# The script of the page of a player (its texts given in T)
SCRIPT = r"""
const S=512;
function $(i){return document.getElementById(i);}
function show(tab){document.querySelectorAll('.tabs button').forEach(b=>b.classList.toggle('on',b.dataset.tab==tab));
 document.querySelectorAll('.panel').forEach(p=>p.classList.toggle('on',p.id==tab));}
function status(id,text,ok){const e=$(id);e.textContent=text;e.className='status '+(ok?'ok':'ko');}
async function sendBlob(blob,id){
 status(id,T.sending,true);
 try{const r=await fetch(BASE+'/photo',{method:'POST',body:blob,headers:{'Content-Type':blob.type}});
  if(!r.ok)throw new Error(r.status);const j=await r.json();$('current').src=j.image+'?t='+Date.now();
  status(id,T.sent,true);}catch(e){status(id,T.error,false);}}
async function choose(value,button){
 try{const r=await fetch(BASE+'/avatar',{method:'POST',body:new URLSearchParams({avatar:value})});
  if(!r.ok)throw new Error(r.status);const j=await r.json();$('current').src=j.image;
  document.querySelectorAll('.avatars button').forEach(b=>b.classList.remove('on'));button.classList.add('on');
  status('st-avatars',T.sent,true);}catch(e){status('st-avatars',T.error,false);}}
/* Photo : moved with a finger, zoomed with the slider or two fingers */
const pc=$('photo-canvas'),px=pc.getContext('2d');let img=null,zoom=1,base=1,ox=0,oy=0;
function drawPhoto(){px.fillStyle='#222';px.fillRect(0,0,S,S);if(!img)return;
 const k=base*zoom,w=img.width*k,h=img.height*k;px.drawImage(img,S/2-w/2+ox,S/2-h/2+oy,w,h);}
function loadFile(input){const f=input.files[0];if(!f)return;const u=URL.createObjectURL(f);const i=new Image();
 i.onload=()=>{img=i;base=Math.max(S/i.width,S/i.height);zoom=1;ox=oy=0;$('zoom').value=100;drawPhoto();
  $('photo-tools').style.display='';status('st-photo','',true);};i.src=u;input.value='';}
$('zoom').oninput=e=>{zoom=e.target.value/100;drawPhoto();};
const pts=new Map();let pinch=null;
function scale(){return S/pc.getBoundingClientRect().width;}
pc.addEventListener('pointerdown',e=>{pc.setPointerCapture(e.pointerId);pts.set(e.pointerId,{x:e.clientX,y:e.clientY});
 if(pts.size==2){const [a,b]=[...pts.values()];pinch={d:Math.hypot(a.x-b.x,a.y-b.y),z:zoom};}});
pc.addEventListener('pointermove',e=>{if(!pts.has(e.pointerId)||!img)return;const p=pts.get(e.pointerId);
 if(pts.size==1){ox+=(e.clientX-p.x)*scale();oy+=(e.clientY-p.y)*scale();}
 pts.set(e.pointerId,{x:e.clientX,y:e.clientY});
 if(pts.size==2&&pinch){const [a,b]=[...pts.values()];zoom=Math.min(4,Math.max(1,pinch.z*Math.hypot(a.x-b.x,a.y-b.y)/pinch.d));
  $('zoom').value=zoom*100;}
 drawPhoto();});
['pointerup','pointercancel'].forEach(t=>pc.addEventListener(t,e=>{pts.delete(e.pointerId);if(pts.size<2)pinch=null;}));
function sendPhoto(){if(!img)return;pc.toBlob(b=>sendBlob(b,'st-photo'),'image/jpeg',0.92);}
/* Drawing */
const dc=$('draw-canvas'),dx=dc.getContext('2d');let colour='#000000',size=18,erase=false,undo=[],last=null;
dx.lineCap='round';dx.lineJoin='round';
function clearDraw(){dx.fillStyle='#ffffff';dx.fillRect(0,0,S,S);}
clearDraw();
function keep(){undo.push(dx.getImageData(0,0,S,S));if(undo.length>20)undo.shift();}
function pick(c,b){colour=c;erase=false;document.querySelectorAll('.swatch').forEach(s=>s.classList.remove('on'));b.classList.add('on');
 $('eraser').classList.remove('on');}
function pickSize(n,b){size=n;document.querySelectorAll('.size').forEach(s=>s.classList.remove('on'));b.classList.add('on');}
function eraser(b){erase=!erase;b.classList.toggle('on',erase);}
function fill(){keep();dx.fillStyle=colour;dx.fillRect(0,0,S,S);}
function back(){if(undo.length)dx.putImageData(undo.pop(),0,0);}
function wipe(){keep();clearDraw();}
function at(e){const r=dc.getBoundingClientRect();return {x:(e.clientX-r.left)*S/r.width,y:(e.clientY-r.top)*S/r.height};}
dc.addEventListener('pointerdown',e=>{dc.setPointerCapture(e.pointerId);keep();last=at(e);
 dx.beginPath();dx.fillStyle=erase?'#ffffff':colour;dx.arc(last.x,last.y,size/2,0,Math.PI*2);dx.fill();});
dc.addEventListener('pointermove',e=>{if(!last)return;const p=at(e);dx.strokeStyle=erase?'#ffffff':colour;dx.lineWidth=size;
 dx.beginPath();dx.moveTo(last.x,last.y);dx.lineTo(p.x,p.y);dx.stroke();last=p;});
['pointerup','pointercancel'].forEach(t=>dc.addEventListener(t,()=>{last=null;}));
function sendDraw(){dc.toBlob(b=>sendBlob(b,'st-draw'),'image/png');}
window.addEventListener('pageshow',e=>{if(e.persisted)location.reload();});
if(location.hash.length>1&&$(location.hash.slice(1)))show(location.hash.slice(1));
"""


def config_names():
    '''
    The players known by the borne : the bank of names, then the favorites (once each, in order)
    '''
    config = configparser.ConfigParser(inline_comment_prefixes='#', interpolation=None)
    config.optionxform = str
    path = os.path.join(cpaths.user_dir(), cpaths.CONFIG_NAME)
    if not os.path.isfile(path):
        path = os.path.join(cpaths.user_dir(), cpaths.OLD_CONFIG_NAME)
    config.read(path, encoding='utf-8')
    names = []
    for section, option in (('SectionAdvanced', 'localplayers'), ('Favorites', 'firstnames')):
        if config.has_section(section):
            for name in str(config[section].get(option, '')).split(','):
                name = name.strip()
                if name and name.casefold() not in [known.casefold() for known in names]:
                    names.append(name)
    return names


def image_address(file):
    '''
    The address of an avatar or of an image of a player (None : none)
    '''
    if not file:
        return None
    if cavatars.is_own(file):
        return f"/joueurs-own/{urllib.parse.quote(os.path.basename(file))}"
    theme_dir = cavatars.current_theme_dir()
    if cavatars.is_theme(file, theme_dir):
        relative = os.path.relpath(file, os.path.join(theme_dir, cavatars.THEME_DIR_NAME)).replace(os.sep, '/')
        return f"/joueurs-theme/{urllib.parse.quote(relative)}"
    relative = os.path.relpath(file, cavatars.AVATARS_DIR).replace(os.sep, '/')
    return f"/joueurs-img/{urllib.parse.quote(relative)}"


def valid_name(name):
    return 0 < len(name.strip()) <= MAX_NAME and not any(ord(char) < 32 for char in name)


def page(conf, title, body, back=None, script=''):
    home = f'<a href="{back}">&larr;</a>' if back else ''
    return (f'<!doctype html><html lang="{conf["lang"]}"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{html.escape(title)}</title><style>{STYLE}</style></head><body>'
            f'<header>{home}<h1>{html.escape(title)}</h1></header>{body}{script}</body></html>')


# ------------------------------------------------------------------ answers (handler : cgallery.Handler)
def get(handler, conf, parts):
    '''
    The GET of the addresses of this page : True if answered
    '''
    if parts == ['joueurs']:
        players_list(handler, conf)
        return True
    if parts[0] == 'joueurs' and len(parts) == 2:
        if not valid_name(parts[1]):
            return False
        player_page(handler, conf, parts[1])
        return True
    if parts[0] == 'joueurs-img' and len(parts) == 3:
        file = os.path.join(cavatars.AVATARS_DIR, parts[1], parts[2])
        if os.path.basename(file) == parts[2] and parts[1] in os.listdir(cavatars.AVATARS_DIR) and os.path.isfile(file):
            handler.send_file(file, 'image/png')
            return True
        return False
    if parts[0] == 'joueurs-theme' and len(parts) in (2, 3):
        theme_dir = cavatars.current_theme_dir()
        file = os.path.join(theme_dir or '', cavatars.THEME_DIR_NAME, *parts[1:])
        if theme_dir and '..' not in parts and cavatars.is_theme(file, theme_dir) and os.path.isfile(file):
            handler.send_file(file, 'image/png' if file.lower().endswith('.png') else 'image/jpeg')
            return True
        return False
    if parts[0] == 'joueurs-own' and len(parts) == 2:
        file = os.path.join(cavatars.own_dir(), parts[1])
        if os.path.basename(file) == parts[1] and parts[1].endswith('.png') and os.path.isfile(file):
            handler.send_file(file, 'image/png')
            return True
        return False
    return False


def post(handler, conf, parts, body):
    '''
    The POST of this page : True if answered
    '''
    if len(parts) != 3 or parts[0] != 'joueurs' or not valid_name(parts[1]):
        return False
    name = parts[1]
    avatars = cavatars.Avatars()
    if parts[2] == 'photo':
        if cavatars.robot_level(name) is not None or not body or len(body) > MAX_UPLOAD:
            handler.send(400, 'bad image', 'text/plain; charset=utf-8')
            return True
        try:
            from PIL import Image    # pylint: disable=import-outside-toplevel
            with Image.open(io.BytesIO(body)) as picture:
                picture.load()
                path = cavatars.save_own(name, picture)
        except Exception:    # pylint: disable=broad-except
            handler.send(400, 'bad image', 'text/plain; charset=utf-8')
            return True
        avatars.choose(name, path)
        answer(handler, path)
        return True
    if parts[2] == 'avatar':
        value = urllib.parse.parse_qs(body.decode('utf-8', 'replace')).get('avatar', [''])[0]
        if value.startswith('own:'):
            file = os.path.join(cavatars.own_dir(), value[4:])
            if file not in cavatars.player_images(name):
                handler.send(400, 'unknown', 'text/plain; charset=utf-8')
                return True
            chosen = file
        elif value.startswith('theme:'):
            theme_dir = cavatars.current_theme_dir()
            file = os.path.join(theme_dir or '', cavatars.THEME_DIR_NAME, *value[6:].split('/'))
            if not theme_dir or '..' in value or not cavatars.is_theme(file, theme_dir) or not os.path.isfile(file):
                handler.send(400, 'unknown', 'text/plain; charset=utf-8')
                return True
            chosen = file
        else:
            category = value.split('/')[0]
            allowed = (cavatars.ROBOTS,) if cavatars.robot_level(name) is not None else cavatars.CATEGORIES
            if category not in allowed or cavatars.path(value) is None or '..' in value:
                handler.send(400, 'unknown', 'text/plain; charset=utf-8')
                return True
            chosen = value
        avatars.choose(name, chosen)
        answer(handler, cavatars.path(chosen))
        return True
    return False


def answer(handler, file):
    handler.send(200, json.dumps({'image': image_address(file)}), 'application/json')


def players_list(handler, conf):
    _ = conf['_']
    avatars = cavatars.Avatars()
    names = config_names()
    if names:
        rows = ''.join(f'<a href="/joueurs/{urllib.parse.quote(name, safe="")}">'
                       f'<img loading="lazy" src="{image_address(avatars.of(name)) or ""}" alt="">'
                       f'<span>{html.escape(name)}</span></a>' for name in names)
        body = f'<p class="hint">{html.escape(_("players-web-choose"))}</p><div class="players">{rows}</div>'
    else:
        body = f'<p class="hint">{html.escape(_("players-web-none"))}</p>'
    handler.send(200, page(conf, _('players-web-title'), body))


def player_page(handler, conf, name):
    _ = conf['_']
    avatars = cavatars.Avatars()
    robot = cavatars.robot_level(name) is not None
    shown = cavatars.shown_name(name)
    current = avatars.of(name)
    chosen = avatars.chosen_of(name)
    texts = {key: html.escape(_(key)) for key in (
        'players-web-photo', 'players-web-take', 'players-web-gallery', 'players-web-drag', 'players-web-zoom',
        'players-web-send', 'players-web-draw', 'players-web-eraser', 'players-web-fill', 'players-web-undo',
        'players-web-clear', 'players-web-avatars', 'players-web-current')}
    # The avatars : his images, then those of the game, by folder
    groups = []
    if not robot:
        own = avatars_buttons([(f"own:{os.path.basename(file)}", file) for file in cavatars.player_images(name)], chosen)
        if own:
            groups.append(f'<h2>{html.escape(_("avatars-own"))}</h2><div class="avatars">{own}</div>')
    if not robot:
        # The avatars of the theme first among the avatars
        theme_dir = cavatars.current_theme_dir()
        base = os.path.join(theme_dir or '', cavatars.THEME_DIR_NAME)
        for category, files in cavatars.theme_categories(theme_dir):
            buttons = avatars_buttons([(f"theme:{os.path.relpath(file, base).replace(os.sep, '/')}", file) for file in files], chosen)
            groups.append(f'<h2>{html.escape(category)}</h2><div class="avatars">{buttons}</div>')
    for category, files in cavatars.categories(robot):
        buttons = avatars_buttons([(f"{category}/{file}", os.path.join(cavatars.AVATARS_DIR, category, file)) for file in files],
                                  chosen)
        groups.append(f'<h2>{html.escape(_(f"avatars-{category}"))}</h2><div class="avatars">{buttons}</div>')
    avatars_panel = (f'<div class="panel{" on" if robot else ""}" id="avatars"><div class="status" id="st-avatars"></div>'
                     f'{"".join(groups)}</div>')
    if robot:
        tabs = ''
        panels = avatars_panel
    else:
        tabs = (f'<div class="tabs"><button class="on" data-tab="photo" onclick="show(\'photo\')">{texts["players-web-photo"]}</button>'
                f'<button data-tab="drawing" onclick="show(\'drawing\')">{texts["players-web-draw"]}</button>'
                f'<button data-tab="avatars" onclick="show(\'avatars\')">{texts["players-web-avatars"]}</button></div>')
        swatches = ''.join(f'<button class="swatch{" on" if number == 0 else ""}" style="background:{colour}" '
                           f'onclick="pick(\'{colour}\',this)"></button>' for number, colour in enumerate(COLOURS))
        sizes = ''.join(f'<button class="size{" on" if value == 18 else ""}" onclick="pickSize({value},this)">'
                        f'<span style="width:{max(4, value // 2)}px;height:{max(4, value // 2)}px"></span></button>'
                        for value in (6, 18, 40))
        panels = (f'<div class="panel on" id="photo">'
                  f'<div class="row"><label class="button" for="camera">{texts["players-web-take"]}</label>'
                  f'<label class="button" for="file">{texts["players-web-gallery"]}</label></div>'
                  f'<input type="file" id="camera" accept="image/*" capture="user" onchange="loadFile(this)">'
                  f'<input type="file" id="file" accept="image/*" onchange="loadFile(this)">'
                  f'<div class="stage"><canvas id="photo-canvas" width="512" height="512"></canvas><div class="ring"></div></div>'
                  f'<div id="photo-tools" style="display:none"><p class="hint">{texts["players-web-drag"]}</p>'
                  f'<div class="row"><input type="range" id="zoom" min="100" max="400" value="100" aria-label="{texts["players-web-zoom"]}"></div>'
                  f'<div class="row"><button class="send" onclick="sendPhoto()">{texts["players-web-send"]}</button></div></div>'
                  f'<div class="status" id="st-photo"></div></div>'
                  f'<div class="panel" id="drawing">'
                  f'<div class="stage"><canvas id="draw-canvas" width="512" height="512"></canvas><div class="ring"></div></div>'
                  f'<div class="row">{swatches}</div>'
                  f'<div class="row">{sizes}<button class="tool" id="eraser" onclick="eraser(this)">{texts["players-web-eraser"]}</button>'
                  f'<button onclick="fill()">{texts["players-web-fill"]}</button></div>'
                  f'<div class="row"><button onclick="back()">{texts["players-web-undo"]}</button>'
                  f'<button onclick="wipe()">{texts["players-web-clear"]}</button></div>'
                  f'<div class="row"><button class="send" onclick="sendDraw()">{texts["players-web-send"]}</button></div>'
                  f'<div class="status" id="st-draw"></div></div>'
                  f'{avatars_panel}')
    head = (f'<div class="current"><img id="current" src="{image_address(current) or ""}" alt="">'
            f'<div>{texts["players-web-current"]}<br><b>{html.escape(shown)}</b></div></div>')
    base = f"/joueurs/{urllib.parse.quote(name, safe='')}"
    words = {'sending': _('players-web-sending'), 'sent': _('players-web-sent'), 'error': _('players-web-error')}
    script = (f'<script>const BASE={json.dumps(base)};const T={json.dumps(words)};'
              + (SCRIPT if not robot else SCRIPT[:SCRIPT.index('/* Photo')]) + '</script>')
    handler.send(200, page(conf, shown, head + tabs + panels, back='/joueurs', script=script))


def avatars_buttons(items, chosen):
    '''
    The buttons of avatars ([(value sent, file)]), the one chosen framed
    '''
    buttons = []
    for value, file in items:
        on = ' on' if (value.startswith(('own:', 'theme:')) and chosen == file) or value == chosen else ''
        buttons.append(f'<button class="{on.strip()}" onclick="choose({html.escape(json.dumps(value))},this)">'
                       f'<img loading="lazy" src="{image_address(file)}" alt=""></button>')
    return ''.join(buttons)
