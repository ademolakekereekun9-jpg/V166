import os
import threading
from flask import Flask
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

ADMIN_ID = 9075375859
ADMIN_DASHBOARD_URL = "https://v166-2.onrender.com"
BOT_TOKEN = os.getenv("BOT_TOKEN")

# Fake web server so Render sees a port
app_web = Flask(__name__)
@app_web.route("/")
def home():
    return "V166 Bot is Live"

def run_web():
    port = int(os.environ.get("PORT", 10000))
    app_web.run(host="0.0.0.0", port=port)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    keyboard = [
        [InlineKeyboardButton("▶️ START", callback_data="start")],
        [InlineKeyboardButton("⏹️ STOP", callback_data="stop")],
    ]
    if user.id == ADMIN_ID:
        keyboard.append([InlineKeyboardButton("🔐 ADMIN DASHBOARD", url=ADMIN_DASHBOARD_URL)])
    await update.message.reply_text(
        "✅ Bot Started\nV166 START\nPair: XAUUSD HOLD\nPrice: $3737.60",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.data == "start":
        await query.edit_message_text("▶️ Bot Running...")
    elif query.data == "stop":
        await query.edit_message_text("⏹️ Bot Stopped...")

def main():
    threading.Thread(target=run_web, daemon=True).start()
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button))
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()
