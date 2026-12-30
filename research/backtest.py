"""backtest.py - replay the bot's rules on real gold ticks around every past CPI release.
Uses the same settings as the bot (config.py). Run export_cpi_ticks.py first to save the ticks.

How each tick is read, like MT5 does it:
  buy stop opens when the ask reaches it, sell stop when the bid reaches it (at that tick's price)
  a buy closes at the bid, a sell at the ask; a stop that price jumps past closes at the jump price
  the take-profit is at the broker, so it closes at exactly +TAKE_PROFIT
"""
import csv
import glob
import gzip
import os
import sys
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import config  # noqa: E402

TICKS = os.path.join(HERE, "..", "data", "ticks")
PIP = 0.10
RELEASE = "15:30"          # 08:30 New York = 15:30 broker server time (STARTRADER)


def ms(day, hhmm):
    return int(datetime.fromisoformat(f"{day} {hhmm}:00").replace(tzinfo=timezone.utc).timestamp() * 1000)


def load(path):
    with gzip.open(path, "rt") as f:
        r = csv.reader(f)
        next(r)
        return [(int(t), float(b), float(a)) for t, b, a in r]


def hhmmss(t):
    return datetime.fromtimestamp(t / 1000, tz=timezone.utc).strftime("%H:%M:%S")


def close(tr, price, t, how, trades):
    sign = 1 if tr["side"] == "buy" else -1
    tr.update(close=price, t_close=t, how=how, pips=round(sign * (price - tr["open"]) / PIP))
    trades.append(tr)


def replay(day, ticks):
    release = ms(day, RELEASE)
    place_at = release - config.MINUTES_BEFORE * 60_000
    close_at = release + config.CLOSE_AFTER_MINUTES * 60_000
    ref = [b for t, b, a in ticks if t <= place_at][-1]                 # gold bid when the orders go in
    orders = {"buy": round(ref + config.ORDER_DISTANCE, 2), "sell": round(ref - config.ORDER_DISTANCE, 2)}
    open_, trades = {}, []
    for t, b, a in ticks:
        if t <= place_at:
            continue
        if t >= close_at:                                               # the 15-minute close
            for side, tr in list(open_.items()):
                close(tr, b if side == "buy" else a, t, "15-min close", trades)
            open_.clear()
            break
        for side in list(orders):                                       # an order opens
            if (side == "buy" and a >= orders[side]) or (side == "sell" and b <= orders[side]):
                price = a if side == "buy" else b
                sign = 1 if side == "buy" else -1
                open_[side] = dict(side=side, open=price, t_open=t, best=b if side == "buy" else a,
                                   sl=round(price - sign * config.START_STOP, 2),
                                   tp=round(price + sign * config.TAKE_PROFIT, 2), moved=-10**12)
                del orders[side]
        for side, tr in list(open_.items()):
            sign = 1 if side == "buy" else -1
            px = b if side == "buy" else a
            if sign * (px - tr["sl"]) <= 0:                             # stop hit
                close(tr, px, t, "breakeven stop" if tr["sl"] == tr["open"] else "stop", trades)
                del open_[side]
                continue
            if sign * (px - tr["tp"]) >= 0:                             # target hit (broker order)
                close(tr, tr["tp"], t, "target", trades)
                del open_[side]
                continue
            tr["best"] = max(tr["best"], b) if side == "buy" else min(tr["best"], a)
            reached = sign * (tr["best"] - tr["open"]) >= config.BREAKEVEN_AT - 1e-9
            if reached and tr["sl"] != tr["open"] and t - tr["moved"] >= config.STOP_CHANGE_EVERY_MS:
                tr["sl"], tr["moved"] = tr["open"], t                    # stop to breakeven
    return ref, trades


def main():
    files = sorted(glob.glob(os.path.join(TICKS, "XAUUSD_ticks_*.csv.gz")))
    if not files:
        raise SystemExit("No tick files - run research/export_cpi_ticks.py first")
    print(f"Rules: orders ${config.ORDER_DISTANCE:g} away, {config.MINUTES_BEFORE} min before | stop ${config.START_STOP:g} | "
          f"breakeven at +${config.BREAKEVEN_AT:g} | target +${config.TAKE_PROFIT:g} | close after {config.CLOSE_AFTER_MINUTES} min\n")
    nets = []
    for path in files:
        day = os.path.basename(path)[13:23]
        ref, trades = replay(day, load(path))
        net = sum(tr["pips"] for tr in trades)
        nets.append(net)
        legs = " ; ".join(f"{tr['side'].upper()} {hhmmss(tr['t_open'])} {tr['pips']:+d} ({tr['how']})" for tr in trades)
        print(f"CPI {day} | {net:+5d} pips | {legs or 'no order opened'}")
    equity, peak, drop = 0, 0, 0
    for n in nets:
        equity += n
        peak = max(peak, equity)
        drop = max(drop, peak - equity)
    print(f"\nReleases: {len(nets)} | won {sum(n > 0 for n in nets)} | lost {sum(n < 0 for n in nets)}")
    print(f"Total: {sum(nets):+d} pips | best {max(nets):+d} | worst {min(nets):+d} | biggest drop {drop} pips")
    money = sum(nets) * config.LOTS * 10
    print(f"At {config.LOTS} lot: {'+' if money >= 0 else '-'}${abs(money):,.0f}")


if __name__ == "__main__":
    main()
