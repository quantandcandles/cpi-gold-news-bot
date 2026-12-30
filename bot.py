# bot.py - the GOLD CPI NEWS Straddle Bot
#   python bot.py           run it for the next CPI release
#   python bot.py --check   show the plan and ask the broker to check the orders (nothing is sent)

import sys
import time
from datetime import timedelta
import MetaTrader5 as mt5
import config
from log import log
from display import banner, status_line, clock
from connect import connect, algo_trading_on
from cpi_calendar import next_release, CalendarError
from server_clock import wait_for_offset, to_server, server_now, as_mt5_time, mt5_seconds
from orders import gold, straddle_prices, place_order, check_order, my_orders, my_positions
from manage import TradeWatcher
from time_exit import close_everything
from report import results_between


def plan():
    try:
        release_ny = next_release()
    except CalendarError as e:
        raise SystemExit(f"No orders: {e}")
    offset = wait_for_offset()
    release = to_server(release_ny, offset)
    place_at = release - timedelta(minutes=config.MINUTES_BEFORE)
    close_at = release + timedelta(minutes=config.CLOSE_AFTER_MINUTES)
    log(f"Next CPI: {release_ny:%a %d %b %Y %H:%M} New York  =  {release:%H:%M} server time")
    log(f"Orders go in at {place_at:%H:%M:%S} | everything closes at {close_at:%H:%M} (server time)")
    return offset, release, place_at, close_at


def price_now():
    tick = mt5.symbol_info_tick(config.SYMBOL)
    return tick.bid if tick else 0.0


def check():
    offset, release, place_at, close_at = plan()
    info = gold()
    price = price_now()
    log(f"If the orders went in now, with gold at {price:.2f}:")
    for side, (entry, sl, tp) in straddle_prices(price, info.digits).items():
        ok, answer = check_order(side, entry, sl, tp, mt5_seconds(close_at))
        log(f"  {side.upper()} STOP {entry:.2f} | stop {sl:.2f} | target {tp:.2f} | broker: {answer}")
    log(f"Algo Trading in MT5: {'ON' if algo_trading_on() else 'OFF'}")
    log("Check only - nothing was sent")


def wait_until(target, offset, label):
    while True:
        left = (target - server_now(offset)).total_seconds()
        if left <= 0:
            print()
            return
        status_line(f"{label} in {clock(left)} | gold {price_now():,.2f}")
        time.sleep(config.LOOP_SECONDS)


def place_straddle(offset, release, close_at):
    """Both waiting orders, priced from gold 1 minute before the news. Retries until the release."""
    info = gold()
    price = price_now()
    prices = straddle_prices(price, info.digits)
    log(f"Gold at {price:.2f} - placing the buy stop and the sell stop")
    placed, warned = {}, False
    while server_now(offset) < release:
        if not algo_trading_on():
            if not warned:
                log("Algo Trading is OFF - switch it on in MT5 to place the orders")
                warned = True
            time.sleep(1)
            continue
        for side, (entry, sl, tp) in prices.items():
            if side not in placed:
                ticket = place_order(side, entry, sl, tp, mt5_seconds(close_at))
                if ticket:
                    placed[side] = ticket
        if len(placed) == 2:
            return True
        time.sleep(1)
    log(f"CPI is out - {len(placed)} of 2 orders placed")
    return bool(placed)


def trades_text(positions):
    parts = []
    for p in positions:
        buy = p.type == mt5.POSITION_TYPE_BUY
        pips = (p.price_current - p.price_open) / 0.1 * (1 if buy else -1)
        parts.append(f"{'BUY' if buy else 'SELL'} {pips:+.0f} pips")
    return " | ".join(parts) or "no trade open yet"


def manage_until(close_at, offset, release):
    watcher = TradeWatcher()
    news_out = server_now(offset) >= release
    while server_now(offset) < close_at:
        if not news_out and server_now(offset) >= release:
            print()
            log("CPI IS OUT")
            news_out = True
        positions = watcher.update()
        if news_out and not positions and not my_orders():
            print()
            log("Both trades are finished")
            return
        if not news_out:
            status_line(f"CPI in {clock((release - server_now(offset)).total_seconds())} | gold {price_now():,.2f}")
        else:
            status_line(f"{trades_text(positions)} | close in {clock((close_at - server_now(offset)).total_seconds())}")
        time.sleep(config.LOOP_SECONDS)
    print()
    log(f"{config.CLOSE_AFTER_MINUTES} minutes after CPI - closing everything")
    close_everything()
    watcher.update()


def summary(place_at, offset):
    start = as_mt5_time(place_at - timedelta(minutes=1))
    results = results_between(start, as_mt5_time(server_now(offset) + timedelta(minutes=1)))
    if not results:
        log("No trades this CPI")
        return
    for r in results:
        log(f"  {r['side'].upper():4} {r['open']:.2f} -> {r['close']:.2f}  {r['pips']:+d} pips  ({r['how']})")
    log(f"Total: {sum(r['pips'] for r in results):+d} pips")


def run():
    offset, release, place_at, close_at = plan()
    if server_now(offset) >= close_at:
        log("This CPI's trading is already over")
        return
    if my_orders() or my_positions():
        log("This bot's orders or trades are already in MT5 - picking them up")
    else:
        if server_now(offset) > place_at:
            log(f"Started after {place_at:%H:%M:%S} - too late for this CPI, so no orders. Run it again before the next one")
            return
        if (place_at - server_now(offset)).total_seconds() > 15 * 60:
            wait_until(place_at - timedelta(minutes=10), offset, "Last check of the CPI date")
            offset, release, place_at, close_at = plan()        # the date or the clock may have changed
        wait_until(place_at, offset, "Orders go in")
        if server_now(offset) > place_at + timedelta(seconds=5):
            log("The order time passed while waiting (PC asleep?) - no orders this CPI")
            return
        if not place_straddle(offset, release, close_at):
            log("No orders went in - stopping")
            return
    manage_until(close_at, offset, release)
    summary(place_at, offset)


if __name__ == "__main__":
    checking = "--check" in sys.argv
    banner()
    connect()
    try:
        check() if checking else run()
    except KeyboardInterrupt:
        print()
        log("Stopped by you - orders and trades in MT5 stay as they are")
    finally:
        mt5.shutdown()
