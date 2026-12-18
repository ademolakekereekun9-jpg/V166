import os
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = 9075375859  # <-- YOU, ONLY YOU

bot = telebot.TeleBot(TOKEN)

STATUS = "STOPPED"
LIVE_PRICE = 3737.60
TOTAL_USERS = 0
TOTAL_SIGNALS_SENT = 0

def is_admin(user_id):
    return user_id == ADMIN_ID

def main_keyboard():
    markup = InlineKeyboardMarkup()
    markup.row(InlineKeyboardButton("🎁 TRY DEMO FREE", callback_data="demo"))
    markup.row(InlineKeyboardButton("🔌 CONNECT MT5", callback_data="connect"))
    markup.row(InlineKeyboardButton("💵 $1", callback_data="deposit_1"),
               InlineKeyboardButton("💵 $5", callback_data="deposit_5"))
    markup.row(InlineKeyboardButton("▶️ START", callback_data="start_bot"),
               InlineKeyboardButton("⏹️ STOP", callback_data="stop_bot"))
    markup.row(InlineKeyboardButton("🔄 REFRESH", callback_data="refresh"))
    return markup

def admin_keyboard():
    markup = InlineKeyboardMarkup()
    markup.row(InlineKeyboardButton("👥 Users", callback_data="admin_users"),
               InlineKeyboardButton("📊 Stats", callback_data="admin_stats"))
    markup.row(InlineKeyboardButton("💰 Balance", callback_data="admin_balance"),
               InlineKeyboardButton("📡 Signals", callback_data="admin_signals"))
    markup.row(InlineKeyboardButton("▶️ START ALL", callback_data="admin_start_all"),
               InlineKeyboardButton("⏹️ STOP ALL", callback_data="admin_stop_all"))
    markup.row(InlineKeyboardButton("📢 Broadcast", callback_data="admin_broadcast"))
    markup.row(InlineKeyboardButton("🔙 Back to Menu", callback_data="back_menu"))
    return markup

def menu_text():
    emoji = "🟢 RUNNING" if STATUS == "RUNNING" else "🔴 STOPPED"
    return f"V166 Bot\nBalance: $1000.00\nStatus: {emoji}\nPair: XAUUSD\nLive Price: ${LIVE_PRICE:.2f}"

def admin_text():
    return f"""🔐 V166 ADMIN DASHBOARD

👥 Total Users: {TOTAL_USERS}
📡 Signals Sent: {TOTAL_SIGNALS_SENT}
💰 Balance: $1000.00
📈 Pair: XAUUSD
🟢 MT5: Connected
Status: {STATUS}

Admin ID: {ADMIN_ID}"""

@bot.message_handler(commands=['start'])
def handle_start(message):
    bot.send_message(message.chat.id, menu_text(), reply_markup=main_keyboard())

@bot.message_handler(commands=['admin'])
def handle_admin(message):
    if not is_admin(message.from_user.id):
        bot.send_message(message.chat.id, "⛔ Access Denied. You are not admin.")
        return
    bot.send_message(message.chat.id, admin_text(), reply_markup=admin_keyboard())

@bot.callback_query_handler(func=lambda call: call.data.startswith("admin_") or call.data == "back_menu")
def handle_admin_buttons(call):
    if not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "⛔ Not admin", show_alert=True)
        return
    chat_id = call.message.chat.id
    if call.data == "admin_users":
        bot.send_message(chat_id, f"👥 Users: {TOTAL_USERS}", reply_markup=admin_keyboard())
    elif call.data == "admin_stats":
        bot.send_message(chat_id, f"📊 Signals: {TOTAL_SIGNALS_SENT}", reply_markup=admin_keyboard())
    elif call.data == "admin_balance":
        bot.send_message(chat_id, "💰 Balance: $1000.00", reply_markup=admin_keyboard())
    elif call.data == "admin_signals":
        bot.send_message(chat_id, f"📡 Last: XAUUSD HOLD ${LIVE_PRICE:.2f}", reply_markup=admin_keyboard())
    elif call.data == "admin_start_all":
        bot.send_message(chat_id, "✅ All users STARTED", reply_markup=admin_keyboard())
    elif call.data == "admin_stop_all":
        bot.send_message(chat_id, "⏹️ All users STOPPED", reply_markup=admin_keyboard())
    elif call.data == "admin_broadcast":
        bot.send_message(chat_id, "📢 Send your broadcast message now.", reply_markup=admin_keyboard())
    elif call.data == "back_menu":
        bot.send_message(chat_id, menu_text(), reply_markup=main_keyboard())
    bot.answer_callback_query(call.id)

print("V166 Bot running - Admin locked to 9075375859")
bot.infinity_polling()
