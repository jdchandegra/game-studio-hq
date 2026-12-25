"""Zero-dependency Telegram Bot notification helper for Game Studio HQ."""

import json
import os
import urllib.error
import urllib.request


def send_telegram_message(text: str, parse_mode: str = "HTML") -> bool:
    """Send a message to Telegram using TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID.

    Returns True if delivered, False if env vars are missing or delivery fails.
    """
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()

    if not token or not chat_id:
        print("[Telegram] Skipped: TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID not set.")
        return False

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = json.dumps(
        {
            "chat_id": chat_id,
            "text": text[:4096],
            "parse_mode": parse_mode,
            "disable_web_page_preview": True,
        }
    ).encode("utf-8")

    req = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            body = json.loads(resp.read().decode("utf-8"))
            if body.get("ok"):
                print("[Telegram] Notification sent.")
                return True
            print(f"[Telegram] API returned ok=false: {body}")
            return False
    except urllib.error.URLError as exc:
        print(f"[Telegram] Failed to send notification: {exc}")
        return False


if __name__ == "__main__":
    ok = send_telegram_message(
        "<b>Game Studio HQ</b>\nTelegram notifications are connected and ready!"
    )
    raise SystemExit(0 if ok else 1)
