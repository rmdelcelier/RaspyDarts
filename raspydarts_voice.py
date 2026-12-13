#!/usr/bin/env python3
"""
The listening of the voice (include/cvoice.py starts it) : reads the microphone, says what it
heard among the phrases it is given.

Its input : a line of JSON, {library, model, microphone, phrases}, then nothing : it ends when
it is closed (the game ended). Its output : a line of JSON each time,
{"state": "ready" | "microphone"}, {"unknown": [phrases with a word the model does not know]},
{"level": 0 to 100}, {"text": "what was heard"}.

Tried without a microphone : RASPYDARTS_VOICE_FILE=sound.wav (16 kHz, mono, 16 bits), read at the
speed of a microphone, again and again.
"""

import ctypes
import json
import os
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
# arecord, ended with this program
RECORDERS = []


def tell(**said):
    '''
    A line for the game ; the game is not there any more : the end
    '''
    try:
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
                ('vosk_recognizer_result', ctypes.c_char_p, (ctypes.c_void_p,)),
                ('vosk_recognizer_reset', None, (ctypes.c_void_p,))):
            function = getattr(vosk, name)
            function.restype, function.argtypes = result, arguments
        self.vosk = vosk
        vosk.vosk_set_log_level(-1)
        model = vosk.vosk_model_new(model.encode())
        if not model:
            raise RuntimeError('model not loaded')
        words = {word for phrase in phrases for word in phrase.split()}
        unknown = {word for word in words if vosk.vosk_model_find_word(model, word.encode()) < 0}
        self.unknown = [phrase for phrase in phrases if unknown.intersection(phrase.split())]
        kept = [phrase for phrase in phrases if not unknown.intersection(phrase.split())]
        self.handle = vosk.vosk_recognizer_new_grm(model, RATE, json.dumps(kept + ['[unk]'], ensure_ascii=False).encode())
        if not self.handle:
            raise RuntimeError('phrases not accepted')

    def hear(self, data):
        '''
        A piece of sound : the phrase ended by it, '' : none
        '''
        if self.vosk.vosk_recognizer_accept_waveform(self.handle, data, len(data)) <= 0:
            return ''
        return json.loads(self.vosk.vosk_recognizer_result(self.handle)).get('text', '')

    def reset(self):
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


def wait_end():
    '''
    The input closed : the game ended, or does not listen any more
    '''
    while sys.stdin.readline():
        pass
    leave()


def main():
    '''
    Until the game ends
    '''
    request = json.loads(sys.stdin.readline())
    signal.signal(signal.SIGTERM, leave)
    signal.signal(signal.SIGINT, signal.SIG_IGN)
    threading.Thread(target=wait_end, daemon=True).start()
    os.nice(10)
    from include.cvoice import microphone_device    # pylint: disable=import-outside-toplevel
    recognizer = Recognizer(request['library'], request['model'], request['phrases'])
    if recognizer.unknown:
        tell(unknown=recognizer.unknown)
    trial = os.environ.get('RASPYDARTS_VOICE_FILE')
    while True:
        device = trial or microphone_device(request['microphone'])
        level = None
        if device:
            for data in from_file(device) if trial else from_microphone(device):
                if level is None:
                    recognizer.reset()
                    tell(state='ready', detail=device)
                samples = memoryview(data).cast('h')
                # (the square root : a voice is far under the maximum, the noise of a quiet room seen)
                peak = int(100 * (max(max(samples), -min(samples)) / 32768) ** 0.5)
                if level is None or abs(peak - level) > 2:
                    level = peak
                    tell(level=peak)
                text = recognizer.hear(data)
                if text:
                    tell(text=text)
        tell(state='microphone', detail=device or 'none')
        time.sleep(RETRY)


if __name__ == '__main__':
    main()
