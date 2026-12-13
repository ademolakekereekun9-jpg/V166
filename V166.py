import os
import time
import threading
import requests
from flask import Flask

# --- PUT YOURS HERE ---
TOKEN = "9229639508:AAHy7DMxgZH6Q3rWNlJAiNcgltypExpVQcs "
GROUP_LINK = "https://t.me/naC66hU4ZjVk"
GROUP_ID = -1001234567890  # <-- we will fix this after it works, leave it for now
# ----------------------

app = Flask(__name__)

@app.route('/')
def home():
    return "Bot is running!"

def send_message(chat_id, text, reply_markup=None):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    data = {"chat_id": chat_id, "text": text, "parse_mode": "HTML"}
    if reply_markup:
        import json
        data["reply_markup"] = json.dumps(reply_markup)
    try:
        requests.post(url, data=data, timeout=10)
    except Exception as e:
        print("Send error:", e)

def start_polling():
    print("Bot polling started...")
    offset = 0
    while True:
        try:
            url = f"https://api.telegram.org/bot{TOKEN}/getUpdates"
            r = requests.get(url, params={"offset": offset, "timeout": 30}, timeout=35)
            data = r.json()
            if not data.get("ok"):
                print("Telegram error:", data)
                time.sleep(5)
                continue
            for update in data.get("result", []):
                offset = update["update_id"] + 1
                msg = update.get("message")
                if msg and msg.get("text") == "/start":
                    chat_id = msg["chat"]["id"]
                    keyboard = {
                        "inline_keyboard": [
                            [{"text": "Join Group", "url": GROUP_LINK}],
                            [{"text": "I Joined ✅ Verify", "callback_data": "verify"}]
                        ]
                    }
                    send_message(chat_id, "Welcome! Join the group first, then tap Verify.", keyboard)
                cb = update.get("callback_query")
                if cb and cb.get("data") == "verify":
                    chat_id = cb["message"]["chat"]["id"]
                    user_id = cb["from"]["id"]
                    # For now, just approve - we will add real check later
                    send_message(chat_id, "✅ Verified! Welcome!")
        except Exception as e:
            print("Polling error:", e)
            time.sleep(5)

# Start bot in background, Flask in foreground (for Render)
threading.Thread(target=start_polling, daemon=True).start()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
