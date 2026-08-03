"""
Hydra-22 — Mode Management Module
Modes: Chat, Analysis, Live
"""

from enum import Enum


class BotMode(Enum):
    CHAT = "chat"
    ANALYSIS = "analysis"
    LIVE = "live"


class ModeManager:
    """Manages the bot's current mode and live monitoring state."""

    def __init__(self):
        self.mode = BotMode.ANALYSIS
        self.live_active = False
        self.live_channel = None
        self.live_symbols = ["XAUUSD", "EURUSD", "GBPUSD", "USDJPY"]
        self.live_interval = 30 * 60  # 30 minutes
        self.max_messages = 6
        self.messages_sent = 0

    def set_mode(self, mode: str) -> str:
        """Switch bot mode. Returns a confirmation message."""
        mode = mode.lower().strip()
        if mode in ("chat", "general", "ask"):
            self.mode = BotMode.CHAT
            return "💬 **Chat Mode** — Ask me anything! Use `@Hydra` or `/ask` for general questions."
        elif mode in ("analysis", "analyze", "trading", "trade"):
            self.mode = BotMode.ANALYSIS
            return "📊 **Analysis Mode** — I'll analyze markets with deep SMC + pattern detection. Mention a symbol or ask about gold/EUR/GBP."
        elif mode in ("live", "monitor", "watch"):
            self.mode = BotMode.LIVE
            self.live_active = True
            self.messages_sent = 0
            return "🔴 **Live Mode** — I'm now monitoring the market. I'll send you up to 6 high-confidence entries. Use `/stop` to end."
        else:
            return f"❌ Unknown mode `{mode}`. Available: `chat`, `analysis`, `live`"

    def get_mode(self) -> str:
        """Get current mode as a string."""
        return self.mode.value

    def stop_live(self) -> str:
        """Stop live monitoring."""
        self.live_active = False
        self.mode = BotMode.ANALYSIS
        return "🛑 **Live Mode stopped.** Returning to Analysis Mode."

    def can_send_live_message(self) -> bool:
        """Check if we can still send live messages."""
        return self.live_active and self.messages_sent < self.max_messages

    def register_live_message(self):
        """Increment the live message counter."""
        self.messages_sent += 1


# Global mode manager instance
mode_manager = ModeManager()
