"""Attenuation-only voice tone control. No global EQ or external dependencies."""
from array import array
from functools import lru_cache
import math
import sys
import io
import wave
import threading
import subprocess

FAMILIES = ('hit', 'miss', 'player', 'player_name', 'speech')


def setting(config):
    try:
        return max(0, min(100, int(float(config.config['SectionGlobals'].get('voice_tone', 100)))))
    except (TypeError, ValueError, OverflowError, AttributeError, KeyError):
        return 100


def filtered(raw, rate, channels, position):
    """First-order shelving filter, signed native 16-bit. Preserve stereo balance."""
    if position == 100 or not raw or channels < 1:
        return raw
    # Bilinear transform. Cut bass by up to 8 dB, never boost.

    gain = 10 ** (-8 * (100-position) / 2000)
    k = math.tan(math.pi * min(420, rate * 0.35) / rate)
    hf, lf = 1., gain
    a = (1-k) / (1+k)
    b = (hf+lf*k) / (1+k)
    c = (lf*k-hf) / (1+k)
    samples = array('h')
    samples.frombytes(raw)
    for channel in range(channels):
        x1 = y1 = 0.
        for i in range(channel, len(samples), channels):
            x = samples[i]
            y1 = b*x + c*x1 + a*y1
            x1 = x
            samples[i] = 32767 if y1 > 32767 else -32768 if y1 < -32768 else round(y1)
    return samples.tobytes()


@lru_cache(maxsize=24)
def _sound(sound, rate, channels, position):
    import pygame
    return pygame.mixer.Sound(buffer=filtered(sound.get_raw(), rate, channels, position))


def adjusted(sound, family, position):
    if family not in FAMILIES or position == 100:
        return sound
    import pygame
    fmt = pygame.mixer.get_init()
    if not fmt or fmt[1] != -16:
        return sound
    try:
        if sound.get_length() > 5:
            return _sound.__wrapped__(sound, fmt[0], fmt[2], position)
        return _sound(sound, fmt[0], fmt[2], position)
    except (ValueError, TypeError, pygame.error):
        return sound


def speech_pipe(pipe, position):
    """Keep the original non-blocking path at neutral. Process short eSpeak WAVs off the UI thread."""
    if position == 100:
        subprocess.Popen(['aplay'], stdin=pipe, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        pipe.close()
        return

    def play():
        with pipe:
            data = pipe.read()
        if not data:
            return
        try:
            with wave.open(io.BytesIO(data), 'rb') as wav:
                rate, channels = wav.getframerate(), wav.getnchannels()
                if wav.getsampwidth() == 2 and sys.byteorder == 'little':
                    frames = wav.readframes(wav.getnframes())
                    result = io.BytesIO()
                    with wave.open(result, 'wb') as out:
                        out.setparams((channels, 2, rate, 0, 'NONE', 'not compressed'))
                        out.writeframes(filtered(frames, rate, channels, position))
                    data = result.getvalue()
        except (wave.Error, EOFError, ValueError):
            pass
        try:
            subprocess.run(['aplay'], input=data, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=90, check=False)
        except (OSError, subprocess.SubprocessError):
            pass
    threading.Thread(target=play, name='voice-tone', daemon=True).start()
