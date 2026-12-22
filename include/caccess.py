"""
Protected accesses of the borne, managed from compte.raspyhub.fr (Mes bornes > Accès protégés) by
the owner of the borne :
- the passwords of the coin acceptor (monnayeur.json) and of the gallery of the memories
  ([Gallery] password) : RaspyHub keeps only their hash, made in the browser in the format of the
  game, until the borne takes it (GET /borne/secrets, then POST /borne/secrets/applied) ;
- the address of the gallery on the local network, for its link « Ouvrir la galerie » (PUT
  /borne/gallery), never with its key (?k=) ;
- the QR code of access RHK1 shown by the page, read by the webcam of the borne and checked here
  alone, without Internet : the screen opened as if the password had been typed.
Called by the thread of the presence (include/cpresence.py) : nothing on the network from the
thread of the game
"""
import base64
import hashlib
import hmac
import os
import re
import shutil
import subprocess
import tempfile
import threading
import time

from include import craspyhub

KINDS = ('coins', 'gallery')
# The hashes as the game makes them (include/ccoins.py, include/cgallery.py)
HASHES = {'coins': re.compile(r'^pbkdf2\$\d+\$[0-9a-f]{32}\$[0-9a-f]{64}$'),
          'gallery': re.compile(r'^pbkdf2_sha256\$\d+\$[0-9a-f]{32}\$[0-9a-f]{64}$')}
# QR code of access : its prefix, the length of its signature, the clocks a bit apart (seconds)
QR_PREFIX = 'RHK1'
QR_SIGNATURE = 32
QR_SKEW = 120
# Seconds : the secrets asked again this often
SECRETS_EVERY = 60

_nonces = {}
_nonces_lock = threading.Lock()
_state = {'secrets_at': 0.0, 'gallery_url': False}


# ------------------------------------------------------------------ the passwords from RaspyHub
def _apply(kind, stored, config, logs):
    '''
    A hash written where the game reads it ('' : no password). True : written
    '''
    if kind == 'coins':
        from include import ccoins    # pylint: disable=import-outside-toplevel
        return ccoins.set_password_hash(stored, logs)
    if config is None:
        return False
    gallery = config.config.setdefault('Gallery', {'password': ''})
    gallery['password'] = stored
    config.write_file()
    return True


def apply_secrets(config, logs=None):
    '''
    The passwords changed on compte.raspyhub.fr written on the borne, then RaspyHub told (it forgets
    them). At most every SECRETS_EVERY seconds
    '''
    now = time.monotonic()
    if now - _state['secrets_at'] < SECRETS_EVERY:
        return
    _state['secrets_at'] = now
    status, answer = craspyhub.call('GET', '/borne/secrets', craspyhub.game_version())
    if status != 200:
        return
    applied = []
    for secret in answer.get('secrets') or []:
        if not isinstance(secret, dict) or secret.get('kind') not in KINDS:
            continue
        kind = secret['kind']
        stored = '' if secret.get('remove') else str(secret.get('hash') or '')
        if stored and not HASHES[kind].match(stored):
            if logs:
                logs.warning(f"RaspyHub : password of {kind} not in the format of the game, not written")
            continue
        try:
            if _apply(kind, stored, config, logs):
                applied.append(kind)
                if logs:
                    logs.info(f"RaspyHub : password of {kind} {'removed' if not stored else 'changed'} from the account")
        except Exception as error:    # pylint: disable=broad-except
            if logs:
                logs.error(f"RaspyHub : password of {kind} not written ({error})")
    if applied:
        craspyhub.call('POST', '/borne/secrets/applied', craspyhub.game_version(), {'kinds': applied})


# ------------------------------------------------------------------ the link of the gallery
def push_gallery(logs=None):
    '''
    The address of the gallery on the local network given to RaspyHub when it changes (None : the
    gallery stopped). Never its key : the page asks for its password
    '''
    from include import cgallery    # pylint: disable=import-outside-toplevel
    url = cgallery.address(cgallery.local_ip()) if cgallery.running() else None
    if url == _state['gallery_url']:
        return
    status, answer = craspyhub.call('PUT', '/borne/gallery', craspyhub.game_version(), {'url': url})
    if status == 200:
        _state['gallery_url'] = url
        if logs:
            logs.info(f"RaspyHub : address of the gallery {url or 'removed'} given to the account")
    elif status == 400:
        # (an address RaspyHub does not take : not sent again until it changes)
        _state['gallery_url'] = url
        if logs:
            logs.info(f"RaspyHub : address of the gallery {url} refused ({answer.get('error')})")


# ------------------------------------------------------------------ the QR code of access
def _b64(data):
    return base64.urlsafe_b64encode(data).decode().rstrip('=')


def check_qr(text, kind):
    '''
    A QR code of access RHK1.<borne>.<kind>.<exp>.<nonce>.<sig> for this borne and this access, not
    expired, signed with the key of the borne and never used : True
    '''
    parts = str(text or '').strip().split('.')
    if len(parts) != 6 or parts[0] != QR_PREFIX:
        return False
    _prefix, borne, qr_kind, expires, nonce, signature = parts
    kept = craspyhub.load()
    if not kept or str(kept.get('id') or '') != borne or qr_kind != kind:
        return False
    try:
        expires = int(expires)
    except ValueError:
        return False
    now = time.time()
    if expires + QR_SKEW < now:
        return False
    key = hashlib.sha256(str(kept['token']).encode()).hexdigest().encode()
    message = '.'.join(parts[:5]).encode()
    good = _b64(hmac.new(key, message, hashlib.sha256).digest())[:QR_SIGNATURE]
    if not hmac.compare_digest(good, signature):
        return False
    with _nonces_lock:
        for old in [old for old, until in _nonces.items() if until + QR_SKEW < now]:
            del _nonces[old]
        if nonce in _nonces:
            return False
        _nonces[nonce] = expires
    return True


def can_scan(screen):
    '''
    A QR code of access can be read here : the borne linked to RaspyHub, a webcam, zbarimg
    '''
    camera = getattr(screen, 'camera', None)
    return bool(craspyhub.linked() and camera is not None and camera.is_connected() and shutil.which('zbarimg'))


def _zbarimg(path):
    try:
        result = subprocess.run(['zbarimg', '--quiet', '--raw', '-Sdisable', '-Sqrcode.enable', path],
                                capture_output=True, text=True, timeout=5, check=False)
    except (OSError, subprocess.SubprocessError):
        return []
    return [line.strip() for line in result.stdout.splitlines() if line.strip()]


def _boosted(path):
    '''
    The middle of the picture, twice bigger, its contrast and its edges raised : a webcam with a
    fixed focus (Logitech C270...) sees the phone sharp from about 40 cm only, its QR code small
    there (measured on a Pi 3 : read from 75 px instead of 90-110 px, 1.3 s). None : no Pillow
    '''
    try:
        from PIL import Image, ImageFilter, ImageOps    # pylint: disable=import-outside-toplevel
    except ImportError:
        return None
    picture = Image.open(path).convert('L')
    width, height = picture.size
    picture = picture.crop((width // 6, height // 6, width - width // 6, height - height // 6))
    picture = ImageOps.autocontrast(picture, cutoff=1).resize((picture.width * 2, picture.height * 2),
                                                               Image.LANCZOS)
    picture = picture.filter(ImageFilter.UnsharpMask(radius=3, percent=200, threshold=0))
    handle, boosted = tempfile.mkstemp(suffix='.png')
    os.close(handle)
    picture.save(boosted)
    return boosted


def read_qr(path):
    '''
    The texts of the QR codes of a picture (zbarimg), [] : none. Not found : tried again on the
    picture made sharper (_boosted)
    '''
    found = _zbarimg(path)
    if found:
        return found
    boosted = None
    try:
        boosted = _boosted(path)
        return _zbarimg(boosted) if boosted else []
    except (OSError, ValueError):
        return []
    finally:
        if boosted:
            try:
                os.remove(boosted)
            except OSError:
                pass


def temporary_copy(path):
    '''
    The last picture of the webcam copied (the recorder writes it again while zbarimg reads it)
    '''
    handle, copy = tempfile.mkstemp(suffix=os.path.splitext(path)[1] or '.jpg')
    os.close(handle)
    shutil.copyfile(path, copy)
    return copy
