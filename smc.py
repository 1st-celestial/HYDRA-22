"""
Hydra-22 — Smart Money Concepts (SMC) Module
Detects: Order Blocks, Fair Value Gaps, Break of Structure, CHoCH,
Liquidity Zones, Market Structure, Premium/Discount zones.
"""

import pandas as pd
import numpy as np


def detect_order_blocks(df: pd.DataFrame, lookback: int = 50) -> list:
    """Find order blocks — last opposite candle before a strong move."""
    blocks = []
    df = df.tail(lookback).reset_index(drop=True)
    for i in range(2, len(df) - 1):
        candle = df.iloc[i]
        next_candle = df.iloc[i + 1]
        move = abs(next_candle["Close"] - candle["Close"])
        avg_range = (df["High"] - df["Low"]).mean()
        if avg_range == 0:
            continue
        # Strong move = 1.5x average range
        if move > avg_range * 1.5:
            if next_candle["Close"] > candle["High"]:  # Bullish move
                blocks.append({
                    "type": "bullish",
                    "price": float(candle["Low"]),
                    "zone_high": float(candle["High"]),
                    "zone_low": float(candle["Low"]),
                    "strength": float(move / avg_range),
                })
            elif next_candle["Close"] < candle["Low"]:  # Bearish move
                blocks.append({
                    "type": "bearish",
                    "price": float(candle["High"]),
                    "zone_high": float(candle["High"]),
                    "zone_low": float(candle["Low"]),
                    "strength": float(move / avg_range),
                })
    return blocks[-5:]  # Last 5 order blocks


def detect_fvg(df: pd.DataFrame, lookback: int = 50) -> list:
    """Find Fair Value Gaps — 3-candle imbalances."""
    fvgs = []
    df = df.tail(lookback).reset_index(drop=True)
    for i in range(1, len(df) - 1):
        prev, curr, next_c = df.iloc[i - 1], df.iloc[i], df.iloc[i + 1]
        # Bullish FVG: gap between prev high and next low
        if prev["High"] < next_c["Low"]:
            fvgs.append({
                "type": "bullish",
                "top": float(next_c["Low"]),
                "bottom": float(prev["High"]),
                "midpoint": float((next_c["Low"] + prev["High"]) / 2),
            })
        # Bearish FVG: gap between prev low and next high
        elif prev["Low"] > next_c["High"]:
            fvgs.append({
                "type": "bearish",
                "top": float(prev["Low"]),
                "bottom": float(next_c["High"]),
                "midpoint": float((prev["Low"] + next_c["High"]) / 2),
            })
    return fvgs[-5:]  # Last 5 FVGs


def detect_swings(df: pd.DataFrame, lookback: int = 50) -> dict:
    """Find swing highs and lows."""
    highs = df["High"].tail(lookback).reset_index(drop=True)
    lows = df["Low"].tail(lookback).reset_index(drop=True)
    swing_highs, swing_lows = [], []
    for i in range(2, len(highs) - 2):
        if highs.iloc[i] == highs.iloc[i-2:i+3].max():
            swing_highs.append({"index": i, "price": float(highs.iloc[i])})
        if lows.iloc[i] == lows.iloc[i-2:i+3].min():
            swing_lows.append({"index": i, "price": float(lows.iloc[i])})
    return {"swing_highs": swing_highs, "swing_lows": swing_lows}


def detect_market_structure(df: pd.DataFrame, lookback: int = 50) -> dict:
    """Determine market structure: HH/HL (bullish) or LH/LL (bearish)."""
    swings = detect_swings(df, lookback)
    highs = [s["price"] for s in swings["swing_highs"]]
    lows = [s["price"] for s in swings["swing_lows"]]

    if len(highs) >= 2 and len(lows) >= 2:
        higher_highs = highs[-1] > highs[-2]
        higher_lows = lows[-1] > lows[-2]
        if higher_highs and higher_lows:
            structure = "bullish"
        elif not higher_highs and not higher_lows:
            structure = "bearish"
        else:
            structure = "ranging"
    else:
        structure = "ranging"

    return {
        "structure": structure,
        "swing_highs": highs[-3:],
        "swing_lows": lows[-3:],
    }


def detect_bos_choch(df: pd.DataFrame, lookback: int = 50) -> dict:
    """Detect Break of Structure (BOS) and Change of Character (CHoCH)."""
    swings = detect_swings(df, lookback)
    highs = [s["price"] for s in swings["swing_highs"]]
    lows = [s["price"] for s in swings["swing_lows"]]
    close = float(df["Close"].iloc[-1])

    result = {"bos": None, "choch": None}

    # BOS: price breaks last swing high/low in trend direction
    if len(highs) >= 2 and close > highs[-1]:
        result["bos"] = {"type": "bullish", "level": highs[-1], "price": close}
    elif len(lows) >= 2 and close < lows[-1]:
        result["bos"] = {"type": "bearish", "level": lows[-1], "price": close}

    # CHoCH: first break against the prevailing structure
    structure = detect_market_structure(df, lookback)["structure"]
    if structure == "bullish" and len(lows) >= 2 and close < lows[-1]:
        result["choch"] = {"type": "bearish", "level": lows[-1], "price": close}
    elif structure == "bearish" and len(highs) >= 2 and close > highs[-1]:
        result["choch"] = {"type": "bullish", "level": highs[-1], "price": close}

    return result


def detect_liquidity(df: pd.DataFrame, lookback: int = 50) -> dict:
    """Find liquidity pools — buy-side above highs, sell-side below lows."""
    df = df.tail(lookback)
    recent_high = float(df["High"].max())
    recent_low = float(df["Low"].min())
    prev_high = float(df["High"].iloc[:-5].max()) if len(df) > 5 else recent_high
    prev_low = float(df["Low"].iloc[:-5].min()) if len(df) > 5 else recent_low

    return {
        "buy_side": round(recent_high, 5),
        "sell_side": round(recent_low, 5),
        "prev_high": round(prev_high, 5),
        "prev_low": round(prev_low, 5),
    }


def detect_premium_discount(df: pd.DataFrame, lookback: int = 50) -> dict:
    """Determine if price is in premium or discount zone of the range."""
    df = df.tail(lookback)
    high = float(df["High"].max())
    low = float(df["Low"].min())
    close = float(df["Close"].iloc[-1])
    if high == low:
        return {"zone": "neutral", "equilibrium": close, "position_pct": 50.0}
    eq = (high + low) / 2
    position_pct = ((close - low) / (high - low)) * 100
    zone = "premium" if position_pct > 50 else "discount"
    return {
        "zone": zone,
        "equilibrium": round(eq, 5),
        "range_high": round(high, 5),
        "range_low": round(low, 5),
        "position_pct": round(position_pct, 1),
    }


def analyze_smc(df: pd.DataFrame) -> dict:
    """Run all SMC analysis on a dataframe."""
    return {
        "order_blocks": detect_order_blocks(df),
        "fvgs": detect_fvg(df),
        "structure": detect_market_structure(df),
        "bos_choch": detect_bos_choch(df),
        "liquidity": detect_liquidity(df),
        "premium_discount": detect_premium_discount(df),
    }