# manage.py - watch every open trade: keep its best price and move its stop to breakeven

from datetime import datetime, timezone
import MetaTrader5 as mt5
import config
from log import log
from orders import my_positions, set_stop, set_stop_and_target, close_position, side_of
from report import trade_result


def _mt5_time(msc):
    return datetime.fromtimestamp(msc / 1000, tz=timezone.utc)


def wanted_stop(side, open_price, stop, best):
    """best = the best bid since the trade opened (buy) or the best ask (sell).
    Once the trade has been BREAKEVEN_AT in profit, the stop goes to the open price. It never moves back."""
    sign = 1 if side == "buy" else -1
    if sign * (best - open_price) >= config.BREAKEVEN_AT - 1e-9:
        return max(stop, open_price) if side == "buy" else min(stop, open_price)
    return stop


class TradeWatcher:
    def __init__(self):
        self.best = {}          # trade ticket -> best price since it opened
        self.last_msc = None    # newest price tick already counted
        self.tried_at = {}      # trade ticket -> when a stop change was last sent (ms)
        self.fixed = set()      # trades whose stop and target are already measured from their open price
        tick = mt5.symbol_info_tick(config.SYMBOL)
        self.started_msc = tick.time_msc if tick else 0

    def _new_ticks(self):
        """Every price since the last check, so a fast spike between two checks still counts."""
        tick = mt5.symbol_info_tick(config.SYMBOL)
        if tick is None:
            return []
        if self.last_msc is None:
            self.last_msc = tick.time_msc
            return [tick]
        got = mt5.copy_ticks_from(config.SYMBOL, _mt5_time(self.last_msc), 100000, mt5.COPY_TICKS_ALL)
        new = [t for t in (got if got is not None else []) if t["time_msc"] > self.last_msc]
        if new:
            self.last_msc = int(new[-1]["time_msc"])
        return new or [tick]

    def _best_since_open(self, pos, side):
        best = pos.price_open
        got = mt5.copy_ticks_from(config.SYMBOL, _mt5_time(pos.time_msc), 100000, mt5.COPY_TICKS_ALL)
        for t in (got if got is not None else []):
            if t["time_msc"] >= pos.time_msc:
                best = max(best, t["bid"]) if side == "buy" else min(best, t["ask"])
        return best

    def _from_open_price(self, pos, side, info, tick, gap):
        """A stop order can open worse than its price when gold jumps. The stop and the target
        sent with the order were measured from the order price, so measure them again from the
        price the trade really opened at. The stop never moves backwards (a breakeven stop stays).
        Returns True if the trade had to be closed instead."""
        sign = 1 if side == "buy" else -1
        sl = round(pos.price_open - sign * config.START_STOP, info.digits)
        if pos.sl and sign * (pos.sl - sl) > 0:
            sl = pos.sl
        tp = round(pos.price_open + sign * config.TAKE_PROFIT, info.digits)
        if abs(sl - pos.sl) < info.point / 2 and abs(tp - pos.tp) < info.point / 2:
            self.fixed.add(pos.ticket)
            return False
        px = tick.bid if side == "buy" else tick.ask
        if sign * (px - sl) <= gap or sign * (tp - px) <= gap:
            hit = "stop" if sign * (px - sl) <= gap else "target"
            log(f"{side.upper()} opened at {pos.price_open:.2f} and is already past its {hit} - closing it now")
            if close_position(pos):
                self.fixed.add(pos.ticket)
            return True
        if set_stop_and_target(pos, sl, tp):
            self.fixed.add(pos.ticket)
            log(f"{side.upper()} opened at {pos.price_open:.2f} - stop {sl:.2f} | target {tp:.2f} (from the open price)")
        return False

    def update(self):
        positions = my_positions()
        ticks = self._new_ticks()
        info = mt5.symbol_info(config.SYMBOL)
        tick = mt5.symbol_info_tick(config.SYMBOL)
        gap = max(info.trade_stops_level, info.trade_freeze_level) * info.point
        for pos in positions:
            side = side_of(pos)
            if pos.ticket not in self.best:
                self.best[pos.ticket] = self._best_since_open(pos, side)
                if pos.time_msc < self.started_msc - 2000:
                    log(f"{side.upper()} already open from {pos.price_open:.2f} | stop {pos.sl:.2f} | target {pos.tp:.2f}")
                else:
                    log(f"{side.upper()} OPENED at {pos.price_open:.2f} | stop {pos.sl:.2f} | target {pos.tp:.2f}")
            if pos.ticket not in self.fixed and self._from_open_price(pos, side, info, tick, gap):
                continue
            best = self.best[pos.ticket]
            for t in ticks:
                if _field(t, "time_msc") >= pos.time_msc:
                    best = max(best, _field(t, "bid")) if side == "buy" else min(best, _field(t, "ask"))
            self.best[pos.ticket] = best
            stop = pos.sl or (pos.price_open - config.START_STOP if side == "buy" else pos.price_open + config.START_STOP)
            want = round(wanted_stop(side, pos.price_open, stop, best), info.digits)
            moved = (want - stop) if side == "buy" else (stop - want)
            room = (tick.bid - want) if side == "buy" else (want - tick.ask)
            waited = tick.time_msc - self.tried_at.get(pos.ticket, 0) >= config.STOP_CHANGE_EVERY_MS
            if moved > 1e-9 and room > gap and waited:
                self.tried_at[pos.ticket] = tick.time_msc
                if set_stop(pos, want):
                    pips = round(config.BREAKEVEN_AT / 0.1)
                    log(f"{side.upper()} +{pips} pips - stop moved to breakeven {want:.2f}")
        still_open = {p.ticket for p in positions}
        for ticket in [t for t in self.best if t not in still_open]:
            r = trade_result(ticket)
            if r:
                log(f"{r['side'].upper()} CLOSED at {r['close']:.2f} | {r['pips']:+d} pips | {r['how']}")
            for d in (self.best, self.tried_at):
                d.pop(ticket, None)
        return positions


def _field(t, name):
    return t[name] if not hasattr(t, name) else getattr(t, name)
