#!/usr/bin/env python3
"""
The listening of the voice (include/cvoice.py starts it) : reads the microphone, says what it
heard among the phrases it is given.

Its input : a line of JSON, {library, model, microphone, phrases}, then an order by line :
{"free": true | false} (any word heard, to choose the name called first ; then the phrases again),
{"check": [[spellings of a word]...]} (the first one known by the model). It ends when its input
is closed (the game ended). Its output : a line of JSON each time,
{"state": "ready" | "microphone"}, {"unknown": [phrases with a word the model does not know]},
{"level": 0 to 100, "wave": [the same, each twentieth of a second]}, {"partial": "what is being
said"}, {"text": "what was said"}, {"mode": "free" | "phrases"} (that order done), {"checked": [the
word known or null...]}. "free" in the two of the words : heard without the phrases or not.

Tried without a microphone : RASPYDARTS_VOICE_FILE=sound.wav (16 kHz, mono, 16 bits), read at the
speed of a microphone, again and again.
"""

import ctypes
import json
import os
import queue
import signal
import subprocess
import sys
import threading
import time

RATE = 16000
# A quarter of a second, in bytes
BLOCK = RATE // 4 * 2
# A microphone lost, or not there yet : looked for again after this time (s)
RETRY = 4
# Blocks waiting for the recognition, late for a moment (its first words, a game loading) : at most
LATE = 60
# Pieces of a block whose level is told (the drawing of the voice)
PIECES = 5
# arecord, ended with this program
RECORDERS = []
# The orders of the game, done between two pieces of sound
ORDERS = queue.Queue()
# One line at a time (the levels are told by the reading of the sound)
TELLING = threading.Lock()


def tell(**said):
    '''
    A line for the game ; the game is not there any more : the end
    '''
    try:
        with TELLING:
            sys.stdout.write(json.dumps(said) + '\n')
            sys.stdout.flush()
    except OSError:
        leave()


def leave(*_):
    '''
    The end, at once (its threads, the recognition under way)
    '''
    for recorder in RECORDERS:
        recorder.terminate()
    os._exit(0)


class Recognizer:
    '''
    Vosk, by its library only (its Python package asks for several others)
    '''

    def __init__(self, library, model, phrases):
        vosk = ctypes.CDLL(library)
        for name, result, arguments in (
                ('vosk_set_log_level', None, (ctypes.c_int,)),
                ('vosk_model_new', ctypes.c_void_p, (ctypes.c_char_p,)),
                ('vosk_model_find_word', ctypes.c_int, (ctypes.c_void_p, ctypes.c_char_p)),
                ('vosk_recognizer_new_grm', ctypes.c_void_p, (ctypes.c_void_p, ctypes.c_float, ctypes.c_char_p)),
                ('vosk_recognizer_accept_waveform', ctypes.c_int, (ctypes.c_void_p, ctypes.c_char_p, ctypes.c_int)),
                ('vosk_recognizer_new', ctypes.c_void_p, (ctypes.c_void_p, ctypes.c_float)),
                ('vosk_recognizer_result', ctypes.c_char_p, (ctypes.c_void_p,)),
                ('vosk_recognizer_partial_result', ctypes.c_char_p, (ctypes.c_void_p,)),
                ('vosk_recognizer_reset', None, (ctypes.c_void_p,))):
            function = getattr(vosk, name)
            function.restype, function.argtypes = result, arguments
        self.vosk = vosk
        vosk.vosk_set_log_level(-1)
        model = vosk.vosk_model_new(model.encode())
        if not model:
            raise RuntimeError('model not loaded')
        self.model = model
        words = {word for phrase in phrases for word in phrase.split()}
        unknown = {word for word in words if not self.known(word)}
        self.unknown = [phrase for phrase in phrases if unknown.intersection(phrase.split())]
        kept = [phrase for phrase in phrases if not unknown.intersection(phrase.split())]
        self.phrases = vosk.vosk_recognizer_new_grm(model, RATE, json.dumps(kept + ['[unk]'], ensure_ascii=False).encode())
        if not self.phrases:
            raise RuntimeError('phrases not accepted')
        self.handle = self.phrases
        # (any word : made when asked, some seconds, then kept)
        self.words = None
        self.said = ''

    @property
    def free(self):
        return self.handle != self.phrases

    def known(self, word):
        return self.vosk.vosk_model_find_word(self.model, word.encode()) >= 0

    def listen_free(self, free):
        '''
        Any word heard, or the phrases again
        '''
        if free and self.words is None:
            self.words = self.vosk.vosk_recognizer_new(self.model, RATE)
        self.handle = self.words if free else self.phrases
        self.reset()

    def hear(self, data):
        '''
        A piece of sound : {text : the phrase ended by it}, {partial : what is being said, when it
        changed}, {} : nothing new
        '''
        if self.vosk.vosk_recognizer_accept_waveform(self.handle, data, len(data)) > 0:
            text = json.loads(self.vosk.vosk_recognizer_result(self.handle)).get('text', '')
            self.said = ''
            return {'text': text} if text else {}
        said = json.loads(self.vosk.vosk_recognizer_partial_result(self.handle)).get('partial', '')
        if said == self.said:
            return {}
        self.said = said
        return {'partial': said}

    def reset(self):
        self.said = ''
        self.vosk.vosk_recognizer_reset(self.handle)


def from_file(path):
    '''
    The sound of a file, at the speed of a microphone
    '''
    with open(path, 'rb') as file:
        sound = file.read()[44:]
    started, count = time.monotonic(), 0
    while True:
        for start in range(0, len(sound) - BLOCK, BLOCK):
            count += 1
            time.sleep(max(0, started + count * 0.25 - time.monotonic()))
            yield sound[start:start + BLOCK]


def from_microphone(device):
    '''
    The sound of a microphone, until it stops answering
    '''
    with subprocess.Popen(['arecord', '-q', '-D', device, '-t', 'raw', '-f', 'S16_LE', '-r', str(RATE), '-c', '1'],
                          stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as recorder:
        RECORDERS[:] = [recorder]
        try:
            while True:
                data = recorder.stdout.read(BLOCK)
                if len(data) < BLOCK:
                    return
                yield data
        finally:
            recorder.terminate()
            RECORDERS.clear()


def read(source, sound):
    '''
    The sound read without waiting for the recognition (nothing lost when it is late), its level
    told at once. None : its end
    '''
    for data in source:
        samples = memoryview(data).cast('h')
        size = len(samples) // PIECES
        wave = [loudness(samples[start * size:(start + 1) * size]) for start in range(PIECES)]
        tell(level=max(wave), wave=wave)
        if sound.qsize() >= LATE:
            empty(sound)
        sound.put(data)
    sound.put(None)


def empty(sound):
    '''
    What was said before : forgotten
    '''
    while not sound.empty():
        if sound.get() is None:
            sound.put(None)
            return


def wait_orders():
    '''
    The orders of the game. The input closed : it ended, or does not listen any more
    '''
    for line in sys.stdin:
        try:
            ORDERS.put(json.loads(line))
        except ValueError:
            pass
    leave()


def obey(recognizer, sound=None):
    '''
    The orders received done
    '''
    while not ORDERS.empty():
        order = ORDERS.get()
        if 'free' in order:
            recognizer.listen_free(bool(order['free']))
            if sound is not None:
                empty(sound)
            tell(mode='free' if recognizer.free else 'phrases')
        if 'check' in order:
            tell(checked=[next((word for word in words if recognizer.known(word)), None) for words in order['check']])


def loudness(samples):
    '''
    The level of a piece of sound, 0 to 100 (the square root : a voice is far under the maximum,
    the noise of a quiet room is seen)
    '''
    return int(100 * (max(max(samples), -min(samples)) / 32768) ** 0.5)


def main():
    '''
    Until the game ends
    '''
    request = json.loads(sys.stdin.readline())
    signal.signal(signal.SIGTERM, leave)
    signal.signal(signal.SIGINT, signal.SIG_IGN)
    threading.Thread(target=wait_orders, daemon=True).start()
    os.nice(10)
    from include.cvoice import microphone_device    # pylint: disable=import-outside-toplevel
    recognizer = Recognizer(request['library'], request['model'], request['phrases'])
    if recognizer.unknown:
        tell(unknown=recognizer.unknown)
    trial = os.environ.get('RASPYDARTS_VOICE_FILE')
    while True:
        device = trial or microphone_device(request['microphone'])
        started = False
        if device:
            sound = queue.Queue()
            source = from_file(device) if trial else from_microphone(device)
            threading.Thread(target=read, args=(source, sound), daemon=True).start()
            for data in iter(sound.get, None):
                if not started:
                    started = True
                    recognizer.reset()
                    tell(state='ready', detail=device)
                obey(recognizer, sound)
                heard = recognizer.hear(data)
                if heard:
                    tell(free=recognizer.free, **heard)
        tell(state='microphone', detail=device or 'none')
        again = time.monotonic() + RETRY
        while time.monotonic() < again:
            obey(recognizer)
            time.sleep(0.2)


if __name__ == '__main__':
    main()
