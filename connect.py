# connect.py - attach to the MT5 terminal that is already open and logged in.
# This bot never logs in and never switches accounts.

import os
import MetaTrader5 as mt5
from dotenv import load_dotenv
import config
from log import log


def connect():
    load_dotenv()
    path = os.getenv("MT5_PATH")        # optional: which MT5 to attach to
    ok = mt5.initialize(path=path) if path else mt5.initialize()
    if not ok:
        raise SystemExit(f"Could not reach MT5 {mt5.last_error()} - open MT5, log in, then run again")
    account = mt5.account_info()
    if account is None:
        raise SystemExit("MT5 is open but not logged in - log in inside MT5, then run again")
    if not mt5.symbol_select(config.SYMBOL, True):
        raise SystemExit(f"{config.SYMBOL} is not in Market Watch")
    kind = "real-money" if account.trade_mode == mt5.ACCOUNT_TRADE_MODE_REAL else "practice"
    log(f"Connected to MT5 ({kind} account) | {config.SYMBOL} ready")
    if not algo_trading_on():
        log("Algo Trading is OFF in MT5 - switch it on before the news")


def algo_trading_on():
    term = mt5.terminal_info()
    return bool(term and term.trade_allowed)
