# display.py - what you see in the terminal

BANNER = r"""
 =============================================================
   G O L D   C P I   N E W S   S T R A D D L E   B O T
   XAUUSD  |  MT5
 =============================================================
   Quant & Candles
"""


def banner():
    print(BANNER)


def status_line(text):
    print("\r  " + text + " " * 8, end="", flush=True)


def clock(seconds):
    seconds = max(0, int(seconds))
    d, rest = divmod(seconds, 86400)
    h, rest = divmod(rest, 3600)
    m, s = divmod(rest, 60)
    return (f"{d}d " if d else "") + f"{h:02d}:{m:02d}:{s:02d}"
