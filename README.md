# Hydra-22 — Cloud Trading Intelligence Bot

🐺 **Natural Language Trading Assistant powered by Groq AI (Llama-3 70B)**

---

## What is Hydra-22?

Hydra-22 is a **cloud-based Discord trading bot** that provides real-time market analysis using artificial intelligence. Unlike traditional bots that require slash commands, Hydra-22 understands **natural language** — you can speak to it like a human trading assistant.

### Features
- ✅ **Natural language chat** - "@hydra check gold" or "what's EUR doing right now"
- ✅ **Live market data** from Yahoo Finance (no broker connection needed)
- ✅ **AI-powered analysis** using Groq's Llama-3 70B model (FREE tier)
- ✅ **Multi-symbol support** - Gold (XAUUSD), EUR/USD, GBP/USD, USD/JPY
- ✅ **24/7 cloud hosting** on Replit (FREE)

---

## Why Was It Built?

Hydra-22 was created to **test and demonstrate** how AI trading models can be deployed as cloud applications for mobile access. Instead of running analysis on a laptop, you can:

- Get instant market insights from your phone via Discord
- Share analysis in groups or communities
- Access trading intelligence anytime, anywhere
- Test different AI models with various market data sources

This is the **community/research version** — perfect for learning and testing.

---

## K-9 Pro (Professional Version)

For **serious trading execution**, there's K-9 Pro:

- Full MT5 integration with live trading
- Advanced SMC analysis + Phi-3 reasoning
- Multi-timeframe precision
- Automated limit orders and position management
- Three-headed system: K-9 Pro, Cerberus, Hydra-22

**Contact for K-9 Pro access and professional deployment options.**

---

## How It Works

```
Discord (phone/computer) → @hydra check XAUUSD
         ↓
    Hydra-22 Bot (Replit Cloud)
         ↓
    Yahoo Finance API (data)
         ↓
    Groq AI (Llama-3 70B) (analysis)
         ↓
    Discord Embed Response
```

---

## Usage

### Natural Language (Any wording works)
```
@hydra check gold
@hydra what's EUR doing
@hydra analyze XAUUSD please
@hydra help me with GBP
```

### Commands
```
/analyze XAUUSD    - Direct analysis
/status            - Bot status and models
/help              - Available commands
```

### Response Example
```
🐺 Hydra-22 Analysis: XAUUSD
📊 Current Price: $4,027.74
📈 Bias: BULLISH
📊 Confidence: 72%
🔑 Entry Price: 4015.00
🎯 Stop Loss: 4000.00
🎯 Take Profit: 4060.00
📊 Risk Reward: 2.0
📝 Setup: Bullish OB + FVG at support zone
🔮 Prediction: Gold likely to rally toward 4050
🧠 Reasoning: Structure break confirmed...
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
3. Add secrets in Replit's **Secrets** tab
4. Click **Run** - Bot is online!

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
- **AI Model**: Groq Llama-3 70B (or switch to DeepSeek/8B)
- **Data Source**: Yahoo Finance
- **Hosting**: Replit.com (FREE tier available)
- **Interface**: Discord Bot

---

## Security Note
Always use **your own API keys**. The provided keys in code are examples only. Do not commit `.env` to GitHub — use the Secrets tab in Replit.

---

*Hydra-22 v1.0 — Created for accessible trading AI. For professional trading systems, reach out.*