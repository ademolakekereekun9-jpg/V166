import os, threading
import yfinance as yf
import pandas as pd
from flask import Flask
from telegram import Update, ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters

TOKEN = os.getenv("BOT_TOKEN", "")
TELEGRAM_GROUP = "https://t.me/naC66hU4ZjVk"
ADMIN_URL = "https://your-app.streamlit.app"
bot_running = False

# --- FAKE WEBSITE FOR RENDER FREE ---
app_flask = Flask(__name__)
@app_flask.route("/")
def home():
    return "V166 Bot Alive - OK"
@app_flask.route("/health")
def health():
    return "OK"
def run_flask():
    port = int(os.environ.get("PORT", 10000))
    app_flask.run(host="0.0.0.0", port=port)

def kb():
    return ReplyKeyboardMarkup([
        [KeyboardButton("▶️ START"), KeyboardButton("⏹️ STOP")],
        [KeyboardButton("🔄 REFRESH"), KeyboardButton("👥 JOIN")],
        [KeyboardButton("📊 ADMIN DASHBOARD"), KeyboardButton("💳 SUBSCRIPTION")],
    ], resize_keyboard=True)

def get_signal():
    try:
        df = yf.download("GC=F", period="5d", interval="15m", progress=False)
        if df.empty:
            return "No data", 0
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        close = df['Close']
        ema9 = close.ewm(span=9).mean()
        ema21 = close.ewm(span=21).mean()
        macd = close.ewm(span=12).mean() - close.ewm(span=26).mean()
        sig = close.ewm(span=9).mean() - macd
        if float(ema9.iloc[-1]) > float(ema21.iloc[-1]) and float(macd.iloc[-1]) > float(sig.iloc[-1]):
            s = "BUY 🟢"
        elif float(ema9.iloc[-1]) < float(ema21.iloc[-1]) and float(macd.iloc[-1]) < float(sig.iloc[-1]):
            s = "SELL 🔴"
        else:
            s = "HOLD 🟡"
        return s, float(close.iloc[-1])
    except Exception as e:
        return f"Error: {e}", 0

async def start_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("👋 Welcome to My Gold Radar - V166\n\n▶️ START - Start scanning\n⏹️ STOP - Stop bot\n🔄 REFRESH - Latest signal\n👥 JOIN - Join group\n📊 ADMIN DASHBOARD - Open Streamlit\n💳 SUBSCRIPTION - $20 / 30 days", reply_markup=kb())

async def handle_buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global bot_running
    text = update.message.text or ""
    if text == "▶️ START":
        bot_running = True
        s, price = get_signal()
        await update.message.reply_text(f"✅ Bot Started\nV166 START\nPair: XAUUSD {s}\nPrice: ${price:.2f}\nStake: $20 | Steps: 3 | Deals: 5", reply_markup=kb())
    elif text == "⏹️ STOP":
        bot_running = False
        await update.message.reply_text("⏹️ Bot Stopped. Press ▶️ START to start again.", reply_markup=kb())
    elif text == "🔄 REFRESH":
        s, price = get_signal()
        await update.message.reply_text(f"🔄 REFRESH\nXAUUSD: {s}\nPrice: ${price:.2f}\nBot: {'Running 🟢' if bot_running else 'Stopped 🔴'}", reply_markup=kb())
    elif text == "👥 JOIN":
        await update.message.reply_text(f"👥 Join our group:\n{TELEGRAM_GROUP}", reply_markup=kb())
    elif text == "📊 ADMIN DASHBOARD":
        btn = [[InlineKeyboardButton("📊 OPEN ADMIN DASHBOARD", url=ADMIN_URL)]]
        await update.message.reply_text("📊 Click below:", reply_markup=InlineKeyboardMarkup(btn))
    elif text == "💳 SUBSCRIPTION":
        await update.message.reply_text("💳 SUBSCRIPTION\n$20 / 30 days\nPay to Mimi Pay / MoMo: 9130644487\nThen send receipt to Owner", reply_markup=kb())
    else:
        await update.message.reply_text("Choose a button below 👇", reply_markup=kb())

def main():
    print("V166 Bot Running - Token:", "YES" if TOKEN else "NO")
    threading.Thread(target=run_flask, daemon=True).start()
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start_cmd))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_buttons))
    app.run_polling()

if __name__ == "__main__":
    main()
