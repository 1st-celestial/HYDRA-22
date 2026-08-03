"""
Hydra-22 v2.0 — Cloud Trading Intelligence Bot
Multi-timeframe SMC + Pattern Analysis with Groq AI
Modes: Chat, Analysis, Live
"""

import discord
from discord.ext import commands
import os
import asyncio
from datetime import datetime

import indicators
import smc as smc_module
import patterns
import groq_client
from modes import mode_manager, BotMode
import web_server

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN", "")

# Live mode event for immediate checks (created in on_ready)
live_check_event = None


# --- Symbol Detection ---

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
    if any(w in msg for w in ["GBP"]):
        return "GBPUSD"
    if any(w in msg for w in ["JPY"]):
        return "USDJPY"
    return "XAUUSD"


def is_trading_query(content: str) -> bool:
    """Check if a message is asking for trading analysis."""
    symbols = ["gold", "xau", "eur", "gbp", "usdjpy", "usd", "jpy", "silver", "oil", "btc", "bitcoin", "forex", "fx"]
    actions = ["check", "analyze", "analysis", "price", "market", "trade", "trading", "entry", "signal", "chart", "trend", "support", "resistance", "long", "short"]
    return any(s in content for s in symbols) or any(a in content for a in actions)


# --- Market Context ---

def build_market_context(symbol: str) -> dict:
    """Fetch multi-timeframe data and build full market context."""
    context = {"symbol": symbol, "timeframes": {}}
    price = None

    for tf in ["1m", "15m", "1h", "4h", "1d"]:
        try:
            df = indicators.fetch_data(symbol, tf)
            if df.empty:
                continue
            ind = indicators.calculate_all_indicators(df)
            smc = smc_module.analyze_smc(df)
            pats = patterns.analyze_patterns(df)

            context["timeframes"][tf] = {
                "price": ind["price"],
                "ema9": ind["ema9"],
                "ema21": ind["ema21"],
                "ema50": ind["ema50"],
                "rsi": ind["rsi"],
                "atr": ind["atr"],
                "macd": ind["macd"],
                "bollinger": ind["bollinger"],
                "volume_ratio": ind["volume"]["volume_ratio"],
                "volume_spike": ind["volume"]["volume_spike"],
                "support": ind["support_resistance"]["support"],
                "resistance": ind["support_resistance"]["resistance"],
                "structure": smc["structure"]["structure"],
                "order_blocks": smc["order_blocks"],
                "fvgs": smc["fvgs"],
                "bos_choch": smc["bos_choch"],
                "liquidity": smc["liquidity"],
                "premium_discount": smc["premium_discount"],
                "patterns": {
                    "head_shoulders": pats["head_shoulders"],
                    "double_top_bottom": pats["double_top_bottom"],
                    "triangles": pats["triangles"],
                    "flags": pats["flags"],
                    "wedges": pats["wedges"],
                    "candlesticks": pats["candlesticks"],
                },
            }
            if price is None:
                price = ind["price"]
        except Exception as e:
            print(f"[Context] Error fetching {symbol} {tf}: {e}")

    context["price"] = price
    return context


# --- Embed Creation ---

def _fmt_price(val) -> str:
    """Format a price value for display."""
    if val in (None, "N/A", ""):
        return "N/A"
    try:
        return f"${float(val):.2f}"
    except (ValueError, TypeError):
        return str(val)


def create_analysis_embed(symbol: str, analysis: dict, price: float) -> discord.Embed:
    """Create a Discord embed from analysis data."""
    embed = discord.Embed(title=f"🐺 Hydra-22: {symbol}", timestamp=datetime.now(), color=0x9B59B6)

    if "raw_analysis" in analysis:
        embed.add_field(name="Analysis", value=str(analysis["raw_analysis"])[:1000], inline=False)
        embed.set_footer(text="Hydra-22 • SMC + Price Action AI")
        return embed

    bias = str(analysis.get("bias", "neutral")).upper()
    confidence = analysis.get("confidence", 0)
    if isinstance(confidence, str):
        try:
            confidence = float(confidence.replace("%", "").strip())
        except (ValueError, TypeError):
            confidence = 0

    embed.add_field(name="📊 Price", value=_fmt_price(price), inline=True)
    embed.add_field(name="📈 Bias", value=bias, inline=True)
    embed.add_field(name="🎯 Confidence", value=f"{confidence:.0f}%" if isinstance(confidence, (int, float)) else str(confidence), inline=True)
    embed.add_field(name="🔑 Entry", value=_fmt_price(analysis.get("entry_price")), inline=True)
    embed.add_field(name="🛑 Stop Loss", value=_fmt_price(analysis.get("stop_loss")), inline=True)
    embed.add_field(name="✅ Take Profit", value=_fmt_price(analysis.get("take_profit")), inline=True)
    embed.add_field(name="⚖️ Risk/Reward", value=str(analysis.get("risk_reward", "N/A")), inline=True)
    embed.add_field(name="📝 Setup", value=str(analysis.get("setup", "N/A")), inline=False)
    embed.add_field(name="🧠 SMC Analysis", value=str(analysis.get("smc_analysis", "N/A")), inline=False)
    embed.add_field(name="🔮 Pattern Analysis", value=str(analysis.get("pattern_analysis", "N/A")), inline=False)
    embed.add_field(name="⏱ Timeframe Alignment", value=str(analysis.get("timeframe_alignment", "N/A")), inline=False)
    embed.add_field(name="🎯 Key Levels", value=str(analysis.get("key_levels", "N/A")), inline=False)
    embed.add_field(name="🧠 Reasoning", value=str(analysis.get("reasoning", "N/A")), inline=False)
    embed.add_field(name="⚠️ Risk", value=str(analysis.get("risk_warning", "Trade at your own risk.")), inline=False)
    embed.set_footer(text="Hydra-22 • SMC + Price Action AI")
    return embed


# --- Bot Setup ---

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="/", intents=intents, help_command=None)


@bot.event
async def on_ready():
    global live_check_event
    live_check_event = asyncio.Event()
    print(f"[Hydra-22] 🐺 Online as {bot.user}")
    print(f"[Hydra-22] Mode: {mode_manager.get_mode()}")
    bot.loop.create_task(live_monitor_loop())


# --- Live Mode ---

async def check_live_market():
    """Check all symbols for high-confidence setups."""
    if not mode_manager.live_channel:
        return
    channel = mode_manager.live_channel
    for symbol in mode_manager.live_symbols:
        if not mode_manager.can_send_live_message():
            break
        try:
            await channel.typing()
            context = build_market_context(symbol)
            analysis = groq_client.quick_analysis(symbol, context)
            confidence = analysis.get("confidence", 0)
            if isinstance(confidence, str):
                try:
                    confidence = float(confidence.replace("%", "").strip())
                except (ValueError, TypeError):
                    confidence = 0
            if confidence >= 70:
                embed = create_analysis_embed(symbol, analysis, context.get("price", 0))
                await channel.send(embed=embed)
                mode_manager.register_live_message()
                print(f"[Live] High-confidence entry: {symbol} ({confidence}%)")
        except Exception as e:
            print(f"[Live] Error checking {symbol}: {e}")


async def live_monitor_loop():
    """Background task that monitors the market in live mode."""
    global live_check_event
    while True:
        if mode_manager.live_active and mode_manager.live_channel:
            if mode_manager.messages_sent >= mode_manager.max_messages:
                mode_manager.live_active = False
                mode_manager.mode = BotMode.ANALYSIS
                await mode_manager.live_channel.send(
                    f"✅ **Live Mode complete.** Sent {mode_manager.messages_sent} high-confidence entries. Returning to Analysis Mode."
                )
            else:
                await check_live_market()

        try:
            if live_check_event is None:
                live_check_event = asyncio.Event()
            await asyncio.wait_for(live_check_event.wait(), timeout=mode_manager.live_interval)
            live_check_event.clear()
        except asyncio.TimeoutError:
            pass


# --- Message Handler ---

@bot.event
async def on_message(message):
    if message.author == bot.user:
        return

    content = message.content.lower()
    is_mentioned = bot.user in message.mentions
    addressed = is_mentioned or "hydra" in content
    trading_query = is_trading_query(content)

    should_respond = False
    if mode_manager.mode == BotMode.CHAT:
        should_respond = addressed
    elif mode_manager.mode in (BotMode.ANALYSIS, BotMode.LIVE):
        should_respond = addressed or trading_query

    if should_respond:
        await message.channel.typing()

        if mode_manager.mode == BotMode.CHAT and not trading_query:
            # General chat
            response = groq_client.general_chat(message.content)
            if len(response) > 1900:
                response = response[:1900] + "..."
            await message.channel.send(response)
        else:
            # Trading analysis
            symbol = detect_symbol(message.content)
            try:
                context = build_market_context(symbol)
                analysis = groq_client.deep_analysis(symbol, context)
                embed = create_analysis_embed(symbol, analysis, context.get("price", 0))
                await message.channel.send(embed=embed)
            except Exception as e:
                await message.channel.send(f"❌ Analysis error: {str(e)}")

    await bot.process_commands(message)


# --- Commands ---

@bot.command(name="analyze")
async def analyze(ctx, symbol: str = "XAUUSD"):
    """Deep analysis of a symbol."""
    symbol = symbol.upper()
    if symbol not in indicators.SYMBOL_MAP:
        await ctx.send("❌ Supported: XAUUSD, EURUSD, GBPUSD, USDJPY")
        return
    await ctx.trigger_typing()
    try:
        context = build_market_context(symbol)
        analysis = groq_client.deep_analysis(symbol, context)
        embed = create_analysis_embed(symbol, analysis, context.get("price", 0))
        await ctx.send(embed=embed)
    except Exception as e:
        await ctx.send(f"❌ Analysis error: {str(e)}")


@bot.command(name="ask")
async def ask(ctx, *, question: str):
    """Ask any general question."""
    await ctx.trigger_typing()
    response = groq_client.general_chat(question)
    if len(response) > 1900:
        response = response[:1900] + "..."
    await ctx.send(response)


@bot.command(name="mode")
async def mode_cmd(ctx, mode: str = None):
    """Switch bot mode: chat, analysis, live."""
    if mode is None:
        await ctx.send(f"Current mode: **{mode_manager.get_mode()}**")
        return
    msg = mode_manager.set_mode(mode)
    if mode_manager.mode == BotMode.LIVE:
        mode_manager.live_channel = ctx.channel
        if live_check_event:
            live_check_event.set()
    await ctx.send(msg)


@bot.command(name="live")
async def live_cmd(ctx):
    """Start live monitoring."""
    msg = mode_manager.set_mode("live")
    mode_manager.live_channel = ctx.channel
    if live_check_event:
        live_check_event.set()
    await ctx.send(msg)


@bot.command(name="stop")
async def stop_cmd(ctx):
    """Stop live monitoring."""
    if mode_manager.live_active:
        msg = mode_manager.stop_live()
        await ctx.send(msg)
    else:
        await ctx.send("Live mode is not active.")


@bot.command(name="status")
async def status_cmd(ctx):
    """Show bot status."""
    embed = discord.Embed(title="🐺 Hydra-22 Status", color=0x9B59B6, timestamp=datetime.now())
    embed.add_field(name="Mode", value=mode_manager.get_mode(), inline=True)
    embed.add_field(name="Reasoning Model", value=groq_client.AVAILABLE_MODELS["reasoning"], inline=True)
    embed.add_field(name="Live Active", value="✅" if mode_manager.live_active else "❌", inline=True)
    embed.add_field(name="Messages Sent", value=f"{mode_manager.messages_sent}/{mode_manager.max_messages}", inline=True)
    embed.add_field(name="Symbols", value=", ".join(mode_manager.live_symbols), inline=True)
    embed.add_field(name="Check Interval", value=f"{mode_manager.live_interval // 60} min", inline=True)
    await ctx.send(embed=embed)


@bot.command(name="help")
async def help_cmd(ctx):
    """Show help."""
    embed = discord.Embed(title="🐺 Hydra-22 Help", color=0x9B59B6)
    embed.add_field(name="/analyze [symbol]", value="Deep SMC + pattern analysis (XAUUSD, EURUSD, GBPUSD, USDJPY)", inline=False)
    embed.add_field(name="/ask [question]", value="Ask any general question", inline=False)
    embed.add_field(name="/mode [chat|analysis|live]", value="Switch bot mode", inline=False)
    embed.add_field(name="/live", value="Start live monitoring (max 6 high-confidence entries)", inline=False)
    embed.add_field(name="/stop", value="Stop live monitoring", inline=False)
    embed.add_field(name="/status", value="Show bot status", inline=False)
    embed.add_field(name="Natural Language", value="@Hydra check gold • @Hydra what's EUR doing • @Hydra analyze GBP", inline=False)
    await ctx.send(embed=embed)


# --- Main ---

if __name__ == "__main__":
    print("[Hydra-22] Starting...")
    # Start web server for uptime pings
    web_server.start_web_server_thread(port=8080)
    print("[Hydra-22] Web server started on port 8080")
    bot.run(DISCORD_TOKEN)