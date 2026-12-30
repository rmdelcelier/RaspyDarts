"""
The electronic boards read by Bluetooth (raspydarts_granboard.py) : one family for each protocol.

- granboard : the GranBoards ; their hits are short codes ended by @, their LEDs are known.
- sdb : the boards of the application SDBplay (Decathlon Canaveral ED900, SDB-C1, and very likely the
  Lit Board V2). Never tried here on a real one : experimental, each frame received goes to the log and
  is shown by « Tester les impacts ». How to light their LEDs is not known.

The facts of the protocol SDB (no code taken from them) :
https://github.com/aassif/dartpunk, https://github.com/Dennis-Otto/homedarts-for-autodarts

A new family : its decoder here, its texts (bluetooth-about-<family>) ; the screen makes its tab.
"""


class SdbDecoder:
    '''
    A frame of 10 bytes for each hit or button : a counter (4), 2 bytes unknown, the ring, the units and
    the tens of the number, their sum
    '''
    RINGS = {0x0A: 's', 0x0B: 'T', 0x0C: 'S', 0x0D: 'D'}
    BULLS = {(0x0C, 0x00, 0x0E): 'SB', (0x0D, 0x00, 0x0F): 'DB'}
    NEXT_PLAYER = 0xFF
    LENGTH = 10
    # Just connected, a board may say its last hit again
    WARM_UP = 2.0
    # The same frame again (its counter too) : the same hit said twice ; the same number just after : a dart
    # across the two singles, or a contact which bounces
    SAME_FRAME, SAME_BED = 1.0, 0.3

    def __init__(self):
        self.started = 0.0
        self.frame, self.frame_time = None, 0.0
        self.value, self.value_time = None, 0.0

    def start(self, now):
        '''
        The board says its hits from now on
        '''
        self.__init__()
        self.started = now

    @classmethod
    def read(cls, frame):
        '''
        What a frame says : a segment (s20 : the inner single), BTN_NEXTPLAYER, None : nothing for the game
        '''
        if len(frame) != cls.LENGTH:
            return None
        ring, units, tens, total = frame[6:]
        if (ring + units + tens) & 0xFF != total:
            return None
        if (ring, units, tens) in cls.BULLS:
            return cls.BULLS[(ring, units, tens)]
        if ring == 0 and units == 0:
            # (the other buttons, a long press, a button released : not known well enough to be used)
            return 'BTN_NEXTPLAYER' if tens == cls.NEXT_PLAYER else None
        number = tens * 10 + units
        if ring in cls.RINGS and units <= 9 and 1 <= number <= 20:
            return f'{cls.RINGS[ring]}{number}'
        return None

    def feed(self, data, now):
        '''
        What was received : [(kind, value)], input : for the game, raw : the frame (the log, the try of the hits)
        '''
        said = []
        for start in range(0, len(data), self.LENGTH):
            frame = bytes(data[start:start + self.LENGTH])
            said.append(('raw', frame.hex(' ').upper()))
            repeated = frame == self.frame and now - self.frame_time < self.SAME_FRAME
            self.frame, self.frame_time = frame, now
            value = self.read(frame)
            if value is None or repeated or now - self.started < self.WARM_UP:
                continue
            bed = value.upper()
            if bed == self.value and now - self.value_time < self.SAME_BED:
                continue
            self.value, self.value_time = bed, now
            said.append(('input', value))
        return said


class Family:
    '''
    A family of boards : its name, how to recognize its boards around and to read them
    '''
    def __init__(self, code, name, tab, names, notify, decoder=None, leds=False, open_search=False):
        self.code = code
        self.name = name
        self.tab = tab
        # How the names of its boards begin or what they contain (capitals)
        self.names = names
        # The characteristic which says the hits
        self.notify = notify
        self.decoder = decoder
        self.leds = leds
        # The boards of the family not all known : any Bluetooth device can be chosen
        self.open_search = open_search

    def is_mine(self, name):
        '''
        The name of a device around is the one of a board of this family
        '''
        return any(part in str(name).upper() for part in self.names)


FAMILIES = {family.code: family for family in (
    Family('granboard', 'GranBoard', 'GranBoard', ('GRANBOARD',), '442f1571-8a00-9a28-cbe1-e1d4212d53eb', leds=True),
    Family('sdb', 'SDB', 'ED900 - SDB - Lit Board', ('SDB', 'LITBOARD', 'LIT BOARD', 'LIT-BOARD'), '0000fff1-0000-1000-8000-00805f9b34fb',
           decoder=SdbDecoder, open_search=True),
)}


def get(code):
    '''
    A family by its code (a code not known : the GranBoards)
    '''
    return FAMILIES.get(code) or FAMILIES['granboard']
