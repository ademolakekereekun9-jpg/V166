import os
import telebot
from flask import Flask
from threading import Thread

# --- 1. FAKE WEBSITE FOR RENDER (Keep this) ---
app = Flask(__name__)

@app.route('/')
def home():
    return "V166 Bot is alive!"

def run_web():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)

Thread(target=run_web, daemon=True).start()

# --- 2. YOUR BOT SETTINGS ---
BOT_TOKEN = os.environ.get("BOT_TOKEN", "PUT_YOUR_BOT_TOKEN_HERE")
ADMIN_ID = 9075375859
bot = telebot.TeleBot(BOT_TOKEN)

# --- 3. YOUR BOT BUTTONS ---
@bot.message_handler(commands=['start'])
def start(message):
    if message.from_user.id != ADMIN_ID:
        bot.reply_to(message, "Access denied. This bot is private.")
        return
    
    markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row("📊 Get Signal", "📈 MT5 Status")
    markup.row("⚙️ Settings", "❓ Help")
    bot.reply_to(message, "Welcome Boss! V166 Bot is running ✅", reply_markup=markup)

@bot.message_handler(func=lambda m: m.text == "📊 Get Signal")
def signal(message):
    if message.from_user.id != ADMIN_ID:
        return
    bot.reply_to(message, "📊 V166 SIGNAL\nPair: XAUUSD\nDirection: BUY\nEntry: 2650.00\nTP: 2660.00\nSL: 2645.00")

@bot.message_handler(func=lambda m: m.text == "📈 MT5 Status")
def mt5(message):
    if message.from_user.id != ADMIN_ID:
        return
    bot.reply_to(message, "📈 MT5 Status: Connected ✅\nAccount: V166\nBalance: Check MT5")

@bot.message_handler(func=lambda m: True)
def all_messages(message):
    if message.from_user.id != ADMIN_ID:
        bot.reply_to(message, "Access denied.")
        return
    bot.reply_to(message, "Use the buttons below 👇")

# --- 4. START BOT ---
print("V166 Bot running - Admin locked to 9075375859")
bot.infinity_polling()
