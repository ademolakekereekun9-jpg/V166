import os
import telebot
from telebot import types
from flask import Flask
from threading import Thread

# --- FLASK FIX FOR RENDER - DO NOT REMOVE ---
app = Flask(__name__)
@app.route('/')
def home():
    return "V166 Bot is alive!"
def run_web():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
Thread(target=run_web, daemon=True).start()

# --- SETTINGS ---
BOT_TOKEN = os.environ.get("BOT_TOKEN", "PUT_YOUR_BOT_TOKEN_HERE")
ADMIN_ID = 9075375859  # Change this if your admin account is different
bot = telebot.TeleBot(BOT_TOKEN)

# --- BOT STATE - Matches your screenshot ---
state = {
    "balance": 1000.00,
    "stake": 100.00,
    "mode": "DEMO",
    "step": 0,
    "coeff": 2.2,
    "micros": 5,
    "status": "STOPPED", # STOPPED / RUNNING
    "renewal": "$20 / ₦30,000",
    "mt5_connected": False,
    "users": set()
}

def max_safe_stake():
    return round(state["balance"] / 8.04, 2)

def dashboard_text():
    return (
        f"Balance: ${state['balance']:.2f}\n"
        f"Stake: ${state['stake']:.2f}\n"
        f"Max Safe Stake: ${max_safe_stake():.2f} (Balance / 8.04)\n"
        f"Mode: {state['mode']} | Step: {state['step']}/3 | Coeff: {state['coeff']} | Micros: {state['micros']}\n"
        f"Status: {'🟢 RUNNING' if state['status']=='RUNNING' else '🔴 STOPPED'}\n\n"
        f"Renewal: {state['renewal']}"
    )

def main_keyboard():
    kb = types.InlineKeyboardMarkup(row_width=1)
    kb.add(types.InlineKeyboardButton("🔗 Open Exness Account - Create MT5", url="https://www.exness.com"))
    kb.add(types.InlineKeyboardButton("🧪 TRY DEMO FREE", callback_data="demo"))
    kb.add(types.InlineKeyboardButton("🔗 CONNECT MT5", callback_data="connect_mt5"))
    kb.row(
        types.InlineKeyboardButton("💰 $1", callback_data="stake_1"),
        types.InlineKeyboardButton("💰 $5", callback_data="stake_5"),
        types.InlineKeyboardButton("💰 $100", callback_data="stake_100"),
    )
    kb.row(
        types.InlineKeyboardButton("💰 $1000", callback_data="stake_1000"),
        types.InlineKeyboardButton("💰 Custom", callback_data="stake_custom"),
    )
    kb.row(
        types.InlineKeyboardButton("▶️ START", callback_data="start"),
        types.InlineKeyboardButton("⏹️ STOP", callback_data="stop"),
    )
    kb.add(types.InlineKeyboardButton("🔄 REFRESH", callback_data="refresh"))
    kb.add(types.InlineKeyboardButton("📱 JOIN TELEGRAM", url="https://t.me/"))
    kb.add(types.InlineKeyboardButton("👑 ADMIN DASHBOARD", callback_data="admin"))
    return kb

def bottom_keyboard():
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.row("📊 Get Signal", "📈 MT5 Status")
    kb.row("⚙️ Settings", "❓ Help")
    return kb

def send_dashboard(chat_id):
    bot.send_message(chat_id, dashboard_text(), reply_markup=main_keyboard())

# --- /start ---
@bot.message_handler(commands=['start'])
def start_cmd(message):
    state["users"].add(message.from_user.id)
    bot.send_message(message.chat.id, dashboard_text(), reply_markup=main_keyboard())
    bot.send_message(message.chat.id, "Use the buttons below 👇", reply_markup=bottom_keyboard())

# --- BUTTON CLICKS ---
@bot.callback_query_handler(func=lambda c: True)
def callbacks(call):
    data = call.data
    chat_id = call.message.chat.id

    if data == "start":
        state["status"] = "RUNNING"
        bot.answer_callback_query(call.id, "Bot STARTED 🟢")
    elif data == "stop":
        state["status"] = "STOPPED"
        bot.answer_callback_query(call.id, "Bot STOPPED 🔴")
    elif data == "refresh":
        bot.answer_callback_query(call.id, "Refreshed 🔄")
    elif data == "demo":
        state["mode"] = "DEMO"
        state["balance"] = 1000.00
        state["status"] = "STOPPED"
        bot.answer_callback_query(call.id, "DEMO Mode Activated - $1000 Demo Balance")
    elif data == "connect_mt5":
        bot.send_message(chat_id, "🔗 CONNECT MT5\n\nSend your MT5 Login, Password and Server like this:\n`LOGIN PASSWORD SERVER`\n\nExample:\n`12345678 MyPass123 Exness-MT5Real`", parse_mode="Markdown")
        bot.answer_callback_query(call.id)
        return
    elif data.startswith("stake_"):
        if data == "stake_1": state["stake"] = 1
        elif data == "stake_5": state["stake"] = 5
        elif data == "stake_100": state["stake"] = 100
        elif data == "stake_1000": state["stake"] = 1000
        elif data == "stake_custom":
            bot.send_message(chat_id, "Send your custom stake amount. Example: 50")
            bot.answer_callback_query(call.id)
            return
        bot.answer_callback_query(call.id, f"Stake set to ${state['stake']}")
    elif data == "admin":
        if call.from_user.id != ADMIN_ID:
            bot.answer_callback_query(call.id, "❌ Admin Only", show_alert=True)
            return
        bot.send_message(chat_id,
            f"👑 ADMIN DASHBOARD\n\n"
            f"Total Users: {len(state['users'])}\n"
            f"Balance: ${state['balance']:.2f}\n"
            f"Stake: ${state['stake']:.2f}\n"
            f"Mode: {state['mode']}\n"
            f"Status: {state['status']}\n"
            f"MT5: {'Connected ✅' if state['mt5_connected'] else 'Not Connected ❌'}\n"
            f"Renewal: {state['renewal']}")
        bot.answer_callback_query(call.id)
        return

    # Update dashboard message after any click
    try:
        bot.edit_message_text(dashboard_text(), chat_id, call.message.message_id, reply_markup=main_keyboard())
    except:
        pass

# --- BOTTOM KEYBOARD ---
@bot.message_handler(func=lambda m: m.text == "📊 Get Signal")
def get_signal(message):
    bot.reply_to(message, "📊 V166 SIGNAL\nPair: XAUUSD (GOLD)\nDirection: BUY\nEntry: 2650.00\nTP: 2660.00\nSL: 2645.00\nConfidence: High")

@bot.message_handler(func=lambda m: m.text == "📈 MT5 Status")
def mt5_status(message):
    bot.reply_to(message, f"📈 MT5 Status: {'Connected ✅' if state['mt5_connected'] else 'Not Connected ❌ - Tap CONNECT MT5'}\nMode: {state['mode']}\nBalance: ${state['balance']:.2f}")

@bot.message_handler(func=lambda m: m.text == "⚙️ Settings")
def settings(message):
    bot.reply_to(message, f"⚙️ Settings\n\nBalance: ${state['balance']:.2f}\nStake: ${state['stake']:.2f}\nMode: {state['mode']}\nCoeff: {state['coeff']}\nMicros: {state['micros']}\n\nTap stake buttons to change stake.")

@bot.message_handler(func=lambda m: m.text == "❓ Help")
def help_cmd(message):
    bot.reply_to(message, "❓ Help\n\n1. Tap TRY DEMO FREE to test\n2. Tap CONNECT MT5 to connect your real account\n3. Choose Stake $1 / $5 / $100 / $1000\n4. Tap START to start trading\n5. Tap STOP to stop\n\nSupport: Contact Admin")

@bot.message_handler(func=lambda m: True)
def all_msg(message):
    # If user sends a number, treat as custom stake
    try:
        amount = float(message.text.replace("$","").strip())
        if 1 <= amount <= 10000:
            state["stake"] = amount
            send_dashboard(message.chat.id)
            return
    except:
        pass
    bot.reply_to(message, "Use the buttons 👇", reply_markup=bottom_keyboard())

print("V166 Bot running - My Gold Radar")
bot.infinity_polling()
