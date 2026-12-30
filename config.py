# config.py - every setting in one place. Change these, not the bot code.
# Gold: 1 pip = $0.10, so $5 = 50 pips and $20 = 200 pips.

SYMBOL = "XAUUSD"
LOTS = 0.10                 # size of each trade

# the two waiting orders
MINUTES_BEFORE = 1          # placed this many minutes before the CPI release
ORDER_DISTANCE = 5.0        # $ above the price (buy stop) and $ below it (sell stop)
                            # when one order opens, the other one keeps waiting

# every trade, in $ from its own open price
START_STOP = 7.0            # starting stop, sent to the broker with the order
BREAKEVEN_AT = 10.0         # this far in profit -> stop moves to the open price
TAKE_PROFIT = 20.0          # target, sent to the broker with the order

# this many minutes after the release: every trade closed, every waiting order cancelled
CLOSE_AFTER_MINUTES = 15

# official CPI (Consumer Price Index) dates from the BLS website
# BLS blocks programs that don't say who runs them, so the bot names itself and a contact
BLS_USER_AGENT = "QuantAndCandles-CPI-Bot/1.0 (+https://t.me/quantandcandles)"
BLS_SOURCES = [
    "https://www.bls.gov/schedule/news_release/cpi.htm",
    "https://www.bls.gov/schedule/news_release/bls.ics",
]

# broker server clock vs UTC in hours. None = measure it from MT5 prices
SERVER_UTC_OFFSET = None

MAGIC = 240005              # tag so the bot only touches its own orders and trades
COMMENT = "cpi_straddle"
DEVIATION = 50              # points of slippage allowed when closing at market
STOP_CHANGE_EVERY_MS = 1000 # try a stop change at most once a second per trade
LOOP_SECONDS = 0.5          # how often the bot checks prices
