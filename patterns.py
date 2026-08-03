"""
Hydra-22 — Chart Pattern Detection Module
Detects: Head & Shoulders, Double Top/Bottom, Triangles, Flags, Wedges, Candlesticks
"""

import pandas as pd
import numpy as np


def detect_head_shoulders(df: pd.DataFrame, lookback: int = 60) -> dict:
    """Detect Head & Shoulders and Inverse Head & Shoulders."""
    df = df.tail(lookback).reset_index(drop=True)
    highs = df["High"].values
    lows = df["Low"].values
    n = len(df)
    if n < 20:
        return {"pattern": None, "confidence": 0}

    # Find local maxima/minima
    peaks, troughs = [], []
    for i in range(2, n - 2):
        if highs[i] == highs[i-2:i+3].max():
            peaks.append((i, float(highs[i])))
        if lows[i] == lows[i-2:i+3].min():
            troughs.append((i, float(lows[i])))

    if len(peaks) < 3:
        return {"pattern": None, "confidence": 0}

    # Head & Shoulders: 3 peaks, middle highest
    for i in range(len(peaks) - 2):
        left, head, right = peaks[i], peaks[i+1], peaks[i+2]
        if head[1] > left[1] and head[1] > right[1]:
            # Shoulders roughly equal
            shoulder_diff = abs(left[1] - right[1]) / max(left[1], right[1])
            if shoulder_diff < 0.05:
                # Neckline = min of troughs between peaks
                troughs_between = [t[1] for t in troughs if left[0] < t[0] < right[0]]
                if troughs_between:
                    neckline = min(troughs_between)
                    return {
                        "pattern": "head_and_shoulders",
                        "type": "bearish",
                        "neckline": round(neckline, 5),
                        "head": round(head[1], 5),
                        "confidence": 80,
                    }

    # Inverse Head & Shoulders: 3 troughs, middle lowest
    if len(troughs) >= 3:
        for i in range(len(troughs) - 2):
            left, head, right = troughs[i], troughs[i+1], troughs[i+2]
            if head[1] < left[1] and head[1] < right[1]:
                shoulder_diff = abs(left[1] - right[1]) / max(left[1], right[1])
                if shoulder_diff < 0.05:
                    peaks_between = [p[1] for p in peaks if left[0] < p[0] < right[0]]
                    if peaks_between:
                        neckline = max(peaks_between)
                        return {
                            "pattern": "inverse_head_and_shoulders",
                            "type": "bullish",
                            "neckline": round(neckline, 5),
                            "head": round(head[1], 5),
                            "confidence": 80,
                        }

    return {"pattern": None, "confidence": 0}


def detect_double_top_bottom(df: pd.DataFrame, lookback: int = 60) -> dict:
    """Detect Double Top and Double Bottom patterns."""
    df = df.tail(lookback).reset_index(drop=True)
    highs = df["High"].values
    lows = df["Low"].values
    n = len(df)
    if n < 15:
        return {"pattern": None, "confidence": 0}

    peaks, troughs = [], []
    for i in range(2, n - 2):
        if highs[i] == highs[i-2:i+3].max():
            peaks.append((i, float(highs[i])))
        if lows[i] == lows[i-2:i+3].min():
            troughs.append((i, float(lows[i])))

    # Double Top: two similar peaks with a trough between
    if len(peaks) >= 2:
        for i in range(len(peaks) - 1):
            p1, p2 = peaks[i], peaks[i+1]
            diff = abs(p1[1] - p2[1]) / max(p1[1], p2[1])
            if diff < 0.02:
                troughs_between = [t[1] for t in troughs if p1[0] < t[0] < p2[0]]
                if troughs_between:
                    neckline = min(troughs_between)
                    return {
                        "pattern": "double_top",
                        "type": "bearish",
                        "neckline": round(neckline, 5),
                        "level": round(p1[1], 5),
                        "confidence": 75,
                    }

    # Double Bottom: two similar troughs with a peak between
    if len(troughs) >= 2:
        for i in range(len(troughs) - 1):
            t1, t2 = troughs[i], troughs[i+1]
            diff = abs(t1[1] - t2[1]) / max(t1[1], t2[1])
            if diff < 0.02:
                peaks_between = [p[1] for p in peaks if t1[0] < p[0] < t2[0]]
                if peaks_between:
                    neckline = max(peaks_between)
                    return {
                        "pattern": "double_bottom",
                        "type": "bullish",
                        "neckline": round(neckline, 5),
                        "level": round(t1[1], 5),
                        "confidence": 75,
                    }

    return {"pattern": None, "confidence": 0}


def detect_triangles(df: pd.DataFrame, lookback: int = 60) -> dict:
    """Detect ascending, descending, and symmetrical triangles."""
    df = df.tail(lookback).reset_index(drop=True)
    highs = df["High"].values
    lows = df["Low"].values
    n = len(df)
    if n < 15:
        return {"pattern": None, "confidence": 0}

    peaks, troughs = [], []
    for i in range(2, n - 2):
        if highs[i] == highs[i-2:i+3].max():
            peaks.append((i, float(highs[i])))
        if lows[i] == lows[i-2:i+3].min():
            troughs.append((i, float(lows[i])))

    if len(peaks) < 2 or len(troughs) < 2:
        return {"pattern": None, "confidence": 0}

    # Check slope of peaks (resistance) and troughs (support)
    if len(peaks) >= 2:
        peak_slope = (peaks[-1][1] - peaks[0][1]) / max(peaks[-1][0] - peaks[0][0], 1)
    else:
        peak_slope = 0
    if len(troughs) >= 2:
        trough_slope = (troughs[-1][1] - troughs[0][1]) / max(troughs[-1][0] - troughs[0][0], 1)
    else:
        trough_slope = 0

    # Ascending triangle: flat resistance, rising support
    if abs(peak_slope) < 0.001 and trough_slope > 0.001:
        return {
            "pattern": "ascending_triangle",
            "type": "bullish",
            "resistance": round(peaks[-1][1], 5),
            "support": round(troughs[-1][1], 5),
            "confidence": 70,
        }
    # Descending triangle: flat support, falling resistance
    if abs(trough_slope) < 0.001 and peak_slope < -0.001:
        return {
            "pattern": "descending_triangle",
            "type": "bearish",
            "resistance": round(peaks[-1][1], 5),
            "support": round(troughs[-1][1], 5),
            "confidence": 70,
        }
    # Symmetrical triangle: converging slopes
    if peak_slope < 0 and trough_slope > 0:
        return {
            "pattern": "symmetrical_triangle",
            "type": "neutral",
            "resistance": round(peaks[-1][1], 5),
            "support": round(troughs[-1][1], 5),
            "confidence": 65,
        }

    return {"pattern": None, "confidence": 0}


def detect_flags(df: pd.DataFrame, lookback: int = 60) -> dict:
    """Detect bullish and bearish flags (small consolidation after strong move)."""
    df = df.tail(lookback).reset_index(drop=True)
    if len(df) < 20:
        return {"pattern": None, "confidence": 0}

    closes = df["Close"].values
    # Strong move in first half
    first_half = closes[:len(closes)//2]
    second_half = closes[len(closes)//2:]
    if len(first_half) < 5 or len(second_half) < 5:
        return {"pattern": None, "confidence": 0}

    move = first_half[-1] - first_half[0]
    avg_range = (df["High"] - df["Low"]).mean()
    if avg_range == 0:
        return {"pattern": None, "confidence": 0}

    # Strong move = 3x average range
    if abs(move) > avg_range * 3:
        # Consolidation = low volatility in second half
        second_range = second_half.max() - second_half.min()
        if second_range < avg_range * 1.5:
            if move > 0:
                return {"pattern": "bullish_flag", "type": "bullish", "confidence": 72}
            else:
                return {"pattern": "bearish_flag", "type": "bearish", "confidence": 72}

    return {"pattern": None, "confidence": 0}


def detect_wedges(df: pd.DataFrame, lookback: int = 60) -> dict:
    """Detect rising and falling wedges."""
    df = df.tail(lookback).reset_index(drop=True)
    highs = df["High"].values
    lows = df["Low"].values
    n = len(df)
    if n < 15:
        return {"pattern": None, "confidence": 0}

    peaks, troughs = [], []
    for i in range(2, n - 2):
        if highs[i] == highs[i-2:i+3].max():
            peaks.append((i, float(highs[i])))
        if lows[i] == lows[i-2:i+3].min():
            troughs.append((i, float(lows[i])))

    if len(peaks) < 2 or len(troughs) < 2:
        return {"pattern": None, "confidence": 0}

    peak_slope = (peaks[-1][1] - peaks[0][1]) / max(peaks[-1][0] - peaks[0][0], 1)
    trough_slope = (troughs[-1][1] - troughs[0][1]) / max(troughs[-1][0] - troughs[0][0], 1)

    # Rising wedge: both slopes up, but resistance steeper (bearish)
    if peak_slope > 0 and trough_slope > 0 and peak_slope > trough_slope:
        return {"pattern": "rising_wedge", "type": "bearish", "confidence": 68}
    # Falling wedge: both slopes down, but support steeper (bullish)
    if peak_slope < 0 and trough_slope < 0 and abs(trough_slope) > abs(peak_slope):
        return {"pattern": "falling_wedge", "type": "bullish", "confidence": 68}

    return {"pattern": None, "confidence": 0}


def detect_candlestick_patterns(df: pd.DataFrame) -> list:
    """Detect candlestick patterns on the last candle."""
    patterns = []
    if len(df) < 2:
        return patterns

    last = df.iloc[-1]
    prev = df.iloc[-2]
    o, h, l, c = float(last["Open"]), float(last["High"]), float(last["Low"]), float(last["Close"])
    body = abs(c - o)
    wick_upper = h - max(o, c)
    wick_lower = min(o, c) - l
    range_total = h - l

    if range_total == 0:
        return patterns

    body_pct = body / range_total
    upper_pct = wick_upper / range_total
    lower_pct = wick_lower / range_total

    # Bullish Engulfing
    if c > o and prev["Close"] < prev["Open"] and c >= prev["Open"] and o <= prev["Close"]:
        patterns.append({"name": "bullish_engulfing", "type": "bullish", "confidence": 70})

    # Bearish Engulfing
    if c < o and prev["Close"] > prev["Open"] and c <= prev["Open"] and o >= prev["Close"]:
        patterns.append({"name": "bearish_engulfing", "type": "bearish", "confidence": 70})

    # Hammer (bullish reversal)
    if body_pct < 0.3 and lower_pct > 0.5 and upper_pct < 0.1 and c > o:
        patterns.append({"name": "hammer", "type": "bullish", "confidence": 65})

    # Shooting Star (bearish reversal)
    if body_pct < 0.3 and upper_pct > 0.5 and lower_pct < 0.1 and c < o:
        patterns.append({"name": "shooting_star", "type": "bearish", "confidence": 65})

    # Doji (indecision)
    if body_pct < 0.1:
        patterns.append({"name": "doji", "type": "neutral", "confidence": 40})

    # Inside Bar
    if h <= prev["High"] and l >= prev["Low"]:
        patterns.append({"name": "inside_bar", "type": "neutral", "confidence": 45})

    # Pin Bar
    if (lower_pct > 0.6 and upper_pct < 0.15) or (upper_pct > 0.6 and lower_pct < 0.15):
        direction = "bullish" if lower_pct > upper_pct else "bearish"
        patterns.append({"name": "pin_bar", "type": direction, "confidence": 60})

    return patterns


def analyze_patterns(df: pd.DataFrame) -> dict:
    """Run all pattern detection on a dataframe."""
    return {
        "head_shoulders": detect_head_shoulders(df),
        "double_top_bottom": detect_double_top_bottom(df),
        "triangles": detect_triangles(df),
        "flags": detect_flags(df),
        "wedges": detect_wedges(df),
        "candlesticks": detect_candlestick_patterns(df),
    }