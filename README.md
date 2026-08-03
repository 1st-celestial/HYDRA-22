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
- ✅ **24/7 Uptime** — Web server endpoint for uptime monitors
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
   - Do not put real keys in `.replit`; committed env values can override or expose secrets.
4. Click **Run** - Bot is online!

---

## 24/7 Uptime Setup (UptimeRobot)

The bot now includes a **web server** that runs alongside the Discord bot. This lets free uptime monitors keep your Replit instance awake.

### Step-by-Step:

1. **Find your Replit URL**
   - After running, Replit shows a web view URL like:
   - `https://hydra-22.your-username.repl.co`
   - (Or check the "Webview" tab in Replit)

2. **Create an UptimeRobot account** (FREE)
   - Go to https://uptimerobot.com
   - Sign up with email

3. **Add a new monitor**
   - Click **"Add New Monitor"**
   - Monitor Type: **HTTP(s)**
   - Friendly Name: `Hydra-22`
   - URL: `https://hydra-22.your-username.repl.co/`
   - Monitoring Interval: **5 minutes**
   - Click **"Create Monitor"**

4. **Done!** UptimeRobot pings your Replit every 5 minutes, preventing it from sleeping. The bot stays online 24/7.

> **Note:** Free Replit accounts may still sleep during long inactivity. For guaranteed 24/7, consider Replit's paid plan or use the "Always On" feature.

---

## Project Structure

```
main.py          → Entry point (Discord bot + mode management)
indicators.py    → Technical indicators (EMA, RSI, MACD, Bollinger, Volume, S/R)
smc.py           → Smart Money Concepts (Order Blocks, FVG, BOS, CHoCH, Liquidity)
patterns.py      → Chart patterns (H&S, Triangles, Flags, Wedges, Candlesticks)
groq_client.py   → Groq AI client (chat + deep analysis + JSON parsing)
modes.py         → Mode management (chat / analysis / live)
web_server.py    → Flask web server for uptime pings
```

---

## Requirements
```
discord.py>=2.3.0
yfinance>=0.2.0
pandas>=1.5.0
requests>=2.28.0
flask>=2.3.0
```

---

## Tech Stack
- **Language**: Python 3.x
- **AI Models**: Groq DeepSeek-R1 (reasoning) + Llama-3 70B (chat)
- **Data Source**: Yahoo Finance (multi-timeframe)
- **Hosting**: Replit.com (FREE tier available)
- **Interface**: Discord Bot
- **Uptime**: UptimeRobot (FREE)

---

## Security Note
Always use **your own API keys**. Do not commit `.env` to GitHub — use the Secrets tab in Replit.

---

*Hydra-22 v2.0 — SMC + Price Action AI. For professional trading systems, reach out.*
