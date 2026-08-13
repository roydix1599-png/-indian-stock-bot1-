"""
main.py
Entry point for the Indian Stock Market Telegram Bot.

Runs an infinite loop: every SCAN_INTERVAL_MINUTES it scans your watchlist,
generates BUY / SELL signals, and pushes alerts to your Telegram chat.

Run with:
    python main.py
"""

import os
import sys
import time
from datetime import datetime

import schedule
from dotenv import load_dotenv

from signal_engine import scan_watchlist
from telegram_notifier import TelegramNotifier

load_dotenv()

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
INTERVAL_MIN = int(os.getenv("SCAN_INTERVAL_MINUTES", "15"))
WATCHLIST = [s.strip() for s in os.getenv("WATCHLIST", "").split(",") if s.strip()]


def format_alert(results: list) -> str:
    now = datetime.now().strftime("%d-%b-%Y %I:%M %p")
    buys = [r for r in results if r["signal"] == "BUY"]
    sells = [r for r in results if r["signal"] == "SELL"]

    if not buys and not sells:
        return None  # nothing worth sending this round

    lines = [f"*Stock Market Scan* — {now}", ""]

    if buys:
        lines.append("*BUY SIGNALS*")
        for r in buys:
            lines.append(f"🟢 *{r['symbol']}* — ₹{r['price']}")
            lines.append(f"   RSI: {r['rsi']}  |  " + "; ".join(r["reasons"]))
        lines.append("")

    if sells:
        lines.append("*SELL SIGNALS*")
        for r in sells:
            lines.append(f"🔴 *{r['symbol']}* — ₹{r['price']}")
            lines.append(f"   RSI: {r['rsi']}  |  " + "; ".join(r["reasons"]))
        lines.append("")

    lines.append("_Rule-based technical signals — not financial advice. Do your own research._")
    return "\n".join(lines)


def run_scan(notifier: TelegramNotifier):
    print(f"[{datetime.now()}] Scanning {len(WATCHLIST)} symbols: {WATCHLIST}")
    results = scan_watchlist(WATCHLIST)

    for r in results:
        print(f"  {r['symbol']:<12} {r['signal']:<5} price={r['price']} rsi={r['rsi']}")

    message = format_alert(results)
    if message:
        notifier.send_message(message)
        print("[Telegram] Alert sent.")
    else:
        print("[Telegram] No BUY/SELL signals this round — nothing sent.")


def main():
    if not BOT_TOKEN or not CHAT_ID:
        print("ERROR: TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID must be set in your .env file.")
        print("Copy .env.example to .env and fill in your values first.")
        sys.exit(1)

    if not WATCHLIST:
        print("ERROR: WATCHLIST is empty. Add comma-separated NSE symbols to your .env file.")
        sys.exit(1)

    notifier = TelegramNotifier(BOT_TOKEN, CHAT_ID)

    print("Testing Telegram connection...")
    if not notifier.test_connection():
        print("ERROR: Could not connect to Telegram. Check your bot token.")
        sys.exit(1)

    notifier.send_message(
        f"🤖 *Indian Stock Bot started*\nWatching: {', '.join(WATCHLIST)}\n"
        f"Scanning every {INTERVAL_MIN} minutes."
    )

    # Run once immediately, then on a schedule
    run_scan(notifier)
    schedule.every(INTERVAL_MIN).minutes.do(run_scan, notifier)

    print(f"Bot is running. Scanning every {INTERVAL_MIN} minutes. Press Ctrl+C to stop.")
    while True:
        schedule.run_pending()
        time.sleep(5)


if __name__ == "__main__":
    main()
