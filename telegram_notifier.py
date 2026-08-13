"""
telegram_notifier.py
Handles sending messages to your personal Telegram chat via the Telegram Bot API.
"""

import requests


class TelegramNotifier:
    def __init__(self, bot_token: str, chat_id: str):
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.base_url = f"https://api.telegram.org/bot{bot_token}"

    def send_message(self, text: str, parse_mode: str = "Markdown") -> bool:
        """Send a text message to the configured chat. Returns True on success."""
        url = f"{self.base_url}/sendMessage"
        payload = {
            "chat_id": self.chat_id,
            "text": text,
            "parse_mode": parse_mode,
            "disable_web_page_preview": True,
        }
        try:
            resp = requests.post(url, data=payload, timeout=15)
            resp.raise_for_status()
            return True
        except requests.exceptions.RequestException as e:
            print(f"[Telegram] Failed to send message: {e}")
            return False

    def test_connection(self) -> bool:
        """Verify the bot token is valid and can reach Telegram."""
        url = f"{self.base_url}/getMe"
        try:
            resp = requests.get(url, timeout=10)
            resp.raise_for_status()
            data = resp.json()
            if data.get("ok"):
                bot_name = data["result"].get("username", "unknown")
                print(f"[Telegram] Connected successfully as @{bot_name}")
                return True
            return False
        except requests.exceptions.RequestException as e:
            print(f"[Telegram] Connection test failed: {e}")
            return False
