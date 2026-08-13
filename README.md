# Indian Stock Market Telegram Bot

A Python bot that watches a list of NSE (Indian stock market) stocks, analyzes
them with technical indicators, and sends **BUY / SELL** alerts straight to
your Telegram.

⚠️ **Important:** This uses a rule-based technical engine (RSI, moving average
crossovers, MACD). It is **not financial advice** — treat the alerts as
research prompts, not instructions to trade.

---

## 1. What's in this folder

| File | Purpose |
|---|---|
| `main.py` | Runs the bot — scans on a schedule and sends Telegram alerts |
| `signal_engine.py` | Fetches stock data and computes BUY/SELL/HOLD signals |
| `telegram_notifier.py` | Sends messages to your Telegram chat |
| `requirements.txt` | Python packages needed |
| `.env.example` | Template for your secret keys / settings |

---

## 2. Setup (one-time)

### Step 1 — Install Python packages
```bash
pip install -r requirements.txt
```

### Step 2 — Create your Telegram bot
1. Open Telegram, search for **@BotFather**.
2. Send `/newbot` and follow the prompts (give it a name and username).
3. BotFather will give you a **token** like `123456789:AAExample...` — copy it.

### Step 3 — Find your Chat ID
1. Search for **@userinfobot** on Telegram and send it any message — it replies with your numeric Chat ID.
   *(Alternative: message your new bot anything, then visit
   `https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates` in a browser and read `"chat":{"id":...}`.)*

### Step 4 — Configure the bot
```bash
cp .env.example .env
```
Open `.env` and fill in:
```
TELEGRAM_BOT_TOKEN=your_token_here
TELEGRAM_CHAT_ID=your_chat_id_here
SCAN_INTERVAL_MINUTES=15
WATCHLIST=RELIANCE,TCS,HDFCBANK,INFY,ICICIBANK,SBIN,TATAMOTORS,ITC,LT,AXISBANK
```
Use plain NSE symbols (no `.NS` needed — the code adds it automatically).

### Step 5 — Run it
```bash
python main.py
```
You should immediately get a Telegram message confirming the bot started,
followed by scan alerts every `SCAN_INTERVAL_MINUTES`.

---

## 3. How the signal engine works

For each stock it pulls 6 months of daily price data and checks:

- **RSI (14)** — below 30 = oversold (bullish), above 70 = overbought (bearish)
- **SMA20 vs SMA50** — a "golden cross" (20 crosses above 50) is bullish, a "death cross" is bearish
- **MACD vs Signal line** — a bullish/bearish crossover adds to the score

These combine into a score; a strongly positive score → **BUY**, strongly
negative → **SELL**, otherwise **HOLD** (and HOLDs aren't sent to keep your
Telegram from getting spammy — only real signals are pushed).

---

## 4. Keeping it running 24/7

Running `python main.py` in a terminal only works while that terminal is
open. For always-on monitoring, pick one:

- **Simplest (your own PC):** leave the terminal open, or use `nohup python main.py &` on Mac/Linux.
- **Free cloud option:** deploy on [Railway](https://railway.app) or [Render](https://render.com) as a "worker" — push this folder to a GitHub repo, connect it, add your `.env` values as environment variables in their dashboard, and it runs continuously without your PC being on.
- **Raspberry Pi / VPS:** use a `systemd` service or `pm2` to auto-restart the script if it crashes.

I'd recommend Railway or Render since NSE market hours are only ~6 hours a day and you don't want to keep a laptop running.

---

## 5. Customizing

- **Add/remove stocks:** edit `WATCHLIST` in `.env`.
- **Change scan frequency:** edit `SCAN_INTERVAL_MINUTES` (don't go below ~5 minutes — Yahoo Finance may rate-limit).
- **Adjust sensitivity:** in `signal_engine.py`, the `generate_signal()` function has a `score` threshold (`>= 3` for BUY, `<= -3` for SELL) — lower it for more frequent alerts, raise it for stricter ones.
- **Add more indicators:** the `ta` library (already installed) has Bollinger Bands, Stochastic Oscillator, ADX, etc. if you want to expand the logic.

---

## 6. Disclaimer

This bot performs automated technical analysis for informational purposes
only. It does not place trades and is not a substitute for professional
financial advice. Markets carry risk — always do your own research before
buying or selling.
