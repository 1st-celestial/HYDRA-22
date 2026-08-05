# Hydra-22 v2.0 — Cloud Trading Intelligence Bot

🐺 **Multi-Timeframe SMC + Pattern Analysis powered by Groq AI (DeepSeek-R1 + Llama-3 70B)**

---

## What is Hydra-22?

Hydra-22 is a **cloud-based Discord trading bot** that provides real-time market analysis using artificial intelligence. It understands **natural language** — you can speak to it like a human trading assistant.

### v2.0 Features
- ✅ **3 Modes** — Chat, Analysis, Live
- ✅ **Smart Money Concepts (SMC)** — Order Blocks, Fair Value Gaps, BOS, CHoCH, Liquidity Zones, Premium/Discount
- ✅ **Chart Pattern Detection** — Head & Shoulders, Double Tops/Bottoms, Triangles, Flags, Wedges, Candlesticks
- ✅ **Multi-Timeframe Analysis** — 1m, 15m, 1h, 4h, Daily
- ✅ **DeepSeek-R1 Reasoning** — Deep reasoning model for market analysis
- ✅ **General AI Chat** — Ask anything, not just trading
- ✅ **Live Mode** — Monitors market, sends up to 6 high-confidence entries
- ✅ **Natural language** — "@hydra check gold" or "what's EUR doing right now"
- ✅ **Multi-symbol support** — Gold (XAUUSD), EUR/USD, GBP/USD, USD/JPY

---

## Modes

| Mode | Command | What it does |
|------|---------|-------------|
| **Chat** | `/mode chat` | General Groq conversation — ask anything |
| **Analysis** | `/mode analysis` | Deep SMC + pattern analysis on demand |
| **Live** | `/mode live` | Watches market, sends max 6 high-confidence entries |

---

## Commands

```
/analyze XAUUSD    - Deep SMC + pattern analysis
/ask [question]    - Ask any general question
/mode [mode]       - Switch mode (chat / analysis / live)
/live              - Start live monitoring
/stop              - Stop live monitoring
/status            - Bot status and models
/help              - Available commands
```

### Natural Language (Any wording works)
```
@hydra check gold
@hydra what's EUR doing
@hydra analyze XAUUSD please
@hydra help me with GBP
```

---

## How It Works

```
Discord (phone/computer) → @hydra check XAUUSD
         ↓
    Hydra-22 Bot (Replit Cloud)
         ↓
    Yahoo Finance API (multi-timeframe data)
         ↓
    SMC + Pattern Detection (local analysis)
         ↓
    Groq AI (DeepSeek-R1) (deep reasoning)
         ↓
    Discord Embed Response
```

---

## Setup & Run

### 1. Get API Keys (FREE)
- **Groq API**: https://console.groq.com → Create account → API Keys
- **Discord Bot**: https://discord.com/developers/applications → New App → Bot → Copy Token

### 2. Configure Environment
Create `.env` file:
```bash
GROQ_API_KEY=gsk_your_actual_key_here
DISCORD_TOKEN=your_discord_token_here
```

### 3. Install & Run
```bash
pip install -r requirements.txt
python main.py
```

### 4. Deploy to Replit (Cloud)

1. Push to GitHub
2. Import repo to Replit
3. Add secrets in Replit's **Secrets** tab:
   - `GROQ_API_KEY`
   - `DISCORD_TOKEN`
4. Click **Run** - Bot is online!

### 5. Optional UptimeRobot Ping

After Replit gives you the app URL, create an HTTP(s) monitor for:
```bash
https://your-repl-url/health
```

The health endpoint uses Python's built-in HTTP server, so it does not add anything to `requirements.txt`.

## Project Structure

```
main.py          → Entry point (Discord bot + mode management)
indicators.py    → Technical indicators (EMA, RSI, MACD, Bollinger, Volume, S/R)
smc.py           → Smart Money Concepts (Order Blocks, FVG, BOS, CHoCH, Liquidity)
patterns.py      → Chart patterns (H&S, Triangles, Flags, Wedges, Candlesticks)
groq_client.py   → Groq AI client (chat + deep analysis + JSON parsing)
modes.py         → Mode management (chat / analysis / live)
```

---

## Requirements
```
discord.py>=2.3.0
yfinance>=0.2.0
pandas>=1.5.0
requests>=2.28.0
```

---

## Tech Stack
- **Language**: Python 3.x
- **AI Models**: Groq DeepSeek-R1 (reasoning) + Llama-3 70B (chat)
- **Data Source**: Yahoo Finance (multi-timeframe)
- **Hosting**: Replit.com (FREE tier available)
- **Interface**: Discord Bot
- **Uptime**: Built-in `/health` endpoint, no Flask required

---

## Security Note
Always use **your own API keys**. Do not commit `.env` to GitHub — use the Secrets tab in Replit.

---

*Hydra-22 v2.0 — SMC + Price Action AI. For professional trading systems, reach out.*
