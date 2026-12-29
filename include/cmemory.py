"""
The memory on a Raspberry of 512 MB (Zero 2 W, 3 A+) : 361 MB for everything, its swap in the memory
itself (zram). Another theme chosen, its video prepared by ffmpeg meanwhile : 1 MB of swap left, a
screen took 10 to 20 s, then the Raspberry froze and its watchdog started it again (29/12/2026).

- tune() : what is freed given back to the system. The images freed raised the threshold of the C
  library by themselves (up to 16 MB) : the next ones went in the heap, which kept its holes, 60 MB
  after a change of theme.
- limit(usual, small) : less is kept drawn on these machines.
- trim() : after a big change (a theme).
"""

import ctypes
import sys
from functools import lru_cache

# mallopt (malloc.h of glibc)
M_TRIM_THRESHOLD, M_MMAP_THRESHOLD, M_ARENA_MAX = -1, -3, -8
SMALL_MB = 700


@lru_cache(maxsize=None)
def total_mb():
    ''' The memory of the machine in MB, 0 : not known '''
    try:
        with open('/proc/meminfo', encoding='utf-8') as meminfo:
            for line in meminfo:
                if line.startswith('MemTotal:'):
                    return int(line.split()[1]) // 1024
    except (OSError, ValueError):
        pass
    return 0


def small():
    ''' A machine of 512 MB or less '''
    return 0 < total_mb() < SMALL_MB


def limit(usual, few):
    ''' The most to keep : usual, few on a small machine '''
    return few if small() else usual


def libc():
    ''' The C library, None : not the one of glibc '''
    if not sys.platform.startswith('linux'):
        return None
    try:
        library = ctypes.CDLL(None)
        return library if hasattr(library, 'mallopt') and hasattr(library, 'malloc_trim') else None
    except OSError:
        return None


def tune():
    ''' At the start, before the images : on a small machine only (a big image is slower to make so) '''
    library = libc() if small() else None
    if library is not None:
        library.mallopt(M_MMAP_THRESHOLD, 131072)
        library.mallopt(M_TRIM_THRESHOLD, 131072)
        library.mallopt(M_ARENA_MAX, 2)


def trim():
    ''' What is free in the heap given back now '''
    library = libc()
    if library is not None:
        library.malloc_trim(0)
