"""
Hydra-22 — Technical Indicators Module
Multi-timeframe indicators: EMA, RSI, ATR, MACD, Bollinger Bands, Volume, S/R
"""

import pandas as pd
import numpy as np
import yfinance as yf

SYMBOL_MAP = {
    "XAUUSD": "GC=F", "GOLD": "GC=F",
    "EURUSD": "EURUSD=X", "EUR": "EURUSD=X",
    "GBPUSD": "GBPUSD=X", "GBP": "GBPUSD=X",
    "USDJPY": "USDJPY=X",
}

TIMEFRAMES = {
    "1m": {"period": "2d", "interval": "1m"},
    "15m": {"period": "5d", "interval": "15m"},
    "1h": {"period": "10d", "interval": "1h"},
    "4h": {"period": "30d", "interval": "1h"},  # resampled from 1h
    "1d": {"period": "60d", "interval": "1d"},
}


def fetch_data(symbol: str, timeframe: str = "1m") -> pd.DataFrame:
    """Fetch OHLCV data for a symbol and timeframe."""
    yf_sym = SYMBOL_MAP.get(symbol.upper(), symbol)
    tf = TIMEFRAMES.get(timeframe, TIMEFRAMES["1m"])
    try:
        ticker = yf.Ticker(yf_sym)
        hist = ticker.history(period=tf["period"], interval=tf["interval"])
        if hist.empty:
            return pd.DataFrame()
        # Resample 1h to 4h
        if timeframe == "4h":
            hist = hist.resample("4h").agg({
                "Open": "first", "High": "max", "Low": "min",
                "Close": "last", "Volume": "sum"
            }).dropna()
        return hist.dropna()
    except Exception:
        return pd.DataFrame()


def ema(series: pd.Series, period: int) -> float:
    """Exponential Moving Average."""
    return float(series.ewm(span=period, adjust=False).mean().iloc[-1])


def rsi(series: pd.Series, period: int = 14) -> float:
    """Relative Strength Index."""
    delta = series.diff()
    gain = delta.clip(lower=0).rolling(period).mean()
    loss = -delta.clip(upper=0).rolling(period).mean()
    if loss.iloc[-1] > 0:
        rs = gain.iloc[-1] / loss.iloc[-1]
        return float(100 - (100 / (1 + rs)))
    return 50.0


def atr(df: pd.DataFrame, period: int = 14) -> float:
    """Average True Range."""
    high, low, close = df["High"], df["Low"], df["Close"]
    tr = pd.concat([
        high - low,
        (high - close.shift()).abs(),
        (low - close.shift()).abs()
    ], axis=1).max(axis=1)
    return float(tr.ewm(com=period - 1, min_periods=period).mean().iloc[-1])


def macd(series: pd.Series) -> dict:
    """MACD indicator."""
    ema12 = series.ewm(span=12, adjust=False).mean()
    ema26 = series.ewm(span=26, adjust=False).mean()
    macd_line = ema12 - ema26
    signal = macd_line.ewm(span=9, adjust=False).mean()
    return {
        "macd": float(macd_line.iloc[-1]),
        "signal": float(signal.iloc[-1]),
        "histogram": float((macd_line - signal).iloc[-1]),
    }


def bollinger_bands(series: pd.Series, period: int = 20, std_dev: float = 2.0) -> dict:
    """Bollinger Bands."""
    sma = series.rolling(period).mean()
    std = series.rolling(period).std()
    upper = sma + (std * std_dev)
    lower = sma - (std * std_dev)
    mid = sma.iloc[-1]
    return {
        "upper": float(upper.iloc[-1]),
        "middle": float(mid),
        "lower": float(lower.iloc[-1]),
        "bandwidth": float((upper.iloc[-1] - lower.iloc[-1]) / mid) if mid else 0.0,
    }


def volume_analysis(df: pd.DataFrame) -> dict:
    """Detect volume spikes and trends."""
    vol = df["Volume"]
    if len(vol) < 20:
        return {"latest_volume": float(vol.iloc[-1]), "avg_volume": float(vol.mean()), "volume_ratio": 1.0, "volume_spike": False}
    avg_vol = vol.rolling(20).mean()
    latest_vol = float(vol.iloc[-1])
    avg = float(avg_vol.iloc[-1]) if not np.isnan(avg_vol.iloc[-1]) else latest_vol
    ratio = latest_vol / avg if avg > 0 else 1.0
    return {
        "latest_volume": latest_vol,
        "avg_volume": avg,
        "volume_ratio": ratio,
        "volume_spike": ratio > 1.5,
    }


def support_resistance(df: pd.DataFrame, lookback: int = 50) -> dict:
    """Find key support/resistance levels using swing highs/lows."""
    highs = df["High"].tail(lookback)
    lows = df["Low"].tail(lookback)

    pivots_high, pivots_low = [], []
    for i in range(2, len(highs) - 2):
        if highs.iloc[i] == highs.iloc[i-2:i+3].max():
            pivots_high.append(float(highs.iloc[i]))
        if lows.iloc[i] == lows.iloc[i-2:i+3].min():
            pivots_low.append(float(lows.iloc[i]))

    def cluster(levels, tolerance=0.002):
        if not levels:
            return []
        levels = sorted(levels)
        clusters = [[levels[0]]]
        for lvl in levels[1:]:
            if abs(lvl - clusters[-1][-1]) / clusters[-1][-1] < tolerance:
                clusters[-1].append(lvl)
            else:
                clusters.append([lvl])
        return [round(sum(c) / len(c), 5) for c in clusters]

    return {
        "support": cluster(pivots_low)[-3:],
        "resistance": cluster(pivots_high)[-3:],
    }


def calculate_all_indicators(df: pd.DataFrame) -> dict:
    """Calculate all indicators for a dataframe."""
    close = df["Close"]
    n = len(close)
    ema50_val = ema(close, 50) if n > 50 else (ema(close, 21) if n > 21 else ema(close, max(5, n)))
    return {
        "price": float(close.iloc[-1]),
        "open": float(df["Open"].iloc[-1]),
        "high": float(df["High"].iloc[-1]),
        "low": float(df["Low"].iloc[-1]),
        "ema9": ema(close, 9),
        "ema21": ema(close, 21),
        "ema50": ema50_val,
        "rsi": rsi(close),
        "atr": atr(df),
        "macd": macd(close),
        "bollinger": bollinger_bands(close),
        "volume": volume_analysis(df),
        "support_resistance": support_resistance(df),
    }