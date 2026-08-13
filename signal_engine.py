"""
signal_engine.py
The "brain" of the bot. Pulls price data for NSE-listed stocks and generates
BUY / SELL / HOLD signals using a mix of standard technical indicators:

  - RSI (14)              -> overbought / oversold
  - SMA 20 vs SMA 50       -> trend direction (golden/death cross behaviour)
  - MACD vs Signal line    -> momentum shift

This is a RULE-BASED technical engine, not financial advice. It is meant to
flag noteworthy setups for you to review, not to auto-trade.
"""

import pandas as pd
import yfinance as yf
from ta.momentum import RSIIndicator
from ta.trend import SMAIndicator, MACD

NSE_SUFFIX = ".NS"


def to_nse_ticker(symbol: str) -> str:
    symbol = symbol.strip().upper()
    if not symbol.endswith(NSE_SUFFIX):
        symbol += NSE_SUFFIX
    return symbol


def fetch_history(symbol: str, period: str = "6mo", interval: str = "1d") -> pd.DataFrame:
    """Fetch historical OHLCV data for a symbol from Yahoo Finance."""
    ticker = to_nse_ticker(symbol)
    df = yf.Ticker(ticker).history(period=period, interval=interval)
    if df is None or df.empty:
        raise ValueError(f"No data returned for {ticker}")
    return df


def compute_indicators(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["RSI"] = RSIIndicator(close=df["Close"], window=14).rsi()
    df["SMA20"] = SMAIndicator(close=df["Close"], window=20).sma_indicator()
    df["SMA50"] = SMAIndicator(close=df["Close"], window=50).sma_indicator()
    macd = MACD(close=df["Close"])
    df["MACD"] = macd.macd()
    df["MACD_SIGNAL"] = macd.macd_signal()
    return df


def generate_signal(symbol: str) -> dict:
    """
    Analyze one symbol and return a dict describing the current signal:
    {symbol, price, signal, reasons, rsi, sma20, sma50}
    """
    df = fetch_history(symbol)
    df = compute_indicators(df)
    latest = df.iloc[-1]
    prev = df.iloc[-2]

    reasons = []
    score = 0  # positive => bullish, negative => bearish

    # --- RSI ---
    rsi = latest["RSI"]
    if pd.notna(rsi):
        if rsi < 30:
            score += 2
            reasons.append(f"RSI {rsi:.1f} (oversold)")
        elif rsi > 70:
            score -= 2
            reasons.append(f"RSI {rsi:.1f} (overbought)")

    # --- SMA20 vs SMA50 trend / crossover ---
    if pd.notna(latest["SMA20"]) and pd.notna(latest["SMA50"]):
        if latest["SMA20"] > latest["SMA50"] and prev["SMA20"] <= prev["SMA50"]:
            score += 3
            reasons.append("Golden cross: SMA20 crossed above SMA50")
        elif latest["SMA20"] < latest["SMA50"] and prev["SMA20"] >= prev["SMA50"]:
            score -= 3
            reasons.append("Death cross: SMA20 crossed below SMA50")
        elif latest["SMA20"] > latest["SMA50"]:
            score += 1
            reasons.append("Uptrend: price above SMA50, SMA20 > SMA50")
        else:
            score -= 1
            reasons.append("Downtrend: SMA20 < SMA50")

    # --- MACD crossover ---
    if pd.notna(latest["MACD"]) and pd.notna(latest["MACD_SIGNAL"]):
        if latest["MACD"] > latest["MACD_SIGNAL"] and prev["MACD"] <= prev["MACD_SIGNAL"]:
            score += 2
            reasons.append("MACD crossed above signal line (bullish momentum)")
        elif latest["MACD"] < latest["MACD_SIGNAL"] and prev["MACD"] >= prev["MACD_SIGNAL"]:
            score -= 2
            reasons.append("MACD crossed below signal line (bearish momentum)")

    if score >= 3:
        signal = "BUY"
    elif score <= -3:
        signal = "SELL"
    else:
        signal = "HOLD"

    return {
        "symbol": symbol.upper(),
        "price": round(float(latest["Close"]), 2),
        "signal": signal,
        "score": score,
        "reasons": reasons,
        "rsi": round(float(rsi), 1) if pd.notna(rsi) else None,
        "sma20": round(float(latest["SMA20"]), 2) if pd.notna(latest["SMA20"]) else None,
        "sma50": round(float(latest["SMA50"]), 2) if pd.notna(latest["SMA50"]) else None,
    }


def scan_watchlist(symbols: list) -> list:
    """Run generate_signal on every symbol; skip + report any that fail."""
    results = []
    for sym in symbols:
        try:
            results.append(generate_signal(sym))
        except Exception as e:
            print(f"[SignalEngine] Skipping {sym}: {e}")
    return results
