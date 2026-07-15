"""
Hydra-22 — Cloud Trading Bot
Natural language Discord bot with Groq AI.
NO local dependencies - runs on Replit.
"""

import discord
from discord.ext import commands
import os
import requests
import yfinance as yf
import pandas as pd
from datetime import datetime

# Keys are loaded from Replit Secrets tab - NEVER hardcode here
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN", "")

GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
AVAILABLE_MODELS = {
    "primary": "llama-3.3-70b-versatile",
    "fast": "llama-3.1-8b-instant", 
    "reasoning": "deepseek-r1-distill-llama-70b",
}

SYMBOL_MAP = {
    "XAUUSD": "GC=F", "GOLD": "GC=F",
    "EURUSD": "EURUSD=X", "EUR": "EURUSD=X",
    "GBPUSD": "GBPUSD=X", "GBP": "GBPUSD=X",
    "USDJPY": "USDJPY=X",
}


def detect_symbol(message: str) -> str:
    """Extract trading symbol from natural language."""
    msg = message.upper()
    for sym in ["XAUUSD", "GOLD", "EURUSD", "GBPUSD", "USDJPY"]:
        if sym in msg:
            return sym
    if any(w in msg for w in ["GOLD", "XAU", "AU"]):
        return "XAUUSD"
    if any(w in msg for w in ["EUR"]):
        return "EURUSD"
    return "XAUUSD"


def get_market_data(symbol: str) -> dict:
    """Fetch OHLCV from Yahoo Finance."""
    yf_sym = SYMBOL_MAP.get(symbol, symbol)
    try:
        ticker = yf.Ticker(yf_sym)
        hist = ticker.history(period="2d", interval="1m")
        if hist.empty or len(hist) < 50:
            return {"error": f"No data for {symbol}"}
        df = hist.tail(100)
        return {
            "open": float(df["Open"].iloc[-1]), "high": float(df["High"].iloc[-1]),
            "low": float(df["Low"].iloc[-1]), "close": float(df["Close"].iloc[-1]),
            "volume": float(df["Volume"].iloc[-1]), "ohlcv": df[["Open", "High", "Low", "Close", "Volume"]],
            "success": True,
        }
    except Exception as e:
        return {"error": str(e)}


def calculate_indicators(data: dict) -> dict:
    """Calculate TA indicators."""
    df, price = data["ohlcv"], data["close"]
    ema9 = df["Close"].ewm(span=9, adjust=False).mean().iloc[-1]
    ema21 = df["Close"].ewm(span=21, adjust=False).mean().iloc[-1]
    delta = df["Close"].diff()
    gain, loss = delta.clip(lower=0).rolling(14).mean(), -delta.clip(upper=0).rolling(14).mean()
    rsi = 100 - (100 / (1 + gain.iloc[-1] / loss.iloc[-1])) if loss.iloc[-1] > 0 else 50
    high, low, close = df["High"], df["Low"], df["Close"]
    tr = pd.concat([high - low, (high - close.shift()).abs(), (low - close.shift()).abs()], axis=1).max(axis=1)
    return {"ema9": ema9, "ema21": ema21, "rsi": rsi, "atr": tr.ewm(com=13, min_periods=14).mean().iloc[-1], "price": price}


def analyze_with_groq(symbol: str, market_data: dict) -> str:
    """Send to Groq for analysis."""
    ind = calculate_indicators(market_data)
    prompt = f"""You are Hydra-22, a trading analyst. Return KEY: VALUE only.

SYMBOL: {symbol}
PRICE: {ind['price']:.5f}
EMA9: {ind['ema9']:.5f}
EMA21: {ind['ema21']:.5f}
RSI: {ind['rsi']:.1f}
ATR: {ind['atr']:.5f}

BIAS: bullish|bearish|neutral
CONFIDENCE: 0-100
ENTRY_PRICE: price level
STOP_LOSS: price
TAKE_PROFIT: price
SETUP: brief description
REASONING: 2-3 sentences
"""
    try:
        r = requests.post(
            GROQ_API_URL,
            headers={"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"},
            json={"model": AVAILABLE_MODELS["primary"], "messages": [
                {"role": "system", "content": "Return KEY: VALUE format only."},
                {"role": "user", "content": prompt}
            ], "max_tokens": 500, "temperature": 0.7}, timeout=30
        )
        return r.json()["choices"][0]["message"]["content"] if r.status_code == 200 else f"Error: {r.status_code}"
    except Exception as e:
        return f"Error: {str(e)}"


def create_embed(symbol: str, data: dict, analysis: str) -> discord.Embed:
    """Create Discord embed."""
    embed = discord.Embed(title=f"🐺 Hydra-22: {symbol}", timestamp=datetime.now(), color=0x9B59B6)
    embed.add_field(name="Price", value=f"${data['close']:.2f}", inline=True)
    for line in analysis.split('\n'):
        if ':' in line:
            k, v = line.split(':', 1)
            k, v = k.strip().upper(), v.strip()
            if k in ["BIAS", "CONFIDENCE", "ENTRY_PRICE", "STOP_LOSS", "TAKE_PROFIT", "SETUP", "REASONING"]:
                embed.add_field(name=k.replace('_', ' ').title(), value=v, inline=False)
    embed.set_footer(text="Hydra-22 • FREE Groq API")
    return embed


intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="/", intents=intents, help_command=None)


@bot.event
async def on_ready():
    print(f"[Hydra-22] 🐺 Online as {bot.user}")


@bot.event
async def on_message(message):
    if message.author == bot.user:
        return
    content = message.content.lower()
    if bot.user in message.mentions or any(k in content for k in ["hydra", "check", "analyze", "gold", "eur", "gbp"]):
        symbol = detect_symbol(message.content)
        await message.channel.typing()
        data = get_market_data(symbol)
        if not data.get("success"):
            await message.channel.send(f"❌ {data.get('error')}")
            return
        analysis = analyze_with_groq(symbol, data)
        await message.channel.send(embed=create_embed(symbol, data, analysis))
    await bot.process_commands(message)


@bot.command(name="analyze")
async def analyze(ctx, symbol: str = "XAUUSD"):
    if symbol.upper() not in SYMBOL_MAP:
        await ctx.send("❌ XAUUSD, EURUSD, GBPUSD, USDJPY only")
        return
    await ctx.trigger_typing()
    data = get_market_data(symbol.upper())
    if not data.get("success"):
        await ctx.send(f"❌ {data.get('error')}")
        return
    await ctx.send(embed=create_embed(symbol.upper(), data, analyze_with_groq(symbol.upper(), data)))


@bot.command(name="help")
async def help_cmd(ctx):
    await ctx.send("Ask `@Hydra check gold` or `/analyze XAUUSD`")


if __name__ == "__main__":
    print("[Hydra-22] Starting...")
    bot.run(DISCORD_TOKEN)