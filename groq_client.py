"""
Hydra-22 — Groq AI Client Module
Handles: general chat, deep market analysis, JSON parsing
"""

import os
import json
import re
import requests

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"

AVAILABLE_MODELS = {
    "primary": "llama-3.3-70b-versatile",
    "fast": "llama-3.1-8b-instant",
    "reasoning": "deepseek-r1-distill-llama-70b",
}

SYSTEM_PROMPT = """You are Hydra-22, an elite trading intelligence AI with deep knowledge of:
- Smart Money Concepts (SMC): Order Blocks, Fair Value Gaps, Break of Structure, Change of Character, Liquidity Zones, Premium/Discount zones
- Price Action: Market structure (HH/HL/LH/LL), support/resistance, candlestick patterns
- Chart Patterns: Head & Shoulders, Double Tops/Bottoms, Triangles, Flags, Wedges
- Technical Analysis: EMA, RSI, MACD, Bollinger Bands, ATR, Volume analysis
- Risk Management: Position sizing, risk/reward ratios, stop loss placement

You provide clear, actionable trading insights with proper risk warnings.
You are NOT financial advice — always remind users to manage risk.
"""


def _call_groq(messages: list, model: str = "primary", max_tokens: int = 1000, temperature: float = 0.7) -> str:
    """Make a request to the Groq API."""
    if not GROQ_API_KEY:
        return "Error: GROQ_API_KEY not set. Add it to your environment secrets."
    try:
        r = requests.post(
            GROQ_API_URL,
            headers={"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"},
            json={
                "model": AVAILABLE_MODELS.get(model, AVAILABLE_MODELS["primary"]),
                "messages": messages,
                "max_tokens": max_tokens,
                "temperature": temperature,
            },
            timeout=60,
        )
        if r.status_code == 200:
            return r.json()["choices"][0]["message"]["content"]
        return f"Error: Groq API returned {r.status_code} — {r.text[:200]}"
    except Exception as e:
        return f"Error: {str(e)}"


def general_chat(user_message: str) -> str:
    """Answer any general question using Groq."""
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT + "\n\nYou are also a helpful general assistant. Answer any question clearly and concisely."},
        {"role": "user", "content": user_message},
    ]
    return _call_groq(messages, model="primary", max_tokens=800, temperature=0.7)


def parse_json_response(response: str) -> dict:
    """Parse JSON from Groq response, handling markdown and reasoning tags."""
    cleaned = response.strip()

    # Remove reasoning tags if present (DeepSeek R1 style)
    if "<reasoning>" in cleaned:
        cleaned = re.sub(r"<reasoning>.*?</reasoning>", "", cleaned, flags=re.DOTALL)

    # Strip markdown code blocks
    if cleaned.startswith("```"):
        cleaned = cleaned.split("\n", 1)[1].rsplit("```", 1)[0]

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        # Try to find JSON object in the text
        match = re.search(r"\{.*\}", cleaned, re.DOTALL)
        if match:
            try:
                return json.loads(match.group())
            except json.JSONDecodeError:
                pass
    return {"raw_analysis": response}


def deep_analysis(symbol: str, market_context: dict) -> dict:
    """Send full market context to Groq for deep SMC + pattern analysis."""
    prompt = f"""Analyze {symbol} using Smart Money Concepts and Price Action.

MARKET DATA (multi-timeframe):
{json.dumps(market_context, indent=2, default=str)}

Return STRICT JSON only with this exact structure:
{{
  "bias": "bullish|bearish|neutral",
  "confidence": 0-100,
  "entry_price": number,
  "stop_loss": number,
  "take_profit": number,
  "risk_reward": number,
  "setup": "brief description of the setup",
  "smc_analysis": "what SMC concepts are in play (order blocks, FVG, liquidity, structure)",
  "pattern_analysis": "any chart patterns detected",
  "timeframe_alignment": "how the timeframes align",
  "key_levels": "important support/resistance levels",
  "reasoning": "2-3 sentences of deep reasoning",
  "risk_warning": "brief risk note"
}}
"""

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT + "\n\nYou MUST return valid JSON only. No markdown, no extra text."},
        {"role": "user", "content": prompt},
    ]
    response = _call_groq(messages, model="reasoning", max_tokens=1200, temperature=0.3)
    return parse_json_response(response)


def quick_analysis(symbol: str, market_context: dict) -> dict:
    """Faster analysis using the primary model (for live mode checks)."""
    prompt = f"""Quick analysis of {symbol}.

DATA:
{json.dumps(market_context, indent=2, default=str)}

Return STRICT JSON only:
{{
  "bias": "bullish|bearish|neutral",
  "confidence": 0-100,
  "entry_price": number,
  "stop_loss": number,
  "take_profit": number,
  "setup": "brief description",
  "reasoning": "1-2 sentences"
}}
"""

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT + "\n\nYou MUST return valid JSON only. No markdown, no extra text."},
        {"role": "user", "content": prompt},
    ]
    response = _call_groq(messages, model="primary", max_tokens=600, temperature=0.3)
    return parse_json_response(response)