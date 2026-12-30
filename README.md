<div align="center">

<img src="assets/banner.png" alt="Gold CPI News Straddle Bot for MT5 in Python" width="100%">

# 🤖 Gold CPI News Straddle Bot · Python + MT5

**A free, open-source XAUUSD trading bot that trades the US CPI (inflation) release with a straddle:<br>a buy stop above the price, a sell stop below it, and it catches the spike *and* the snap back.**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![MetaTrader 5](https://img.shields.io/badge/MetaTrader-5-0B5394?style=for-the-badge)](https://www.metatrader5.com/)
[![Symbol](https://img.shields.io/badge/Symbol-XAUUSD-F5B800?style=for-the-badge)](#-how-it-works)
[![Strategy](https://img.shields.io/badge/Strategy-CPI%20News%20Straddle-14B8A6?style=for-the-badge)](#-the-rules)

[![YouTube](https://img.shields.io/badge/YouTube-Watch%20the%20video-FF0000?style=for-the-badge&logo=youtube&logoColor=white)](https://youtu.be/aVg5rTQp_pQ)
[![Telegram](https://img.shields.io/badge/Telegram-Free%20Bots-26A5E4?style=for-the-badge&logo=telegram&logoColor=white)](https://t.me/quantandcandles)
[![Instagram](https://img.shields.io/badge/Instagram-Follow-E4405F?style=for-the-badge&logo=instagram&logoColor=white)](https://www.instagram.com/quantandcandles)

**Built in public by [Quant & Candles](https://www.youtube.com/@quantandcandles)** · trading strategies turned into running code

</div>

---

## ▶️ Watch the full build

<div align="center">
<a href="https://youtu.be/aVg5rTQp_pQ"><img src="assets/video_thumbnail.jpg" alt="Gold CPI Trading Bot: 400 Pips in 90 Seconds, Both Directions (Python + MT5)" width="70%"></a>

**[Gold CPI Trading Bot: 400 Pips in 90 Seconds, Both Directions (Python + MT5)](https://youtu.be/aVg5rTQp_pQ)**
</div>

---

## 🎬 The last CPI, replayed tick by tick

<div align="center">
<img src="assets/replay.gif" alt="Replay of the 10 Dec 2026 CPI: the buy and the sell both hit their target" width="85%">
</div>

The bot was run on every real gold price of the **10 December 2026 CPI release** (351,645 ticks saved from MT5). Gold shot up, the buy stop opened and hit its target, then gold snapped back down through the sell stop, which hit its target too.

| Trade | Opened (New York) | Open price | Closed (New York) | Close price | Result |
|:--|:--:|--:|:--:|--:|--:|
| 🟢 **BUY 0.10** | 08:30:01 | 3809.64 | 08:30:06 | 3829.64 | **+200 pips** (target) |
| 🔴 **SELL 0.10** | 08:30:58 | 3798.78 | 08:31:32 | 3778.78 | **+200 pips** (target) |
| | | | | **Total** | **+400 pips in about 90 seconds** |

> On the same evening the rules of my NFP bot made **−4 pips**. CPI moves differently, which is why this bot exists.

---

## 📊 Backtest: 19 real CPI releases

<div align="center">
<img src="assets/backtest.png" alt="Gold CPI bot backtest, pips per CPI release" width="100%">
</div>

| | |
|:--|--:|
| CPI releases tested (May 2025 → Dec 2026) | **19** |
| Total | **+1,917 pips** |
| Releases that made money / lost | **15 / 4** |
| Worst release | **−91 pips** |
| With an extra **$0.50 cost on every entry and every exit** | **+1,741 pips** |
| Same releases with the NFP bot's rules | −939 pips |

<details>
<summary><b>Every release, one by one</b></summary>

| CPI release | Pips | Trades |
|:--|--:|:--|
| 13 May 2025 | −71 | buy −71 (stop) |
| 11 Jun 2025 | +57 | buy +57 (15-min close) |
| 15 Jul 2025 | −91 | buy −71 (stop), sell −20 (15-min close) |
| 12 Aug 2025 | +34 | buy +34 (15-min close) |
| 11 Sep 2025 | +4 | sell −74 (stop), buy +78 (15-min close) |
| 24 Oct 2025 | +200 | buy +200 (target) |
| 18 Dec 2025 | +53 | buy +53 (15-min close) |
| 13 Jan 2026 | +108 | buy +108 (15-min close) |
| 13 Feb 2026 | +200 | buy +200 (target) |
| 11 Mar 2026 | −32 | buy −74 (stop), sell +42 (15-min close) |
| 10 Apr 2026 | +61 | buy +61 (15-min close) |
| 12 May 2026 | −52 | sell −71 (stop), buy +19 (15-min close) |
| 10 Jun 2026 | +200 | buy +200 (target) |
| 14 Jul 2026 | +200 | buy +200 (target) |
| 12 Aug 2026 | +199 | buy −1 (breakeven stop), sell +200 (target) |
| 11 Sep 2026 | +47 | buy −153 (gold jumped past the stop), sell +200 (target) |
| 14 Oct 2026 | +200 | sell +200 (target) |
| 10 Nov 2026 | +200 | sell +200 (target) |
| 10 Dec 2026 | +400 | buy +200 (target), sell +200 (target) |

</details>

Run it yourself: `research/export_cpi_ticks.py` saves the ticks from your own MT5, then `research/backtest.py` replays the rules tick by tick. Gold: 1 pip = $0.10.

> ⚠️ Past results never promise future results. On news, prices can jump past your orders and your stops (see 11 Sep 2026).

---

## ⚙️ How it works

```mermaid
flowchart LR
    A["📅 Reads the next CPI date<br/>from bls.gov"] --> B["⏱️ 1 min before CPI<br/>BUY STOP +$5<br/>SELL STOP −$5"]
    B --> C["📰 8:30 New York<br/>CPI is out"]
    C --> D["Gold jumps into<br/>one of the orders"]
    D --> E["+$10 in profit →<br/>stop moves to entry"]
    E --> F["🎯 +$20 target<br/>at the broker"]
    D -. gold turns around .-> G["The other order<br/>opens too, same rules"]
    F --> H["⏹️ 15 min after CPI<br/>close everything,<br/>cancel what didn't open"]
    G --> H
```

**Why a straddle?** The bot doesn't guess the direction. It stands with one leg on each side of the price, so it only needs gold to move. In all 19 releases tested, gold moved far enough to reach at least one of the two orders.

---

## 🧾 The rules

Every number lives in [`config.py`](config.py). Change the settings, not the code.

| Setting | Value | What it means |
|:--|:--:|:--|
| `MINUTES_BEFORE` | `1` | orders go in 1 minute before the release |
| `ORDER_DISTANCE` | `5.0` | buy stop $5 above, sell stop $5 below the price |
| `START_STOP` | `7.0` | every trade starts with a $7 stop (70 pips), sent with the order |
| `BREAKEVEN_AT` | `10.0` | at +$10 the stop moves to the open price |
| `TAKE_PROFIT` | `20.0` | $20 target (200 pips), sitting at the broker |
| `CLOSE_AFTER_MINUTES` | `15` | 15 minutes after the release everything is closed |
| `LOTS` | `0.10` | size of each trade |

Two more behaviours:
- If a trade opens worse than the order price (normal on news), the stop and target are reset from the **real open price**.
- If the bot is not running by the order time, it **skips that CPI** and waits for the next one. It never chases a move that already happened.

---

## 🚀 Quick start (5 minutes)

1. Install **Python 3.10+** and **MetaTrader 5** from your broker
2. Install the packages (on Windows you can double-click `setup.bat`):
   ```bash
   pip install -r requirements.txt
   ```
3. Open MT5, log in, add **XAUUSD** to Market Watch and switch on **Algo Trading**
4. Only if you have more than one MT5: copy `.env.example` to `.env` and set the path to `terminal64.exe`
5. Check the plan for the next CPI (nothing is sent):
   ```bash
   python check.py
   ```
6. Before CPI day, start the bot and leave it running until it says it's done:
   ```bash
   python bot.py
   ```

<details>
<summary><b>What <code>check.py</code> prints</b></summary>

```text
 =============================================================
   G O L D   C P I   N E W S   S T R A D D L E   B O T
   XAUUSD  |  MT5
 =============================================================
   Quant & Candles

[16:34:40] Connected to MT5 (practice account) | XAUUSD ready
[16:34:42] Next CPI: Wed 13 Jan 2027 08:30 New York  =  15:30 server time
[16:34:42] Orders go in at 15:29:00 | everything closes at 15:45 (server time)
[16:34:42] If the orders went in now, with gold at 3544.52:
[16:34:42]   BUY STOP 3549.52 | stop 3542.52 | target 3569.52 | broker: accepted
[16:34:42]   SELL STOP 3539.52 | stop 3546.52 | target 3519.52 | broker: accepted
[16:34:42] Algo Trading in MT5: ON
[16:34:42] Check only - nothing was sent
```

</details>

The bot **never logs in and never switches accounts**: it attaches to the MT5 that is already open and trades on whatever account that MT5 is logged into. **Test it on a demo account first.**

The bot reads the CPI dates from bls.gov. BLS blocks programs that don't say who they are, so put your own name and contact in `BLS_USER_AGENT` in `config.py`.

---

## 📦 Files

| File | Job |
|:--|:--|
| [`config.py`](config.py) | every setting |
| [`bot.py`](bot.py) | the main loop |
| [`check.py`](check.py) | the plan for the next CPI, nothing sent |
| [`connect.py`](connect.py) | attaches to the open MT5 |
| [`cpi_calendar.py`](cpi_calendar.py) | official CPI dates from BLS |
| [`server_clock.py`](server_clock.py) | New York time → broker time |
| [`orders.py`](orders.py) | places, cancels and closes orders |
| [`manage.py`](manage.py) | watches open trades, moves the stop to breakeven |
| [`time_exit.py`](time_exit.py) | the 15-minute close |
| [`report.py`](report.py) | trade results from MT5 history |
| [`display.py`](display.py) | what you see in the terminal |
| [`log.py`](log.py) | log lines and log files |
| [`research/`](research) | tick export + tick-by-tick backtest |

---

## ❓ FAQ

<details>
<summary><b>What happens if my internet drops during the spike?</b></summary>

The stop and the $20 target are sent to the broker with each order, so they still close the trade without your PC.
</details>

<details>
<summary><b>Does it work on a real account?</b></summary>

It trades on whatever account your MT5 is logged into. News fills can be worse than on a demo, so test on a demo first. The backtest with an extra $0.50 cost on every entry and exit still made +1,741 pips on the 19 releases.
</details>

<details>
<summary><b>Can I use it on NFP too?</b></summary>

NFP moves differently (it picks a direction and runs for hours), so it has its own bot with a trailing stop: watch the NFP bot video on the channel. The code link is in the Telegram channel.
</details>

<details>
<summary><b>When is the next CPI?</b></summary>

Run <code>python check.py</code>. It reads the official BLS calendar and prints the date in New York time and in your broker's time.
</details>

---

## 🛠️ Want a bot built for your own strategy?

Send me your rules, your market and your platform, and I turn it into a bot that runs on your account: MT5 EAs, Telegram signal copiers, prop-firm-safe bots, crypto bots.

<div align="center">

**[💬 DM @fxwithalex on Telegram](https://t.me/fxwithalex)**

[▶️ YouTube](https://www.youtube.com/@quantandcandles) · [📢 Telegram channel](https://t.me/quantandcandles) · [📈 Free gold signals](https://t.me/qc_goldsignals) · [📸 Instagram](https://www.instagram.com/quantandcandles)

</div>

---

<div align="center">

⚠️ **Trading involves risk.** News trading is fast and prices can jump past your orders and stops. This bot is shared for education. Backtests are not a promise of future results. Test it first. You are responsible for what runs on your account.

Made with ☕ by **Quant & Candles**

<sub>gold trading bot · xauusd bot · cpi trading bot · news trading bot · mt5 python bot · metatrader 5 · straddle strategy · algo trading</sub>

</div>
